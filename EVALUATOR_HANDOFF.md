# Shared evaluator and sweep candidate

Download both assets from the private repository's [evaluator prerelease](https://github.com/MahirNagersheth/AI-Agents-Final-Project/releases/tag/evaluator-science-arm64-v1).
Do not rebuild. The archive contains the existing validated image, tagged
`finql-evaluator:science-arm64-v1`. No model credentials are part of this image.

On WSL/Linux, from the download directory:

```sh
sha256sum -c evaluator-science-arm64.tar.sha256
docker load -i evaluator-science-arm64.tar
docker image inspect finql-evaluator:science-arm64-v1 --format '{{.Id}} {{.Os}}/{{.Architecture}}'
```

Expected archive SHA256:
`7b1c703562b40a48cc6a9905ec89e41b483e1a42369508244899a42836f49855`

Expected Docker image ID on Mahir's containerd image store:
`sha256:e29266a09789b8e274b2e0dc49d98f00d2d7f7dc1c6331e56c6e4ec504136987`

Platform: **linux/arm64**. WSL on x86 needs working ARM64 emulation. A classic
Docker image store may expose a config digest instead of the OCI index digest,
even for the same archive. Do not rewrite IDs or bypass the manifest mismatch;
resolve image-store/platform compatibility before freezing. If this image cannot
run reliably on both machines, choose one AMD64 artifact and revalidate both.
Emulation may affect execution timeouts; image equality alone does not prove
identical evaluator behavior on different hosts.

Run the no-model-call evaluator checks from the repository:

```sh
EVAL_IMAGE=finql-evaluator:science-arm64-v1 python3 scripts/validate_evaluator.py --manifest tasks/research_draft.json --output results/evaluator-mahika.json
```

All references, negative controls, isolation checks and timeout checks must pass.
This validator allows references 30 seconds; the sweep timeout is 10 seconds.
Review per-reference durations and verify the actual sweep timeout is suitable
on both hosts before freezing. Report any slow or failing cases instead of
silently increasing only one machine's timeout.

## Agreed direction; final freeze pending

Keep all 30 tasks including task 6 in the primary analysis with published tests.
Report a separate sensitivity analysis excluding task 6, and disclose its fixture
issue was diagnosed after the pilot. The label draft is `tasks/research_draft.json`;
Mahika's label approval is still pending. No `research_frozen.json` is created yet.

`configs/sweep_candidate.json` records the proposed study settings. It is a
handoff specification, not an automatically loaded run configuration:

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
exec_timeout_s=10
```

Single uses N=1 only: 990 cells across 30 tasks. These new SAIL identity strings
explicitly describe unreported provider revisions; they do not attest to fixed
weights or identical serving across accounts or time. Preserve the pilot's
original placeholder strings and schema-2 identity. Never relabel old results.
Modal has a separate cohort, pinned weights and its own serving identity.

The account loader needs `MAHIR_SAIL_MODEL_ID`, `MAHIR_SAIL_MODEL_REVISION`,
`MAHIR_SAIL_SERVING_ID` on Mahir's side and the corresponding `MAHIKA_SAIL_*`
variables on Mahika's side, plus global `MODEL_ID`. Set them to the above values.
Do not set READY merely because these fields are present; verify the account's
actual route/model first. Keep each runner limited to its own account order.

After PR #4 merges, labels are approved, and one full manifest is frozen, use
SWEEP_RUNBOOK.md's shard commands with `--prepare-only`. Compare the complete
experiment IDs before generation. Upload named result JSONLs and their
`.manifest.json` sidecars; keep SQLite locally for resume. Use the strict merge
script for analysis. This handoff has not started a sweep or deployed a GPU.

## Pilot provenance now available

Main commit 86f3bbd supplied `results/sail-pilot.jsonl.sqlite3`. Read-only checks
confirmed its manifest hash, exact equality of all 70 cells to the uploaded
JSONL, and completed records for all referenced calls (290 total, Mahika).
Its actual grid used N=1,2,4 and trials 1,2. The embedded config defaults list a
larger grid, so actual cells remain the authority for what ran in schema 2.
The record establishes run provenance, not a verified SAIL model revision.
