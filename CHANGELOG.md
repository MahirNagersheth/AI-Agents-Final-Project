# Shared change log

Both teammates' assistants append an entry for each completed batch of edits.
Times use America/New_York with an explicit UTC offset. Each entry records the
human teammate, assistant, changed files, change, rationale, and validation.
Never include API keys or other secret values. See AGENTS.md for the workflow.

Logging begins with this setup; older work is available in Git history and has
not been retroactively attributed to an assistant.

## 2026-11-16T17:27:18-05:00 — Mahir

- Entry ID: 53a69419-3e32-4c87-bec5-e9be308e4b0e
- Assistant: Codex
- Files: PLAN.md, PLAN_VALIDATION.md, AGENTS.md, CLAUDE.md, .cursor/rules/change-log.mdc, scripts/log_change.py, CHANGELOG.md, README.md
- Change: Validated and corrected the experiment plan; added shared change logging and assistant instructions.
- Reason: The original sample-reuse and timing assumptions undermine fixed-budget comparisons. Both teammates need an attributed record of edits, rationale, and validation.
- Validation: Reviewed all scaffold modules and prior 60-cell stub evidence; verified log helper CLI, Mahika attribution, entry formatting and timezone offset; git diff --check passed. No paid API calls or experiment-code changes.

## 2026-11-16T17:28:02-05:00 — Mahir

- Entry ID: 04fe6c36-171d-4c7f-8c26-5a7e2a93db14
- Assistant: Codex
- Files: README.md, PLAN.md, CHANGELOG.md
- Change: Recorded Mahir and Mahika credit balances and updated combined provider totals in README and plan.
- Reason: Use the supplied account balances for pilot and sweep planning instead of the outdated Modal estimate; preserve account-level accounting.
- Validation: Verified sums: Sail 1000, Modal 451.5, Fireworks 400. Balances are user-reported; no provider calls made. git diff --check passed.

## 2026-11-16T17:33:14-05:00 — Mahir

- Entry ID: 052e2e46-a17c-4ab3-ad11-da01f55952a7
- Assistant: Codex
- Files: .agents/skills/start/SKILL.md, .claude/commands/start.md, .cursor/commands/start.md, AGENTS.md, README.md, CHANGELOG.md
- Change: Added shared start skill and Cursor/Claude command wrappers, with Codex instruction routing.
- Reason: Give both teammates a consistent context-loading workflow using current plans, change history, Git state, and relevant implementation before starting work.
- Validation: Skill creator quick_validate passed; git diff --check passed. Command wrappers reference the shared skill. Client command-menu discovery has not been tested.

## 2026-11-22T19:59:46-05:00 — Mahir

- Entry ID: 9d712796-4d29-42eb-ad80-1e938134e92a
- Assistant: Codex
- Files: agents/coordinated.py, tests/test_coordinated.py, CHANGELOG.md
- Change: Started coordinated-agent implementation: bounded concurrent rounds, own-draft retention, and measured solve wall time.
- Reason: GitHub main was unchanged at 0cf8c8d. Sequential calls and synthetic latency prevented measuring parallelism; round barriers and stable agent order preserve consistent revision state.
- Validation: Three offline unittest cases passed, covering overlapping calls, round barriers, stable ordering, own-state retention, cap=1, timing, invalid inputs and provider error propagation. git diff --check passed. Budget fairness and coordination accounting remain pending; no API calls.

## 2026-11-22T20:09:27-05:00 — Mahir

- Entry ID: d3cb409c-d02c-4367-a555-41b2312a2d7c
- Assistant: Codex
- Files: core/config.py, scripts/run_pilot.py, scripts/run_sweep.py, tests/test_account_selection.py, PLAN.md, ACCOUNT_HANDOFF.md, CHANGELOG.md
- Change: Selected Gemma 4 12B IT for pilot validation, limited default runs to three primary conditions, and added independent provider account selectors and handoff requirements.
- Reason: Prioritize a feasible study and support cumulative use of separate teammate credits without silently changing models or assuming Modal resources migrate with credentials.
- Validation: Five offline tests passed and git diff --check passed. Read-only Sail models request confirmed candidate availability. Consulted provider/model documentation. No inference or deployment performed; automatic exhaustion recovery, Modal migration, and Fireworks model compatibility remain unimplemented or unverified.

## 2026-11-22T20:18:45-05:00 — Mahir

- Entry ID: ca60defb-f720-4563-8461-201077434195
- Assistant: Codex
- Files: providers/accounts.py, providers/checkpoints.py, providers/router.py, core/types.py, eval/harness.py, eval/metrics.py, scripts/run_pilot.py, scripts/run_sweep.py, scripts/checkpoint_admin.py, scripts/check_account_readiness.py, tests/test_checkpoints.py, .gitignore, ACCOUNT_HANDOFF.md, PLAN_VALIDATION.md, README.md, CHANGELOG.md
- Change: Implemented durable per-call and per-cell checkpoints, account exhaustion handoff, readiness validation, explicit uncertain-call recovery, provenance, and latency filtering.
- Reason: Use separate account credits cumulatively without regenerating saved responses, silently changing models, or treating replay/handoff timings as valid parallelism measurements. Changes to Mahika-owned harness and metrics are submitted by PR.
- Validation: 14 offline tests passed, including restart/partial-cell recovery, concurrent draining, error classification, uncertain-call blocking, account compatibility, proxy auth and latency filtering. git diff --check passed. Offline Modal readiness correctly rejects missing verification declarations. No real inference, GPU deployment, volume transfer or exhaustion test performed.

## 2026-11-22T20:49:48-05:00 — Mahir

- Entry ID: e9742829-c0ce-48ba-bdcd-7f35fdfc996c
- Assistant: Codex
- Files: ACCOUNT_HANDOFF.md, PLAN_VALIDATION.md, README.md, EVALUATION.md, agents/base.py, agents/coordinated.py, agents/ensemble.py, agents/execution.py, agents/manager_worker.py, agents/single.py, analysis/plots.py, core/config.py, core/types.py, eval/executor.py, eval/harness.py, eval/metrics.py, eval/docker/Dockerfile, providers/checkpoints.py, providers/router.py, scripts/experiment.py, scripts/prepare_benchmark.py, scripts/run_pilot.py, scripts/run_sweep.py, tasks/loader.py, tasks/pilot_candidate.json, tests/test_coordinated.py, tests/test_pipeline.py
- Change: Implement non-training evaluation pipeline and analysis for teammate review
- Reason: Complete Mahika-owned harness, benchmark loading, baselines and analysis while enforcing fixed token ceilings, isolated evaluation and reproducible account-aware runs
- Validation: 27 offline tests passed; 42-cell stub pilot completed and resumed without duplicates; all cells satisfy budget and retain evaluation records; official v0.1.1 snapshot checksum and five-task loading/restoration verified; accuracy and latency figures rendered and visually checked in temporary clean plotting environment. Docker runtime unavailable, live container validation pending. No training or paid inference performed; candidate research strata not frozen.

## 2026-11-22T20:57:40-05:00 — Mahir

- Entry ID: 95eb9974-4d5a-409f-bce3-0d9c947a40e7
- Assistant: Codex
- Files: ACCOUNT_HANDOFF.md, EVALUATION.md, PLAN.md, PLAN_VALIDATION.md, README.md, agents/coordinated.py, core/types.py, eval/docker/Dockerfile, eval/failure_tags.py, eval/harness.py, eval/metrics.py, requirements.txt, requirements-offline.lock, tasks/loader.py, tasks/research_pilot.json, tasks/ANNOTATION.md, scripts/check_offline.py, scripts/validate_evaluator.py, tests/test_offline_readiness.py, validation/evaluator-pilot-v1.json, report/REPORT_OUTLINE.md, report/POSTER_OUTLINE.md
- Change: Validate local Docker evaluator and prepare remaining zero-credit study infrastructure
- Reason: Close local evaluator readiness gaps, freeze a bounded pre-outcome pilot, replace unsupported misalignment heuristics with observed evidence, and make offline checks and report preparation reproducible
- Validation: 30 offline tests pass; 42-cell stub run passes budget/provenance checks and byte-identical resume. Local Docker: all five references pass 31 tests; five negative controls fail; nonroot/read-only, network, environment and timeout probes pass. Pilot labels validate as two decomposable and three monolithic; labels are assisted and await teammate review. Docker base digest and plotting dependency versions pinned. No paid APIs, cloud GPUs or hosted CI runs used.

## 2026-11-23T13:19:48-05:00 — Mahika

- Entry ID: 8581a0a4-8a43-4c73-aa1c-90b81e84beda
- Assistant: Claude
- Files: tasks/loader.py, tasks/bigcodebench_frozen.json, agents/ensemble.py, agents/single.py, agents/__init__.py, eval/metrics.py, eval/executor.py, providers/router.py, scripts/freeze_benchmark.py, scripts/deploy_modal_vllm.py
- Change: BigCodeBench loader from a frozen file, matched total-budget ensemble and single-agent accounting with real concurrent timing, paired bootstrap significance analysis with per-stratum break-even, headless matplotlib executor, and a Modal vLLM deploy script with a per-account endpoint-auth key in the shared router
- Reason: Loader was an unimplemented stub blocking the pilot; the subsample shortcut under-spent the budget at smaller N; single agent was capped below the ensemble budget; results need uncertainty not point estimates; matplotlib tasks froze the run; and latency needed a self-hosted endpoint with correct auth
- Validation: Canonical solutions pass their own tests in stub mode at 0.60 over 30 tasks; matched budget verified equal across N; significance verified on a synthetic planted crossover; headless executor runs a plotting task in under a second; stub pipeline intact after router change; all files compile; no API calls

## 2026-11-23T19:40:27-05:00 — Mahir

- Entry ID: c7efcd8f-40f6-4211-b611-dcfab18a699e
- Assistant: Codex
- Files: ACCOUNT_HANDOFF.md, CHANGELOG.md, EVALUATION.md, INTEGRATION.md, MODAL_DEPLOYMENT.md, agents/__init__.py, eval/executor.py, eval/metrics.py, providers/accounts.py, providers/router.py, scripts/deploy_modal_vllm.py, scripts/freeze_benchmark.py, scripts/modal_config.py, tasks/bigcodebench_frozen.json, tasks/mahika_candidate.json, tasks/loader.py, tests/test_branch_integration.py, validation/evaluator-integration.json
- Change: Reconcile Mahika loader/significance/Modal branch with checkpointed evaluation pipeline
- Reason: Preserve both teammates history and useful contributions while retaining tested isolation, budget fairness, pairing and handoff guarantees; make endpoint authentication explicit and reject unverified deployment pins
- Validation: 35 tests and 42-cell byte-identical stub resume pass; 30 imported test suites parse without local execution and do not expose reference fields. Docker five references pass 31 tests, five negative controls fail, isolation and timeout probes pass. No paid APIs/cloud deployment. Exact model/image pins, live auth/serving and 30-task dependencies/annotations remain pending. Mahika original log entry preserved.

## 2026-11-26T21:31:18-05:00 — Mahika

- Entry ID: 6982c6cc-f717-4019-8bc4-d7d43d592449
- Assistant: Claude
- Files: providers/router.py
- Change: Drop the seed parameter for SAIL requests in the router; keep it for Fireworks and Modal
- Reason: SAIL returns 400 'seed is not supported', which blocked every SAIL call; omitting seed for SAIL unblocks real runs while preserving reproducibility seeds on providers that accept them
- Validation: SAIL readiness check and a five-task pilot ran successfully on gemma-4-31B-it after the fix; stub unittest suite still passes on Linux; no other files changed

## 2026-11-26T23:02:42-05:00 — Mahir

- Entry ID: be8765e3-d542-4942-9a4e-1e048fccded2
- Assistant: Codex
- Files: EVALUATION.md, MODAL_DEPLOYMENT.md, PLAN.md, PLAN_VALIDATION.md, SWEEP_RUNBOOK.md, core/config.py, configs/modal31_calibration.json, eval/harness.py, eval/shards.py, eval/docker-science/Dockerfile, scripts/experiment.py, scripts/merge_results.py, scripts/calibrate_modal.py, scripts/modal_config.py, scripts/deploy_modal_vllm.py, scripts/validate_evaluator.py, requirements-modal.txt, tasks/ANNOTATION.md, tasks/research_draft.json, tests/test_sail_seed.py, tests/test_shards.py, validation/candidate-science.json, validation/modal31-feasibility.json, validation/preflight-review.json
- Change: Prepare shared task shards, validate full candidate suite and calibrate 31B on Modal
- Reason: Enable compatible parallel sweeps without identity rewriting, verify dependencies before inference, preserve honest annotation/model provenance, and test the 31B alternative with minimal bounded GPU use
- Validation: Reviewed seed fix 73342cb fast-forwarded to GitHub main. 40 offline tests and 42-cell byte-identical resume pass; two CLI shards merge into complete 9-cell smoke study; prepare-only makes no model calls. All 30 candidate references pass 173 Docker tests, all 30 negative controls fail; unzip added without benchmark changes. Read-only GitHub artifact search found no paid pilot outputs. Mahir Modal auth works; 31B probe passed on A10080 after two image-startup fixes, then app stopped. No paid benchmark sweep or persistent endpoint. Total invoice not verified; short-prompt feasibility is not research latency validation. Assisted labels await human review.

## 2026-11-26T23:33:32-05:00 — Mahir

- Entry ID: 62218dd3-9176-4c2d-a0fd-61cd991125ef
- Assistant: Codex
- Files: TASK6_REVIEW.md, MODAL_DEPLOYMENT.md, PLAN_VALIDATION.md, scripts/diagnose_task6.py, scripts/modal_gateway.py, scripts/modal_config.py, scripts/deploy_modal_vllm.py, scripts/validate_modal_endpoint.py, tests/test_modal_gateway.py, tests/test_branch_integration.py, validation/task6-diagnosis.json, validation/modal-endpoint-validation.json
- Change: Diagnose pilot task 6 fixture mismatch and validate authenticated Modal HTTP serving
- Reason: Separate benchmark fixture failures from model failures, and verify bounded secure serving before any research latency sweep
- Validation: 43 local tests pass; all 14 saved task 6 solutions fail original fixture but pass consistent mocks and three real-filesystem cases; live endpoint auth checks and four concurrent 128-token prompts pass (8.97 s batch); app stopped and zero tasks verified. Two setup errors corrected before inference. No full sweep; billing unverified. Original pilot scores unchanged.

## 2026-11-26T23:54:41-05:00 — Mahir

- Entry ID: b9762d42-0701-4df7-a447-06c2f0de7903
- Assistant: Codex
- Files: EVALUATOR_HANDOFF.md, configs/sweep_candidate.json, SWEEP_RUNBOOK.md
- Change: Export validated evaluator and record shared sweep handoff pending label review
- Reason: Share exact image bytes and honest SAIL identity placeholders; retain task 6 in primary with a disclosed exclusion sensitivity analysis
- Validation: Docker export contains the validated OCI digest; archive SHA256 recorded. Read-only checkpoint validation confirms manifest hash, all 70 cells and 290 completed calls. ARM64 platform and image-store compatibility require Mahika validation. No sweep or GPU run; cohort remains unfrozen.

## 2026-11-27T02:53:13-05:00 — Mahir

- Entry ID: 8ee7a13a-d04b-4dcf-8ada-479330f6296e
- Assistant: Codex
- Files: tasks/research_frozen.json, tasks/ANNOTATION.md, configs/sweep_frozen.json, core/config.py, EVALUATOR_HANDOFF.md, SWEEP_RUNBOOK.md, PLAN.md, PLAN_VALIDATION.md, validation/evaluator-amd64-mahir.json, validation/evaluator-amd64-timeout10.json, validation/sweep-prepared-mahir.json
- Change: Freeze approved cohort and share validated AMD64 evaluator with 30-second timeout
- Reason: Unblock matching cross-machine shards with identical task bytes and image; prevent known AMD64 emulation reference timeouts using the user-approved shared 30-second limit
- Validation: 30 references pass 173 tests; all 30 negative controls rejected and isolation/timeout checks pass. Explicit 10-second rechecks timed out for tasks 0/99; user approved 30 seconds on both machines. 43 local tests pass. AMD64 archive exported and uploaded. Shard-1 prepare-only succeeds with zero calls/cells. Mahika validation and matching ID remain pending; no paid generation.

## 2026-11-27T03:00:53-05:00 — Mahir

- Entry ID: 5d765be3-306e-47f5-b35e-cb26b634d1cf
- Assistant: Codex
- Files: .github/workflows/publish-evaluator.yml
- Change: Add manual GHCR publication of the validated evaluator artifact
- Reason: Share the exact AMD64 image through a private registry using repository-scoped Actions credentials while preserving the frozen image digest
- Validation: Confirmed repository is private and Mahika has read access; source archive and image digest match the validated study. Current local credential lacks package scopes. Workflow performs archive checksum, remote digest and private repository-association checks; first live workflow validation pending.

## 2026-11-27T03:05:33-05:00 — Mahir

- Entry ID: a9c3e055-952d-4473-b985-031b6ceaabf8
- Assistant: Codex
- Files: CONTAINER_REGISTRY.md, EVALUATOR_HANDOFF.md, validation/ghcr-publication.json
- Change: Document private GHCR image publication and pending repository access link
- Reason: Provide exact pull instructions and distinguish verified publication from incomplete teammate access configuration
- Validation: Live Actions run 45962493895 copied the original OCI artifact and verified the frozen registry digest. Package visibility is private; association is null, causing final workflow check to fail. Mahika repository read access confirmed. Browser/native controls unavailable, so user was asked to connect package and enable inherited access. No image rebuild or experiment change.

## 2026-11-27T16:50:24-05:00 — Mahir

- Entry ID: 0a93d012-c28e-4200-9c62-e7b5929d3e41
- Assistant: Codex
- Files: results/sweep-mahir.jsonl, results/sweep-mahir.jsonl.manifest.json, results/sweep-mahir.jsonl.sqlite3, results/sweep-mahir.launch.json, results/sweep-mahir.runner.log
- Change: Start authorized SAIL accuracy shard 1 after checking non-overlap
- Reason: Run Mahirs disjoint half alongside Mahikas reported matching shard 0 without duplicate task cells or cross-account fallback
- Validation: Full prepared ID matches 29569b23ea53a9a9e0eedd54701179b02b5af13ddfa86f940186f6d02fc97d7f. Frozen shards each contain 495 cells across 15 tasks, with zero intersection. No prior Mahir calls/cells before launch. First four cells completed successfully through the harness, calls attributed only to MAHIR. Mahikas live process cannot be inspected; shard-0 identity is user-reported. Runner continues independently with checkpoint recovery; this is paid SAIL generation. No experiment source/config changes.

## 2026-11-27T16:59:52-05:00 — Mahir

- Entry ID: 2c44d0e4-90d0-4db0-9583-c9c93b0467b6
- Assistant: Codex
- Files: results/sweep-mahir.jsonl.sqlite3, results/sweep-mahir.jsonl, results/sweep-mahir.launch.json, results/sweep-mahir.runner.log
- Change: Recover one uncertain SAIL connection failure and resume shard 1
- Reason: User authorized recovery; reuse checkpointed responses instead of repeating completed cells
- Validation: Inspected APIConnectionError with no HTTP status. Explicitly authorized retry of the single pending 500-output-token-cap call using checkpoint_admin; possible duplicate charge acknowledged. Preserved original launch receipt and resumed MAHIR-only shard with unchanged experiment configuration. Completed cells and calls are reused.

## 2026-11-27T18:29:23-05:00 — Mahir

- Entry ID: 483f7ec4-436a-4d4a-8fe6-ea6196cd4959
- Assistant: Codex
- Files: results/sweep-mahir.jsonl.sqlite3, results/sweep-mahir.jsonl, results/sweep-mahir.launch.json, results/sweep-mahir.runner.log
- Change: Recover two uncertain connection failures and resume SAIL shard 1
- Reason: User authorized explicit recovery; retain completed calls and frozen study settings rather than restart the sweep
- Validation: Both pending calls were APIConnectionError with no HTTP status, each capped at 1000 output tokens. Explicit retries succeeded; runner active at 190/495 cells and 2077 completed MAHIR calls. Original launch receipt preserved. Possible duplicate charges remain unverified; automatic retry policy and experiment source unchanged.

## 2026-11-27T19:25:07-05:00 — Mahir

- Entry ID: 6d84ac5a-0552-427a-ac9c-50e4234d668c
- Assistant: Codex
- Files: validation/sail-uncertain-calls-mahir.json, results/sweep-mahir.jsonl.sqlite3, results/sweep-mahir.launch.json
- Change: Audit all uncertain calls and recover shard after connection failure and stopped Docker
- Reason: User requested full uncertain-call accounting and resumption while preserving all checkpointed work
- Validation: Four uncertain calls across three cells, all APIConnectionError without HTTP status; all four now done after explicit retries. Output caps sum to 2625 for uncertain originals, not verified duplicate billing. Latest launch initially failed before generation because Docker daemon was stopped; restarted Docker Desktop, verified frozen image digest and resumed. Runner active at 358/495 cells. Underlying connection cause not retained by checkpoint; no experimental code/config changes.

## 2026-11-27T20:10:57-05:00 — Mahir

- Entry ID: 353b6e4a-35cd-42f6-8b99-d905a843decc
- Assistant: Codex
- Files: results/sweep-mahir.jsonl, results/sweep-mahir.jsonl.manifest.json, results/sweep-combined.jsonl, results/sweep-combined.jsonl.manifest.json, results/sweep-combined.jsonl.merge.json, results/sweep-combined.jsonl.summary.json
- Change: Publish completed Mahir accuracy shard and strictly merge both team shards
- Reason: Combine the disjoint completed runs into the full frozen study for shared analysis
- Validation: Strict merger passes all 990 expected cells with no missing, duplicate or out-of-grid cells and identical manifests/experiment IDs. Mahir 495 exported cells exactly match checkpoint. Credential scan passed on named artifacts. Full primary summary recomputed. SQLite remains local; combined export is for analysis, not resume. No model calls.

## 2026-11-27T20:14:18-05:00 — Mahir

- Entry ID: d2497241-54bf-438c-b099-eeef63b679e0
- Assistant: Codex
- Files: analysis/analyze_completed_sweep.py, analysis/completed_sweep/REPORT.md, analysis/completed_sweep/analysis.json, analysis/completed_sweep/accuracy_tokens_truncation.png
- Change: Analyze full SAIL accuracy study with paired uncertainty and task-6 sensitivity
- Reason: Assess accuracy crossover, token usage and truncation on both completed shards without conflating SAIL results with controlled Modal latency
- Validation: Verified 990-cell grid/IDs and exact reproduction of committed primary summary; 957-cell exclusion sensitivity computed. No observed coordinated accuracy crossover; pointwise task-cluster intervals and limitations documented. Figure generated and visually inspected. No model calls, no source changes to frozen experiment. Process errors noted but not adjudicated; no causal or multiplicity-adjusted claims.

## 2026-11-27T20:22:18-05:00 — Mahir

- Entry ID: 312dfd9d-255e-4825-8956-c22a85b61d66
- Assistant: Codex
- Files: PLAN.md, PLAN_VALIDATION.md
- Change: Update remaining project plan after full accuracy analysis and review Modal status
- Reason: Focus on latency evidence, error adjudication and deliverables while preserving the frozen study and flagging preregistration inconsistencies
- Validation: Reviewed full accuracy analysis and committed latency configuration. Compared all six latency labels to frozen labels; identified swapped prose groups for 42/2 and mismatched lowest-ID rule. Read-only Mahika Modal check reports one deployed break-even-vllm task; actual cohort progress unverified and no Modal results on main. No inference, deployment changes or experiment edits.

## 2026-11-27T21:12:51-05:00 — Mahir

- Entry ID: 05e6facc-2bd8-4c0d-b11e-b1f355742495
- Assistant: Codex
- Files: analysis/audit_process_errors.py, analysis/summarize_process_error_audit.py, analysis/process_error_audit, analysis/completed_sweep/REPORT.md, PLAN.md
- Change: Audit all 132 process-error cells and publish separate rescored accuracy analysis
- Reason: Distinguish evaluator infrastructure failure from model errors and correct interpretation without overwriting original experimental evidence
- Validation: All 132 original process-error cells replayed under identical frozen image/driver/limits: 85 pass, 22 syntax errors, 25 test failures; no unresolved process errors. Original failures form contiguous Mahir execution block with sub-0.4s durations. Controlled disconnected-Docker probe confirms exit-1 misclassification; original daemon stderr unavailable. Audited baseline 50% versus original 40%; no observed coordinated crossover after paired and task-6 sensitivity recomputation. No model calls or experiment source/data edits; future evaluator fix remains pending.

## 2026-11-28T12:44:04-05:00 — Mahir

- Entry ID: 745024b5-a5a5-40cd-b181-862fdc4d1468
- Assistant: Codex
- Files: eval/executor.py, tests/test_pipeline.py, validation/evaluator-fail-closed.json, analysis/plot_audited_results.py, report/REPORT_DRAFT.md, report/REPORT_OUTLINE.md, report/figures
- Change: Fail closed on unverified Docker evaluation; draft audited accuracy and Modal results with figures
- Reason: Prevent infrastructure errors from becoming model failures and report completed experiments with explicit diagnostic rescoring and cohort limitations
- Validation: 45 unit tests passed; real CLI nonexistent-socket regression raised EvaluationUnavailable with exit 1 and no model calls; both generated figures visually inspected; original study artifacts unchanged; report remains a draft requiring teammate and citation review

## 2026-11-28T13:27:56-05:00 — Mahir

- Entry ID: 36989a5d-b348-4e6c-b696-1c47bf58a413
- Assistant: Codex
- Files: configs/LATENCY_SELECTION_CLARIFICATION.md, report/REPORT_DRAFT.md, PLAN_VALIDATION.md
- Change: Record dated latency cohort selection clarification and resolve report placeholder
- Reason: Explain the original data-label selection rule while preserving preregistration and using approved labels for stratification
- Validation: Reproduced original six-task selection from data-file labels; verified 15/30 disagreements and approved cohort strata; documentation only, no model calls or experiment changes

## 2026-11-28T13:29:30-05:00 — Mahir

- Entry ID: 0f24eaa4-d3e8-4e61-bd43-53cd5185ba5d
- Assistant: Codex
- Files: configs/LATENCY_SELECTION_CLARIFICATION.md
- Change: Correct latency clarification attribution: authored by Mahika, relayed by Mahir
- Reason: Mahir clarified the source of the message; the previous document incorrectly credited him. Entry 36989a5d-b348-4e6c-b696-1c47bf58a413 records incorporation in Mahir session, not authorship of the clarification.
- Validation: Checked attribution text; documentation only, no experiment or result changes

## 2026-11-28T13:37:21-05:00 — Mahir

- Entry ID: 4f9cbcb7-6d0b-43c6-9267-750bebdabf84
- Assistant: Codex
- Files: PLAN.md, PLAN_VALIDATION.md, research/PHASE2_PLAN.md
- Change: Expand research plan with budget and peer-access controls, allocation intervention and held-out confirmation
- Reason: Use remaining resources to investigate mechanisms and strengthen the workshop-level research contribution beyond the initial negative result
- Validation: Checked original agent implementations and assignment handouts; verified official course requirements; computed 4044 planned cells and 67464000 maximum allocated output tokens; confirmed Phase 1 usage; no paid runs or frozen artifact changes

## 2026-11-28T14:08:54-05:00 — Mahir

- Entry ID: 6628597a-c69d-468f-99bd-3970b1c4076a
- Assistant: Codex
- Files: analysis/audit_saved_drafts.py, analysis/saved_drafts_inventory.json
- Change: Audit available Phase 1 revision transcripts and reproduce final votes
- Reason: Measure stage truncation and syntactic changes before sandbox scoring; identify missing shard checkpoint
- Validation: Recovered 5625 calls and reproduced all 225 coordinated selections on Mahir shard; measured static compile transitions without model calls

## 2026-11-28T14:19:08-05:00 — Mahir

- Entry ID: 2274c22b-f3b1-49a0-8704-a8e4d0cc535a
- Assistant: Codex
- Files: analysis/score_saved_drafts.py
- Change: Start resumable Docker evaluation of saved coordinated drafts on both shards and review the independent revision implementation
- Reason: Measure functional changes and final vote losses with the frozen tests while Mahika owns calibration
- Validation: Reproduced CLI registration and ran 45 passing tests on f71ebfd. Docker produced initial verified verdicts. Full audit in progress.

## 2026-11-28T17:40:07-05:00 — Mahir

- Entry ID: 336d069a-2cba-406f-93a6-290141a0f0bb
- Assistant: Codex
- Files: analysis/saved_drafts_inventory.json, analysis/draft_audit
- Change: Publish completed two-shard Docker draft audit and recover Mahir Phase 2 SAIL shard after connection errors
- Reason: Share functional revision and voting counts with Mahika and resume the frozen grids while preserving completed API calls
- Validation: Verified 450 reproduced votes, 5580 transitions, and 5764 cached verdicts with zero timeouts. Validated SAIL route, recovered four uncertain calls, and matched both frozen IDs before resuming.

## 2026-11-28T18:16:25-05:00 — Mahir

- Entry ID: 71e4e145-3c45-4324-a91b-5f33a8d0ad08
- Assistant: Codex
- Files: results/phase2-6k-mahir.jsonl, results/phase2-6k-mahir.jsonl.manifest.json, results/phase2-6k-mahir.jsonl.summary.json
- Change: Publish Mahir’s completed Phase 2 6k shard with manifest and summary
- Reason: Share all 240 completed shard-1 cells with Mahika and enable team analysis
- Validation: Strict merge with Mahika shard passed for all 480 cells under the exact frozen experiment identity

## 2026-11-28T20:46:59-05:00 — Mahir

- Entry ID: d8af7524-ffcd-444c-9078-4fcb4eb526af
- Assistant: Codex
- Files: results/phase2-24k-mahir.jsonl, results/phase2-24k-mahir.jsonl.manifest.json, results/phase2-24k-mahir.jsonl.summary.json
- Change: Publish Mahir’s completed Phase 2 24k shard with manifest and summary
- Reason: Share shard 1 with Mahika for full cohort analysis
- Validation: Strict merge with Mahika shard verified all 480 expected cells under the frozen experiment ID. Four uncertain SAIL calls were retried during recovery. No calls remain pending.

## 2026-11-28T20:57:34-05:00 — Mahir

- Entry ID: d473bba6-9d91-47df-9147-db751d0a91ef
- Assistant: Codex
- Files: ANALYSIS.md, analysis/phase2, report/figures/phase2_budget.png
- Change: Extend Mahika’s consolidated analysis with full 24k results, paired budget effects, delivery scope and a report figure
- Reason: Reconcile completed studies against planned extensions and quantify budget recovery and peer access using both teammates’ published shards
- Validation: Strict merges returned 480 cells per budget. Checked 30 paired tasks at every setting, regenerated statistics with the cohort bootstrap and rendered the figure.

## 2026-11-28T23:22:46-05:00 — Mahika

- Entry ID: f4d0d22a-3c1d-486d-9621-aa1c5330ca51
- Assistant: Codex
- Files: analysis/train_version_selector.py
- Change: Add a task-held-out selector for consecutive coding-agent drafts
- Reason: Measure whether draft selection preserves passing solutions after revision
- Validation: Syntax check passed; selector ran on available checkpoints; trained 0 held-out folds

## 2026-11-28T23:32:15-05:00 — Mahika

- Entry ID: 78a18354-97a8-4187-bd1c-3107643afcb8
- Assistant: Codex
- Files: tasks/manager_worker_fresh20_candidate.json
- Change: Select 20 fresh BigCodeBench candidates for the manager-worker comparison
- Reason: Fix task selection before observing new model outcomes
- Validation: Loaded 20 unique candidates with the checksum-pinned loader and verified zero overlap with prior local task IDs; sandbox eligibility checks remain pending

## 2026-11-28T23:47:03-05:00 — Mahika

- Entry ID: 0e64452d-30bf-4acd-a60b-608e9f3e809f
- Assistant: Codex
- Files: analysis/phase2/version_selector_full_audit.json
- Change: Record full-audit draft selector results
- Reason: Compare learned selection with keeping the earlier draft before fresh-task evaluation
- Validation: Two runs matched: 5580 labeled transitions, 4647 unique pairs, 30 held-out folds; selector 788, keep earlier 790, take revision 592, hindsight 797

## 2026-11-28T20: Mahika
- H2 decomposability analysis: per-group coordinated-minus-ensemble accuracy gaps with within-group bootstrap CIs, plus a bootstrap CI on the difference-of-gaps (interaction), at 6k and 24k. No new model calls. Adds scripts/analyze_h2.py.

## 2026-11-28T21:49:03-05:00 — Mahika

- Entry ID: e59f97cf-a524-4faf-a40c-1887fb924835
- Assistant: Claude
- Files: scripts/analyze_cohort.py, results/phase2-6k-combined.jsonl, results/phase2-6k-combined.summary.txt, ANALYSIS.md
- Change: Merged the two 6k Phase 2 shards into a 30-task cohort after verifying identical manifests; added per-task bootstrap 95% CIs and paired coordinated-minus-ensemble and coordinated-minus-independent_revision accuracy deltas to analyze_cohort.py; wrote a consolidated ANALYSIS.md.
- Reason: Needed report-grade full-cohort 6k accuracy with confidence intervals and a single findings record; the merge required manifest-identity verification to avoid combining mismatched shards.
- Validation: Confirmed manifest field match and disjoint task coverage (overlap 0, union 30, grid identical, budget 6000/6000); syntax-checked and smoke-tested the updated analyzer. No new model calls.

## 2026-11-28T21:49:25-05:00 — Mahika

- Entry ID: 360fa098-38ca-40a7-ba6e-bde829670589
- Assistant: Claude
- Files: scripts/analyze_h2.py, results/phase2-6k-h2.txt, results/phase2-24k-h2.txt, results/phase2-24k-combined.jsonl, results/phase2-24k-combined.summary.txt
- Change: Added H2 decomposability-interaction analysis: per-group (14 decomposable / 16 monolithic) coordinated-minus-ensemble pass gaps with within-group bootstrap CIs, plus a bootstrap CI on the difference-of-gaps, at 6k and 24k; verified and merged the 24k shards into a 30-task cohort.
- Reason: Tests whether task decomposability modulates the coordination penalty (H2), reusing existing runs so no paid API calls.
- Validation: Verified 24k manifest identity and disjoint coverage (overlap 0, union 30, budget 24000/24000); smoke-tested analyze_h2.py on synthetic data with a known interaction. Result is a null interaction (all CIs include zero) with the coordination penalty individually significant in both strata. No new model calls.

## 2026-11-28T23:38:24-05:00 — Mahir

- Entry ID: c672ddef-c9fe-44c5-8f8f-056bb03dff66
- Assistant: Codex
- Files: results/draft-audit-cache.sqlite3, results/sweep-mahir.jsonl.sqlite3
- Change: Share completed Phase 1 draft score cache and Mahir shard checkpoint with Mahika
- Reason: Supply saved verdicts and candidate transcripts for selector development
- Validation: SQLite integrity checks passed, verdict counts match published audit, shard hash matches provenance, and 5625 completed calls are present.

## 2026-11-28T23:51:12-05:00 — Mahir

- Entry ID: 2205477e-76f4-4445-8114-9e55a7217d5f
- Assistant: Codex
- Files: agents/reviewed.py, agents/__init__.py, core/config.py, core/types.py, eval/harness.py, eval/shards.py, providers/checkpoints.py, providers/router.py, tests/test_reviewed.py, tasks/reviewed_calibration.json, research/REVIEWED_CALIBRATION.md, analysis/train_version_selector.py, analysis/selector_review, results/reviewed-calibration-final.jsonl, results/reviewed-calibration-final.jsonl.manifest.json, results/reviewed-calibration-traces.jsonl
- Change: Implement reviewed single and concurrent manager team, publish paired live calibration traces, and independently evaluate the offline selector with baselines and examples
- Reason: Enable a matched 24k comparison and joint trace review before fresh-task generation; measure selector value against keeping the original
- Validation: 46 tests passed, stub resume retained 24 calls across six cells, four real calibration cells verified against 16 checkpointed calls, held-out selector analysis covered all 30 tasks, and all seven repairs plus 40 sampled controls were exported.

## 2026-11-29T00:06:34-05:00 — Mahir

- Entry ID: 8fb0bea9-3e0c-4843-ad9a-996b1514a33c
- Assistant: Codex
- Files: agents/reviewed.py, tests/test_reviewed.py, scripts/score_review_versions.py, research/REVIEWED_CALIBRATION.md, results/reviewed-prose-v2.jsonl, results/reviewed-prose-v2.jsonl.manifest.json, results/reviewed-prose-traces.jsonl, results/reviewed-prose-verdicts.jsonl, results/reviewed-scoped.jsonl, results/reviewed-scoped.jsonl.manifest.json, results/reviewed-scoped-traces.jsonl, results/reviewed-scoped-verdicts.jsonl
- Change: Calibrated manager delegation and worker helper scope, exported both program versions and call traces, and added an offline paired Docker scorer.
- Reason: Workers initially repeated the entire task. Explicit helper ownership makes delegation inspectable and preserves both versions for independent offline selection.
- Validation: 46 tests passed. Both complete two-task runs saved four cells and 16 calls apiece. Offline Docker reproduced all eight final verdicts across runs. Final traces linked all three worker responses into each integration; all six workers supplied helpers. Candidate snapshot checksum verified and zero overlap with the prior 30.

## 2026-11-29T13:16:45-05:00 — Mahir

- Entry ID: 3aeaa7fb-1a7a-4a68-bb67-33b7a430b21e
- Assistant: Codex
- Files: research/FRESH20_GRID.md, CHANGELOG.md
- Change: Proposed the 40-cell fresh-task grid for sign-off, documented alternating ten-task shards, and synchronized PR 13 with the newly merged main branch.
- Reason: Fix the primary comparison and shared configuration before inspecting fresh outcomes, and preserve independent labels until both teammates review them.
- Validation: Verified 20 source IDs against reference and negative-control verdicts; harness expected-cell expansion yielded 40 cells, two disjoint shards of 20 cells and complete coverage. Preserved both sets of historical log entries. Calibrated agents, core, eval, providers and tasks unchanged. All 46 tests passed; no fresh generation.

## 2026-11-29T12:54:56-05:00 — Mahika

- Entry ID: c42d6bad-81e4-45bc-b40c-9bad1fbc594a
- Assistant: Codex
- Files: analysis/fresh20, tasks
- Change: Prepare fresh cohort for independent decomposability labeling
- Reason: Preserve screening evidence and give both reviewers the same 20 eligible prompts before generation
- Validation: Selected 20 eligible tasks in seeded draw order using reference and negative controls in the pinned Docker image; human labels pending

## 2026-11-29T13:25:54-05:00 — Mahika

- Entry ID: b43ffd08-1f19-4d7a-843d-cb5e2c8079f7
- Assistant: Codex
- Files: analysis/fresh20/fresh20_labels_Mahika.csv
- Change: Record Mahika's initial Codex-assisted fresh-task labels
- Reason: Preserve annotations before comparison with Mahir
- Validation: Verified all 20 rows contain a label and reason

## 2026-11-29T13:38:58-05:00 — Mahika

- Entry ID: ec4fe5b3-2f91-4189-b5ca-1acbefdae1e1
- Assistant: Codex
- Files: tasks/manager_worker_fresh20_frozen.json
- Change: Freeze the 20-task manager-worker cohort and reconciled labels
- Reason: Fix task order and labels before fresh generation while preserving both initial sheets
- Validation: Checked 20 matching IDs and prompts, planned shard order, 19/20 initial agreement, and the sole reconciled label on task 130

## 2026-11-29T13:45:54-05:00 — Mahir

- Entry ID: b0e17e60-e13d-4e61-8149-9f3af7b1d85c
- Assistant: Codex
- Files: CHANGELOG.md, analysis/fresh20/fresh20_labels_Mahir.csv
- Change: Integrated fresh cohort and scoped helpers, restoring the populated Mahir CSV from the commit named in the annotation record.
- Reason: The cohort branch retained a blank Mahir template; the restored file matches the existing manifest checksum.
- Validation: Both CSV checksums, 19/20 initial agreement, reconciled task 130, 14/6 strata, eligibility order, disjoint 10/10 task shards, 46 tests passed.

## 2026-11-30T01:07:10-05:00 — Mahir

- Entry ID: 1c8498f9-b2b2-4f0d-b650-8548355e91c4
- Assistant: Codex
- Files: report/submission/FinQL-report.pdf, report/submission/FinQL-report-source.zip, report/submission/FinQL-poster.pdf, report/submission/FinQL-poster.pptx
- Change: Published the final research report and print poster with their editable sources.
- Reason: Give both authors a versioned copy of the verified deliverables.
- Validation: All four staged deliverables are byte-identical to the reviewed local copies.

## 2026-11-30T01:28:05-05:00 — Mahir

- Entry ID: 99e2166d-69da-4e5b-bca5-ae49a66d372a
- Assistant: Codex
- Files: ANALYSIS.md, research/KIMI_REPLICATION.md, report/submission
- Change: Revised phase labels and poster baselines, added the paired fresh-task stage and token analysis, refreshed the report and poster, and scoped a Kimi cross-model replication.
- Reason: Address Mahika’s poster review, make the tested single-agent comparison explicit, and estimate the cost of checking whether the delegation result transfers to another model.
- Validation: Checked both one-shot series in the editable charts, inspected rendered report and poster, verified print dimensions, both author IDs, absence of em dashes, and source archive integrity. Queried the SAIL catalog without launching inference.

## 2026-11-30T01:43:17-05:00 — Mahir

- Entry ID: 8090a5c5-2a30-42d8-97b2-e006881c9e65
- Assistant: Codex
- Files: report/submission/FinQL-poster.pdf, report/submission/FinQL-poster.pptx
- Change: Revised poster headlines, chart guidance, delegation labels, outcome summary, task 843 example, and takeaway.
- Reason: Make the observed outcomes and the role of random sentence length clear to poster readers.
- Validation: Rendered and visually inspected the single-page poster with editable charts, dashed baselines, and the 20-task graphic.

## 2026-11-30T14:13:01-05:00 — Mahir

- Entry ID: 26cbcb33-9742-40cf-8a17-a12dfa04cd96
- Assistant: Claude Code
- Files: report/submission/claude-version
- Change: Added a redesigned 48 x 36 in print poster (plus a 36 x 48 rotated copy), its HTML source, and a script reproducing three new post hoc analyses: per-call token caps, truncation of revised drafts, and per-task headroom.
- Reason: Explain why coordination never beat the independent ensemble, and give Mahika and the print shop the same files; content keeps at least 0.5 in from every edge for the printer.
- Validation: Ran analysis/poster_analyses.py on a 546a937 export: every number on the poster reproduced, including all 450 final votes. Both PDFs are one page at 48x36 / 36x48 in with Literata embedded and at least 0.62 in blank margin on every side. No model, Docker, or provider calls.

## 2026-11-30T14:18:02-05:00 — Mahir

- Entry ID: 048599ad-847b-49c9-9e9b-c01a414461e1
- Assistant: Claude Code
- Files: report/submission/claude-version/paper
- Change: Added an ACL LaTeX revision of the report with a new results subsection and figure on per-call caps, truncated revisions and per-task headroom, sections matching the course list, and audit detail moved to the appendix.
- Reason: Bring the paper in line with the poster's post hoc analyses and the required report sections for Mahika to validate before the Dec 4 deadline.
- Validation: Figure 2 drawn from poster_analyses.py outputs and inspected; every stated number checked against that script's run on a 546a937 export. NOT compiled: no LaTeX engine was available, so the page count and rendering are unverified.

## 2026-12-05T16:25:45-05:00 — Mahika

- Entry ID: a75c8aad-fd0d-44d4-bd55-281e52c57ccb
- Assistant: Codex
- Files: report/submission/gemma-kimi-version
- Change: Add ACL report with Kimi delegation replication
- Reason: Share the updated report and editable source for joint review
- Validation: Compiled PDF; required sections fit within nine pages; checked Kimi table against the three replicate summaries

## 2026-12-06T19:59:00-05:00 — Mahika

- Entry ID: 1175673a-7dc5-4a63-9c81-dec7e078f672
- Assistant: Claude
- Files: report/submission/gemma-kimi-version/paper/main.tex, report/submission/gemma-kimi-version/Coding-Agents-Gemma-Kimi.pdf
- Change: Applied Mahir's Dec 6 report feedback in report/submission/gemma-kimi-version: cited Gemma (546a937) and Kimi (c07d6bf; results-only ee4497e) evidence separately in Reproducibility; named Gemma in the Fig. 3 caption, Section 5.5 opening and the task-843 conclusion; stated Kimi model and temperature 0.7 in Section 4.1; documented the Phase 3 bootstrap draw count in Section 4.4; added the per-call-cap recommendation to the abstract and a Kimi-pilot plus within-model output-ratio paragraph to the Discussion; added babel english and rebuilt to fix midword hyphenation. Replaced the compiled PDF.
- Reason: Address reviewer feedback and fix PDF typography before the Dec 7 submission.
- Validation: Rebuilt with TeX Live: 0 undefined references/citations, no overfull boxes >5pt, correct English hyphenation, main text within 9 pages, references on page 9. Phase 3 interval [0,+15] reproduced from the paired outcomes at 10,000 draws. No new model calls.

## 2026-12-06T20:12:31-05:00 — Mahir

- Entry ID: 6b9be300-ccab-41b9-addf-bd4f66db5b5e
- Assistant: Claude Code
- Files: report/submission/gemma-kimi-version/paper/main.tex
- Change: Wording and logic pass on the Gemma-Kimi report: fixed contradictory or overstated sentences (never-solved tasks vs 3,906 Phase 1 drafts; concurrency-four timing; conclusion hedging and peer-revision-only latency claim; team not manager at 2.6x; calibration vs development tasks); stated H1/H2 plainly; added an intro findings paragraph; merged the duplicate selection paragraphs in Related work and moved the cohort sentence to Data; defined SAIL and the ensemble once; named Kimi runs consistently; made the credentials sentence accurate; added the repository URL to Reproducibility.
- Reason: Make every claim match the results it rests on and read as a research paper before the Dec 7 submission.
- Validation: Each replacement matched exactly once; every \ref has a matching \label. Arithmetic in the text re-checked against tables. PDF NOT rebuilt (no LaTeX on this machine), so page count and the committed PDF are not yet updated. No model calls.

## 2026-12-06T20:26:09-05:00 — Mahir

- Entry ID: 8267dfca-af08-4ce9-9286-b4cd7abfebec
- Assistant: Claude Code
- Files: report/submission/gemma-kimi-version/paper/main.tex
- Change: Tone pass on the Gemma-Kimi report: lead with what each experiment showed and what the paper contributes (intro findings and contributions, abstract ending, results, discussion, conclusion), and phrase limitations as scope. No claim strengthened beyond the data; Limitations section retained.
- Reason: Present the work by what it established rather than by what did not help, before the Dec 7 submission.
- Validation: Each replacement matched exactly once; reworded claims re-checked against Tables 2-6 and the selector summary (Table 5 counts are on the 4,647 unique pairs). PDF NOT rebuilt (no LaTeX available), so page count and the committed PDF are not yet updated. No model calls.

## 2026-12-06T20:26:22-05:00 — Mahir

- Entry ID: 883afcf4-5f7c-4363-92af-0ca16e2537fb
- Assistant: Claude Code
- Files: .env, .env.example
- Change: Stopped tracking .env and replaced the four credential values in .env.example with blank placeholders (variable names and public base URLs kept). .env stays in .gitignore.
- Reason: Provider keys were committed to the repository; they must not remain in the tracked tree before course staff get access. Keys still need rotating because earlier commits keep the old values.
- Validation: No key-shaped strings remain in .env.example; .env removed from the index only. Keys NOT rotated by this change and history NOT rewritten.
## 2026-12-05T12:50:34-05:00 — Mahika

- Entry ID: 3b0a5f2c-2453-4591-b0c1-fb2579f880ae
- Assistant: Codex
- Files: core/types.py, providers/router.py, providers/checkpoints.py, tests/test_checkpoints.py
- Change: Preserve provider usage details for Kimi calibration
- Reason: Audit returned model, service tier, and reasoning-token breakdown on checkpoint replay
- Validation: SAIL routing and checkpoint tests passed without provider calls

## 2026-12-05T13:49:24-05:00 — Mahika

- Entry ID: b20b6c52-cf99-4f15-b6b8-c1a5ac23b5c1
- Assistant: Codex
- Files: core/config.py, providers/router.py
- Change: Add explicit low reasoning effort for Kimi calibration
- Reason: Default planning exhausted the 2000-token cap; the low-effort Task 2 probe returned three assignments
- Validation: Routing and checkpoint tests passed; offline request check verified low effort and unchanged stage cap

## 2026-12-05T16:18:35-05:00 — Mahika

- Entry ID: 8115f877-1996-49a4-9fcd-79ae43e43c81
- Assistant: Codex
- Files: analysis/kimi/fresh20-replicates.md
- Change: Record the three-replicate Kimi delegation comparison
- Reason: Preserve the task-paired accuracy and token results for the final report
- Validation: Verified 120 unique cells on 20 tasks; paired task bootstrap used 10000 resamples

## 2026-12-06T18:53:03-05:00 — Mahika

- Entry ID: ba9b892a-338f-4ed0-8def-39570fd593d8
- Assistant: Codex
- Files: results/kimi-mahika-low-fresh20.jsonl.sqlite3, results/kimi-mahika-low-fresh20-reps-2-3.jsonl.sqlite3
- Change: Publish Kimi fresh20 call-level SQLite checkpoints
- Reason: Let Mahir inspect prompts, worker replies, and provider token accounting across all three replicates
- Validation: SQLite integrity passed for both databases; verified 160 and 320 referenced calls have saved responses

## 2026-12-06T19:01:41-05:00 — Mahika

- Entry ID: 724a6b5f-20fe-44b8-889d-fbc6e46f16bc
- Assistant: Claude
- Files: results/kimi-mahika-low-fresh20.jsonl.sqlite3, results/kimi-mahika-low-fresh20-reps-2-3.jsonl.sqlite3
- Change: Published the two Kimi fresh-20 call checkpoints (replicate 1: 160 calls; replicates 2-3: 320 calls) as standalone SQLite databases on mahika/kimi-pilot-accounting.
- Reason: Mahir needs the call traces alongside the summary JSONL for review and reproducibility.
- Validation: PRAGMA integrity_check=ok on both (read-only); every (experiment_id, call_id) referenced in the JSONL matched a state='done' row with non-null response (160/160 and 320/320, zero missing); no active non-empty -wal. No new model calls.

## 2026-12-07T11:11:11-05:00 — Mahika

- Entry ID: 3920f8d5-46c9-47e4-9f7d-6ca010121d3a
- Assistant: Claude
- Files: report/submission/gemma-kimi-version/paper/main.tex, report/submission/gemma-kimi-version/Coding-Agents-Gemma-Kimi.pdf
- Change: Merged mahir/report-wording-fixes and kimi-pilot-accounting into gemma-kimi-report (kept both changelog histories), set per-author email addresses, reduced three figure widths so the main text fits in nine pages after the wording additions, and rebuilt the PDF.
- Reason: Combine the wording/tone fixes and Kimi data on the submission branch and keep the main text within the nine-page limit before the Dec 7 deadline.
- Validation: Rebuilt with TeX Live: 0 undefined references/citations, no overfull boxes, figures legible; Contributions (last main-text section) ends on page 9 with references on page 10. No new model calls.

## 2026-12-07T16:18:57-05:00 — Mahika

- Entry ID: c8355c1e-e295-41bc-9234-10583cd23542
- Assistant: Claude
- Files: report/submission/gemma-kimi-version/Team33_AI_Agents_Project_Report.pdf, report/submission/gemma-kimi-version/README.md
- Change: Renamed the final report PDF to Team33_AI_Agents_Project_Report.pdf and updated the README reference.
- Reason: Match the team's submission naming for the Canvas upload and repository.
- Validation: git mv preserves the file; README reference updated; no content change. No model calls.
## 2026-11-29T14:03:01-05:00 — Mahika

- Entry ID: 00fa2c69-d9e9-48b8-87f8-76e0a2d1efac
- Assistant: Codex
- Files: results/fresh20-shard-0.jsonl, results/fresh20-shard-0.jsonl.manifest.json
- Change: Record completed fresh 20-task experiment shard 0
- Reason: Publish paired reviewed single-agent and manager-team outcomes for strict shard merging
- Validation: Verified experiment ID, 24k budget, 20 unique cells, 10 complete task pairs, and shard manifest presence. Both systems passed the same five tasks.

## 2026-11-29T14:06:19-05:00 — Mahika

- Entry ID: 028e6097-81b3-40d6-8fbe-4975880bcce3
- Assistant: Codex
- Files: results/fresh20-shard-0.jsonl.sqlite3
- Change: Share fresh20 shard 0 SQLite checkpoint
- Reason: Give Mahir the call-level traces for offline analysis
- Validation: SQLite integrity check passed and all 80 call IDs referenced by the shard have saved responses
