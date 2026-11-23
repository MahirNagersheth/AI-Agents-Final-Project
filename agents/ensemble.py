"""Independent parallel samples at equal TOTAL budget for every N."""
from __future__ import annotations
from time import perf_counter
from core import config
from core.types import Result
from agents.base import build_prompt, extract_code, vote_details
from agents.execution import allocate_budget, generate_batch
from eval.executor import evaluate


def solve(task, *, budget_tokens, n, seed=0, provider=None, model=None):
    caps = allocate_budget(budget_tokens, n)
    model = model or config.FROZEN['model_id']
    started = perf_counter()
    completions = generate_batch([build_prompt(task)] * n, caps,
                                 [seed * 1000 + i for i in range(n)],
                                 provider=provider, model=model)
    selection = vote_details([extract_code(c.text) for c in completions])
    latency = perf_counter() - started
    evaluation = evaluate(selection['code'], task)
    return Result(task.id, 'ensemble', n, seed, model, evaluation.passed,
                  sum(c.output_tokens for c in completions), latency,
                  code=selection['code'], evaluation=evaluation.to_dict(),
                  selection_tied=selection['tied'],
                  truncated_calls=sum(c.finish_reason == 'length' for c in completions))


def solve_curve(task, *, n_values, budget_tokens, seed=0, provider=None, model=None):
    """Compatibility API: independent full-budget runs, no largest-pool reuse."""
    return [solve(task, budget_tokens=budget_tokens, n=n, seed=seed,
                  provider=provider, model=model) for n in n_values]
