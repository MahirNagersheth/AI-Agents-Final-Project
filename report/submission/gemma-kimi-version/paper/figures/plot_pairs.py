from pathlib import Path
import csv
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
base = Path(__file__).resolve().parent
pairs = {}
for row in csv.DictReader((base.parent / "evidence/fresh20-cells.csv").open()):
    task = int(row["task_id"].split("/")[-1])
    pairs.setdefault(task, {})[row["condition"]] = int(row["measured_output_tokens"])
items = sorted(pairs.items(), key=lambda t: t[1]["strong_single"])
fig, ax = plt.subplots(figsize=(6.25,3.6))
for i,(task,row) in enumerate(items):
    a,b = row["strong_single"],row["manager_team"]
    ax.plot([i,i],[a,b],color="#abb4bd",linewidth=1.6)
    ax.scatter(i,a,color="#295283",s=28,marker="o")
    ax.scatter(i,b,color="#ab4527",s=32,marker="s")
ax.set_xticks(range(20),[str(t) for t,_ in items],rotation=55,ha="right")
ax.set(xlabel="BigCodeBench task ID, ordered by single-agent output",ylabel="Generated tokens per task",ylim=(0,None))
ax.spines[['top','right']].set_visible(False)
ax.grid(axis='y',alpha=.2)
ax.legend(handles=[Line2D([],[],marker=m,color=c,linestyle='',label=l) for m,c,l in [('o','#295283','Reviewed single agent'),('s','#ab4527','Manager and three workers')]],frameon=False,loc='upper left')
fig.tight_layout()
fig.savefig(base / 'fresh_cost.pdf')
