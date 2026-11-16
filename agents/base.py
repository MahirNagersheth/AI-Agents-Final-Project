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


def majority_vote(codes: list[str]) -> str:
    """Pick the most common solution (canonicalized by whitespace).

    This is how the ensemble turns N samples into ONE answer with no
    coordination — the baseline that isolates 'more samples' from 'coordination'.
    """
    if not codes:
        return ""
    norm = ["\n".join(line.rstrip() for line in c.strip().splitlines()) for c in codes]
    counts = Counter(norm)
    winner, _ = counts.most_common(1)[0]
    return winner
