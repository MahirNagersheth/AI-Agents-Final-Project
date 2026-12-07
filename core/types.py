"""Shared data types — the result schema the whole project agrees on.

These three dataclasses are the 'seam' from PLAN.md. Freeze them early;
every agent produces a Result, the harness logs it, analysis reads it.
"""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any
import json


@dataclass
class Task:
    """One coding problem with an executable test."""
    id: str
    prompt: str          # natural-language spec shown to the agent
    test_code: str       # python asserts; `solution` must define `entry_point`
    entry_point: str     # the function name the solution must define
    decomposable: bool | None = None  # None means not yet annotated
    test_kind: str = "asserts"
    trusted_fixture: bool = False
    dataset_revision: str = ""


@dataclass
class Completion:
    """What a single model call returns, via providers.router.generate()."""
    text: str
    output_tokens: int
    latency_s: float
    raw: Any = None
    input_tokens: int | None = None
    finish_reason: str | None = None
    call_id: str | None = None
    provider_metadata: dict = field(default_factory=dict)


@dataclass
class Result:
    """One (task, condition, n, seed) cell. One JSON line in results/*.jsonl."""
    task_id: str
    condition: str
    n: int
    seed: int
    model: str
    passed: bool
    total_output_tokens: int
    latency_s: float
    coordination_tokens: int = 0          # deprecated: revision output, not communication
    failure_tags: list[str] = field(default_factory=list)
    code: str = ""                        # final submitted code (for inspection)

    communication: dict = field(default_factory=dict)
    evaluation: dict = field(default_factory=dict)
    selection_tied: bool = False
    truncated_calls: int = 0

    def key(self) -> tuple:
        return (self.task_id, self.condition, self.n, self.seed)

    def to_json(self) -> str:
        d = asdict(self)
        d.pop("code", None)               # keep the log line small
        return json.dumps(d)


def result_cell_key(task_id: str, condition: str, n: int, seed: int) -> tuple:
    return (task_id, condition, n, seed)
