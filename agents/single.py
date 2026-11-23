"""Condition: single agent. One call, at the full budget. The baseline."""
from __future__ import annotations

from core.types import Task, Result
from core import config
from providers import router
from agents.base import build_prompt, extract_code
from eval.executor import run_tests


def solve(task: Task, *, budget_tokens: int, n: int = 1, seed: int = 0,
          provider: str | None = None, model: str | None = None) -> Result:
    model = model or config.FROZEN["model_id"]
    # single agent gets the FULL matched budget in one call (no per-call cap),
    # so it is compared against the ensemble/coordinated at the same ceiling B.
    # A ceiling does not force the model to consume it; actual usage is recorded.
    comp = router.generate(build_prompt(task), provider=provider, model=model,
                           max_tokens=budget_tokens, seed=seed)
    code = extract_code(comp.text)
    passed = run_tests(code, task)
    return Result(task_id=task.id, condition="single", n=1, seed=seed, model=model,
                  passed=passed, total_output_tokens=comp.output_tokens,
                  latency_s=comp.latency_s, coordination_tokens=0, code=code)
