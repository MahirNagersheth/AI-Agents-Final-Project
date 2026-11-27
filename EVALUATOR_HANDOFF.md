# Frozen cohort and shared AMD64 evaluator — November 27, 2026

The approved cohort is now `tasks/research_frozen.json`: all 30 draft tasks,
unchanged order, labels, reasons and published tests. Task 6 stays in the primary
analysis. Report a separate sensitivity analysis excluding it and disclose the
post-pilot fixture diagnosis. Historical draft/ARM64 artifacts are retained but
are superseded for this sweep by the files below.

## Pull from GHCR, or download the single build; do not rebuild

The shared private registry instructions are in [CONTAINER_REGISTRY.md](CONTAINER_REGISTRY.md).
GHCR uses the same frozen digest and image; it is an alternative distribution
route, not a new evaluator. The release download below remains available.

Download both assets from the private [AMD64 evaluator release](https://github.com/MahirNagersheth/AI-Agents-Final-Project/releases/tag/evaluator-science-amd64-v1).
The image was built once with `--platform linux/amd64 --provenance=false` from
`eval/docker-science/Dockerfile`, then exported with `docker save`.

On WSL, from the download directory:

```sh
sha256sum -c evaluator-science-amd64.tar.sha256
docker load -i evaluator-science-amd64.tar
docker image inspect finql-evaluator:science-amd64-v1 --format '{{.Id}} {{.Os}}/{{.Architecture}}'
```

Expected image ID: `sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9`

Expected platform: `linux/amd64` (native on x86 WSL; emulated on Apple Silicon).

Archive SHA256: `23b770995f3dc6c8fa1d94faddb6112cdcd55d411ab3e794c00b37820fa38081`

Frozen task-file SHA256: `98dcea910165f3953566916ea74a1e0a3bdfc67cdd30a82d6cefa8e08780c92b`

Different Docker storage backends can expose different image IDs for identical
archives. If the ID differs, stop and resolve that compatibility issue; do not
rewrite experiment manifests or bypass comparison. Identical image bytes do not
make native and emulated execution equally fast. Validate on both machines.

## Validate locally without model calls

From the repository root after pulling main:

```sh
export EVAL_IMAGE=finql-evaluator:science-amd64-v1
export EVAL_BACKEND=docker
python3 scripts/validate_evaluator.py --manifest tasks/research_frozen.json --output results/evaluator-mahika-amd64.json
```

Require all 30 references to pass, all 30 negative controls to fail with
`test_failure`, and all isolation/timeout checks to pass. Share the named report.
Both the validator reference allowance and the sweep timeout are 30 seconds.
Mahir approved this shared change after tasks 0 and 99 timed out at 10 seconds
on the Mac. All 30 references pass at 30 seconds (slowest: 25.54 s). See
validation/evaluator-amd64-mahir.json and evaluator-amd64-timeout10.json.
Do not silently change one teammate's timeout.

## Exact shared settings

`configs/sweep_frozen.json` is the frozen handoff specification. It is not loaded
automatically by the CLI. Use the explicit exports and arguments below.

```text
MODEL_ID=google/gemma-4-31B-it
MODEL_REVISION=sail-unreported-revision-study-v1
SERVING_ID=sail-hosted-unreported-study-v1
budget=6000
conditions=single,ensemble,coordinated
seeds=1,2,3
N=1,2,4,8,16
temperature=0.7
concurrency=4
exec_timeout_s=30
```

Single uses only N=1: 990 cells total, 495 per shard. These SAIL identity strings
are study placeholders, not verified provider weight/serving revisions. The
pilot retains its original schema and declarations. Modal remains a separate
latency cohort with its own weights and serving identity.

## Mahika: prepare shard 0

Keep credentials in the existing local environment. Her READY declaration must
reflect her own account validation; it is not set by this handoff.

```sh
export MODEL_ID=google/gemma-4-31B-it
export MAHIKA_SAIL_MODEL_ID="$MODEL_ID"
export MAHIKA_SAIL_MODEL_REVISION=sail-unreported-revision-study-v1
export MAHIKA_SAIL_SERVING_ID=sail-hosted-unreported-study-v1
export SAIL_ACCOUNT_ORDER=MAHIKA
export EVAL_BACKEND=docker
export EVAL_IMAGE=finql-evaluator:science-amd64-v1
export MAX_CONCURRENCY=4
python3 scripts/run_sweep.py --provider sail --benchmark-manifest tasks/research_frozen.json --budget 6000 --conditions single ensemble coordinated --n 1 2 4 8 16 --seeds 1 2 3 --concurrency 4 --shard-count 2 --shard-index 0 --results results/sweep-mahika.jsonl --prepare-only
```

Mahir uses the same values with `MAHIR_SAIL_*`, `SAIL_ACCOUNT_ORDER=MAHIR`, shard
index 1 and `results/sweep-mahir.jsonl`. Both retain the full task manifest.

Mahir's prepared experiment ID:
`29569b23ea53a9a9e0eedd54701179b02b5af13ddfa86f940186f6d02fc97d7f`

Only remove `--prepare-only` after Mahika's evaluator report passes and her
printed experiment ID matches exactly. Existing readiness checks also apply.
Mahir's preparation used temporary declarations after authenticated SAIL catalog
access confirmed the exact model; it did not test inference health or balances,
did not change `.env`, and made no generation calls.

Upload each named JSONL and its `.manifest.json` sidecar. Keep SQLite locally
for resume. Merge with `scripts/merge_results.py`; never concatenate incompatible
runs or replace IDs to force a merge.

## Pilot provenance

The uploaded pilot checkpoint's manifest hash, all 70 cells and 290 completed
calls match its JSONL. Its actual grid used N=1,2,4 and trials 1,2; the larger
embedded config defaults were not the actual schema-2 grid. This establishes
recorded run provenance, not a verified SAIL model revision.
