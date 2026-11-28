"""Condition: independent self-revision (no peer communication). MAHIKA LEADS THIS FILE.

No-communication control for `coordinated`. N agents answer, then over R rounds each
agent revises ONLY its own previous answer and never sees the other agents' drafts.
A final majority vote submits one answer. Budget split B/(n*(R+1)), rounds,
concurrency, voting, latency and evaluation are identical to agents/coordinated.py,
so the ONLY difference between the two conditions is access to peer drafts. This
isolates the effect of peer communication from the multi-stage budget split.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

from core.types import Task, Result
from core import config
from providers import router
from agents.base import build_prompt, extract_code, vote_details
from agents.execution import allocate_budget
from eval.executor import evaluate

ROUNDS = 2  # MUST match coordinated.ROUNDS so the two conditions are comparable


def _self_revision_prompt(task: Task, own: str = "") -> str:
    return (
        f"{build_prompt(task)}\n"
        f"Your previous solution:\n{own}\n\n"
        "Critique your own reasoning, then output your best final "
        f"solution as a python code block defining `{task.entry_point}`."
    )


def solve(task: Task, *, budget_tokens: int, n: int, seed: int = 0,
          provider: str | None = None, model: str | None = None,
          max_concurrency: int | None = None) -> Result:
    max_concurrency = config.FROZEN["max_concurrency"] if max_concurrency is None else max_concurrency
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer")
    if (isinstance(max_concurrency, bool) or not isinstance(max_concurrency, int)
            or max_concurrency < 1):
        raise ValueError("max_concurrency must be a positive integer")
    model = model or config.FROZEN["model_id"]
    caps = allocate_budget(budget_tokens, n * (ROUNDS + 1))  # identical split to coordinated
    prompt0 = build_prompt(task)

    task_tokens = 0
    coord_tokens = 0
    revision_inputs = []
    own_bytes = 0
    started = perf_counter()

    def generate_call(item):
        prompt, call_seed, cap = item
        completion = router.generate(prompt, provider=provider, model=model,
                               max_tokens=cap, seed=call_seed)
        if type(completion.output_tokens) is not int or not 0 <= completion.output_tokens <= cap:
            raise ValueError("Invalid or over-budget output usage")
        return completion

    with ThreadPoolExecutor(max_workers=min(n, max_concurrency)) as pool:
        initial = list(pool.map(generate_call,
                                [(prompt0, seed * 1000 + i, caps[i]) for i in range(n)]))
        drafts = [extract_code(comp.text) for comp in initial]
        task_tokens += sum(comp.output_tokens for comp in initial)

        for r in range(ROUNDS):
            own_bytes += sum(len(d.encode('utf-8')) for d in drafts)
            calls = [
                (_self_revision_prompt(task, own=drafts[i]),
                 seed * 1000 + 100 * (r + 1) + i, caps[n * (r + 1) + i])
                for i in range(n)
            ]
            revisions = list(pool.map(generate_call, calls))
            revision_inputs.extend(comp.input_tokens for comp in revisions)
            drafts = [extract_code(comp.text) for comp in revisions]
            coord_tokens += sum(comp.output_tokens for comp in revisions)

    selection = vote_details(drafts)
    final = selection["code"]
    latency = perf_counter() - started
    evaluation = evaluate(final, task)
    return Result(task_id=task.id, condition="independent_revision", n=n, seed=seed, model=model,
                  passed=evaluation.passed, total_output_tokens=task_tokens + coord_tokens,
                  latency_s=latency, coordination_tokens=coord_tokens, code=final, selection_tied=selection["tied"],
                  evaluation=evaluation.to_dict(),
                  communication={
                      "schema": "revision-context-v1",
                      "initial_output_tokens": task_tokens,
                      "revision_output_tokens": coord_tokens,
                      "revision_input_tokens": sum(revision_inputs) if all(v is not None for v in revision_inputs) else None,
                      "peer_payload_utf8_bytes": 0,
                      "own_payload_utf8_bytes": own_bytes,
                      "peer_messages": 0,
                      "peer_context_tokens": 0,
                      "note": "Independent self-revision: no peer drafts shown. Revision input is task, own draft and instructions only."
                  })
