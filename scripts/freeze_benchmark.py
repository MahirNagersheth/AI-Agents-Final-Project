"""Import Mahika's committed candidate snapshot into the checksum-manifest loader.

No download, model call, reference hint, or implicit acceptance of heuristic labels.
For official release subsets use scripts/prepare_benchmark.py instead.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',default='tasks/bigcodebench_frozen.json')
    parser.add_argument('--manifest',default='tasks/mahika_candidate.json')
    args=parser.parse_args()
    source=Path(args.source); target=Path(args.manifest)
    if target.exists():
        parser.error('Manifest exists; use a new path for a revised selection')
    data=source.read_bytes(); rows=json.loads(data)
    ids=[r['id'] for r in rows]
    if not ids or len(ids)!=len(set(ids)):
        parser.error('Snapshot IDs must be nonempty and unique')
    result={'dataset':'team-frozen-bigcodebench','version':'mahika-snapshot-32b5135',
            'source':'Git commit 32b5135; upstream version claimed v0.1.2, not independently verified',
            'data_file':os.path.relpath(source.resolve(),target.parent.resolve()),
            'sha256':hashlib.sha256(data).hexdigest(),'prompt_mode':'instruct',
            'task_ids':ids,'decomposability':{},
            'selection_status':'30 candidate tasks; dependency/reference and independent annotation review required'}
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,indent=2)+'\n')
    print(f'Imported {len(ids)} candidates without promoting heuristic labels')

if __name__=='__main__':
    main()
