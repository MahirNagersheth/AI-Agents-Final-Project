"""Reproduce full accuracy analysis and task-6 sensitivity; no model calls."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter
from statistics import mean
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from eval.metrics import load_results,report_results,validate_rows
from eval.shards import expected_cells
from providers.checkpoints import digest

def main():
 source=ROOT/'results/sweep-combined.jsonl';rows=load_results(source);validate_rows(rows)
 manifest=json.loads(Path(str(source)+'.manifest.json').read_text())
 assert {(r['task_id'],r['condition'],r['n'],r['seed']) for r in rows}==expected_cells(manifest)
 assert all(r['experiment_id']==digest(manifest) for r in rows)
 out=ROOT/'analysis/completed_sweep';out.mkdir(exist_ok=True)
 primary=report_results(rows);sensitivity=report_results([r for r in rows if r['task_id']!='BigCodeBench/6'])
 diagnostics=[]
 for cond,n in sorted({(r['condition'],r['n']) for r in rows}):
  group=[r for r in rows if (r['condition'],r['n'])==(cond,n)]
  diagnostics.append(dict(condition=cond,n=n,cells=len(group),passes=sum(r['passed'] for r in group),mean_input_tokens=mean(r['input_tokens'] for r in group),mean_output_tokens=mean(r['total_output_tokens'] for r in group),cells_with_truncation=sum(r['truncated_calls']>0 for r in group),selection_ties=sum(r['selection_tied'] for r in group),evaluation_statuses=dict(Counter(r['evaluation']['status'] for r in group))))
 report={'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'bootstrap_repeats':2000,'primary':primary,'exclude_task6':sensitivity,'diagnostics':diagnostics,'input_tokens':sum(r['input_tokens'] for r in rows),'replayed_cells':sum(r['checkpoint_replayed'] for r in rows)}
 (out/'analysis.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
 for label,r in [('primary',primary),('without6',sensitivity)]:
  print(label,'crossovers',r['strata']['all']['observed_accuracy_crossover'])
  for b,es in r['strata']['all']['paired_accuracy'].items():
   print(b,[(e['n'],round(e['effect']*100,2),[round(x*100,2) for x in e['ci95']]) for e in es])
 print('input',report['input_tokens'],'replayed',report['replayed_cells'])
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(1,3,figsize=(13,4))
 colors={'single':'#333333','ensemble':'#2878b5','coordinated':'#d95319'}
 for cond in colors:
  points=[r for r in primary['strata']['all']['summary'] if r['condition']==cond]
  xs=[r['n'] for r in points]
  axes[0].plot(xs,[r['pass_rate']*100 for r in points],'-o',label=cond,color=colors[cond])
  if cond=='single':axes[0].axhline(points[0]['pass_rate']*100,color=colors[cond],linestyle=':')
  axes[1].plot(xs,[r['avg_tokens'] for r in points],'-o',color=colors[cond])
  ds=[r for r in diagnostics if r['condition']==cond]
  axes[2].plot(xs,[100*r['cells_with_truncation']/r['cells'] for r in ds],'-o',color=colors[cond])
 for ax,title,ylabel in zip(axes,['Accuracy','Actual output usage','At least one truncated call'],['Pass rate (%)','Mean output tokens per cell','Cells (%)']):
  ax.set(xscale='log',title=title,xlabel='Agents (N)',ylabel=ylabel);ax.set_xticks([1,2,4,8,16],[1,2,4,8,16]);ax.grid(alpha=.2)
 axes[0].legend();axes[0].set_ylim(0,60);axes[2].set_ylim(0,105)
 fig.suptitle('SAIL Gemma 31B: 30 tasks × 3 replicates; 6,000-token ceiling per cell')
 fig.tight_layout();fig.savefig(out/'accuracy_tokens_truncation.png',dpi=180);plt.close(fig)
if __name__=='__main__':main()
