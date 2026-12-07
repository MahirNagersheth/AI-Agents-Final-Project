"""Build the paper figures from the adjacent verified pass-count table."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out = Path(__file__).resolve().parent
plt.rcParams.update({'font.size':9, 'font.family':'DejaVu Sans', 'pdf.fonttype':42,
    'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8B939B',
    'axes.labelcolor':'#242A32','xtick.color':'#303740','ytick.color':'#303740',
    'axes.axisbelow':True, 'lines.linewidth':1.8, 'axes.linewidth':0.55})
with (out / 'budget_counts.csv').open() as source:
    counts = {(int(r['output_ceiling']), r['condition'], int(r['agents'])): int(r['passed']) for r in csv.DictReader(source)}
ns = [1,2,4,8,16]
styles = [('ensemble','Independent vote','#225B8A','o','-'),('coordinated','Peer revision','#A53B27','D','-'),
          ('independent_revision','Self-revision','#247561','s','--')]
fig, panels = plt.subplots(1,2,figsize=(6.7,2.72),sharey=True)
for ax,label,budget in zip(panels,['6k','24k'],[6000,24000]):
    for k,name,col,m,ls in styles:
        points = [counts[budget,k,n] for n in ns]
        ax.plot(range(len(ns)),points,marker=m,markersize=4.3,linestyle=ls,label=name,color=col,markerfacecolor='white' if k=='independent_revision' else col)
    single=counts[budget,'single',1]
    ax.axhline(single,color='#565F69',ls='--',lw=1.2,label='Single agent, one attempt')
    ax.set_title(f'{budget:,} output tokens',loc='left',size=10.5,fontweight='bold')
    ax.set(xticks=range(len(ns)),xticklabels=ns,xlabel='Agents',ylim=(-.6,20),yticks=[0,5,10,15,20])
    ax.grid(axis='y',color='#DADEE2',lw=.55)
panels[0].set_ylabel('Tasks passed (of 30)')
fig.legend(*panels[0].get_legend_handles_labels(),loc='lower center',frameon=False,ncol=4,columnspacing=1.2,handlelength=2.2)
fig.subplots_adjust(top=.87,bottom=.31,left=.09,right=.98,wspace=.15)
fig.savefig(out/'budget.pdf')
