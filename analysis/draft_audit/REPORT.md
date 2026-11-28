# Phase 1 functional audit of coordinated drafts

November 28, 2026 · Mahir and Mahika’s SAIL shards.

All 450 coordinated cells were recovered from the two saved checkpoints, and every final vote was reproduced. The frozen AMD64 Docker image and published tests scored the original drafts with a 30-second limit. The replay cache contains 5,764 distinct task-and-exact-code verdicts, including normalized selections scored when needed. It recorded 1,161 passes, 3,754 syntax errors, and 849 test failures, with zero timeouts. Repeated occurrences contribute separately to transition counts. The audit required zero new model calls.

| Before revision | After revision | Agent-level transitions |
|---|---|---:|
| Fail | Fail | 4,783 |
| Fail | Pass | 7 |
| Pass | Fail | 205 |
| Pass | Pass | 585 |

Of 790 revisions that started with a passing draft, 205 (26.0%) ended with a failing answer. Of 4,790 that started with a failing draft, 7 (0.15%) ended with a pass. The final vote selected a failing answer while a passing final candidate was available in two cells. This diagnostic uses hidden tests after the run. The inference-time voting rule does not have access to those tests.

The counts describe this coordination policy and the Phase 1 budget. Transitions share tasks, agents and rounds. They are descriptive counts, and the phase lacked a matched no-peer control needed to attribute the changes to peer access.

The [summary](summary.json) contains the transition counts. [Provenance](provenance.json) records input hashes and evaluator identity. Reproduce with `python analysis/score_saved_drafts.py` after providing both original shard exports and SQLite checkpoints under `results/` and loading the pinned image. The script caches verdicts locally. Aggregate artifacts are sufficient for the review in this change.
