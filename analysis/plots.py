"""Export task-bootstrap accuracy plots, cohort-specific latency and paired effects."""
from __future__ import annotations
import json
import math
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eval.metrics import load_results, report_results, aggregate

COLORS = {'single': '#607080', 'ensemble': '#198ca0', 'coordinated': '#db8730'}


def plot_curves(results_path='results/runs.jsonl', out_dir='results'):
    rows = load_results(results_path)
    report = report_results(rows)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'summary.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    figure, axes = plt.subplots(1, 3, figsize=(13, 4), sharey=True)
    for ax, label in zip(axes, ['all', 'monolithic', 'decomposable']):
        summary = report['strata'][label]['summary']
        for condition in COLORS:
            points = [r for r in summary if r['condition'] == condition]
            if not points:
                continue
            xs = [r['n'] for r in points]
            ys = [r['task_weighted_pass_rate'] for r in points]
            lower = [max(0, y - r['accuracy_ci95'][0]) for y, r in zip(ys, points)]
            upper = [max(0, r['accuracy_ci95'][1] - y) for y, r in zip(ys, points)]
            ax.errorbar(xs, ys, yerr=[lower, upper], marker='o', capsize=3,
                        label=condition, color=COLORS[condition])
            if condition == 'single':
                ax.axhline(ys[0], color=COLORS[condition], linestyle=':', alpha=.6)
        if not summary:
            ax.text(.5, .5, 'No labeled observations', ha='center', transform=ax.transAxes)
        ax.set_title(label.capitalize())
        ax.set_xlabel('Agents (N)')
        ax.set_xscale('log', base=2)
        ax.set_ylim(-.05, 1.05)
    axes[0].set_ylabel('Task-weighted pass rate (95% bootstrap CI)')
    if axes[0].get_legend_handles_labels()[0]:
        axes[0].legend(fontsize=8)
    stub = all(r.get('provider') == 'stub' for r in rows)
    figure.suptitle('STUB PIPELINE CHECK — not research results' if stub else 'Accuracy by task decomposability')
    figure.tight_layout()
    accuracy_path = out / 'accuracy_vs_n.png'
    figure.savefig(accuracy_path, dpi=160)
    plt.close(figure)

    cohorts = sorted({tuple(r.get('deployments_used', [])) for r in rows if r.get('latency_valid')})
    figure, axes = plt.subplots(1, max(1, len(cohorts)), figsize=(6 * max(1, len(cohorts)), 4), squeeze=False)
    if not cohorts:
        axes[0, 0].text(.5, .5, 'No eligible Modal latency measurements', ha='center', transform=axes[0, 0].transAxes)
        axes[0, 0].set_axis_off()
    for ax, cohort in zip(axes[0], cohorts):
        subset = [r for r in rows if r.get('latency_valid') and tuple(r['deployments_used']) == cohort]
        grouped = aggregate(subset)
        for condition in COLORS:
            points = sorted((n, a['avg_latency']) for (c, n), a in grouped.items() if c == condition)
            if points:
                xs, ys = zip(*points)
                ax.plot(xs, ys, marker='o', label=condition, color=COLORS[condition])
                if condition == 'single':
                    ax.axhline(ys[0], color=COLORS[condition], linestyle=':')
        ax.set(xlabel='Agents (N)', ylabel='Solve wall time (s)', title=' / '.join(cohort))
        ax.set_xscale('log', base=2)
        ax.legend()
    figure.tight_layout()
    latency_path = out / 'latency_vs_n.png'
    figure.savefig(latency_path, dpi=160)
    plt.close(figure)
    return str(accuracy_path), str(latency_path)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results')
    parser.add_argument('--out-dir', default='results/plots')
    args = parser.parse_args()
    print(*plot_curves(args.results, args.out_dir), sep='\n')
