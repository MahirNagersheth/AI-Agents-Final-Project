"""The experiment runner. Runs (task x condition x n x seed) cells, logs one
JSONL line each, and SKIPS any cell already logged so a crash costs nothing.
"""
from __future__ import annotations

import json
import os

from core.types import Task, Result
from core import config
from agents import REGISTRY, CURVE
from eval.failure_tags import tag_failure


def _load_done(results_path: str) -> set:
    done = set()
    if os.path.exists(results_path):
        with open(results_path) as f:
            for line in f:
                try:
                    d = json.loads(line)
                    done.add((d["task_id"], d["condition"], d["n"], d["seed"]))
                except Exception:
                    continue
    return done


def _append(results_path: str, result: Result):
    if not result.passed:
        result.failure_tags = tag_failure(result)
    with open(results_path, "a") as f:
        f.write(result.to_json() + "\n")


def run(tasks: list[Task], conditions: list[str], n_values: list[int],
        seeds: list[int], *, provider: str | None = None,
        results_path: str = "results/runs.jsonl", budget_tokens: int | None = None,
        verbose: bool = True) -> str:
    os.makedirs(os.path.dirname(results_path) or ".", exist_ok=True)
    budget = budget_tokens or config.FROZEN["budget_tokens"]
    done = _load_done(results_path)

    for task in tasks:
        for cond in conditions:
            for seed in seeds:
                # whole-curve shortcut (ensemble): one pass covers all n_values
                if cond in CURVE:
                    missing = [n for n in n_values if (task.id, cond, n, seed) not in done]
                    if not missing:
                        continue
                    for res in CURVE[cond](task, n_values=n_values, budget_tokens=budget,
                                           seed=seed, provider=provider):
                        if (task.id, cond, res.n, seed) in done:
                            continue
                        _append(results_path, res)
                        if verbose:
                            print(f"  {task.id:10s} {cond:14s} n={res.n:<2} seed={seed} "
                                  f"pass={res.passed} tok={res.total_output_tokens}")
                    continue

                for n in n_values:
                    if cond == "single" and n != 1:
                        continue  # single agent has no n
                    if (task.id, cond, n, seed) in done:
                        continue
                    res = REGISTRY[cond](task, budget_tokens=budget, n=n, seed=seed,
                                         provider=provider)
                    _append(results_path, res)
                    if verbose:
                        print(f"  {task.id:10s} {cond:14s} n={n:<2} seed={seed} "
                              f"pass={res.passed} tok={res.total_output_tokens} "
                              f"coord={res.coordination_tokens}")
    return results_path
