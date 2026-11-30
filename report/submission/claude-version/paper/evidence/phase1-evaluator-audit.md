# Audit of 132 SAIL process errors

The original accuracy report materially understated accuracy. Replaying the
132 saved process-error cells in the unchanged frozen Docker image produces
85 passes, 22 syntax errors and 25 test failures, with no remaining process
errors, timeouts or output-limit failures. The rescored full-study overlay
raises single-agent accuracy from 40.0% to 50.0%. The central result survives:
no observed coordinated accuracy crossover against either baseline.

## Evidence and mechanism

All 132 original process errors belong to Mahir's shard. They form exactly one
contiguous block, zero-based execution positions 225–356. Last model-call
completions for those cells span 2026-11-27 18:40:01 to 19:09:53 America/New_York.
These are model-call timestamps, not evaluator timestamps. Original evaluation
durations are only 0.262–0.388 seconds. Affected tasks: 0 (33 cells), 2 (33),
4 (33), 6 (27), and 193 (6). That differs from the four uncertain SAIL API calls:
this audit concerns evaluation after generated responses were already saved.

The frozen evaluator recognizes Docker exit codes 125/126/127 as infrastructure
failure, but not exit code 1. A controlled probe using a nonexistent Docker
socket exits 1 and prints a daemon-connect error without a result marker. The
current evaluator would classify that as `process_error` and score it false.
The probe executed no candidate. Docker was unavailable at the start of this
audit and was restarted through Docker Desktop before any replay.

This confirms an evaluator classification defect and strongly supports a Docker
availability interruption as the explanation for the original contiguous block.
It does NOT prove the exact historical daemon error: the original evaluator
retained neither return codes nor stderr for these rows. Replays demonstrate
that 85 saved solutions pass now; the original failure cause cannot be recovered
with certainty. Do not present it as 132 demonstrated model mistakes.

## Replay protocol

Every affected cell was replayed exactly once after Docker was available,
sequentially, using the original saved candidate code and tests embedded in the
original experiment manifest. Original image digest, driver, 30-second timeout,
nonroot identity, network isolation, read-only root, CPU/memory/process limits
and output limit were retained. No model calls were made, no tests were patched,
and no extra execution privileges were given to candidates. Captured output is
bounded. Cell keys, candidate hashes, image ID, return codes, elapsed times and
result records are in `replays.jsonl`. Source and replay hashes are in summary.json.

The 858 other cells were not replayed. This is a diagnostic rescoring overlay,
not new model sampling or an independently repeated full study. Randomized
candidate/test behavior could differ on re-execution. Original JSONLs, manifests,
SQLite checkpoints and summaries are unchanged; do not resume the experiment
from a rescored analysis artifact.

## Rescored accuracy (90 observations per setting)

| Setting | Original | Replay-overlay accuracy |
|---|---:|---:|
| Single | 40.0% | 50.0% |
| Ensemble N=1 | 40.0% | 48.9% |
| Ensemble N=2 | 40.0% | 50.0% |
| Ensemble N=4 | 40.0% | 50.0% |
| Ensemble N=8 | 40.0% | 50.0% |
| Ensemble N=16 | 27.8% | 37.8% |
| Coordinated N=1 | 35.6% | 46.7% |
| Coordinated N=2 | 37.8% | 48.9% |
| Coordinated N=4 | 24.4% | 34.4% |
| Coordinated N=8 | 2.2% | 5.6% |
| Coordinated N=16 | 0.0% | 0.0% |

The overlay adds 85 passes: overall 295 becomes 380 out of 990. Overall success
across heterogeneous settings is bookkeeping, not the headline baseline metric.
Token usage and model-generated outputs are unchanged. Do not use the earlier
40% single baseline in the final report without this audit disclosure.

Paired effects versus single, in percentage points, with 95% task-cluster
percentile bootstrap intervals (2,000 resamples):

| N | Effect | CI |
|---:|---:|---:|
| 1 | -3.3 | [-13.3, +4.4] |
| 2 | -1.1 | [-7.8, +5.6] |
| 4 | -15.6 | [-27.8, -5.6] |
| 8 | -44.4 | [-62.2, -28.9] |
| 16 | -50.0 | [-68.9, -33.3] |

Intervals versus matching ensembles also exclude zero negatively at N=4/8/16
and include zero at N=1/2. All intervals are pointwise/exploratory, not adjusted
for multiple testing. Exact effects, strata and intervals are in summary.json.

Task 6 still fails all cells after replay. Excluding it gives a 29-task, 957-cell
sensitivity overlay: single 51.7%; coordinated 48.3%, 50.6%, 35.6%, 5.7%, 0.0%.
There is still no observed crossover. The known fixture defect remains disclosed.
This audit does not re-evaluate or alter the separate Modal latency cohort.

## Reporting and follow-up

Use this explicitly audited overlay alongside the immutable original study in
the final accuracy report. Replace figures based only on original scores before
submission, and link the replay evidence. Have Mahika review the correction and
its provenance. No new paid sweep is needed to recover these saved solutions.

Before any future experiment, fix the evaluator to fail closed on Docker CLI
infrastructure errors and retain bounded exit/stderr diagnostics. Do not classify
all exit-code-1 outcomes as infrastructure: candidate failures also need distinct
handling. Add a regression for the disconnected-daemon case. That implementation
fix is not part of this audit; the frozen evaluator source remains untouched.

Reproduce replays (requires the frozen local image):
`python analysis/audit_process_errors.py`

Recompute audited comparisons:
`python analysis/summarize_process_error_audit.py`

The replay script resumes existing audit records by cell key. Start a separate
copy of the audit directory for an independent repeat; do not mix runs silently.
