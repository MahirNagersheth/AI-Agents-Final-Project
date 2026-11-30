"""Draw Figure 2 (mechanisms) from the CSVs written by analysis/poster_analyses.py."""
from pathlib import Path
import numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
here = Path(__file__).resolve().parent
plt.rcParams.update({'font.size': 8, 'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.edgecolor': '#8B939B', 'axes.linewidth': .55,
                     'xtick.color': '#303740', 'ytick.color': '#303740', 'axes.labelcolor': '#242A32'})
ENS, PEER, SELF, GRAY = '#1d5e9e', '#c1121f', '#b8860b', '#6b7280'
fig, ax = plt.subplots(1, 3, figsize=(6.7, 2.45), gridspec_kw={'width_ratios': [1.2, 1, 1]})

# (a) passes vs tokens per call
s = pd.read_csv(here / 'phase2_settings.csv')
style = {'ensemble': (ENS, 'o', -.04), 'coordinated': (PEER, 'D', 0), 'independent_revision': (SELF, 's', .04), 'single': (GRAY, 'o', .04)}
a = ax[0]
a.axhspan(13, 16, xmin=0, xmax=1, color='#eef1f4', zorder=0)
a.axvline(733, color='#4a525c', ls=(0, (3, 2)), lw=.8)
a.text(760, 19.2, 'longest complete\nanswer: 733', fontsize=6.5, va='top', color='#303740')
for _, r in s.iterrows():
    c, m, dx = style[r.condition]
    x = r.cap * 2 ** dx
    full = r.budget_tokens == 6000
    a.scatter(x, r.passed, s=16 if full else 30, marker=m, color=c if full else 'white', edgecolor=c, lw=.9, zorder=3 if full else 2)
a.set_xscale('log', base=2); a.set_xticks([125, 500, 2000, 8000, 24000]); a.set_xticklabels(['125', '500', '2k', '8k', '24k'])
a.set(ylim=(-.8, 20), xlabel='output tokens allowed per call', ylabel='tasks passed (of 30)')
a.set_title('(a) Phase 2, all 32 settings', loc='left', fontsize=8, fontweight='bold')
a.scatter([], [], marker='o', color=ENS, s=14, label='ensemble'); a.scatter([], [], marker='D', color=PEER, s=14, label='peer rev.')
a.scatter([], [], marker='s', color=SELF, s=14, label='self rev.'); a.scatter([], [], marker='o', color='white', edgecolor='k', s=14, label='hollow: 24k')
a.legend(loc='lower right', fontsize=6, frameon=False, handletextpad=.2, borderaxespad=.1)

# (b) revision outcomes for passing drafts
t = pd.read_csv(here / 'revision_transitions_by_n.csv')
b = ax[1]; y = np.arange(len(t))[::-1]
cut = t.broken_cut_off / t.passing_before; room = t.broken_with_room / t.passing_before
b.barh(y, cut, color=PEER, height=.62, label='cut off at cap')
b.barh(y, room, left=cut, color='#ec9aa0', height=.62, label='broken, had room')
b.barh(y, 1 - cut - room, left=cut + room, color='#d5dae0', height=.62, label='still passing')
for yi, (c_, r_) in zip(y, zip(cut, room)):
    b.text(1.02, yi, (f'{100*(c_+r_):.1f}%' if c_+r_<.1 else f'{100*(c_+r_):.0f}%'), va='center', fontsize=7)
b.set_yticks(y); b.set_yticklabels([f'N={n}\n({c} tok)' for n, c in zip(t.N, t.tokens_per_call)], fontsize=6.5)
b.set(xlim=(0, 1), xlabel='share of passing drafts'); b.set_xticks([0, .5, 1]); b.set_xticklabels(['0', '50%', '100%'])
b.spines['left'].set_visible(False); b.tick_params(axis='y', length=0)
b.set_title('(b) revising passing drafts', loc='left', fontsize=8, fontweight='bold')
b.legend(loc='upper center', bbox_to_anchor=(.5, -.28), fontsize=6, frameon=False, ncol=2, handlelength=1, columnspacing=.8)

# (c) per-task one-shot pass counts
p = pd.read_csv(here / 'task_pass_rates.csv').sort_values('rate', ascending=False).reset_index(drop=True)
c = ax[2]
for i, r in p.iterrows():
    c.bar(i, r.passes, color=ENS, width=.8); c.bar(i, r.attempts - r.passes, bottom=r.passes, color='#dfe3e8', width=.8)
c.set(xlim=(-.8, 29.8), ylim=(0, 15), xlabel='30 tasks, sorted', ylabel='passes of 15 attempts'); c.set_xticks([]); c.set_yticks([0, 5, 10, 15])
for x0, x1, lab in [(0, 11, 'always: 12'), (16, 29, 'never: 14')]:
    c.text((x0 + x1) / 2, 15.6, lab, ha='center', fontsize=6.5)
c.annotate('mixed: 4', xy=(13.5, 9.5), xytext=(19, 11.5), fontsize=6.5, arrowprops=dict(arrowstyle='-', lw=.6, color='#4a525c'))
c.set_title('(c) passes per task', loc='left', fontsize=8, fontweight='bold', pad=12)
fig.subplots_adjust(left=.07, right=.99, top=.86, bottom=.3, wspace=.55)
fig.savefig(here / 'mechanisms.pdf'); fig.savefig(here / 'mechanisms.png', dpi=200)
