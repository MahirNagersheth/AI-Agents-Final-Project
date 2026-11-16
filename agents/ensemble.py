"""Condition: independent sampling ensemble (parallelism WITHOUT coordination).

This is the critical control. N agents answer independently; a majority vote
picks one answer. No agent sees another's work, so coordination_tokens = 0.

TOKEN TRICK (PLAN.md section 3.1): generate the LARGEST n once, cache the
samples, and compute every smaller-n point by subsampling the cache for free.
Use solve_curve() for the whole N-sweep; solve() is the single-point interface.
"""
from __future__ import annotations

from core.types import Task, Result
from core import config
from providers import router
from agents.base import build_prompt, extract_code, majority_vote
from eval.executor import run_tests


def _sample_pool(task: Task, n_max: int, budget_tokens: int, seed: int,
                 provider, model):
    """Generate n_max independent samples once. Returns (codes, latencies, tokens)."""
    per_call = max(1, min(budget_tokens // max(1, n_max),
                          config.FROZEN["per_call_max_tokens"]))
    prompt = build_prompt(task)
    codes, lats, toks = [], [], 0
    for i in range(n_max):
        comp = router.generate(prompt, provider=provider, model=model,
                               max_tokens=per_call, seed=seed * 1000 + i)
        codes.append(extract_code(comp.text))
        lats.append(comp.latency_s)
        toks += comp.output_tokens
    return codes, lats, toks


def solve(task: Task, *, budget_tokens: int, n: int, seed: int = 0,
          provider: str | None = None, model: str | None = None) -> Result:
    model = model or config.FROZEN["model_id"]
    codes, lats, toks = _sample_pool(task, n, budget_tokens, seed, provider, model)
    final = majority_vote(codes[:n])
    passed = run_tests(final, task)
    # independent samples run in parallel -> latency is the slowest one, not the sum
    latency = max(lats) if lats else 0.0
    return Result(task_id=task.id, condition="ensemble", n=n, seed=seed, model=model,
                  passed=passed, total_output_tokens=toks, latency_s=latency,
                  coordination_tokens=0, code=final)


def solve_curve(task: Task, *, n_values: list[int], budget_tokens: int, seed: int = 0,
                provider: str | None = None, model: str | None = None) -> list[Result]:
    """Every ensemble point on the N-sweep from ONE generation pass."""
    model = model or config.FROZEN["model_id"]
    n_max = max(n_values)
    codes, lats, _ = _sample_pool(task, n_max, budget_tokens, seed, provider, model)
    # per-sample token count is uniform in stub; recompute cost proportionally
    per_sample_tokens = max(1, (budget_tokens // n_max))
    out = []
    for n in n_values:
        final = majority_vote(codes[:n])
        out.append(Result(
            task_id=task.id, condition="ensemble", n=n, seed=seed, model=model,
            passed=run_tests(final, task),
            total_output_tokens=per_sample_tokens * n,
            latency_s=max(lats[:n]) if lats[:n] else 0.0,
            coordination_tokens=0, code=final))
    return out
