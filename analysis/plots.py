"""Make the headline figure: pass rate and latency vs N, with the break-even
point marked. Reads results JSONL, writes PNGs you can drop in the poster.
"""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from eval.metrics import load_results, aggregate, break_even_n  # noqa: E402

COLORS = {"single": "#6C7A96", "ensemble": "#3BB0C9",
          "coordinated": "#F2A33C", "manager_worker": "#4C6FB5"}


def _series(agg, cond, field):
    pts = sorted((n, a[field]) for (c, n), a in agg.items() if c == cond)
    return [n for n, _ in pts], [v for _, v in pts]


def plot_curves(results_path="results/runs.jsonl", out_dir="results"):
    rows = load_results(results_path)
    agg = aggregate(rows)
    conds = sorted({c for (c, _) in agg})
    os.makedirs(out_dir, exist_ok=True)

    # 1. accuracy vs N
    fig, ax = plt.subplots(figsize=(6, 4))
    for c in conds:
        xs, ys = _series(agg, c, "pass_rate")
        if xs:
            ax.plot(xs, ys, marker="o", label=c, color=COLORS.get(c, None), linewidth=2)
    be = break_even_n(agg)
    if be is not None:
        ax.axvline(be, ls="--", color="#E05B5B", alpha=0.7)
        ax.text(be, ax.get_ylim()[0], f"  break-even N={be}", color="#E05B5B", va="bottom")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("Number of parallel agents (N)")
    ax.set_ylabel("Coding pass rate")
    ax.set_title("Accuracy vs. parallelism")
    ax.legend(fontsize=8)
    fig.tight_layout()
    p1 = os.path.join(out_dir, "accuracy_vs_n.png")
    fig.savefig(p1, dpi=150)

    # 2. latency vs N
    fig, ax = plt.subplots(figsize=(6, 4))
    for c in conds:
        xs, ys = _series(agg, c, "avg_latency")
        if xs:
            ax.plot(xs, ys, marker="s", label=c, color=COLORS.get(c, None), linewidth=2)
    ax.set_xscale("log", base=2)
    ax.set_xlabel("Number of parallel agents (N)")
    ax.set_ylabel("Latency (s)")
    ax.set_title("Latency vs. parallelism")
    ax.legend(fontsize=8)
    fig.tight_layout()
    p2 = os.path.join(out_dir, "latency_vs_n.png")
    fig.savefig(p2, dpi=150)

    print("Wrote", p1, "and", p2)
    return p1, p2


if __name__ == "__main__":
    plot_curves(sys.argv[1] if len(sys.argv) > 1 else "results/runs.jsonl")
