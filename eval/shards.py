"""Validate and combine disjoint task shards without changing experiment identity."""
import json
import hashlib
from pathlib import Path
from providers.checkpoints import digest
from core.config import FIXED_N
from eval.metrics import load_results, validate_rows


def expected_cells(manifest):
    grid=manifest['grid']
    return {(t['id'],c,n,s) for t in manifest['tasks'] for c in grid['conditions']
            for n in grid['n_values'] if FIXED_N.get(c,n) == n for s in grid['seeds']}


def merge_shards(paths, output, allow_partial=False):
    if len(paths) < 2:
        raise ValueError('Provide at least two shard files')
    output=Path(output)
    destinations=[output,Path(str(output)+'.manifest.json'),Path(str(output)+'.merge.json')]
    if any(p.exists() for p in destinations):
        raise ValueError('Output artifacts already exist; choose a new path')
    manifest=None; rows=[]
    for path in paths:
        current=json.loads(Path(str(path)+'.manifest.json').read_text())
        if current.get('schema') != 3 or 'grid' not in current:
            raise ValueError('Shards require schema 3 full-study manifests')
        if manifest is not None and current != manifest:
            raise ValueError('Incompatible shard manifests: config/source/tasks/executor must match')
        manifest=current
        part=load_results(path)
        if any(r.get('experiment_id') != digest(manifest) for r in part):
            raise ValueError('Row identity does not match manifest')
        rows.extend(part)
    validate_rows(rows)  # duplicates are errors, even if their contents match
    expected=expected_cells(manifest)
    actual={(r['task_id'],r['condition'],r['n'],r['seed']) for r in rows}
    if actual - expected:
        raise ValueError('Rows outside frozen study grid')
    missing=sorted(expected-actual)
    if missing and not allow_partial:
        raise ValueError(f'Incomplete study: {len(missing)} missing cells')
    if any(r['provider'] != manifest['provider'] or r['model'] != manifest['model']
           or r['budget_tokens'] != manifest['budget'] for r in rows):
        raise ValueError('Row metadata differs from manifest')
    audit={'experiment_id':digest(manifest),'complete':not missing,'cells':len(rows),
           'expected_cells':len(expected),'missing_cells':missing,
           'inputs':[{'name':Path(p).name,'sha256':hashlib.sha256(Path(p).read_bytes()).hexdigest()} for p in paths]}
    rows.sort(key=lambda r:(r['task_id'],r['condition'],r['n'],r['seed']))
    encoded_rows = ''.join(json.dumps(r,allow_nan=False)+'\n' for r in rows)
    encoded_manifest = json.dumps(manifest,indent=2,allow_nan=False)
    encoded_audit = json.dumps(audit,indent=2,allow_nan=False)
    output.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation prevents overwriting a prior export. All validation precedes writes.
    with destinations[0].open('x') as f:
        f.write(encoded_rows)
    with destinations[1].open('x') as f: f.write(encoded_manifest)
    with destinations[2].open('x') as f: f.write(encoded_audit)
    return audit
