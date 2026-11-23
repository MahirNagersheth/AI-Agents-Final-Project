"""Condition: coordinated parallel (shared workspace). MAHIR LEADS THIS FILE.

N agents answer, then over R rounds each agent sees the others' current answers
(the shared workspace) and may revise. A final majority vote submits one answer.

Calls within each round run concurrently up to max_concurrency (default 4).
Rounds synchronize before revising. Latency is measured solve wall time,
including scheduling and selection but excluding test execution.

coordination_tokens currently retains the legacy meaning of revision-output
usage. It is not a validated communication-overhead metric; accounting and
budget fairness remain research-readiness blockers.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

from core.types import Task, Result
from core import config
from providers import router
from agents.base import build_prompt, extract_code, majority_vote
from eval.executor import run_tests

ROUNDS = 2  # debate / revision rounds


def _revision_prompt(task: Task, others: list[str], own: str = "") -> str:
    board = "\n\n".join(f"--- Peer solution {i+1} ---\n{c}" for i, c in enumerate(others))
    return (
        f"{build_prompt(task)}\n"
        f"Your previous solution:\n{own}\n\n"
        "Here are solutions from other agents working on the same problem:\n"
        f"{board}\n\n"
        "Critique them and your own reasoning, then output your best final "
        f"solution as a python code block defining `{task.entry_point}`."
    )


def solve(task: Task, *, budget_tokens: int, n: int, seed: int = 0,
          provider: str | None = None, model: str | None = None,
          max_concurrency: int = 4) -> Result:
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer")
    if (isinstance(max_concurrency, bool) or not isinstance(max_concurrency, int)
            or max_concurrency < 1):
        raise ValueError("max_concurrency must be a positive integer")
    model = model or config.FROZEN["model_id"]
    # budget is split across n agents AND R+1 rounds
    per_call = max(1, min(budget_tokens // max(1, n * (ROUNDS + 1)),
                          config.FROZEN["per_call_max_tokens"]))
    prompt0 = build_prompt(task)

    task_tokens = 0
    coord_tokens = 0
    started = perf_counter()

    # map preserves agent order even when calls finish out of order. Each round
    # completes before the next starts, so everyone sees the same prior board.
    def generate_call(item):
        prompt, call_seed = item
        return router.generate(prompt, provider=provider, model=model,
                               max_tokens=per_call, seed=call_seed)

    with ThreadPoolExecutor(max_workers=min(n, max_concurrency)) as pool:
        initial = list(pool.map(generate_call,
                                [(prompt0, seed * 1000 + i) for i in range(n)]))
        drafts = [extract_code(comp.text) for comp in initial]
        task_tokens += sum(comp.output_tokens for comp in initial)

        for r in range(ROUNDS):
            calls = [
                (_revision_prompt(task, [d for j, d in enumerate(drafts) if j != i],
                                  own=drafts[i]),
                 seed * 1000 + 100 * (r + 1) + i)
                for i in range(n)
            ]
            revisions = list(pool.map(generate_call, calls))
            drafts = [extract_code(comp.text) for comp in revisions]
            # Legacy field: revision output, NOT a validated communication-token
            # measure. Separate input/communication accounting remains pending.
            coord_tokens += sum(comp.output_tokens for comp in revisions)

    final = majority_vote(drafts)
    # Solve wall time includes queueing/waves and selection, excludes evaluation.
    latency = perf_counter() - started
    passed = run_tests(final, task)
    return Result(task_id=task.id, condition="coordinated", n=n, seed=seed, model=model,
                  passed=passed, total_output_tokens=task_tokens + coord_tokens,
                  latency_s=latency, coordination_tokens=coord_tokens, code=final)
