"""Replay saved process-error outputs with unchanged Docker isolation and driver."""
import json,sys,hashlib,tempfile,subprocess,time
from pathlib import Path
from uuid import uuid4
from dataclasses import asdict
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from eval.executor import docker_command,_bounded_run
from core.types import Task

def main():
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--limit',type=int);a=p.parse_args()
 source=ROOT/'results/sweep-combined.jsonl';m=json.loads(Path(str(source)+'.manifest.json').read_text())
 tasks={t['id']:t for t in m['tasks']};rows=[json.loads(l) for l in source.read_text().splitlines()];rows=[r for r in rows if r['evaluation']['status']=='process_error']
 # Single-agent cells first, then remaining rows; preserve sequential evaluation.
 rows.sort(key=lambda r:(r['condition']!='single',r['task_id'],r['condition'],r['n'],r['seed']))
 image=m['executor']['image_id'];actual=subprocess.check_output(['docker','image','inspect',image,'--format','{{.Id}}'],text=True).strip();assert actual==image
 out=ROOT/'analysis/process_error_audit/replays.jsonl';seen=set()
 if out.exists():seen={tuple(json.loads(l)['cell']) for l in out.read_text().splitlines()}
 count=0
 for r in rows:
  cell=[r[k] for k in ('task_id','condition','n','seed')]
  if tuple(cell) in seen:continue
  task=tasks[r['task_id']];marker='EVAL_'+uuid4().hex+':' ;name='audit-'+uuid4().hex
  payload=json.dumps(dict(code=r['code'],tests=task['test_code'],entry_point=task['entry_point'],kind=task['test_kind'],marker=marker))
  start=time.perf_counter()
  try:
   with tempfile.TemporaryDirectory() as temp:
    rc,output,timeout,overflow=_bounded_run(docker_command(image,name),payload,temp,30)
  finally:subprocess.run(['docker','rm','-f',name],capture_output=True,timeout=10)
  records=[l[len(marker):] for l in output.splitlines() if l.startswith(marker)]
  result=None
  if len(records)==1:
   try:result=json.loads(records[0])
   except ValueError:pass
  replay={'cell':cell,'original':r['evaluation'],'code_sha256':hashlib.sha256(r['code'].encode()).hexdigest(),'image_id':image,'returncode':rc,'timed_out':timeout,'output_limit':overflow,'elapsed_s':time.perf_counter()-start,'result':result,'captured_output_tail':output[-6000:]}
  with out.open('a') as f:f.write(json.dumps(replay)+'\n')
  print(cell,'rc',rc,'timeout',timeout,'result',result,flush=True)
  count+=1
  if a.limit and count>=a.limit:break
if __name__=='__main__':main()
