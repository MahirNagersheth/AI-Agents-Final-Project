"""Condition: coordinated parallel (shared workspace). MAHIR LEADS THIS FILE.

N agents answer, then over R rounds each agent sees the others' current answers
(the shared workspace) and may revise. A final majority vote submits one answer.

The tokens spent showing agents each other's drafts are counted as
coordination_tokens — the overhead that must be 'earned back' by accuracy for
the break-even point to exist.

This is a WORKING scaffold. Mahir: tune the revision prompt, the number of
rounds, and how the workspace is summarized (full transcript vs. digest).
"""
from __future__ import annotations

from core.types import Task, Result
from core import config
from providers import router
from agents.base import build_prompt, extract_code, majority_vote
from eval.executor import run_tests

ROUNDS = 2  # debate / revision rounds


def _revision_prompt(task: Task, others: list[str]) -> str:
    board = "\n\n".join(f"--- Peer solution {i+1} ---\n{c}" for i, c in enumerate(others))
    return (
        f"{build_prompt(task)}\n"
        "Here are solutions from other agents working on the same problem:\n"
        f"{board}\n\n"
        "Critique them and your own reasoning, then output your best final "
        f"solution as a python code block defining `{task.entry_point}`."
    )


def solve(task: Task, *, budget_tokens: int, n: int, seed: int = 0,
          provider: str | None = None, model: str | None = None) -> Result:
    model = model or config.FROZEN["model_id"]
    # budget is split across n agents AND R+1 rounds
    per_call = max(1, min(budget_tokens // max(1, n * (ROUNDS + 1)),
                          config.FROZEN["per_call_max_tokens"]))
    prompt0 = build_prompt(task)

    task_tokens = 0
    coord_tokens = 0
    lats = []

    # round 0: independent drafts
    drafts = []
    for i in range(n):
        comp = router.generate(prompt0, provider=provider, model=model,
                               max_tokens=per_call, seed=seed * 1000 + i)
        drafts.append(extract_code(comp.text))
        task_tokens += comp.output_tokens
        lats.append(comp.latency_s)

    # rounds 1..R: each agent revises seeing the shared workspace
    for r in range(ROUNDS):
        new_drafts = []
        round_lats = []
        for i in range(n):
            others = [d for j, d in enumerate(drafts) if j != i]
            rp = _revision_prompt(task, others)
            comp = router.generate(rp, provider=provider, model=model,
                                   max_tokens=per_call, seed=seed * 1000 + 100 * (r + 1) + i)
            new_drafts.append(extract_code(comp.text))
            # tokens the agent spent reading peers = coordination overhead (approx:
            # count the revision output beyond a baseline draft as coordination)
            coord_tokens += comp.output_tokens
            round_lats.append(comp.latency_s)
        drafts = new_drafts
        lats.append(max(round_lats) if round_lats else 0.0)  # rounds are sequential

    final = majority_vote(drafts)
    passed = run_tests(final, task)
    # within a round agents are parallel (max); rounds are sequential (sum of maxes)
    latency = sum(lats)
    return Result(task_id=task.id, condition="coordinated", n=n, seed=seed, model=model,
                  passed=passed, total_output_tokens=task_tokens + coord_tokens,
                  latency_s=latency, coordination_tokens=coord_tokens, code=final)
