"""Summarize complete Docker replays without rewriting original study artifacts."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from eval.metrics import report_results

def main():
 out=ROOT/'analysis/process_error_audit';src=ROOT/'results/sweep-combined.jsonl'
 rows=[json.loads(l) for l in src.read_text().splitlines()]
 replay=[json.loads(l) for l in (out/'replays.jsonl').read_text().splitlines()]
 key=lambda r:tuple(r[k] for k in ('task_id','condition','n','seed'))
 affected={key(r):r for r in rows if r['evaluation']['status']=='process_error'}
 bykey={tuple(x['cell']):x for x in replay}
 assert len(replay)==len(bykey)==len(affected)==132 and set(bykey)==set(affected)
 overlay=[]
 for r in rows:
  x=bykey.get(key(r))
  if x:
   assert x['code_sha256']==hashlib.sha256(r['code'].encode()).hexdigest()
   assert x['image_id']=='sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9'
   if x['timed_out']:ev={'passed':False,'status':'timeout'}
   elif x['output_limit']:ev={'passed':False,'status':'output_limit'}
   elif x['returncode']==0 and x['result']:ev=x['result']
   else:raise ValueError('Unresolved replay process/infrastructure failure')
   r=dict(r,passed=ev['passed'],evaluation=ev)
  overlay.append(r)
 report={'scope':'Diagnostic rescoring overlay of 132 process-error cells only; original files unchanged; remaining 858 cells not replayed','source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'replay_sha256':hashlib.sha256((out/'replays.jsonl').read_bytes()).hexdigest(),'affected_tasks':dict(Counter(r['task_id'] for r in affected.values())),'original_elapsed_range_s':[min(r['evaluation']['elapsed_s'] for r in affected.values()),max(r['evaluation']['elapsed_s'] for r in affected.values())],'replay_statuses':dict(Counter(r['evaluation']['status'] for r in overlay if key(r) in affected)),'new_passes':sum(r['passed'] for r in overlay if key(r) in affected),'original':report_results(rows),'replayed_overlay':report_results(overlay),'replayed_overlay_without_task6':report_results([r for r in overlay if r['task_id']!='BigCodeBench/6'])}
 (out/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
 for name in ('original','replayed_overlay','replayed_overlay_without_task6'):
  print(name,[(s['condition'],s['n'],round(100*s['pass_rate'],2)) for s in report[name]['strata']['all']['summary']])
 print('Replay outcomes:',report['replay_statuses'])
 print('Paired comparisons:',json.dumps(report['replayed_overlay']['strata']['all']['paired_accuracy']))
if __name__=='__main__':main()
