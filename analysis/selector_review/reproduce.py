"""Compare selection rules on identical task-held-out examples and export review evidence."""
import difflib
import json
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parents[1]))
from analysis import train_version_selector as model
from scripts.analyze_cohort import paired


def main():
    pairs, coverage = model.recover_pairs(model.load_labels())
    fold = defaultdict(lambda: defaultdict(list))

    def observe(task, old, new, op, npass, choose_new):
        syntax = op if model.features(old)[0] and not model.features(new)[0] else npass
        for name, passed in [('selector', npass if choose_new else op), ('syntax', syntax),
                             ('old', op), ('new', npass)]:
            fold[task][name].append(int(passed))

    result = model.evaluate(pairs, observe)
    rates = {name: {t: float(np.mean(v[name])) for t,v in fold.items()} for name in ('selector','syntax','old','new')}
    result.update(coverage=dict(coverage), totals={k:sum(sum(v[k]) for v in fold.values()) for k in rates},
                  task_mean={k:np.mean(list(v.values())) for k,v in rates.items()},
                  paired={k:paired(rates['selector'],rates[k]) for k in ('old','new','syntax')})
    (OUT/'summary.json').write_text(json.dumps(result,indent=2)+'\n')

    cache = model.open_readonly(model.RESULTS/'draft-audit-cache.sqlite3')
    namespace = model.digest((model.RESULTS/'sweep-combined.jsonl.manifest.json').read_text())
    status = {(t,h):s for t,h,s in cache.execute('select task,hash,status from scores where manifest=?',(namespace,))}
    cases = defaultdict(list)
    for owner in ('mahika','mahir'):
        shard = model.RESULTS/f'sweep-{owner}.jsonl'
        db = model.open_readonly(Path(str(shard)+'.sqlite3'))
        for r in model.read_rows(shard):
            if r['condition']!='coordinated':
                continue
            task = r['task_id']
            drafts = {}
            for call in r['call_ids']:
                req,resp = db.execute('select request,response from calls where id=?',(call,)).fetchone()
                pos = divmod(json.loads(req)['seed']-1000*r['seed'],100)
                drafts[pos] = (model.extract_code(json.loads(resp)['text']),call)
            for stage in (1,2):
                for i in range(r['n']):
                    old,oldid = drafts[stage-1,i]
                    new,newid = drafts[stage,i]
                    a,b = (status[task,model.digest(c)] for c in (old,new))
                    if 'passed' not in (a,b): continue
                    group = 'preserved' if a==b else ('repair' if b=='passed' else 'regression')
                    key = f"{task}|{r['n']}|{r['seed']}|{i}|{stage}"
                    cases[group].append(dict(key=key, task=task, before_status=a,after_status=b,
                        old_call=oldid,new_call=newid,both_parse=bool(model.features(old)[0] and model.features(new)[0]),
                        diff='\n'.join(difflib.unified_diff(old.splitlines(),new.splitlines(),lineterm=''))))
        db.close()
    records=[]
    for group,limit in [('repair',7),('regression',20),('preserved',20)]:
        records.extend(dict(group=group,**row) for row in sorted(cases[group],key=lambda v:model.digest(v['key']))[:limit])
    assert len(cases['repair'])==7 and len(cases['regression'])==205 and len(records)==47
    (OUT/'review_cases.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in records))


if __name__=='__main__':
    main()
