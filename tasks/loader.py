"""Load tasks. Sample tasks ship with the repo; BigCodeBench is a TODO stub.

In stub provider mode, the loader appends a hidden '#REF:' block to each task's
prompt carrying the reference solution, so the stub model can 'solve' it and the
executor runs REAL pass/fail. Real providers never see that block (see build).
"""
from __future__ import annotations

import json
import os

from core.types import Task
from core import config

_HERE = os.path.dirname(__file__)


def load_sample_tasks(for_stub: bool | None = None) -> list[Task]:
    if for_stub is None:
        for_stub = config.FROZEN["default_provider"] == "stub"
    with open(os.path.join(_HERE, "sample_tasks.json")) as f:
        raw = json.load(f)
    tasks = []
    for r in raw:
        prompt = r["prompt"]
        if for_stub:
            # hidden hint ONLY for the stub model, so the pipeline produces
            # real pass/fail without any API. Real runs set for_stub=False.
            prompt = prompt + f"\n\n#REF:\n{r['reference']}\n#ENDREF"
        tasks.append(Task(id=r["id"], prompt=prompt, test_code=r["test_code"],
                          entry_point=r["entry_point"],
                          decomposable=r.get("decomposable", False)))
    return tasks


def load_bigcodebench_subset(task_ids: list[str] | None = None) -> list[Task]:
    """TODO (Mahika): load from the BigCodeBench HF dataset and map fields to Task.

        from datasets import load_dataset
        ds = load_dataset("bigcode/bigcodebench", split="v0.1.2")
        # map: complete_prompt -> prompt, test -> test_code, entry_point -> entry_point
    Keep a fixed, committed list of task_ids so the eval set is frozen.
    """
    raise NotImplementedError("Wire up BigCodeBench here; see docstring.")
