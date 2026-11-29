import sys, json, random
from statistics import mean
from collections import defaultdict

def load(p): return [json.loads(l) for l in open(p) if l.strip()]

def labels(mf):
    m=json.load(open(mf))
    return {t:('decomposable' if v['value'] else 'monolithic') for t,v in m.get('decomposability',{}).items()}

def per_task_pass(rows, cond, n):
    a=defaultdict(list)
    for r in rows:
        if r['condition']==cond and r['n']==n:
            a[r['task_id']].append(1.0 if r['passed'] else 0.0)
    return {t:mean(v) for t,v in a.items()}

def boot_mean_ci(vals, it=10000, seed=0):
    vals=list(vals)
    if len(vals)<2: return (vals[0] if vals else 0.0, vals[0] if vals else 0.0)
    rng=random.Random(seed); k=len(vals)
    bt=sorted(mean(vals[rng.randrange(k)] for _ in range(k)) for _ in range(it))
    return bt[int(.025*it)], bt[min(it-1,int(.975*it))]

def boot_interaction(dg, mg, it=10000, seed=0):
    if len(dg)<2 or len(mg)<2: return None
    rng=random.Random(seed); kd=len(dg); km=len(mg)
    bt=sorted((mean(dg[rng.randrange(kd)] for _ in range(kd)) -
               mean(mg[rng.randrange(km)] for _ in range(km))) for _ in range(it))
    lo=bt[int(.025*it)]; hi=bt[min(it-1,int(.975*it))]
    return dict(point=mean(dg)-mean(mg), lo=lo, hi=hi, sig=(lo>0 or hi<0))

def main(path, mf='tasks/research_frozen.json'):
    rows=load(path); lab=labels(mf)
    Ns=sorted({r['n'] for r in rows if r['condition']=='coordinated'})
    print(f'== H2: decomposability x coordination  ({path}) ==')
    print('   gap = (coordinated - ensemble) pass rate, per task (paired); 10,000-resample bootstrap')
    nd=sum(1 for v in lab.values() if v=='decomposable'); nm=sum(1 for v in lab.values() if v=='monolithic')
    print(f'   label counts: decomposable={nd}  monolithic={nm}')
    for n in Ns:
        cp=per_task_pass(rows,'coordinated',n); ep=per_task_pass(rows,'ensemble',n)
        tasks=sorted(set(cp)&set(ep))
        gaps={t:cp[t]-ep[t] for t in tasks}
        dg=[gaps[t] for t in tasks if lab.get(t)=='decomposable']
        mg=[gaps[t] for t in tasks if lab.get(t)=='monolithic']
        print(f'  N={n}')
        for name,grp in [('decomposable',dg),('monolithic',mg)]:
            if grp:
                lo,hi=boot_mean_ci(grp)
                cc=mean(cp[t] for t in tasks if lab.get(t)==name)
                ee=mean(ep[t] for t in tasks if lab.get(t)==name)
                print(f'    {name:12s} (n={len(grp):2d})  coord={cc:.3f}  ens={ee:.3f}  gap={mean(grp):+.3f}  [{lo:+.3f}, {hi:+.3f}]')
        inter=boot_interaction(dg,mg)
        if inter:
            print(f'    interaction (decomp_gap - mono_gap) = {inter["point"]:+.3f}  [{inter["lo"]:+.3f}, {inter["hi"]:+.3f}]  {"SIG" if inter["sig"] else "ns"}')

if __name__=='__main__': main(*(sys.argv[1:3] or ['results/phase2-6k-combined.jsonl']))
