"""Condition: hierarchical manager-worker (OPTIONAL). MAHIR LEADS THIS FILE.

A manager decomposes the task into subtasks, n-1 workers solve them, the
manager integrates. Sequential coordination, contrasted with the parallel
'coordinated' condition.

Working scaffold: the decomposition here is deliberately simple (ask the
manager for a plan, give the same plan to each worker, integrate). Mahir:
make the manager actually route distinct subtasks to distinct workers.
"""
from __future__ import annotations

from core.types import Task, Result
from core import config
from providers import router
from agents.base import build_prompt, extract_code
from eval.executor import run_tests


def solve(task: Task, *, budget_tokens: int, n: int, seed: int = 0,
          provider: str | None = None, model: str | None = None) -> Result:
    model = model or config.FROZEN["model_id"]
    workers = max(1, n - 1)  # one slot is the manager
    per_call = max(1, min(budget_tokens // max(1, n + 1),
                          config.FROZEN.get("per_call_max_tokens", budget_tokens)))

    task_tokens = 0
    coord_tokens = 0
    lats = []

    # 1. manager plans (coordination)
    plan_prompt = (f"{build_prompt(task)}\n"
                   "You are the manager. Break this into a short numbered plan "
                   "of implementation steps. Do not write code yet.")
    plan = router.generate(plan_prompt, provider=provider, model=model,
                           max_tokens=per_call, seed=seed)
    coord_tokens += plan.output_tokens
    lats.append(plan.latency_s)

    # 2. workers implement (task work, parallel)
    worker_codes = []
    worker_lats = []
    for i in range(workers):
        wp = (f"{build_prompt(task)}\n"
              f"Follow this plan from your manager:\n{plan.text}\n"
              f"You are worker {i+1}. Write the full solution.")
        comp = router.generate(wp, provider=provider, model=model,
                               max_tokens=per_call, seed=seed * 1000 + i)
        worker_codes.append(extract_code(comp.text))
        task_tokens += comp.output_tokens
        worker_lats.append(comp.latency_s)
    lats.append(max(worker_lats) if worker_lats else 0.0)

    # 3. manager integrates (coordination)
    board = "\n\n".join(f"--- Worker {i+1} ---\n{c}" for i, c in enumerate(worker_codes))
    integ_prompt = (f"{build_prompt(task)}\n"
                    f"Here are your workers' solutions:\n{board}\n\n"
                    f"Integrate them into ONE final solution defining `{task.entry_point}`.")
    integ = router.generate(integ_prompt, provider=provider, model=model,
                            max_tokens=per_call, seed=seed + 7)
    coord_tokens += integ.output_tokens
    lats.append(integ.latency_s)

    final = extract_code(integ.text)
    passed = run_tests(final, task)
    return Result(task_id=task.id, condition="manager_worker", n=n, seed=seed, model=model,
                  passed=passed, total_output_tokens=task_tokens + coord_tokens,
                  latency_s=sum(lats), coordination_tokens=coord_tokens, code=final)
