import sys, json, random
from statistics import mean, pstdev
from collections import defaultdict
def load(p): return [json.loads(l) for l in open(p) if l.strip()]
def amap(mf):
    m=json.load(open(mf)); return {t:('decomposable' if v['value'] else 'monolithic') for t,v in m.get('decomposability',{}).items()}
def per_task(rows,c,n,f,sm=None,st=None):
    a=defaultdict(list)
    for r in rows:
        if r['condition']!=c or r['n']!=n: continue
        if st and sm and sm.get(r['task_id'])!=st: continue
        a[r['task_id']].append((1.0 if r['passed'] else 0.0) if f=='passed' else float(r.get(f,0) or 0))
    return {t:mean(v) for t,v in a.items()}
def boot_ci(vals,it=10000,seed=0):
    vals=list(vals)
    if len(vals)<2: return (vals[0],vals[0]) if vals else (0.0,0.0)
    rng=random.Random(seed); k=len(vals)
    bt=sorted(mean(vals[rng.randrange(k)] for _ in range(k)) for _ in range(it))
    return bt[int(.025*it)], bt[min(it-1,int(.975*it))]
def paired(a,b,it=10000,seed=0):
    ts=sorted(set(a)&set(b))
    if len(ts)<2: return None
    d=[a[t]-b[t] for t in ts]; rng=random.Random(seed); k=len(d)
    bt=sorted(mean(d[rng.randrange(k)] for _ in range(k)) for _ in range(it))
    return dict(diff=mean(d),lo=bt[int(.025*it)],hi=bt[min(it-1,int(.975*it))],n=len(ts),sig=(bt[int(.025*it)]>0 or bt[min(it-1,int(.975*it))]<0))
def agg(rows):
    b=defaultdict(lambda:{'p':[],'l':[],'t':[],'c':[]})
    for r in rows:
        x=b[(r['condition'],r['n'])]; x['p'].append(1.0 if r['passed'] else 0.0)
        x['l'].append(float(r.get('latency_s') or 0)); x['t'].append(r.get('total_output_tokens',0)); x['c'].append(r.get('coordination_tokens',0))
    return {k:(mean(v['p']),mean(v['l']),mean(v['t']),mean(v['c'])) for k,v in b.items()}
def main(path,mf='tasks/research_frozen.json'):
    rows=load(path); sm=amap(mf)
    print('== SUMMARY (approved labels) =='); print(f'{"cond":12s}{"n":>3}{"pass":>7}{"lat_s":>9}{"tokens":>9}{"coord":>8}')
    A=agg(rows)
    for k in sorted(A): p,l,t,c=A[k]; print(f'{k[0]:12s}{k[1]:>3}{p:>7.2f}{l:>9.2f}{t:>9.0f}{c:>8.0f}')
    Ns=sorted({r['n'] for r in rows if r['condition']=='coordinated'})
    conds=['single','ensemble','coordinated','independent_revision']
    print('\n== ACCURACY: mean pass with per-task bootstrap 95% CI ==')
    for c in conds:
        cns=[1] if c=='single' else Ns
        for n in cns:
            pt=per_task(rows,c,n,'passed')
            if not pt: continue
            lo,hi=boot_ci(pt.values())
            print(f'  {c:20s} n={n:>2}  pass={mean(pt.values()):.3f}  [{lo:.3f}, {hi:.3f}]  tasks={len(pt)}')
    print('\n== ACCURACY: paired deltas (per-task bootstrap 95% CI; SIG = CI excludes 0) ==')
    for c1,c2 in [('coordinated','ensemble'),('coordinated','independent_revision'),('ensemble','single')]:
        print(f'  {c1} - {c2}:')
        for n in Ns:
            a=per_task(rows,c1,n,'passed'); b=per_task(rows,c2,(1 if c2=='single' else n),'passed')
            r=paired(a,b)
            if r: print(f'    n={n:>2}  d={r["diff"]:+.3f}  [{r["lo"]:+.3f}, {r["hi"]:+.3f}]  tasks={r["n"]}{"  SIG" if r["sig"] else ""}')
    for lab,st in [('ALL',None),('DECOMPOSABLE','decomposable'),('MONOLITHIC','monolithic')]:
        print(f'\n== {lab}: coordinated vs ensemble latency (mean s per cell) ==')
        for n in sorted({r['n'] for r in rows if r['condition']=='coordinated'}):
            cl=per_task(rows,'coordinated',n,'latency_s',sm,st); el=per_task(rows,'ensemble',n,'latency_s',sm,st)
            if cl and el: print(f'  n={n:>2} coord={mean(cl.values()):7.2f}s  ens={mean(el.values()):7.2f}s  tasks={len(cl)}')
if __name__=='__main__': main(*(sys.argv[1:3] or ['results/latency-modal.jsonl']))
