"""Condition: independent sampling ensemble (parallelism WITHOUT coordination).

The critical control. N agents answer independently; a deterministic majority
vote picks one answer. No agent sees another's work, so coordination_tokens = 0.

FIXED-BUDGET ACCOUNTING (corrected per PLAN.md section 3.2 / Mahir's audit):
At each N, the TOTAL output-token budget B is split across the N samples, so
every point on the curve spends the same B. This is the fixed-budget question.
Each sample therefore gets about B/N tokens. We do NOT generate one big pool and
subsample it for smaller N, because that would give smaller N only N*(B/N_max)
tokens and quietly break the matched-budget comparison. (A pool-and-subsample
variant is a DIFFERENT, fixed-per-sample question; it lives in
solve_fixed_per_sample() and must be reported as a separately labeled analysis.)

TIMING: the N calls run concurrently under a fixed concurrency cap shared across
all conditions, and we record the ACTUAL wall-clock elapsed time, not max(call).
When N exceeds the cap the calls run in waves and the elapsed time reflects that.
"""
from __future__ import annotations

import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from core.types import Task, Result
from core import config
from providers import router
from agents.base import build_prompt, extract_code, majority_vote
from eval.executor import run_tests


def _concurrency() -> int:
    default = 4
    try:
        default = int(config.FROZEN.get("concurrency", default))
    except Exception:
        pass
    return max(1, int(os.environ.get("CONCURRENCY", str(default))))


def _run_samples(task: Task, n: int, per_sample_tokens: int, seed: int,
                 provider, model):
    """Launch n independent calls concurrently (fixed cap). Returns
    (codes, total_tokens, wall_clock_s). Order is preserved by index."""
    prompt = build_prompt(task)
    comps = [None] * n

    def _one(i):
        return i, router.generate(prompt, provider=provider, model=model,
                                  max_tokens=per_sample_tokens, seed=seed * 1000 + i)

    t0 = time.perf_counter()
    with ThreadPoolExecutor(max_workers=_concurrency()) as ex:
        futs = [ex.submit(_one, i) for i in range(n)]
        for f in as_completed(futs):
            i, comp = f.result()
            comps[i] = comp
    elapsed = time.perf_counter() - t0

    codes = [extract_code(c.text) for c in comps]
    total_tokens = sum(c.output_tokens for c in comps)
    return codes, total_tokens, elapsed


def solve(task: Task, *, budget_tokens: int, n: int, seed: int = 0,
          provider: str | None = None, model: str | None = None) -> Result:
    """One ensemble point at the fixed total budget B = budget_tokens."""
    model = model or config.FROZEN["model_id"]
    # split the TOTAL budget across n samples so every N spends the same B.
    # integer remainder is dropped (never exceed B); track if you need it exact.
    per_sample = max(1, budget_tokens // max(1, n))
    codes, total_tokens, elapsed = _run_samples(task, n, per_sample, seed, provider, model)
    final = majority_vote(codes)
    passed = run_tests(final, task)
    return Result(task_id=task.id, condition="ensemble", n=n, seed=seed, model=model,
                  passed=passed, total_output_tokens=total_tokens, latency_s=elapsed,
                  coordination_tokens=0, code=final)


def solve_fixed_per_sample(task: Task, *, n_values: list[int], per_sample_tokens: int,
                           seed: int = 0, provider: str | None = None,
                           model: str | None = None) -> list[Result]:
    """SECONDARY analysis ONLY (fixed budget PER SAMPLE, not per task).

    Here the pool-and-subsample shortcut is valid: generate max(n_values) samples
    once, each with per_sample_tokens, then read the first n for each N. Report
    these results under a separate label; they answer a different question than
    solve(), and total cost grows with N (N * per_sample_tokens), not fixed B.
    """
    model = model or config.FROZEN["model_id"]
    n_max = max(n_values)
    codes, _total, _elapsed = _run_samples(task, n_max, per_sample_tokens, seed,
                                           provider, model)
    out = []
    for n in n_values:
        final = majority_vote(codes[:n])
        out.append(Result(
            task_id=task.id, condition="ensemble_fixed_per_sample", n=n, seed=seed,
            model=model, passed=run_tests(final, task),
            total_output_tokens=per_sample_tokens * n, latency_s=0.0,
            coordination_tokens=0, code=final))
    return out
