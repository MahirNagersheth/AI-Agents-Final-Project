"""Train a draft selector on Phase 1 revisions, holding out whole tasks."""

import ast
import hashlib
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from contextlib import closing
from functools import lru_cache
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
sys.path.insert(0, str(ROOT))

from agents.base import extract_code, vote_details


def read_rows(path):
    with path.open(encoding="utf-8") as source:
        for line in source:
            if line.strip():
                yield json.loads(line)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def open_readonly(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)


def load_labels():
    """Match verdicts by task and exact code. Apply the evaluator corrections."""
    labels = {}
    conflicts = set()
    valid_statuses = {"passed", "syntax_error", "test_failure"}

    def record(key, passed):
        if key in labels and labels[key] != passed:
            conflicts.add(key)
        labels[key] = passed

    audit = ROOT / "analysis/process_error_audit/replays.jsonl"
    corrections = {tuple(row["cell"]): row for row in read_rows(audit)}

    for row in read_rows(RESULTS / "sweep-combined.jsonl"):
        task = row["task_id"]
        key = (task, digest(row["code"]))
        cell = (task, row["condition"], row["n"], row["seed"])
        verdict = row["evaluation"]

        if cell in corrections:
            correction = corrections[cell]
            if correction["code_sha256"] != key[1]:
                raise ValueError(f"Replay code hash mismatch for {cell}")
            verdict = correction["result"]

        if verdict["status"] in valid_statuses:
            record(key, bool(verdict["passed"]))

    cache = RESULTS / "draft-audit-cache.sqlite3"
    cache_rows = 0
    if cache.exists():
        manifest = RESULTS / "sweep-combined.jsonl.manifest.json"
        namespace = digest(manifest.read_text(encoding="utf-8"))
        with closing(open_readonly(cache)) as db:
            query = "SELECT task, hash, status, passed FROM scores WHERE manifest = ?"
            for task, code_hash, status, passed in db.execute(query, (namespace,)):
                if status in valid_statuses:
                    record((task, code_hash), bool(passed))
                    cache_rows += 1

    for key in conflicts:
        del labels[key]

    print("Audit cache present:", cache.exists())
    print("Matching usable audit-cache verdicts:", cache_rows)
    print("Conflicting task/code verdicts excluded:", len(conflicts))
    return labels


def recover_pairs(labels):
    """Recover consecutive versions written by the same agent in the same run."""
    pairs = defaultdict(dict)
    coverage = Counter()

    for owner in ("mahika", "mahir"):
        shard = RESULTS / f"sweep-{owner}.jsonl"
        checkpoint = Path(str(shard) + ".sqlite3")
        if not checkpoint.exists():
            print("Checkpoint unavailable:", checkpoint.name)
            continue

        print("Reading:", checkpoint.name)
        with closing(open_readonly(checkpoint)) as db:
            for row in read_rows(shard):
                if row["condition"] != "coordinated":
                    continue

                task = row["task_id"]
                drafts = {}
                for call_id in row["call_ids"]:
                    saved = db.execute(
                        "SELECT request, response FROM calls WHERE experiment=? AND id=?",
                        (row["experiment_id"], call_id),
                    ).fetchone()
                    if saved is None:
                        raise ValueError(f"Missing checkpoint call {call_id}")

                    request, response = map(json.loads, saved)
                    position = divmod(request["seed"] - 1000 * row["seed"], 100)
                    if position in drafts:
                        raise ValueError(f"Duplicate draft position for {task}: {position}")
                    drafts[position] = extract_code(response["text"])

                final_drafts = [drafts[2, agent] for agent in range(row["n"])]
                if vote_details(final_drafts)["code"] != row["code"]:
                    raise ValueError(f"Could not reproduce final vote for {task}")

                for stage in (1, 2):
                    for agent in range(row["n"]):
                        old = drafts[stage - 1, agent]
                        new = drafts[stage, agent]
                        old_key = (task, digest(old))
                        new_key = (task, digest(new))
                        coverage["observed_transitions"] += 1
                        if old_key in labels and new_key in labels:
                            coverage["transitions_with_both_verdicts"] += 1
                            pairs[task][old, new] = (labels[old_key], labels[new_key])

    return pairs, coverage


@lru_cache(maxsize=None)
def features(code):
    """Use only properties available before hidden tests are run."""
    try:
        ast.parse(code)
        parses = 1
    except (SyntaxError, ValueError):
        parses = 0
    return np.array([parses, np.log1p(len(code)), np.log1p(len(code.splitlines()))])


def evaluate(pairs, on_prediction=None):
    totals = Counter()
    trained_folds = 0

    for held_out in sorted(pairs):
        x_train, y_train = [], []
        for task, examples in pairs.items():
            if task == held_out:
                continue
            for (old, new), (old_pass, new_pass) in examples.items():
                if old_pass == new_pass:
                    continue
                difference = features(new) - features(old)
                # Include both orders so position alone cannot predict the winner.
                x_train.extend([difference, -difference])
                y_train.extend([int(new_pass), int(old_pass)])

        selector = None
        if y_train:
            selector = make_pipeline(
                StandardScaler(with_mean=False),
                LogisticRegression(fit_intercept=False, random_state=0),
            )
            selector.fit(x_train, y_train)
            trained_folds += 1

        for (old, new), (old_pass, new_pass) in pairs[held_out].items():
            totals["unique_ordered_pairs"] += 1
            totals["keep_old_passes"] += int(old_pass)
            totals["take_new_passes"] += int(new_pass)
            totals["either_version_passes"] += int(old_pass or new_pass)
            totals["revision_broke_solution"] += int(old_pass and not new_pass)
            totals["revision_repaired_solution"] += int(new_pass and not old_pass)

            if selector is not None:
                difference = features(new) - features(old)
                choose_new = selector.decision_function([difference])[0] > 0
                if on_prediction:
                    on_prediction(held_out, old, new, old_pass, new_pass, choose_new)
                totals["pairs_scored_by_trained_selector"] += 1
                totals["selector_passes"] += int(new_pass if choose_new else old_pass)
                totals["keep_old_on_same_scored_pairs"] += int(old_pass)
                totals["take_new_on_same_scored_pairs"] += int(new_pass)

    return {
        "tasks_with_labeled_pairs": len(pairs),
        "trained_folds": trained_folds,
        "counts": dict(totals),
    }


if __name__ == "__main__":
    pairs, coverage = recover_pairs(load_labels())
    print(json.dumps({"coverage": dict(coverage), **evaluate(pairs)}, indent=2))
