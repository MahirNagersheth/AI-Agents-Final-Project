"""Load tasks.

Two sources:
  - load_sample_tasks(): the 3 toy tasks shipped for pipeline smoke tests only.
  - load_bigcodebench_subset(): the real research tasks, read from a COMMITTED
    frozen file (tasks/bigcodebench_frozen.json). Generate that file once with
    scripts/freeze_benchmark.py so the eval set is fixed and reproducible and is
    not re-pulled from the network on every run.

STUB MODE: the loader appends a hidden '#REF:...#ENDREF' block carrying the
reference solution ONLY when running the stub provider, so the fake model can
'solve' tasks and the executor runs REAL pass/fail with no API. Real providers
(for_stub=False) never see that block.
"""
from __future__ import annotations

import json
import os

from core.types import Task
from core import config

_HERE = os.path.dirname(__file__)
FROZEN_PATH = os.path.join(_HERE, "bigcodebench_frozen.json")


def _is_stub(for_stub: bool | None) -> bool:
    if for_stub is None:
        return config.FROZEN["default_provider"] == "stub"
    return for_stub


def _with_ref(prompt: str, reference: str, for_stub: bool) -> str:
    if for_stub and reference:
        return prompt + f"\n\n#REF:\n{reference}\n#ENDREF"
    return prompt


# ---------------------------------------------------------------- sample tasks
def load_sample_tasks(for_stub: bool | None = None) -> list[Task]:
    for_stub = _is_stub(for_stub)
    with open(os.path.join(_HERE, "sample_tasks.json")) as f:
        raw = json.load(f)
    tasks = []
    for r in raw:
        tasks.append(Task(
            id=r["id"],
            prompt=_with_ref(r["prompt"], r.get("reference", ""), for_stub),
            test_code=r["test_code"], entry_point=r["entry_point"],
            decomposable=r.get("decomposable", False)))
    return tasks


# ------------------------------------------------------------ BigCodeBench test
def wrap_unittest_test(test_src: str, testcase_class: str = "TestCases") -> str:
    """Turn a BigCodeBench unittest TestCase into an executable block that the
    harness executor can run: it runs the suite and raises (non-zero exit) on any
    failure/error, so executor's `returncode == 0 and 'OK_ALL_PASS'` check holds.
    """
    runner = (
        "\n\nimport unittest as _unittest\n"
        f"_suite = _unittest.TestLoader().loadTestsFromTestCase({testcase_class})\n"
        "_res = _unittest.TextTestRunner(verbosity=0).run(_suite)\n"
        "assert _res.wasSuccessful(), "
        "f'{len(_res.failures)} failures, {len(_res.errors)} errors'\n"
    )
    return test_src + runner


# ------------------------------------------------------------ BigCodeBench load
def load_bigcodebench_subset(task_ids: list[str] | None = None,
                             for_stub: bool | None = None) -> list[Task]:
    """Load the frozen BigCodeBench subset. Run scripts/freeze_benchmark.py first.

    task_ids: optional filter; defaults to every task in the frozen file.
    """
    if not os.path.exists(FROZEN_PATH):
        raise FileNotFoundError(
            f"{FROZEN_PATH} not found. Freeze the eval set once with:\n"
            "    python scripts/freeze_benchmark.py --n-per-stratum 15\n"
            "then commit tasks/bigcodebench_frozen.json so it is reproducible.")
    for_stub = _is_stub(for_stub)
    with open(FROZEN_PATH) as f:
        raw = json.load(f)
    wanted = set(task_ids) if task_ids else None
    tasks = []
    for r in raw:
        if wanted and r["id"] not in wanted:
            continue
        # test_code is stored already wrapped (see freeze_benchmark.py)
        tasks.append(Task(
            id=r["id"],
            prompt=_with_ref(r["prompt"], r.get("reference", ""), for_stub),
            test_code=r["test_code"], entry_point=r["entry_point"],
            decomposable=r.get("decomposable", False)))
    if wanted:
        missing = wanted - {t.id for t in tasks}
        if missing:
            raise ValueError(f"task_ids not in frozen file: {sorted(missing)}")
    return tasks


def frozen_stats() -> dict:
    """Quick counts for the frozen subset (total and per decomposability stratum)."""
    if not os.path.exists(FROZEN_PATH):
        return {"frozen": False}
    with open(FROZEN_PATH) as f:
        raw = json.load(f)
    dec = sum(1 for r in raw if r.get("decomposable"))
    return {"frozen": True, "total": len(raw),
            "decomposable": dec, "monolithic": len(raw) - dec}
