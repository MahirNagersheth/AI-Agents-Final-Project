"""Rebuild Phase 2 report statistics from the four published shards."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from eval.shards import merge_shards
from scripts.analyze_cohort import paired

NS = (1, 2, 4, 8, 16)
CONDITIONS = ('single', 'ensemble', 'coordinated', 'independent_revision')


def summarize():
    cohorts = {}
    stats = {}
    with TemporaryDirectory() as directory:
        for budget in (6, 24):
            sources = [ROOT / f'results/phase2-{budget}k-{owner}.jsonl'
                       for owner in ('mahir', 'mahika')]
            path = Path(directory) / f'{budget}.jsonl'
            audit = merge_shards(sources, path)
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            assert audit['complete'] and len(rows) == 480
            assert all(r['budget_tokens'] == budget * 1000 and r['seed'] == 1 for r in rows)
            cohorts[budget] = {}
            groups = {}
            for condition in CONDITIONS:
                for n in ((1,) if condition == 'single' else NS):
                    group = [r for r in rows if (r['condition'], r['n']) == (condition, n)]
                    scores = {r['task_id']: int(r['passed']) for r in group}
                    assert len(scores) == len(group) == 30
                    cohorts[budget][condition, n] = scores
                    groups[f'{condition}@{n}'] = dict(passed=sum(scores.values()),
                        truncated=sum(r['truncated_calls'] > 0 for r in group),
                        output=sum(r['total_output_tokens'] for r in group)/30)
            stats[str(budget)] = dict(merge=audit, groups=groups)
    labels = json.loads((ROOT/'tasks/research_frozen.json').read_text())['decomposability']
    effects = {}
    for n in NS:
        for budget, group in cohorts.items():
            for control in ('single','ensemble','independent_revision'):
                a = group['coordinated', n]
                b = group[control, 1 if control == 'single' else n]
                assert a.keys() == b.keys()
                key = f'{budget}k N={n} peer minus {control}'
                effects[key] = paired(a,b)
                effects[key]['stratum_deltas'] = {
                    str(label): sum(a[t]-b[t] for t in a if labels[t]['value']==label)
                    /sum(labels[t]['value']==label for t in a) for label in (True,False)}
        for condition in ('coordinated','independent_revision','ensemble'):
            a,b = (cohorts[k][condition,n] for k in (24,6))
            assert a.keys() == b.keys()
            effects[f'{condition} N={n} 24k minus 6k'] = paired(a,b)
    stats['paired'] = effects
    return stats


if __name__ == '__main__':
    out = Path(__file__).with_name('summary.json')
    out.write_text(json.dumps(summarize(),indent=2)+'\n')
