"""Aggregate results and compute the headline number: the break-even N."""
from __future__ import annotations

import json
from collections import defaultdict
from statistics import mean


def load_results(path: str) -> list[dict]:
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def aggregate(rows: list[dict]):
    """Mean pass rate, tokens, latency per (condition, n), averaged over seeds/tasks."""
    experiments = {r.get('experiment_id') for r in rows}
    if len(experiments) > 1:
        raise ValueError('Filter to one experiment before aggregation')
    latency_cohorts = {tuple(r.get('deployments_used', [])) for r in rows if r.get('latency_valid')}
    # Never merge timings from different accounts/deployments. Accuracy may
    # still aggregate compatible accounts within a single experiment.
    one_latency_cohort = len(latency_cohorts) == 1
    buckets = defaultdict(lambda: {"pass": [], "tok": [], "lat": [], "coord": []})
    for r in rows:
        b = buckets[(r["condition"], r["n"])]
        b["pass"].append(1.0 if r["passed"] else 0.0)
        b["tok"].append(r["total_output_tokens"])
        if r.get("latency_valid") and one_latency_cohort:
            b["lat"].append(r["latency_s"])
        b["coord"].append(r.get("coordination_tokens", 0))
    out = {}
    for (cond, n), b in buckets.items():
        out[(cond, n)] = {
            "pass_rate": mean(b["pass"]),
            "avg_tokens": mean(b["tok"]),
            "avg_latency": mean(b["lat"]) if b["lat"] else float("nan"),
            "n_latency_samples": len(b["lat"]),
            "avg_coord_tokens": mean(b["coord"]),
            "n_samples": len(b["pass"]),
        }
    return out


def break_even_n(agg: dict, target="coordinated", baseline="ensemble"):
    """Smallest n where target's pass rate first exceeds baseline's. None if never."""
    ns = sorted({n for (_, n) in agg})
    for n in ns:
        t = agg.get((target, n))
        b = agg.get((baseline, n))
        if t and b and t["pass_rate"] > b["pass_rate"]:
            return n
    return None


def summary_table(agg: dict) -> str:
    lines = [f"{'condition':15s} {'n':>3} {'pass':>6} {'tokens':>8} {'latency':>8} {'coord':>7}"]
    for (cond, n) in sorted(agg):
        a = agg[(cond, n)]
        lines.append(f"{cond:15s} {n:>3} {a['pass_rate']:>6.2f} "
                     f"{a['avg_tokens']:>8.0f} {a['avg_latency']:>8.3f} "
                     f"{a['avg_coord_tokens']:>7.0f}")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    rows = load_results(sys.argv[1] if len(sys.argv) > 1 else "results/runs.jsonl")
    agg = aggregate(rows)
    print(summary_table(agg))
    be = break_even_n(agg)
    print(f"\nBreak-even N (coordinated > ensemble on accuracy): {be}")
