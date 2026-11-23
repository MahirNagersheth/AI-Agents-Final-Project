"""Shared helpers for all agent conditions."""
from __future__ import annotations

import re
from collections import Counter

from core.types import Task


def build_prompt(task: Task) -> str:
    return (
        "You are an expert Python programmer. Solve the problem below.\n"
        f"Define a function named `{task.entry_point}`.\n"
        "Return ONLY a python code block.\n\n"
        f"Problem:\n{task.prompt}\n"
    )


def extract_code(text: str) -> str:
    """Pull the code out of a ```python ... ``` block, else return as-is."""
    m = re.search(r"```(?:python)?\s*(.*?)```", text, re.DOTALL)
    return (m.group(1) if m else text).strip()


def vote_details(codes):
    """Exact normalized-code vote; ties choose the earliest agent deterministically.

    This is selected-answer accuracy, not oracle pass@N. Hidden tests are unused.
    """
    if not codes:
        return {"code": "", "tied": False}
    norm = ["\n".join(line.rstrip() for line in c.strip().splitlines()) for c in codes]
    counts = Counter(norm)
    best = max(counts.values())
    return {"code": next(c for c in norm if counts[c] == best),
            "tied": sum(count == best for count in counts.values()) > 1}


def majority_vote(codes):
    return vote_details(codes)['code']
