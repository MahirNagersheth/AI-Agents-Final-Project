# Plan validation — November 16, 2026

Reviewed local commit `190cc24` and the working plan against the implementation.
Verdict: the research question and independent-ensemble control are appropriate;
the current implementation supports pipeline development, not valid research
measurements yet. PLAN.md now incorporates the corrections below. No experiment
code was changed by this review, and no external papers or course deadlines were
independently validated.

| Priority | Finding and evidence | Required resolution |
|---|---|---|
| Blocking | `agents/single.py` caps its call at 1,536 while B defaults to 6,000. `ensemble.solve_curve` reuses B/N_max samples and reports allocated tokens instead of measured usage. | Equal ceiling per condition and N; actual per-call accounting; separate primary N runs. |
| Blocking | Ensemble, coordinated, and worker calls use ordinary sequential loops. Ensemble/worker latency uses max; coordinated sums all initial latencies plus later round maxima. | Implement controlled concurrency and measure actual elapsed time. |
| Blocking | `eval/harness.py` resumes by task/condition/N/seed only; scripts reuse result paths across providers. | Manifest identity must distinguish provider, model, budget, dataset, strategies, and execution settings. |
| Blocking | BigCodeBench loader raises NotImplementedError. Three simple tasks cannot support the proposed study. | Frozen representative benchmark subset and a five-task research pilot. |
| Blocking | No Modal serving deployment exists. Router uses a deployment token secret as an endpoint bearer key without an endpoint authentication contract. | Implement and verify serving/authentication before latency runs. |
| Blocking | `eval/executor.py` executes generated code locally. `-I` does not prevent filesystem, network, or inherited-environment access. | Container/Modal isolation and bounded resources before real generated-code evaluation. |
| High | `FROZEN` is mutable defaults; model may be `stub-model`. A provider-independent string does not establish identical weights or serving settings. | Verify provider mappings and freeze a versioned manifest. |
| High | Entire revision outputs count as coordination; peer input usage is not recorded. `n=1` manager-worker still invokes a worker and makes three calls. | Define meaningful overhead fields; validate allowed N and count all calls against B. |
| High | Coordinated revisions receive peer drafts but not explicitly their own prior draft. Manager workers all receive the same task and plan. | Specify own-state retention; define distinct subtasks if claiming task decomposition. |
| High | Majority vote compares code strings with only trailing whitespace normalization; ties usually pick the earliest candidate. | Freeze selection/tie policy; distinguish selected-answer accuracy from oracle pass@N. |
| High | Result serialization drops code; no saved transcripts, provider, decomposability, input usage, or costs. | Persist artifacts and provenance needed for audit, H2, and cost estimation. |
| High | `break_even_n` checks accuracy against ensemble at matching N only; single exists only at N=1. No latency crossover, paired uncertainty, or strata. | Analyze both baselines correctly, stratify, and estimate task-level uncertainty. |
| High | Stub hints are inserted into Task.prompt. Loader defaults depend on global provider, while harness accepts a provider override. | Reject reference-bearing prompts on real routes; keep reference data outside real prompts. |
| Medium | Failure tags are heuristics; revision accounting can label substantial correct solution work as excessive chatter. | Treat tags as provisional and validate against transcripts; do not claim full MAST coverage. |
| Medium | README says keys are never committed, but `.env` and `.env.example` are tracked by explicit owner choice. Results are described as ignored but `.gitignore` has no results rule. | Reconcile documentation and output tracking before sharing artifacts. Do not silently change the owner's credential policy. |
| Medium | Plan promised deterministic reruns and ~4x savings without a valid fixed-budget derivation. | Record seeds without guarantees; measure real cost and avoid double-counting reused samples. |

## Evidence and limits

The preceding repository review executed 60 temporary stub cells: three tasks,
four conditions, N=1/2/4 (single only at N=1), and two seeds. Aggregation produced
10 groups and an identical rerun appended no rows. That validates basic wiring
and same-configuration resume only. It does not validate real provider behavior,
experimental fairness, concurrency, dollar cost, or any research hypothesis.

## Shared edit logging

AGENTS.md establishes mandatory assistant logging for both teammates. Cursor has
an always-applied rule, and CLAUDE.md points Claude Code to the same instructions.
CHANGELOG.md is the shared append-only record; scripts/log_change.py generates
timestamps and entry IDs. Entries belong in the same commit as their edits.
Other assistants must be configured to read AGENTS.md. This is instruction-based,
not an installed Git hook or CI enforcement mechanism. Preserve both entries
when concurrent edits cause a merge conflict.

## November 22 account-handoff update (branch implementation)

The checkpointed harness now isolates manifests, retains responses/code/account
provenance, resumes partial cells, and uses each ensemble N's own solve path.
The router drains exhausted accounts and switches only on explicit billing
signals. Modal uses endpoint proxy authentication. Latency reports exclude
cached/mixed/unverified timing cohorts. See ACCOUNT_HANDOFF.md for requirements
and limits. This does not close deployment, sandbox, benchmark, overall budget,
model-freeze, or statistical-analysis gates; the original table is a dated audit.

## November 22 non-training evaluation update (review branch)

Implemented exact primary-condition budget allocation, measured concurrency,
checksum-pinned BigCodeBench loading, Docker evaluation with actual unittest
execution, structured evaluation diagnostics, input/output accounting, tie and
truncation records, task-cluster bootstrap comparisons against both baselines,
stratified accuracy plots and separate latency cohorts. The 27 offline tests
pass; a 42-cell stub grid completes and resumes without duplicate cells. The
five candidate benchmark tasks load from the verified official v0.1.1 snapshot.
These are integration tasks, not the frozen representative research split.

Docker was not running: actual container execution remains unvalidated. Model
serving, research subset/stratum review, reference-solution validation, paid
pilot/sweep and final report remain pending. Communication overhead still uses
legacy revision-output accounting and failure tags remain heuristic. See
EVALUATION.md for commands and measurement limitations. No training or paid
inference was performed.

## November 22 local validation follow-up

The earlier Docker blocker is resolved: all five pilot references pass 31 tests
in the local container, all negative controls fail, and isolation/timeout probes
pass. The five-task pilot now has a pre-outcome annotated manifest and explicit
standard-library selection limits. Thirty offline tests and a 42-cell resume
check pass. Dependency pins, local automation and report/poster outlines are
included. Communication fields no longer equate revision output with peer
communication; unsupported misalignment tags were replaced with observed
failure statuses. Model/tokenizer/serving verification, independent annotation
review, paid pilot/sweep and evidence-based research conclusions remain pending.

## November 26: SAIL readiness and parallel sweep support

The reviewed SAIL seed fix is merged into main. New regression tests verify
seed omission on direct/managed Sail requests and preservation elsewhere.
Schema-3 sharding now hashes the full task set and grid, not just each shard;
prepare-only mode permits no-inference identity checks on both laptops. The
merge utility rejects incompatible manifests, duplicate/out-of-grid rows,
metadata mismatches and missing cells (unless explicitly exploratory). Merged
exports cannot be resumed as checkpoints.

All 30 candidate references pass 173 tests in the expanded Docker image, with
30 negative controls rejected and isolation checks passing. The one initial
failure was a missing unzip binary; no benchmark tests or solutions were
modified. Draft structural labels require both teammates' review. No final
research sweep has run. Mahika's paid pilot artifacts were not in tracked
GitHub files, releases or Actions artifacts; request them before analysis.

The 31B feasibility probe passed on a single A100-80GB after resolving the
upstream image's missing python alias and inherited vllm entrypoint. Evidence
is in validation/modal31-feasibility.json; ephemeral app teardown succeeded.
No persistent endpoint or research latency cohort is validated by this check.
Forty offline tests and a separate two-shard CLI merge smoke check pass.

## November 26: uploaded pilot and fixture diagnosis

Main now includes Mahika's 70-cell SAIL pilot JSONL and summary. They cover the
complete five-task, two-replicate, seven-condition/N grid. The recomputed summary
matches; the original manifest/checkpoint is still missing. SAIL latency is
excluded from the latency analysis by design. The pilot cannot establish a
coordination advantage.

All 14 saved task 6 solutions fail the published fixture, but pass a diagnostic
variant with consistent filesystem-existence mocks and three real-filesystem
checks each. Original scores/tests remain unchanged. See TASK6_REVIEW.md and
validation/task6-diagnosis.json. Jointly record the primary/sensitivity analysis
policy before freezing the full cohort; do not silently correct or drop a task
after seeing its results.

A bounded Modal HTTP endpoint check now passes missing/wrong-key rejection,
admin-route blocking, model listing, warmup and four concurrent draft-task
prompts capped at 128 output tokens. Batch wall time was 8.97 s. This does not
validate full-budget latency or cross-provider checkpoint equivalence. The
ephemeral app is stopped with zero tasks. Evidence is saved under validation;
43 local tests pass, including three HTTP gateway contract tests.

## November 27 approved cohort and AMD64 handoff

Mahika reported label approval; Mahir requested a committed frozen copy of the
30-task draft. IDs/order/labels/reasons and dataset/test contents are unchanged.
Task 6 remains in primary with a separate exclusion sensitivity analysis and
post-pilot disclosure. `configs/sweep_frozen.json` records exact shared settings.

One AMD64 image was built, saved and published with its checksum. On Mahir's Mac
all 30 references (173 tests), 30 negative controls and isolation/timeout checks
passed. Tasks 0 and 99 took 20–26 seconds and then timed out in explicit 10-second
rechecks. Mahir approved 30 seconds for both hosts before any sweep generation;
the default config and prepared experiment identity now reflect this change.
The earlier empty 10-second preflight was archived locally, not relabeled.

All 43 local tests pass. Mahir's shard-1 prepare-only check records zero calls
and cells in validation/sweep-prepared-mahir.json. Authenticated SAIL model
listing succeeded; it is not a paid inference-health or balance check. Mahika
must load the same image, validate it and return a matching experiment ID before
generation. No model credits or GPU deployment were used for this handoff.

## November 27 post-accuracy plan update

Both shards merged into all 990 expected cells; full primary analysis and the
957-cell task-6-excluded sensitivity show no observed coordinated accuracy
crossover. Higher-N degradation co-occurs with truncation and syntax errors;
causality is not isolated. 132 process-error outcomes need offline adjudication.
The plan now prioritizes this review, the separate Modal latency study, and final
report/poster work. Frozen accuracy artifacts and hypotheses remain unchanged.

A read-only Mahika Modal account check reports break-even-vllm deployed with one
task/container; no inference was requested. No Modal result artifacts are on
main, so cohort progress is unverified. The committed latency preregistration
has reversed group assignments for tasks 42 and 2 and a lowest-ID rule that
does not match its chosen tasks. The executable latency manifest agrees with
the frozen labels, yielding three tasks in each stratum. Record a dated
clarification and actual run identity; do not silently modify a running cohort
or represent a post-outcome amendment as a pre-outcome selection.


## Latency selection clarification — 2026-11-28

The [dated clarification](configs/LATENCY_SELECTION_CLARIFICATION.md) resolves the outstanding selection-rule wording: the three-lowest-ID rule used data-file labels, not approved manifest labels. Repository checks reproduce the fixed six-task set and confirm 15/30 label disagreements. Approved labels govern stratification (decomposable 2,13,39; monolithic 0,1,42). The original preregistration, tasks, results, and experiment identities are unchanged. This documentation clarification does not eliminate the small-cohort or label-source limitations.


## November 28 — research-depth expansion

Reviewed the course assignment handouts, official final-project guidance, existing strategy implementations and recorded Phase 1 usage. The completed study supports a limited negative result but does not isolate peer communication from revision or resolve per-call budget starvation. PLAN.md now prioritizes the proposed Phase 2 controls, allocation intervention, fresh-task confirmation and separate latency extension described in research/PHASE2_PLAN.md. Grid counts and output ceilings are planning arithmetic, not measured costs or validated configurations. In particular, 24k output requires explicit context/output capability checks; the existing 8192-context Modal configuration is insufficient. No new model calls, task selection, experiment freeze or training was performed.
