"""Render report figures from audited accuracy and the separate Modal cohort."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from eval.metrics import load_results,report_results
out=ROOT/'report/figures';out.mkdir(exist_ok=True)
a=json.loads((ROOT/'analysis/process_error_audit/summary.json').read_text())['replayed_overlay']
modal=report_results(load_results(ROOT/'results/latency-modal.jsonl'))
(out/'modal_analysis.json').write_text(json.dumps(modal,indent=2,allow_nan=False)+'\n')
colors={'single':'#333333','ensemble':'#2878b5','coordinated':'#d95319'}
fig,axes=plt.subplots(1,2,figsize=(10,4))
for c,color in colors.items():
 p=[r for r in a['strata']['all']['summary'] if r['condition']==c];x=[r['n'] for r in p];y=[100*r['pass_rate'] for r in p]
 axes[0].errorbar(x,y,yerr=[[100*(r['pass_rate']-r['accuracy_ci95'][0]) for r in p],[100*(r['accuracy_ci95'][1]-r['pass_rate']) for r in p]],fmt='-o',capsize=3,label=c,color=color)
 axes[1].plot(x,[r['avg_tokens'] for r in p],'-o',color=color)
 if c=='single':axes[0].axhline(y[0],color=color,linestyle=':')
for ax in axes:ax.set_xscale('log',base=2);ax.set_xticks([1,2,4,8,16],[1,2,4,8,16]);ax.set_xlabel('Agents (N)');ax.grid(alpha=.2)
axes[0].set(title='Audited SAIL accuracy',ylabel='Pass rate (%)',ylim=(0,85));axes[0].legend();axes[1].set(title='Actual output usage (unchanged)',ylabel='Mean tokens per cell')
fig.suptitle('30 tasks × 3 replicates; 95% task-bootstrap intervals; diagnostic rescoring disclosed')
fig.tight_layout();fig.savefig(out/'audited_accuracy.png',dpi=180);plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(10,4))
for c,color in colors.items():
 p=[r for r in modal['strata']['all']['summary'] if r['condition']==c];x=[r['n'] for r in p]
 for ax,field,scale in [(axes[0],'avg_latency',1),(axes[1],'pass_rate',100)]:
  ys=[scale*r[field] for r in p];ax.plot(x,ys,'-o',color=color,label=c)
  if c=='single':ax.axhline(ys[0],color=color,linestyle=':')
for ax in axes:ax.set_xscale('log',base=2);ax.set_xticks([1,2,4,8,16],[1,2,4,8,16]);ax.set_xlabel('Agents (N)');ax.grid(alpha=.2)
axes[0].set(title='Modal solve time',ylabel='Mean seconds per cell');axes[0].legend();axes[1].set(title='Accuracy on the same Modal cohort',ylabel='Pass rate (%)',ylim=(0,100))
fig.suptitle('Separate six-task cohort × two replicates; point estimates, not pooled with SAIL')
fig.tight_layout();fig.savefig(out/'modal_latency_accuracy.png',dpi=180);plt.close(fig)
