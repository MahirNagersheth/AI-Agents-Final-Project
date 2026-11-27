# Shared accuracy sweep: review gates and task shards

SAIL seed fix 73342cb is merged into main. SAIL trial seeds are local replicate
identifiers, not provider-side random seeds. Native Windows is unsupported:
use WSL2/Linux or macOS, with Docker available to that environment.

## Before spending on the sweep

1. Obtain Mahika's real pilot JSONL and matching manifest/checkpoint. As of
   November 26 the GitHub repository, releases and Actions artifacts contain no
   pilot outputs. The existing local JSONL is a stub run. Do not infer paid
   results from it or from a chat summary. Share selected artifacts privately;
   never upload environment files as evidence.
2. Review tasks/research_draft.json and tasks/ANNOTATION.md together. These are
   assisted labels, not either teammate's independent sign-off. Original pilot
   labels are retained; aggregate pilot results are already known. New-task
   labels were assigned without reviewing new-task model outcomes.
3. Validate all chosen reference solutions and negative controls with the pinned
   science image. Freeze the full manifest only after annotation review. Never
   remove tasks because a favored model condition performs poorly.
4. Verify one model checkpoint/tokenizer and serving configuration. The 31B
   calibration config is provisional, not a verified Sail checkpoint mapping.
   Do not fabricate MODEL_REVISION or SERVING_ID merely to make strings agree.
5. Both laptops need identical source, full task list/order, budget, grid,
   sampling settings, concurrency, and evaluator identity. Distribute ONE built
   Linux image artifact to both laptops (docker save/load or a private registry),
   rather than assuming separate builds or ARM/x86 images have the same digest.
   Validate on both. Native stub Python versions are also part of smoke identity.

## Run different task assignments with the same full manifest

Example commands after the preceding gates pass (paid):

```sh
# Mahika, own Sail account only:
SAIL_ACCOUNT_ORDER=MAHIKA python3 scripts/run_sweep.py --provider sail --benchmark-manifest tasks/research_frozen.json --shard-count 2 --shard-index 0 --results results/mahika-sweep.jsonl
# Mahir, own Sail account only:
SAIL_ACCOUNT_ORDER=MAHIR python3 scripts/run_sweep.py --provider sail --benchmark-manifest tasks/research_frozen.json --shard-count 2 --shard-index 1 --results results/mahir-sweep.jsonl
```

First run each command with `--prepare-only`: it verifies local declarations
and evaluator identity and writes an empty result/checkpoint plus the full
manifest without making model calls. Compare the printed experiment IDs;
proceed without that flag only if they match.

MODEL_ID and verified owner-specific declarations must already be set. Every
condition/N/trial for a task belongs to one shard; assignment is task list index
modulo shard count. Do not edit each laptop's manifest to remove the other tasks.
Shard index is excluded from experiment identity, but the full task set and grid
are included. Changing the grid is a new schema-3 study. Old checkpoints/results
remain usable with their original source; they are never relabeled or migrated
silently. There is no cross-machine locking: stick to distinct assignments and
result paths. Account handoff is optional; limiting each laptop to its own
account makes usage easier to attribute.

Copy each JSONL and its `.manifest.json` sidecar for analysis. Keep each SQLite
checkpoint with its original owner for resume. Sidecars contain task/tests and
config, not credentials. Rerun the same shard command to resume. Saved calls are
reused, but uncertain server outcomes still require explicit recovery and may
have been billed; crash recovery is not a zero-cost guarantee.

## Validate and combine

```sh
python3 scripts/merge_results.py results/mahika-sweep.jsonl results/mahir-sweep.jsonl --output results/combined.jsonl
python3 -m eval.metrics results/combined.jsonl
python3 analysis/plots.py results/combined.jsonl --out-dir results/combined-plots
```

The merger rejects mismatched manifests, wrong row identities/metadata,
duplicate cells (even identical ones), out-of-grid rows and missing cells. It
refuses to overwrite output. An explicit --allow-partial is for exploratory
analysis only; the `.merge.json` audit records missing cells and completeness.
Merged exports are analysis artifacts, not resumable checkpoints. The harness
rejects attempts to run them; resume original shards instead. No compatibility
checks are bypassed by rewriting experiment IDs.

## Modal feasibility before model freeze

configs/modal31_calibration.json records a public 31B checkpoint and a digest
resolved from the official vLLM gemma4 image. scripts/calibrate_modal.py defaults
to displaying config; --execute is paid and requires Modal credentials. It runs
one A100-80GB, no retries, bounded startup and function execution, one warm-up
and one four-request short-prompt batch, then stops the ephemeral app. This
checks engine feasibility only, not HTTP auth or long-context performance.
During this session a separate watchdog also stops the app after completion or
timeout. Always verify app shutdown. Prices/elapsed time give estimates, not
verified invoice totals; do not treat all credits as interchangeable dollars.

Short feasibility success does not establish a warmed latency cohort. Verify
real prompt lengths, fixed concurrency/GPU, server auth, model alias, and
matching account configuration before a smaller preselected latency study.
