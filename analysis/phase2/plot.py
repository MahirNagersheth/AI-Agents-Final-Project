"""Plot counts from the reproducible Phase 2 summary."""
import json
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

directory = Path(__file__).resolve().parent
data = json.loads((directory / 'summary.json').read_text())
fig, axes = plt.subplots(1, 2, figsize=(9, 4.4), sharey=True)
styles = [('ensemble', 'Ensemble', 'o', '#235789'),
          ('coordinated', 'Peer revision', 's', '#ba490d'),
          ('independent_revision', 'Self-revision', '^', '#27784d')]
for budget, ax in zip(('6', '24'), axes):
    groups = data[budget]['groups']
    ns = (1, 2, 4, 8, 16)
    for condition, label, marker, color in styles:
        ax.plot(range(5), [groups[f'{condition}@{n}']['passed'] for n in ns],
                label=label, color=color, marker=marker)
    ax.axhline(groups['single@1']['passed'], color='#535353', linestyle=':', label='Single')
    ax.set(xticks=range(5), xticklabels=ns, xlabel='Agents', title=f'{budget},000 output-token ceiling',
           ylim=(-1, 30), yticks=range(0, 31, 5))
    ax.grid(axis='y', alpha=.2)
axes[0].set_ylabel('Tasks passed out of 30')
fig.legend(*axes[0].get_legend_handles_labels(), loc='lower center', ncol=4, frameon=False)
fig.tight_layout(rect=(0,.1,1,1))
fig.savefig(directory.parents[1] / 'report/figures/phase2_budget.png', dpi=180)
