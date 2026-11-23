"""Aggregate results and compute the headline numbers with uncertainty.

Two layers:
  - Descriptive: aggregate() / summary_table() / break_even_n() (point estimates).
  - Inferential: paired bootstrap CIs, paired effect sizes (Cohen's dz), a
    significance-aware break-even, and per-decomposability-stratum breakdowns.

The unit of analysis is the TASK. For each (condition, n) we collapse seeds to a
per-task mean pass rate, then compare conditions PAIRED on the same tasks
(same task under two conditions), which is the correct uncertainty for this
design. Repeated seeds on one task are not independent new tasks, so they are
averaged within the task before pairing (see PLAN.md section 7 / 9).
"""
from __future__ import annotations

import json
import random
from collections import defaultdict
from statistics import mean, pstdev


# ----------------------------------------------------------------- loading
def load_results(path: str) -> list[dict]:
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


# ------------------------------------------------------------- descriptive
def aggregate(rows: list[dict]):
    """Mean pass rate, tokens, latency per (condition, n), averaged over seeds/tasks."""
    buckets = defaultdict(lambda: {"pass": [], "tok": [], "lat": [], "coord": []})
    for r in rows:
        b = buckets[(r["condition"], r["n"])]
        b["pass"].append(1.0 if r["passed"] else 0.0)
        b["tok"].append(r["total_output_tokens"])
        b["lat"].append(r["latency_s"])
        b["coord"].append(r.get("coordination_tokens", 0))
    out = {}
    for (cond, n), b in buckets.items():
        out[(cond, n)] = {
            "pass_rate": mean(b["pass"]),
            "avg_tokens": mean(b["tok"]),
            "avg_latency": mean(b["lat"]),
            "avg_coord_tokens": mean(b["coord"]),
            "n_samples": len(b["pass"]),
        }
    return out


def break_even_n(agg: dict, target="coordinated", baseline="ensemble"):
    """Smallest n where target's POINT pass rate first exceeds baseline's.
    Point estimate only; use break_even_significant() for the uncertainty-aware one."""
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


# ------------------------------------------------------- per-task collapsing
def per_task_metric(rows, condition, n, field="passed", stratum_map=None,
                    stratum=None):
    """task_id -> mean metric over seeds, for one (condition, n).

    field: 'passed' (0/1), 'latency_s', 'total_output_tokens', 'coordination_tokens'.
    stratum_map/stratum: optionally keep only tasks in a given decomposability
    stratum ('decomposable' or 'monolithic').
    """
    acc = defaultdict(list)
    for r in rows:
        if r["condition"] != condition or r["n"] != n:
            continue
        if stratum is not None and stratum_map is not None:
            if stratum_map.get(r["task_id"]) != stratum:
                continue
        v = r["passed"] if field == "passed" else r.get(field, 0)
        acc[r["task_id"]].append(1.0 if (field == "passed" and v) else
                                 (0.0 if field == "passed" else float(v)))
    return {t: mean(vs) for t, vs in acc.items()}


# ------------------------------------------------------- paired bootstrap
def paired_bootstrap(a_map: dict, b_map: dict, iters: int = 10000,
                     ci: float = 0.95, seed: int = 0):
    """Paired difference a-b over tasks present in BOTH maps.

    Returns dict with the point difference, bootstrap CI, a two-sided bootstrap
    p-value for diff != 0, the paired effect size (Cohen's dz), and n_tasks.
    None if fewer than 2 shared tasks.
    """
    tasks = sorted(set(a_map) & set(b_map))
    if len(tasks) < 2:
        return None
    diffs = [a_map[t] - b_map[t] for t in tasks]
    point = mean(diffs)
    sd = pstdev(diffs)
    dz = (point / sd) if sd > 0 else float("inf") if point != 0 else 0.0

    rng = random.Random(seed)
    k = len(diffs)
    boot = []
    for _ in range(iters):
        s = [diffs[rng.randrange(k)] for _ in range(k)]
        boot.append(mean(s))
    boot.sort()
    lo_i = int((1 - ci) / 2 * iters)
    hi_i = int((1 - (1 - ci) / 2) * iters) - 1
    lo, hi = boot[lo_i], boot[max(lo_i, hi_i)]
    frac_le0 = sum(1 for d in boot if d <= 0) / iters
    frac_ge0 = sum(1 for d in boot if d >= 0) / iters
    p = min(1.0, 2 * min(frac_le0, frac_ge0))
    return {"diff": point, "ci_lo": lo, "ci_hi": hi, "p": p,
            "effect_dz": dz, "n_tasks": len(tasks),
            "significant": (lo > 0 or hi < 0)}


def compare(rows, a_cond, a_n, b_cond, b_n, iters=10000, stratum_map=None,
            stratum=None, seed=0):
    """Paired comparison of (a_cond,a_n) vs (b_cond,b_n). Positive diff => a > b."""
    a = per_task_metric(rows, a_cond, a_n, "passed", stratum_map, stratum)
    b = per_task_metric(rows, b_cond, b_n, "passed", stratum_map, stratum)
    return paired_bootstrap(a, b, iters=iters, seed=seed)


# ----------------------------------------------- significance-aware break-even
def break_even_significant(rows, target="coordinated", baseline="ensemble",
                           iters=10000, stratum_map=None, stratum=None, seed=0):
    """Per-N paired target-vs-baseline difference with CIs, plus the break-even N:
    the smallest N where target beats baseline AND the 95% CI excludes 0.
    Returns (break_even_N_or_None, per_n_rows)."""
    ns = sorted({r["n"] for r in rows if r["condition"] == target})
    per_n = []
    be = None
    for n in ns:
        res = compare(rows, target, n, baseline, n, iters=iters,
                      stratum_map=stratum_map, stratum=stratum, seed=seed)
        if res is None:
            continue
        res["n"] = n
        per_n.append(res)
        if be is None and res["diff"] > 0 and res["ci_lo"] > 0:
            be = n
    return be, per_n


def vs_single_baseline(rows, target, iters=10000, stratum_map=None, stratum=None,
                       seed=0):
    """Per-N paired difference of target@N vs the single agent (single@1).
    'Does parallelism beat one agent at the same budget?'"""
    ns = sorted({r["n"] for r in rows if r["condition"] == target})
    out = []
    for n in ns:
        res = compare(rows, target, n, "single", 1, iters=iters,
                      stratum_map=stratum_map, stratum=stratum, seed=seed)
        if res is not None:
            res["n"] = n
            out.append(res)
    return out


# --------------------------------------------------------- latency summary
def latency_ci(rows, condition, n, iters=5000, stratum_map=None, stratum=None, seed=0):
    """Mean latency with a bootstrap CI over tasks (one-sample, not paired)."""
    m = per_task_metric(rows, condition, n, "latency_s", stratum_map, stratum)
    vals = list(m.values())
    if not vals:
        return None
    point = mean(vals)
    rng = random.Random(seed)
    k = len(vals)
    boot = sorted(mean([vals[rng.randrange(k)] for _ in range(k)]) for _ in range(iters))
    lo = boot[int(0.025 * iters)]
    hi = boot[min(len(boot) - 1, int(0.975 * iters))]
    return {"mean": point, "ci_lo": lo, "ci_hi": hi, "n_tasks": k}


# ------------------------------------------------------- stratum helper
def stratum_map_from_frozen(path=None):
    """task_id -> 'decomposable'|'monolithic' from the frozen BigCodeBench file.
    Returns {} if the file is not present (e.g. sample/stub runs)."""
    import os
    if path is None:
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        path = os.path.join(here, "tasks", "bigcodebench_frozen.json")
    if not os.path.exists(path):
        return {}
    with open(path) as f:
        raw = json.load(f)
    return {r["id"]: ("decomposable" if r.get("decomposable") else "monolithic")
            for r in raw}


# ------------------------------------------------------------- report
def _fmt_cmp(res):
    star = "*" if res["significant"] else " "
    dz = res["effect_dz"]
    dz_s = f"{dz:+.2f}" if dz not in (float("inf"), float("-inf")) else " inf"
    return (f"n={res['n']:>2}  Δpass={res['diff']:+.3f} "
            f"[{res['ci_lo']:+.3f},{res['ci_hi']:+.3f}] {star} "
            f"p={res['p']:.3f}  dz={dz_s}  tasks={res['n_tasks']}")


def significance_report(rows, iters=10000, stratum_map=None) -> str:
    if stratum_map is None:
        stratum_map = stratum_map_from_frozen()
    strata = [(None, "ALL TASKS")]
    if stratum_map:
        strata += [("decomposable", "DECOMPOSABLE"), ("monolithic", "MONOLITHIC")]

    out = []
    for stratum, label in strata:
        out.append(f"\n==================== {label} ====================")
        # coordinated vs ensemble (same N) -> the headline break-even
        be, per_n = break_even_significant(rows, "coordinated", "ensemble",
                                           iters=iters, stratum_map=stratum_map,
                                           stratum=stratum)
        out.append("coordinated vs ensemble (same N):")
        for res in per_n:
            out.append("  " + _fmt_cmp(res))
        out.append(f"  => break-even N (coordinated > ensemble, 95% CI excludes 0): "
                   f"{be if be is not None else 'no observed crossover'}")
        # coordinated vs single@1 and ensemble vs single@1
        for target in ("ensemble", "coordinated"):
            comps = vs_single_baseline(rows, target, iters=iters,
                                       stratum_map=stratum_map, stratum=stratum)
            if comps:
                out.append(f"{target} vs single@1:")
                for res in comps:
                    out.append("  " + _fmt_cmp(res))
    out.append("\n(* = 95% CI excludes 0; Δpass = paired mean pass-rate difference; "
               "dz = paired effect size; unit = task, seeds averaged within task.)")
    return "\n".join(out)


if __name__ == "__main__":
    import sys
    rows = load_results(sys.argv[1] if len(sys.argv) > 1 else "results/runs.jsonl")
    print(summary_table(aggregate(rows)))
    print("\n" + "=" * 60)
    print("PAIRED SIGNIFICANCE ANALYSIS")
    print(significance_report(rows))
