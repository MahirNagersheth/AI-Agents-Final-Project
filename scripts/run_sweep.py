"""Full N-sweep. Reads frozen config, skips cells already in results/runs.jsonl.

    PROVIDER=sail python scripts/run_sweep.py          # bulk accuracy on SAIL
    PROVIDER=modal python scripts/run_sweep.py          # latency runs on Modal

Run accuracy conditions on SAIL (cheap), then re-run latency-critical conditions
on Modal under controlled concurrency for the latency numbers.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import config  # noqa: E402
from tasks.loader import load_sample_tasks  # noqa: E402
from eval.harness import run  # noqa: E402
from eval.metrics import load_results, aggregate, summary_table, break_even_n  # noqa: E402

PROVIDER = config.FROZEN["default_provider"]
RESULTS = os.environ.get("RESULTS_PATH", "results/runs.jsonl")


def main():
    # TODO: swap load_sample_tasks() for load_bigcodebench_subset(FROZEN_IDS)
    tasks = load_sample_tasks()
    conditions = config.PRIMARY_CONDITIONS
    n_values = config.FROZEN["n_values"]
    seeds = config.FROZEN["seeds"]

    print(f"Sweep: provider={PROVIDER}, {len(tasks)} tasks, n={n_values}, seeds={seeds}")
    run(tasks, conditions, n_values, seeds, provider=PROVIDER, results_path=RESULTS)

    agg = aggregate(load_results(RESULTS))
    print("\n" + summary_table(agg))
    print(f"\nBreak-even N (coordinated > ensemble): {break_even_n(agg)}")
    print("Now run: python analysis/plots.py results/runs.jsonl")


if __name__ == "__main__":
    main()
