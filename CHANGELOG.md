# Shared change log

Both teammates' assistants append an entry for each completed batch of edits.
Times use America/New\_York with an explicit UTC offset. Each entry records the
human teammate, assistant, changed files, change, rationale, and validation.
Never include API keys or other secret values. See AGENTS.md for the workflow.

Logging begins with this setup; older work is available in Git history and has
not been retroactively attributed to an assistant.

## 2026-11-16T17:27:18-05:00 — Mahir

* Entry ID: 53a69419-3e32-4c87-bec5-e9be308e4b0e
* Assistant: Codex
* Files: PLAN.md, PLAN\_VALIDATION.md, AGENTS.md, CLAUDE.md, .cursor/rules/change-log.mdc, scripts/log\_change.py, CHANGELOG.md, README.md
* Change: Validated and corrected the experiment plan; added shared change logging and assistant instructions.
* Reason: The original sample-reuse and timing assumptions undermine fixed-budget comparisons. Both teammates need an attributed record of edits, rationale, and validation.
* Validation: Reviewed all scaffold modules and prior 60-cell stub evidence; verified log helper CLI, Mahika attribution, entry formatting and timezone offset; git diff --check passed. No paid API calls or experiment-code changes.

## 2026-11-16T17:28:02-05:00 — Mahir

* Entry ID: 04fe6c36-171d-4c7f-8c26-5a7e2a93db14
* Assistant: Codex
* Files: README.md, PLAN.md, CHANGELOG.md
* Change: Recorded Mahir and Mahika credit balances and updated combined provider totals in README and plan.
* Reason: Use the supplied account balances for pilot and sweep planning instead of the outdated Modal estimate; preserve account-level accounting.
* Validation: Verified sums: Sail 1000, Modal 451.5, Fireworks 400. Balances are user-reported; no provider calls made. git diff --check passed.

## 2026-11-16T17:33:14-05:00 — Mahir

* Entry ID: 052e2e46-a17c-4ab3-ad11-da01f55952a7
* Assistant: Codex
* Files: .agents/skills/start/SKILL.md, .claude/commands/start.md, .cursor/commands/start.md, AGENTS.md, README.md, CHANGELOG.md
* Change: Added shared start skill and Cursor/Claude command wrappers, with Codex instruction routing.
* Reason: Give both teammates a consistent context-loading workflow using current plans, change history, Git state, and relevant implementation before starting work.
* Validation: Skill creator quick\_validate passed; git diff --check passed. Command wrappers reference the shared skill. Client command-menu discovery has not been tested.

## 2026-11-22T19:59:46-05:00 — Mahir

* Entry ID: 9d712796-4d29-42eb-ad80-1e938134e92a
* Assistant: Codex
* Files: agents/coordinated.py, tests/test\_coordinated.py, CHANGELOG.md
* Change: Started coordinated-agent implementation: bounded concurrent rounds, own-draft retention, and measured solve wall time.
* Reason: GitHub main was unchanged at 0cf8c8d. Sequential calls and synthetic latency prevented measuring parallelism; round barriers and stable agent order preserve consistent revision state.
* Validation: Three offline unittest cases passed, covering overlapping calls, round barriers, stable ordering, own-state retention, cap=1, timing, invalid inputs and provider error propagation. git diff --check passed. Budget fairness and coordination accounting remain pending; no API calls.

## 2026-11-22T20:09:27-05:00 — Mahir

* Entry ID: d3cb409c-d02c-4367-a555-41b2312a2d7c
* Assistant: Codex
* Files: core/config.py, scripts/run\_pilot.py, scripts/run\_sweep.py, tests/test\_account\_selection.py, PLAN.md, ACCOUNT\_HANDOFF.md, CHANGELOG.md
* Change: Selected Gemma 4 12B IT for pilot validation, limited default runs to three primary conditions, and added independent provider account selectors and handoff requirements.
* Reason: Prioritize a feasible study and support cumulative use of separate teammate credits without silently changing models or assuming Modal resources migrate with credentials.
* Validation: Five offline tests passed and git diff --check passed. Read-only Sail models request confirmed candidate availability. Consulted provider/model documentation. No inference or deployment performed; automatic exhaustion recovery, Modal migration, and Fireworks model compatibility remain unimplemented or unverified.


### 2026-11-23T13:16:48-05:00 — Mahika

* 
* \- Entry ID: e24a7769-23d6-48e5-b2f1-d7bee71c113c
* \- Assistant: Claude
* \- Files: tasks/loader.py, tasks/bigcodebench\_frozen.json, agents/ensemble.py, agents/single.py, agents/\_\_init\_\_.py, eval/metrics.py, eval/executor.py, providers/router.py, scripts/freeze\_benchmark.py, scripts/deploy\_modal\_vllm.py
* \- Change: Implemented BigCodeBench subset loading from a committed frozen file (reference reconstructed as signature plus body; unittest tests wrapped). Corrected ensemble and single-agent accounting to a matched total output-token budget per N with real concurrent wall-clock timing; removed the subsample shortcut from the primary sweep. Added paired bootstrap significance analysis (per-N CIs, p-values, Cohen's dz), a significance-aware break-even, and per-decomposability-stratum breakdowns. Forced headless matplotlib in the executor so plotting tasks cannot open a window or block. Added a Modal vLLM deploy script and fixed the Modal endpoint authentication in the shared router to use a dedicated per-account endpoint key with backward-compatible fallback.
* \- Reason: The loader was an unimplemented stub blocking the pilot; the subsample shortcut under-spent the budget at smaller N; the single agent was capped below the ensemble budget; results need uncertainty, not point estimates; matplotlib tasks froze the run; and the latency half needed a self-hosted endpoint with correct auth.
* \- Validation: BigCodeBench canonical solutions pass their own tests in stub mode (0.60 pass over 30 tasks); matched budget verified (total tokens equal across N); significance report verified on synthetic data with a planted crossover; headless executor runs a plotting task in under a second with no window; stub pipeline intact after the router change; all files compile. No API calls, no deployment.
* \- Note: providers/router.py is co-owned; coordinate with Mahir (PR) before pushing to main.



## 2026-11-23T13:19:48-05:00 — Mahika

- Entry ID: 8581a0a4-8a43-4c73-aa1c-90b81e84beda
- Assistant: Claude
- Files: tasks/loader.py, tasks/bigcodebench_frozen.json, agents/ensemble.py, agents/single.py, agents/__init__.py, eval/metrics.py, eval/executor.py, providers/router.py, scripts/freeze_benchmark.py, scripts/deploy_modal_vllm.py
- Change: BigCodeBench loader from a frozen file, matched total-budget ensemble and single-agent accounting with real concurrent timing, paired bootstrap significance analysis with per-stratum break-even, headless matplotlib executor, and a Modal vLLM deploy script with a per-account endpoint-auth key in the shared router
- Reason: Loader was an unimplemented stub blocking the pilot; the subsample shortcut under-spent the budget at smaller N; single agent was capped below the ensemble budget; results need uncertainty not point estimates; matplotlib tasks froze the run; and latency needed a self-hosted endpoint with correct auth
- Validation: Canonical solutions pass their own tests in stub mode at 0.60 over 30 tasks; matched budget verified equal across N; significance verified on a synthetic planted crossover; headless executor runs a plotting task in under a second; stub pipeline intact after router change; all files compile; no API calls
