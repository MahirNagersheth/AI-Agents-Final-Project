"""Local Docker reference/negative-control checks; never calls a model provider."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import config
from core.types import Task
from tasks.loader import load_bigcodebench_subset
from eval.executor import evaluate, executor_identity


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', default='tasks/research_pilot.json')
    parser.add_argument('--output', default='results/evaluator-validation.json')
    args = parser.parse_args()
    path = Path(args.manifest)
    tasks = load_bigcodebench_subset(manifest_path=path)
    identity = executor_identity(tasks, 'stub')
    config.FROZEN['eval_image'] = identity['image_id']
    manifest = json.loads(path.read_text())
    rows = {r['task_id']: r for r in map(json.loads, (path.parent / manifest['data_file']).read_text().splitlines())}
    results = []
    for task in tasks:
        row = rows[task.id]
        reference = evaluate(row['code_prompt'] + row['canonical_solution'], task, timeout_s=30)
        negative = evaluate('def task_func(*args, **kwargs): raise RuntimeError("negative control")', task)
        results.append({'task_id':task.id, 'reference':reference.to_dict(), 'negative_control':negative.to_dict()})
    checks = [
        ('nonroot_readonly', 'import os\ndef answer():\n assert os.getuid() != 0\n try:\n  open("/host-write-probe", "w")\n except OSError:\n  return True\n return False', 'assert answer()'),
        ('network', 'import socket\ndef answer():\n try:\n  socket.create_connection(("1.1.1.1",443),timeout=.2)\n except OSError:\n  return True\n return False', 'assert answer()'),
        ('environment', 'import os\ndef answer(): return not any("API_KEY" in k or "TOKEN_SECRET" in k for k in os.environ)', 'assert answer()'),
    ]
    isolation = {name:evaluate(code,Task(name,'',test,'answer')).to_dict() for name,code,test in checks}
    timeout = evaluate('while True: pass', Task('timeout','','assert answer()','answer'), timeout_s=2)
    valid = all(r['reference']['passed'] and r['reference']['tests_run'] > 0 and not r['negative_control']['passed'] for r in results)
    valid &= all(r['passed'] for r in isolation.values()) and timeout.status == 'timeout'
    report = {'manifest_sha256':hashlib.sha256(path.read_bytes()).hexdigest(), 'executor':identity,
              'references':results,'isolation_checks':isolation,'timeout':timeout.to_dict(),'passed':valid}
    output=Path(args.output); output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
    return 0 if valid else 1


if __name__ == '__main__':
    raise SystemExit(main())
