"""Aggregate results and compute the headline number: the break-even N."""
from __future__ import annotations

import json
from collections import defaultdict
from statistics import mean


def load_results(path: str) -> list[dict]:
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def aggregate(rows: list[dict]):
    """Mean pass rate, tokens, latency per (condition, n), averaged over seeds/tasks."""
    experiments = {r.get('experiment_id') for r in rows}
    if len(experiments) > 1:
        raise ValueError('Filter to one experiment before aggregation')
    latency_cohorts = {tuple(r.get('deployments_used', [])) for r in rows if r.get('latency_valid')}
    # Never merge timings from different accounts/deployments. Accuracy may
    # still aggregate compatible accounts within a single experiment.
    one_latency_cohort = len(latency_cohorts) == 1
    buckets = defaultdict(lambda: {"pass": [], "tok": [], "lat": [], "coord": []})
    for r in rows:
        b = buckets[(r["condition"], r["n"])]
        b["pass"].append(1.0 if r["passed"] else 0.0)
        b["tok"].append(r["total_output_tokens"])
        if r.get("latency_valid") and one_latency_cohort:
            b["lat"].append(r["latency_s"])
        b["coord"].append(r.get("coordination_tokens", 0))
    out = {}
    for (cond, n), b in buckets.items():
        out[(cond, n)] = {
            "pass_rate": mean(b["pass"]),
            "avg_tokens": mean(b["tok"]),
            "avg_latency": mean(b["lat"]) if b["lat"] else float("nan"),
            "n_latency_samples": len(b["lat"]),
            "avg_coord_tokens": mean(b["coord"]),
            "n_samples": len(b["pass"]),
        }
    return out


def break_even_n(agg: dict, target="coordinated", baseline="ensemble"):
    """Smallest n where target's pass rate first exceeds baseline's. None if never."""
    ns = sorted({n for (_, n) in agg})
    for n in ns:
        t = agg.get((target, n))
        b = agg.get((baseline, 1 if baseline == 'single' else n))
        if t and b and t["pass_rate"] > b["pass_rate"]:
            return n
    return None


def summary_table(agg: dict) -> str:
    lines = [f"{'condition':15s} {'n':>3} {'pass':>6} {'tokens':>8} {'latency':>8} {'rev_out':>7}"]
    for (cond, n) in sorted(agg):
        a = agg[(cond, n)]
        lines.append(f"{cond:15s} {n:>3} {a['pass_rate']:>6.2f} "
                     f"{a['avg_tokens']:>8.0f} {a['avg_latency']:>8.3f} "
                     f"{a['avg_coord_tokens']:>7.0f}")
    return "\n".join(lines)



def _bootstrap(values, repeats=2000, seed=0):
    """Percentile bootstrap of task-level means, not independent seed rows."""
    import random
    if not values:
        return None
    rng = random.Random(seed)
    estimates = sorted(mean(rng.choices(values, k=len(values))) for _ in range(repeats))
    return [estimates[int(.025 * (repeats - 1))], estimates[int(.975 * (repeats - 1))]]


def validate_rows(rows):
    keys = [(r['task_id'], r['condition'], r['n'], r['seed']) for r in rows]
    if len(keys) != len(set(keys)):
        raise ValueError('Duplicate experiment cells; refusing double-counting')
    if len({r.get('experiment_id') for r in rows}) > 1:
        raise ValueError('Filter to one experiment')


def paired_effects(rows, target='coordinated', baseline='ensemble', metric='accuracy', repeats=2000):
    """Positive effect favors target. CIs are exploratory/pointwise, not simultaneous."""
    validate_rows(rows)
    if metric not in ('accuracy', 'latency'):
        raise ValueError('Metric must be accuracy or latency')
    if metric == 'latency':
        rows = [r for r in rows if r.get('latency_valid')]
        if len({tuple(r['deployments_used']) for r in rows}) > 1:
            raise ValueError('Latency comparisons require a single deployment cohort')
    out = []
    for n in sorted({r['n'] for r in rows if r['condition'] == target}):
        target_rows = {(r['task_id'], r['seed']): r for r in rows if r['condition'] == target and r['n'] == n}
        base_n = 1 if baseline == 'single' else n
        base_rows = {(r['task_id'], r['seed']): r for r in rows if r['condition'] == baseline and r['n'] == base_n}
        pairs = target_rows.keys() & base_rows.keys()
        clusters = defaultdict(list)
        for key in sorted(pairs):
            t, b = target_rows[key], base_rows[key]
            effect = (float(t['passed']) - float(b['passed']) if metric == 'accuracy'
                      else b['latency_s'] - t['latency_s'])
            clusters[key[0]].append(effect)
        task_means = [mean(values) for values in clusters.values()]
        out.append({'n': n, 'baseline_n': base_n, 'baseline': baseline, 'target': target,
                    'metric': metric, 'effect': mean(task_means) if task_means else None,
                    'ci95': _bootstrap(task_means, repeats), 'paired_tasks': len(task_means),
                    'paired_cells': len(pairs),
                    'unmatched_cells': len(target_rows.keys() ^ base_rows.keys()),
                    'uncertainty_note': 'Task-cluster percentile bootstrap; pointwise, exploratory; small task counts are unstable'})
    return out


def report_results(rows, repeats=2000):
    validate_rows(rows)
    strata = {'all': rows, 'decomposable': [r for r in rows if r.get('decomposable') is True],
              'monolithic': [r for r in rows if r.get('decomposable') is False],
              'unlabeled': [r for r in rows if r.get('decomposable') is None]}
    report = {'experiment_id': rows[0].get('experiment_id') if rows else None,
              'cells': len(rows), 'strata': {}, 'latency_cohorts': {}}
    for label, subset in strata.items():
        groups = aggregate(subset)
        summary = []
        for (cond, n), stats in sorted(groups.items()):
            cluster = defaultdict(list)
            for r in subset:
                if r['condition'] == cond and r['n'] == n:
                    cluster[r['task_id']].append(float(r['passed']))
            values = [mean(v) for v in cluster.values()]
            summary.append(dict(condition=cond, n=n, **stats,
                                task_weighted_pass_rate=mean(values),
                                accuracy_ci95=_bootstrap(values, repeats), tasks=len(values)))
        comparisons = {baseline: paired_effects(subset, baseline=baseline, repeats=repeats)
                       for baseline in ('single', 'ensemble')}
        crossovers = {}
        for baseline, effects in comparisons.items():
            crossovers[baseline] = next((e['n'] for e in effects if e['effect'] is not None and e['effect'] > 0), None)
        report['strata'][label] = {'summary': summary, 'paired_accuracy': comparisons,
                                   'observed_accuracy_crossover': crossovers}
    cohorts = sorted({tuple(r.get('deployments_used', [])) for r in rows if r.get('latency_valid')})
    for cohort in cohorts:
        subset = [r for r in rows if r.get('latency_valid') and tuple(r.get('deployments_used', [])) == cohort]
        comparisons = {baseline: paired_effects(subset, baseline=baseline, metric='latency', repeats=repeats)
                       for baseline in ('single', 'ensemble')}
        report['latency_cohorts'][json.dumps(cohort)] = {
            'paired_latency': comparisons,
            'observed_latency_crossover': {b: next((e['n'] for e in effects if e['effect'] is not None and e['effect'] > 0), None)
                                          for b, effects in comparisons.items()}}
    known_costs = [r['estimated_token_cost_usd'] for r in rows if r.get('estimated_token_cost_usd') is not None]
    report['usage'] = {'output_tokens': sum(r['total_output_tokens'] for r in rows),
                       'known_estimated_token_cost_usd': sum(known_costs) if known_costs else None,
                       'cells_without_cost_estimate': len(rows) - len(known_costs),
                       'note': 'Token estimates only; GPU runtime and uncertain failed-request charges are excluded'}
    contexts = [r['communication'] for r in rows if r.get('communication')]
    report['communication'] = {
        'cells_with_accounting': len(contexts),
        'revision_output_tokens': sum(c.get('revision_output_tokens', 0) for c in contexts),
        'peer_payload_utf8_bytes': sum(c.get('peer_payload_utf8_bytes', 0) for c in contexts),
        'peer_messages': sum(c.get('peer_messages', 0) for c in contexts),
        'peer_context_tokens': None,
        'note': 'Bytes are exact payload sizes; revision output is not communication overhead. Peer token attribution requires a frozen tokenizer.'}
    # Strict JSON: missing latency is null, never NaN or a fictitious zero.
    import math
    def finite(value):
        if isinstance(value, float) and not math.isfinite(value):
            return None
        if isinstance(value, dict):
            return {k: finite(v) for k, v in value.items()}
        if isinstance(value, list):
            return [finite(v) for v in value]
        return value
    return finite(report)


def significance_report(rows, iters=2000, stratum_map=None):
    """Mahika's paired-report interface, using matched seeds and task-cluster CIs.

    Pointwise intervals are exploratory; no uncentered-bootstrap p-values or
    multiple-N significance claims. Missing strata remain unknown.
    """
    if stratum_map is not None:
        rows = [dict(r, decomposable={'decomposable':True,'monolithic':False}.get(
            stratum_map.get(r['task_id']))) for r in rows]
    report = report_results(rows, repeats=iters)
    lines = ['Paired accuracy effects (task-cluster bootstrap; matched task/seed pairs).']
    for label, group in report['strata'].items():
        if not group['summary']:
            continue
        lines.append(label.upper())
        for baseline, effects in group['paired_accuracy'].items():
            for e in effects:
                lines.append(f"coordinated@{e['n']} vs {baseline}@{e['baseline_n']}: "
                             f"effect={e['effect']} ci95={e['ci95']} "
                             f"tasks={e['paired_tasks']} pairs={e['paired_cells']} "
                             f"unmatched={e['unmatched_cells']}")
    lines.append('Pointwise exploratory intervals; no adjusted significance claim across N.')
    return '\n'.join(lines)


if __name__ == '__main__':
    import sys
    rows = load_results(sys.argv[1] if len(sys.argv) > 1 else 'results/runs.jsonl')
    print(summary_table(aggregate(rows)))
    print(significance_report(rows))
