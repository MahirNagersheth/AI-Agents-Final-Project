"""Recover revision trajectories and transfer recorded verdicts for identical task/code pairs."""
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from agents.base import extract_code, vote_details


def read_rows(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def audit():
    results = ROOT / 'results'
    scores = defaultdict(set)
    corrections = {tuple(r['cell']): r['result']['passed'] for r in
                   read_rows(ROOT / 'analysis/process_error_audit/replays.jsonl')}
    for row in read_rows(results / 'sweep-combined.jsonl'):
        cell = tuple(row[k] for k in ('task_id', 'condition', 'n', 'seed'))
        scores[cell[0], row['code']].add(corrections.get(cell, row['passed']))
    summary = {}
    for owner in ('mahir', 'mahika'):
        path = results / f'sweep-{owner}.jsonl'
        checkpoint = Path(str(path) + '.sqlite3')
        rows = read_rows(path)
        counts = Counter(cells=len(rows), linked_calls=sum(len(r['call_ids']) for r in rows))
        summary[owner] = counts
        if not checkpoint.exists():
            continue
        with sqlite3.connect(checkpoint.as_uri() + '?mode=ro', uri=True) as db:
            for row in rows:
                task, n, seed = row['task_id'], row['n'], row['seed']
                drafts = {}
                for call in row['call_ids']:
                    request, response = db.execute(
                        'select request,response from calls where id=? and experiment=?',
                        (call, row['experiment_id'])).fetchone()
                    request, response = json.loads(request), json.loads(response)
                    counts['recovered_calls'] += 1
                    if row['condition'] != 'coordinated':
                        continue
                    stage, agent = divmod(request['seed'] - 1000 * seed, 100)
                    assert 0 <= stage <= 2 and 0 <= agent < n and (stage, agent) not in drafts
                    drafts[stage, agent] = extract_code(response['text'])
                    counts[f'stage_{stage}_length_stops'] += response['finish_reason'] == 'length'
                if not drafts:
                    continue
                assert len(drafts) == 3*n
                final = [drafts[2,i] for i in range(n)]
                selected = vote_details(final)['code']
                assert selected == row['code']
                counts['reproduced_coordinated_votes'] += 1

                def verdict(code):
                    known = scores.get((task, code), set())
                    return next(iter(known)) if len(known) == 1 else None

                if verdict(selected) is False and any(verdict(code) is True for code in final):
                    counts['known_missed_correct_candidate'] += 1
                parses = {}
                for position, code in drafts.items():
                    try:
                        compile(code, '<saved draft>', 'exec', dont_inherit=True)
                        parses[position] = True
                    except (SyntaxError, ValueError):
                        parses[position] = False
                for stage in (1, 2):
                    for i in range(n):
                        change = (parses[stage-1,i], parses[stage,i])
                        counts['syntax_%s_to_%s' % change] += 1
                        before, after = (verdict(drafts[s,i]) for s in (stage-1, stage))
                        key = 'unknown' if None in (before, after) else f'{before}_to_{after}'
                        counts['transitions_' + key] += 1
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == '__main__':
    audit()
