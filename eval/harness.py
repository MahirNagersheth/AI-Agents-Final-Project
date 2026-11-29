"""Checkpointed experiments; manifests isolate configurations and account provenance."""
from dataclasses import asdict
import json
import os
from pathlib import Path
import tempfile

from core import config
from agents import REGISTRY
from agents.coordinated import ROUNDS
from eval.failure_tags import tag_failure
from eval.executor import executor_identity
from agents.execution import allocate_budget
from providers import router
from providers.accounts import Account, load_accounts
from providers.checkpoints import Store, Session, digest

ROOT = Path(__file__).resolve().parents[1]


def manifest_for(tasks, provider, budget, accounts, executor=None):
    # Hash source content, including uncommitted edits, rather than credentials
    # or a Git commit that may only change documentation.
    source = {str(p.relative_to(ROOT)): p.read_text() for folder in
              ('core', 'agents', 'providers', 'eval', 'tasks')
              for p in sorted((ROOT / folder).glob('*.py'))}
    return {'schema': 3, 'provider': provider, 'model': config.FROZEN['model_id'],
            'budget': budget, 'config': dict(config.FROZEN),
            'tasks': [asdict(t) for t in tasks], 'source_hash': digest(source),
            # Credentials/order are excluded, but compatibility identity is fixed.
            'revision': accounts[0].revision, 'serving': accounts[0].serving,
            'executor': executor, 'seed_policy': 'sail-replicate-id-only; seeded-request-elsewhere-v2'}


def export_results(store, experiment, results_path):
    path = Path(results_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.stat().st_size:
        with path.open() as f:
            for line in f:
                if json.loads(line).get('experiment_id') != experiment:
                    raise ValueError('Result file belongs to a different/legacy experiment; use a new path')
    with store.connect() as db:
        rows = db.execute('SELECT result FROM cells WHERE experiment=? ORDER BY cell', (experiment,)).fetchall()
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as f:
            for row in rows:
                f.write(row[0] + '\n')
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def run(tasks, conditions, n_values, seeds, *, provider=None,
        results_path='results/runs.jsonl', budget_tokens=None, verbose=True,
        checkpoint_path=None, shard_index=0, shard_count=1, prepare_only=False):
    if type(shard_count) is not int or type(shard_index) is not int or not 0 <= shard_index < shard_count:
        raise ValueError('Shard index must be in [0, shard_count)')
    if shard_count > len(tasks):
        raise ValueError('Shard count cannot exceed task count')
    if Path(str(results_path) + '.merge.json').exists():
        raise ValueError('Merged analysis exports cannot be resumed; use original shard checkpoints')
    provider = provider or config.FROZEN['default_provider']
    budget = config.FROZEN['budget_tokens'] if budget_tokens is None else budget_tokens
    if type(budget) is not int or budget < 1 or any(type(n) is not int or n < 1 for n in n_values):
        raise ValueError('Budget and N must be positive')
    if not tasks or not conditions or not n_values or not seeds:
        raise ValueError('Experiment grid must not be empty')
    if len({t.id for t in tasks}) != len(tasks):
        raise ValueError('Task IDs must be unique')
    if len(set(conditions)) != len(conditions) or len(set(n_values)) != len(n_values) or len(set(seeds)) != len(seeds):
        raise ValueError('Experiment dimensions must not contain duplicates')
    if any(type(seed) is not int for seed in seeds):
        raise ValueError('Seeds must be integers')
    if any(cond not in config.CONDITION_CHOICES for cond in conditions):
        raise ValueError('Managed harness supports only the three primary conditions')
    for cond in conditions:
        if cond in config.FIXED_N and config.FIXED_N[cond] not in n_values:
            raise ValueError(f'Include N={config.FIXED_N[cond]} for {cond}')
        if cond in ('strong_single', 'manager_team') and budget != 24000:
            raise ValueError('Reviewed conditions require budget 24000')
    for cond in conditions:
        for n in n_values:
            calls = n * (ROUNDS + 1) if cond in ('coordinated', 'independent_revision') else (1 if cond == 'single' else n)
            allocate_budget(budget, calls)
    if provider != 'stub' and any(t.trusted_fixture for t in tasks):
        raise ValueError('Trusted fixtures cannot be used with real generation')
    executor = executor_identity(tasks, provider)
    # Resolve tags to immutable local image identity before generation/evaluation.
    if executor['backend'] == 'docker':
        config.FROZEN['eval_image'] = executor['image_id']
    accounts = load_accounts(provider, config.FROZEN['model_id'])
    if provider == 'stub':
        accounts = [Account('STUB', provider, config.FROZEN['model_id'], 'stub',
                            'stub-v1', 'stub', '', 'stub', False)]
    if provider != 'stub' and any('#REF:' in t.prompt for t in tasks):
        raise ValueError('Reference-bearing tasks are restricted to stub runs')
    manifest = manifest_for(tasks, provider, budget, accounts, executor)
    manifest['grid'] = {'conditions': list(conditions), 'n_values': list(n_values), 'seeds': list(seeds)}
    selected_tasks = tasks[shard_index::shard_count]
    store = Store(checkpoint_path or str(results_path) + '.sqlite3')
    try:
        session = Session(store, manifest, accounts, router.send_account)
        export_results(store, session.id, results_path)  # reject foreign results before any calls
        sidecar = Path(str(results_path) + '.manifest.json')
        if sidecar.exists() and json.loads(sidecar.read_text()) != manifest:
            raise ValueError('Manifest sidecar differs; choose a new result path')
        if not sidecar.exists():
            with sidecar.open('x') as f:
                json.dump(manifest, f, indent=2)
                f.write('\n')
        if prepare_only:
            return results_path
        with router.checkpoint_session(session):
            for task in selected_tasks:
                for cond in conditions:
                    solve = REGISTRY[cond]
                    for seed in seeds:
                        for n in n_values:
                            if config.FIXED_N.get(cond, n) != n:
                                continue
                            with session.cell([task.id, cond, n, seed]) as cell:
                                with store.connect() as db:
                                    done = db.execute('SELECT 1 FROM cells WHERE experiment=? AND cell=?',
                                                      (session.id, cell)).fetchone()
                                if done:
                                    continue
                                # Each N has its own budget and checkpoint namespace.
                                result = solve(task, budget_tokens=budget, n=n, seed=seed,
                                               provider=provider, model=config.FROZEN['model_id'])
                                usage = session.usage()
                                result.truncated_calls = usage['truncated_calls']
                                result.failure_tags = tag_failure(result)
                                record = asdict(result)  # retain code for reproducibility
                                record.update(session.provenance())
                                # Primary strategies measure elapsed solve time before evaluation.
                                record['latency_valid'] &= cond in config.PRIMARY_CONDITIONS
                                if result.total_output_tokens > budget:
                                    raise ValueError('Strategy exceeded global output budget')
                                record.update(usage)
                                record['decomposable'] = task.decomposable
                                record['budget_tokens'] = budget
                                with store.connect() as db:
                                    db.execute('INSERT INTO cells VALUES (?,?,?)',
                                               (session.id, cell, json.dumps(record)))
                                export_results(store, session.id, results_path)
                                if verbose:
                                    print(f'{task.id} {cond} n={n} seed={seed} pass={result.passed} '
                                          f'accounts={record["accounts_used"]}')
        return results_path
    finally:
        store.close()
