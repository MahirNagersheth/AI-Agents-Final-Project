"""Replay coordinated drafts once per task and exact code in the frozen evaluator."""
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agents.base import extract_code, vote_details
from core import config
from core.types import Task
from eval.executor import evaluate


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def main():
    results = ROOT / 'results'
    source = results / 'sweep-combined.jsonl.manifest.json'
    manifest = json.loads(source.read_text())
    config.FROZEN.update(executor='docker', eval_image=manifest['executor']['image_id'])
    tasks = {t['id']: Task(**t) for t in manifest['tasks']}
    namespace = digest(source.read_text())
    cache = sqlite3.connect(results / 'draft-audit-cache.sqlite3')
    cache.execute('create table if not exists scores (manifest, task, hash, status, passed, primary key(manifest, task, hash))')
    counts = Counter()
    for owner in ('mahir', 'mahika'):
        shard = results / f'sweep-{owner}.jsonl'
        db = sqlite3.connect(Path(str(shard)+'.sqlite3').as_uri()+'?mode=ro', uri=True)
        for line in shard.read_text().splitlines():
            row = json.loads(line)
            if row['condition'] != 'coordinated':
                continue
            task = tasks[row['task_id']]
            assert not task.trusted_fixture
            codes = {}
            for call in row['call_ids']:
                req, resp = db.execute('select request,response from calls where experiment=? and id=?', (row['experiment_id'],call)).fetchone()
                stage_agent = divmod(json.loads(req)['seed'] - 1000*row['seed'], 100)
                assert stage_agent not in codes
                codes[stage_agent] = extract_code(json.loads(resp)['text'])
            n = row['n']
            final = [codes[2,i] for i in range(n)]
            assert len(codes)==3*n and vote_details(final)['code']==row['code']
            def score(code):
                key = (namespace,task.id,digest(code))
                existing = cache.execute('select passed from scores where manifest=? and task=? and hash=?', key).fetchone()
                if existing:
                    return bool(existing[0])
                verdict = evaluate(code, task, timeout_s=30)
                with cache:
                    cache.execute('insert into scores values (?,?,?,?,?)', (*key,verdict.status,verdict.passed))
                return verdict.passed
            passes = {pos:score(code) for pos,code in codes.items()}
            for stage in (1,2):
                for i in range(n):
                    counts[f'{passes[stage-1,i]}_to_{passes[stage,i]}'] += 1
            counts['missed_correct_final_candidate'] += any(passes[2,i] for i in range(n)) and not score(row['code'])
            counts['cells'] += 1
        db.close()
    print(json.dumps(counts, indent=2))
    cache.close()


if __name__ == '__main__':
    main()
