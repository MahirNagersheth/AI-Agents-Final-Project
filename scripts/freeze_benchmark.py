"""Freeze a reproducible BigCodeBench subset to tasks/bigcodebench_frozen.json.

Run ONCE, then commit the JSON so every run (and both teammates) uses the exact
same eval set. Re-running overwrites the file, so do it deliberately and commit.

    pip install datasets
    python scripts/freeze_benchmark.py --n-per-stratum 15
    git add tasks/bigcodebench_frozen.json && git commit -m "Freeze BigCodeBench subset"

What it does:
  - pulls BigCodeBench from Hugging Face
  - selects N tasks per decomposability stratum (see label_decomposable below)
  - wraps each unittest `test` so the harness executor can run it
  - stores the natural-language prompt, entry_point, wrapped test, decomposability
    label, and the canonical solution (used ONLY as the stub-mode reference)

IMPORTANT: decomposability is labeled by a heuristic here. The plan requires
labeling WITHOUT looking at outcomes; review tasks/bigcodebench_frozen.json by
hand and correct the `decomposable` flags before you freeze for the real sweep.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tasks.loader import wrap_unittest_test  # noqa: E402

FROZEN_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "tasks", "bigcodebench_frozen.json")

# BigCodeBench field names (v0.1.x). Adjust if the dataset revision differs.
HF_DATASET = "bigcode/bigcodebench"
HF_SPLIT = "v0.1.2"
F_ID = "task_id"
F_PROMPT = "instruct_prompt"       # natural-language instruction (no code skeleton)
F_COMPLETE = "complete_prompt"     # imports + def signature + docstring (prefix)
F_SOLUTION = "canonical_solution"  # ONLY the function body; needs F_COMPLETE prepended
F_TEST = "test"
F_ENTRY = "entry_point"
F_LIBS = "libs"


def build_reference(row: dict) -> str:
    """A runnable standalone reference = signature/imports + body.

    BigCodeBench stores canonical_solution as the body that COMPLETES
    complete_prompt (imports + `def entry_point(...):` + docstring). Concatenate
    them to get a solution that actually defines the function. Used only as the
    stub-mode reference; real providers never see it.
    """
    prefix = row.get(F_COMPLETE) or ""
    body = row.get(F_SOLUTION) or ""
    ref = prefix + body
    # safety net: if the concatenation somehow lacks the def, fall back to body
    if f"def {row.get(F_ENTRY, '')}" not in ref and body:
        ref = body
    return ref


def label_decomposable(row: dict) -> bool:
    """HEURISTIC placeholder. A task is guessed 'decomposable' when it spans
    several libraries / clear sub-steps. REVIEW AND CORRECT BY HAND before the
    real freeze — do not trust this flag blind.
    """
    libs = row.get(F_LIBS) or []
    if isinstance(libs, str):
        try:
            libs = json.loads(libs)
        except Exception:
            libs = [libs]
    prompt = (row.get(F_PROMPT) or "")
    step_markers = prompt.count("\n- ") + prompt.lower().count("then ") + prompt.count(". ")
    return len(libs) >= 3 or step_markers >= 6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-per-stratum", type=int, default=15,
                    help="tasks to keep per decomposability stratum")
    ap.add_argument("--testcase-class", default="TestCases",
                    help="unittest class name inside each task's `test` field")
    ap.add_argument("--out", default=FROZEN_PATH)
    args = ap.parse_args()

    try:
        from datasets import load_dataset
    except ImportError:
        sys.exit("Install datasets first:  pip install datasets")

    print(f"Loading {HF_DATASET} [{HF_SPLIT}] ...")
    ds = load_dataset(HF_DATASET, split=HF_SPLIT)

    strata = {True: [], False: []}
    for row in ds:
        dec = label_decomposable(row)
        if len(strata[dec]) >= args.n_per_stratum:
            if all(len(v) >= args.n_per_stratum for v in strata.values()):
                break
            continue
        strata[dec].append({
            "id": row[F_ID],
            "prompt": row[F_PROMPT],
            "reference": build_reference(row),
            "entry_point": row[F_ENTRY],
            "decomposable": dec,
            "test_code": wrap_unittest_test(row[F_TEST], args.testcase_class),
        })

    frozen = strata[True] + strata[False]
    with open(args.out, "w") as f:
        json.dump(frozen, f, indent=1)
    print(f"Wrote {len(frozen)} tasks "
          f"({len(strata[True])} decomposable, {len(strata[False])} monolithic) "
          f"-> {args.out}")
    print("Now HAND-REVIEW the decomposable flags, then commit the file.")


if __name__ == "__main__":
    main()
