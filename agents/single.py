"""Single sample receives the entire output-token ceiling."""
from __future__ import annotations
from time import perf_counter
from core import config
from core.types import Result
from agents.base import build_prompt, extract_code
from agents.execution import allocate_budget, generate_batch
from eval.executor import evaluate


def solve(task, *, budget_tokens, n=1, seed=0, provider=None, model=None):
    if n != 1:
        raise ValueError('Single condition requires n=1')
    model = model or config.FROZEN['model_id']
    started = perf_counter()
    completion = generate_batch([build_prompt(task)], allocate_budget(budget_tokens, 1), [seed],
                                provider=provider, model=model)[0]
    code = extract_code(completion.text)
    latency = perf_counter() - started
    evaluation = evaluate(code, task)
    return Result(task.id, 'single', 1, seed, model, evaluation.passed,
                  completion.output_tokens, latency, code=code,
                  evaluation=evaluation.to_dict(),
                  truncated_calls=int(completion.finish_reason == 'length'))
