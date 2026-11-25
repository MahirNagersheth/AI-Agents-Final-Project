"""Load sample tasks and checksum-pinned BigCodeBench snapshots.

In stub provider mode, the loader appends a hidden '#REF:' block to each task's
prompt carrying the reference solution, so the stub model can 'solve' it and the
executor runs REAL pass/fail. Real providers never see that block (see build).
"""
from __future__ import annotations

import json
import os

from core.types import Task
from core import config

_HERE = os.path.dirname(__file__)


def load_sample_tasks(for_stub: bool | None = None) -> list[Task]:
    if for_stub is None:
        for_stub = config.FROZEN["default_provider"] == "stub"
    with open(os.path.join(_HERE, "sample_tasks.json")) as f:
        raw = json.load(f)
    tasks = []
    for r in raw:
        prompt = r["prompt"]
        if for_stub:
            # hidden hint ONLY for the stub model, so the pipeline produces
            # real pass/fail without any API. Real runs set for_stub=False.
            prompt = prompt + f"\n\n#REF:\n{r['reference']}\n#ENDREF"
        tasks.append(Task(id=r["id"], prompt=prompt, test_code=r["test_code"],
                          entry_point=r["entry_point"],
                          decomposable=r.get("decomposable"),
                          trusted_fixture=bool(for_stub), dataset_revision="sample-v1"))
    return tasks


def load_bigcodebench_subset(task_ids=None, *, manifest_path=None):
    """Load a frozen local JSONL snapshot; never download or expose reference answers.

    Manifest pins dataset SHA256, task IDs, prompt mode and optional human
    decomposability labels. It is built separately by scripts/prepare_benchmark.py.
    """
    from pathlib import Path
    import hashlib
    manifest_path = Path(manifest_path or Path(_HERE) / "bigcodebench_manifest.json")
    manifest = json.loads(manifest_path.read_text())
    if manifest.get('dataset') not in ('bigcode/bigcodebench', 'team-frozen-bigcodebench'):
        raise ValueError('Unexpected benchmark dataset')
    path = (manifest_path.parent / manifest['data_file']).resolve()
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != manifest['sha256']:
        raise ValueError('Dataset hash mismatch; refusing changed benchmark')
    selected = manifest['task_ids'] if task_ids is None else task_ids
    if not selected or len(set(selected)) != len(selected):
        raise ValueError('Task IDs must be nonempty and unique')
    if not set(selected) <= set(manifest['task_ids']):
        raise ValueError('Requested task is outside the frozen subset')
    if manifest['dataset'] == 'team-frozen-bigcodebench':
        # Mahika's committed snapshot is a JSON list, with a unittest runner suffix.
        # Strip only the known wrapper; the executor discovers/runs TestCases once.
        raw = json.loads(data)
        marker = '\nimport unittest as _unittest\n_suite = '
        rows = []
        for r in raw:
            if marker not in r['test_code']:
                raise ValueError('Imported benchmark has an unrecognized unittest wrapper')
            rows.append({'task_id':r['id'], 'instruct_prompt':r['prompt'],
                         'complete_prompt':r['prompt'], 'code_prompt':'',
                         'test':r['test_code'].split(marker,1)[0],
                         'entry_point':r['entry_point']})
    else:
        rows = [json.loads(line) for line in data.decode().splitlines() if line.strip()]
    by_id = {r['task_id']: r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError('Duplicate benchmark IDs')
    if not set(selected) <= set(by_id):
        raise ValueError('Frozen task IDs missing from dataset')
    mode = manifest.get('prompt_mode', 'instruct')
    if mode not in ('instruct', 'complete'):
        raise ValueError('Unknown prompt mode')
    labels = manifest.get('decomposability', {})
    tasks = []
    for task_id in selected:
        row = by_id[task_id]
        label = labels.get(task_id, {}).get('value')
        if label is not None and type(label) is not bool:
            raise ValueError('Decomposability must be true/false/null')
        if label is not None and not labels[task_id].get('reason'):
            raise ValueError('Decomposability labels require a rationale')
        prompt = row[mode + '_prompt']
        if mode == 'instruct':
            prompt += '\nFunction signature/import context:\n' + row['code_prompt']
        if not prompt.strip() or not row['test'].strip() or not row['entry_point'].isidentifier():
            raise ValueError('Invalid benchmark task fields')
        tasks.append(Task(task_id, prompt, row['test'], row['entry_point'], label,
                          test_kind='unittest', trusted_fixture=False,
                          dataset_revision=manifest['version'] + ':' + manifest['sha256']))
    return tasks
