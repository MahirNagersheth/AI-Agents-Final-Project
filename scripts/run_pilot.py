"""Pilot run: small grid to measure cost per cell before the full sweep.

    python scripts/run_pilot.py                 # stub provider (no credits)
    PROVIDER=sail python scripts/run_pilot.py    # real run on SAIL
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import config  # noqa: E402
from tasks.loader import load_sample_tasks  # noqa: E402
from eval.harness import run  # noqa: E402
from eval.metrics import load_results, aggregate, summary_table, break_even_n  # noqa: E402

PROVIDER = config.FROZEN["default_provider"]
RESULTS = os.environ.get("RESULTS_PATH", "results/pilot.jsonl")


def main():
    tasks = load_sample_tasks()                 # 3 sample tasks ship with the repo
    conditions = config.PRIMARY_CONDITIONS
    n_values = [1, 2, 4]                         # small for the pilot
    seeds = [1, 2]

    print(f"Pilot: provider={PROVIDER}, {len(tasks)} tasks, "
          f"conditions={conditions}, n={n_values}, seeds={seeds}\n")
    run(tasks, conditions, n_values, seeds, provider=PROVIDER, results_path=RESULTS)

    rows = load_results(RESULTS)
    agg = aggregate(rows)
    print("\n" + summary_table(agg))
    total_tok = sum(r["total_output_tokens"] for r in rows)
    print(f"\nTotal output tokens this pilot: {total_tok}")
    print(f"Cells run: {len(rows)}  ->  avg {total_tok/max(1,len(rows)):.0f} tok/cell")
    print(f"Break-even N (coordinated > ensemble): {break_even_n(agg)}")
    print("\nUse avg tok/cell to size the full sweep against your credits.")


if __name__ == "__main__":
    main()
