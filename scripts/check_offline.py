"""Run deterministic offline checks and a temporary stub/resume grid; no API calls."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    env=dict(os.environ, PROVIDER='stub')
    subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=ROOT,env=env,check=True)
    with tempfile.TemporaryDirectory(prefix='finql-offline-') as folder:
        results=Path(folder)/'smoke.jsonl'
        command=[sys.executable,'scripts/run_pilot.py','--provider','stub','--results',str(results)]
        subprocess.run(command,cwd=ROOT,env=env,check=True,stdout=subprocess.DEVNULL)
        before=results.read_bytes()
        subprocess.run(command,cwd=ROOT,env=env,check=True,stdout=subprocess.DEVNULL)
        assert results.read_bytes()==before, 'Resume changed committed results'
        rows=[json.loads(line) for line in before.splitlines()]
        assert len(rows)==42
        assert len({(r['task_id'],r['condition'],r['n'],r['seed']) for r in rows})==42
        assert all(r['total_output_tokens']<=r['budget_tokens'] for r in rows)
        assert all(not r['latency_valid'] and r['provider']=='stub' for r in rows)
        assert all(r['evaluation'] for r in rows)
    print('Offline checks passed: tests, 42 unique cells, budgets, provenance and byte-identical resume.')

if __name__=='__main__':
    main()
