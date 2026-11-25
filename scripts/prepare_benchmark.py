"""Download an explicitly versioned official release and freeze a selected subset."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', default='v0.1.1')
    parser.add_argument('--ids', nargs='+')
    parser.add_argument('--restore', help='Restore the data snapshot referenced by an existing manifest')
    parser.add_argument('--data')
    parser.add_argument('--manifest', default='tasks/bigcodebench_manifest.json')
    parser.add_argument('--local-source', help='Use existing JSONL without network')
    args = parser.parse_args()
    if args.restore:
        existing = Path(args.restore)
        manifest = json.loads(existing.read_text())
        target = (existing.parent / manifest['data_file']).resolve()
        if target.exists():
            data = target.read_bytes()
        else:
            source = manifest['source']
            if not source.startswith('https://github.com/bigcode-project/bigcodebench-annotation/releases/download/'):
                parser.error('Restore requires an official versioned release URL')
            with urllib.request.urlopen(source, timeout=60) as response:
                data = gzip.decompress(response.read())
        if hashlib.sha256(data).hexdigest() != manifest['sha256']:
            parser.error('Snapshot checksum differs from committed manifest')
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        print('Verified/restored frozen benchmark snapshot')
        return
    if not args.ids:
        parser.error('--ids is required when creating a manifest')
    if not re.fullmatch(r'v\d+\.\d+\.\d+', args.version):
        parser.error('Provide an explicit release version')
    manifest_path = Path(args.manifest)
    data_path = Path(args.data or f'results/datasets/BigCodeBench-{args.version}.jsonl')
    if manifest_path.exists() or data_path.exists():
        parser.error('Choose new paths; existing snapshots/manifests are not overwritten')
    url = f'https://github.com/bigcode-project/bigcodebench-annotation/releases/download/{args.version}/BigCodeBench.jsonl.gz'
    if args.local_source:
        data = Path(args.local_source).read_bytes()
    else:
        with urllib.request.urlopen(url, timeout=60) as response:
            data = gzip.decompress(response.read())
    rows = [json.loads(line) for line in data.decode().splitlines() if line.strip()]
    ids = [row['task_id'] for row in rows]
    if len(ids) != len(set(ids)) or len(args.ids) != len(set(args.ids)) or not set(args.ids) <= set(ids):
        parser.error('Duplicate or missing IDs')
    data_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    data_path.write_bytes(data)
    manifest_path.write_text(json.dumps({
        'dataset': 'bigcode/bigcodebench', 'version': args.version, 'source': url,
        'data_file': os.path.relpath(data_path.resolve(), manifest_path.parent.resolve()),
        'sha256': hashlib.sha256(data).hexdigest(), 'prompt_mode': 'instruct',
        'task_ids': args.ids, 'decomposability': {},
        'selection_status': 'candidate subset; annotate strata before study freeze'
    }, indent=2) + '\n')
    print(f'Frozen {len(args.ids)} task IDs from {len(rows)} rows in {manifest_path}')


if __name__ == '__main__':
    main()
