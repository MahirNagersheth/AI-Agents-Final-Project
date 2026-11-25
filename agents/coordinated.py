"""Condition: coordinated parallel (shared workspace). MAHIR LEADS THIS FILE.

N agents answer, then over R rounds each agent sees the others' current answers
(the shared workspace) and may revise. A final majority vote submits one answer.

Calls within each round run concurrently up to max_concurrency (default 4).
Rounds synchronize before revising. Latency is measured solve wall time,
including scheduling and selection but excluding test execution.

coordination_tokens currently retains the legacy meaning of revision-output
usage. It is not a validated communication-overhead metric;
The communication record separates revision usage and peer-context bytes;
peer-context token counts stay unknown without the frozen model tokenizer.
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
          max_concurrency: int | None = None) -> Result:
    max_concurrency = config.FROZEN["max_concurrency"] if max_concurrency is None else max_concurrency
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError("n must be a positive integer")
    if (isinstance(max_concurrency, bool) or not isinstance(max_concurrency, int)
            or max_concurrency < 1):
        raise ValueError("max_concurrency must be a positive integer")
    model = model or config.FROZEN["model_id"]
    # budget is split across n agents AND R+1 rounds
    caps = allocate_budget(budget_tokens, n * (ROUNDS + 1))
    prompt0 = build_prompt(task)

    task_tokens = 0
    coord_tokens = 0
    revision_inputs = []
    peer_bytes = 0
    own_bytes = 0
    peer_messages = 0
    started = perf_counter()

    # map preserves agent order even when calls finish out of order. Each round
    # completes before the next starts, so everyone sees the same prior board.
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
            # Payload bytes are exact UTF-8 counts, not estimated tokenizer tokens.
            peer_bytes += (n - 1) * sum(len(d.encode('utf-8')) for d in drafts)
            own_bytes += sum(len(d.encode('utf-8')) for d in drafts)
            peer_messages += n * (n - 1)
            calls = [
                (_revision_prompt(task, [d for j, d in enumerate(drafts) if j != i],
                                  own=drafts[i]),
                 seed * 1000 + 100 * (r + 1) + i, caps[n * (r + 1) + i])
                for i in range(n)
            ]
            revisions = list(pool.map(generate_call, calls))
            revision_inputs.extend(comp.input_tokens for comp in revisions)
            drafts = [extract_code(comp.text) for comp in revisions]
            # Legacy field: revision output, NOT a validated communication-token
            # measure. Separate input/communication accounting remains pending.
            coord_tokens += sum(comp.output_tokens for comp in revisions)

    selection = vote_details(drafts)
    final = selection["code"]
    # Solve wall time includes queueing/waves and selection, excludes evaluation.
    latency = perf_counter() - started
    evaluation = evaluate(final, task)
    return Result(task_id=task.id, condition="coordinated", n=n, seed=seed, model=model,
                  passed=evaluation.passed, total_output_tokens=task_tokens + coord_tokens,
                  latency_s=latency, coordination_tokens=coord_tokens, code=final, selection_tied=selection["tied"],
                  evaluation=evaluation.to_dict(),
                  communication={
                      "schema": "revision-context-v1",
                      "initial_output_tokens": task_tokens,
                      "revision_output_tokens": coord_tokens,
                      "revision_input_tokens": sum(revision_inputs) if all(v is not None for v in revision_inputs) else None,
                      "peer_payload_utf8_bytes": peer_bytes,
                      "own_payload_utf8_bytes": own_bytes,
                      "peer_messages": peer_messages,
                      "peer_context_tokens": None,
                      "note": "Revision input includes task, own draft, peers and instructions; peer tokens require a frozen tokenizer. Revision output is not communication overhead."
                  })
