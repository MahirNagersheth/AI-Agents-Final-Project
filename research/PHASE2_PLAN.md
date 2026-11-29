# Phase 2: why does coordination fail, and can resource allocation fix it?

Proposed protocol — November 28, 2026. Mahir requested increased research depth using remaining credits. This authorizes preparation of the expanded study, not a claim that its configurations, costs, task lists, or findings are already validated. This document is not a frozen executable manifest. Phase 1 remains unchanged. All new hypotheses are explicitly motivated by its observed results.

## Contribution and research questions

The intended contribution is a controlled account of how output allocation, independent revision, and peer communication affect multi-agent coding, plus a tested resource-allocation intervention. A positive result is not required. An explanation supported by controls is the deliverable; infrastructure volume and credit expenditure are not substitutes.

- RQ1 (budget): does increasing total output allowance reduce the high-N accuracy collapse and truncation?
- RQ2 (communication): with the same N, three stages, per-call caps, voting, and concurrency, does access to peer drafts improve over independent self-revision?
- RQ3 (intervention): does allocating more output to the final stage improve complete, correct solutions compared with uniform allocation?
- RQ4 (transfer): do the selected findings persist on fresh tasks and under controlled Modal latency measurement?

Task decomposability is a moderator, not evidence of actual task decomposition. The current agent writes whole-task solutions. Do not claim this study tests division of labor. A genuine manager-worker extension is secondary and must implement distinct assignments, integration, measured wall time, and fully charged planning/integration; the current scaffold is not an eligible research baseline.

## Evidence already available

Phase 1: 990 cells, 30 tasks, three replicates, B=6,000. Recorded output usage is 2,742,530 tokens; recorded input usage is 13,597,460. The 132-cell diagnostic rescore corrected 85 passes without regenerating model outputs. Preserve originals and disclose the correction. The separate Modal cohort has 132 cells across six tasks. Its selection clarification is recorded separately.

These are development data for Phase 2. They cannot be relabeled as fresh confirmation. Source changes, including the evaluator fix, require new experiment identities. Do not combine historical cells with new cells as though all conditions ran contemporaneously on a verified immutable SAIL model.

## Workstream A — offline mechanism audit (first)

Use saved transcripts/checkpoints where available; never regenerate missing drafts without labeling that as new inference.

1. Recover initial and revised candidates with task, replicate, agent, round, call ID, cap, finish reason, and artifact hash. Inventory availability first; report missing artifacts explicitly.
2. Evaluate candidates in the pinned sandbox. Cache exact duplicate code only within identical task/test/image identities; retain their distinct occurrence counts.
3. Count correct-to-incorrect and incorrect-to-correct transitions, truncation by stage, candidate diversity, voting ties, and whether a correct candidate existed but was not selected.
4. Report oracle candidate success only as a diagnostic upper bound. Hidden-test results must not enter the inference-time selection rule.
5. Review a fixed, documented sample of successes and failures across settings, with both teammates adjudicating evidence. Separate observable copying or lost code from speculative causal explanations. Review disagreements explicitly.

Deliverables: machine-readable transition/selection audit, representative annotated examples, and candidate-availability report. These may explain existing results without additional API expenditure, but Docker evaluation still consumes resources.

## Workstream B — controlled budget and communication study

Use all 30 existing tasks as a declared development cohort, with their approved labels and task-6 primary/sensitivity policy. Proposed grid:

| Dimension | Values |
|---|---|
| Total output ceiling B | 6,000; 12,000; 24,000 |
| Parallel candidates N | 2; 4; 8 |
| Replicates | 1; 2; 3 (not provider RNG guarantees) |
| Conditions | single; ensemble; independent self-revision; peer-coordinated revision |
| Revision stages | initial generation plus two revisions |
| Temperature / concurrency | 0.7 / 4 |

Single is run once per task/replicate/budget, not once for every N. This is ten settings per budget, hence **2,700 cells**, **26,730 model calls** absent retries, and **37.8 million maximum allocated output tokens**. Actual tokens may be much lower. This is an output ceiling, not a price estimate; input context, retries, and unknown charges must be counted separately.

Independent self-revision uses the same own-draft/instruction structure as peer coordination but omits peer drafts. Both allocate B/(3N), including deterministic integer remainders, and use identical selection and concurrency. This contrast estimates the practical effect of adding peer context, including its input-token cost; it does not isolate semantic information at identical input length.

Run the fresh B=6,000 anchors with the new controls and fixed evaluator. Historical rows are context, not substitutes. Record provider account and execution block; balance/randomize condition order within blocks using a saved schedule to reduce time/account confounding. Assign nonoverlapping cells using explicit shard manifests.

Freeze exact model, prompts, source, evaluator, capabilities, schedule, and task hashes before execution. Check context and output limits: a 24,000-token ceiling cannot silently be requested from an 8,192-context serving configuration. Verify output support and worst-case peer-prompt sizes, increase serving context only if feasible, or revise the entire proposed grid before freezing. Never silently cap one condition or drop peers to make a request fit.

Preflight: six deterministically chosen development tasks, both strata, B=6,000/24,000, N=4, one replicate, four conditions = **48 cells**, maximum **720,000 output tokens**. These are explicitly calibration runs with separate identities and not reused as confirmation. Measure tokens, rate limits, request feasibility, evaluator health, wall time, and provider charges where available. Freeze the full protocol only after resolving failures.

## Workstream C — targeted intervention

Test a simple, interpretable final-stage-weighted allocation: 25% of B to initial drafts, 25% to first revisions, and 50% to final revisions, split evenly across agents with deterministic remainder handling. No hidden tests or reference outputs are visible to agents. Uniform allocation remains the control.

At N=4 and B=12,000/24,000, run both independent and peer revision with weighted allocation: **30 tasks × 3 replicates × 2 budgets × 2 conditions = 360 additional cells**, at most **6.48 million output tokens**, **4,320 calls**. Uniform controls come from Workstream B only if exact non-strategy identities and execution-block compatibility match; otherwise run contemporaneous controls. This two-by-two comparison separates allocation effects from peer-access effects better than comparing an improved policy only against the original weakest baseline.

This intervention is proposed before new Phase 2 outcomes. It may fail; report it regardless. Do not search unlimited strategies on the same tasks and present the winner without disclosing the search.

## Workstream D — held-out confirmation

Target **60 new tasks**, excluded from all Phase 1 and development data. Freeze a reproducible sampling frame and selection seed; document dependency/reference validation and pre-outcome exclusions. Validate reference and negative-control behavior before any candidate generation. Both teammates review structural labels without seeing model outcomes. Seek coverage across task/library types rather than handpicking favorable examples; if eligible tasks are fewer than 60, document the limitation before running.

Confirm four methods at one fixed N/budget: single, ensemble, independent revision, and peer revision. Select the revision allocation on development data only: highest task-mean peer accuracy across the prespecified N=4 configurations; break ties by lower actual output use, then lower ceiling, then uniform allocation. Match independent revision's allocation to the selected peer policy. Preserve all development results. This selection rule and resulting exact configuration must be committed before held-out generation.

**60 tasks × 3 replicates × 4 settings = 720 cells**; at B=24,000, maximum **17.28 million output tokens**. The primary confirmatory contrast is peer revision minus independent revision. Also report comparisons with ensemble and single. Report paired task-cluster intervals and multiplicity-adjusted inference if testing multiple confirmatory superiority claims. Treat stratum interactions as exploratory unless power justifies a prespecified confirmatory test. Do not infer an interaction from significance in one stratum but not the other.

Sixty tasks is a planning target, not a power guarantee. Use development variation to report expected interval width or minimum detectable effects before freezing. Extra replicate IDs do not replace more independent tasks. No optional stopping based on significance, no post-result task swaps, and no test-driven retuning on confirmation tasks.

## Workstream E — controlled latency confirmation

Preselect **18 held-out tasks**, stratified using approved labels, before seeing their outcomes. Use three replicates of the same four confirmation settings: **216 cells**, maximum **5.184 million output tokens** at B=24,000. This is a separate Modal cohort, not pooled with SAIL. A single host owns the warmed endpoint; the other teammate must not launch a duplicate latency run.

Pin weights, vLLM image, GPU, context, concurrency, warm-up and idle policy. Archive warm-up evidence. Interleave conditions in a saved balanced order; record queueing and actual solve wall time. Exclude checkpoint-replay timing by rule, never treat it as new latency. Report accuracy alongside time, actual input/output tokens, service failures, and GPU runtime. Stop the deployment when finished.

If larger context or the 18-task cohort cannot fit the deadline or verified remaining budget, reduce this extension prospectively; retain the completed six-task cohort with its limits. Do not sacrifice the primary mechanism controls simply to run a larger latency grid.

## Resource envelope and staged execution

The user authorizes greater depth, not an obligation to exhaust credits. The November 16 balances are historical; verify remaining balances and applicable billing units separately for both accounts before full runs. Do not assume credits equal dollars or transfer between providers. Fireworks is not interchangeable with SAIL; introducing another model/provider creates a separate study.

Planned maximum output allocation, excluding additional control reruns and retries:

| Stage | Cells | Maximum output tokens |
|---|---:|---:|
| Calibration | 48 | 720,000 |
| Budget/control development | 2,700 | 37,800,000 |
| Weighted-allocation intervention | 360 | 6,480,000 |
| Fresh-task confirmation | 720 | 17,280,000 |
| Modal confirmation | 216 | 5,184,000 |
| Total | 4,044 | 67,464,000 |

The proposed maximum output envelope is about 24.6 times Phase 1's actual output usage; those are different quantities, not a forecast of 24.6 times the bill. Input growth can dominate at high N. Use calibration to produce per-account token/cost/runtime estimates and a hard spend ledger before scaling. Reserve 20% of verified usable balances for recovery and final validation; spend estimates must fit the remaining envelope. Enforce a retry cap, stop on uncertain billing rather than blind retry, fail closed on evaluator/infrastructure failure, and checkpoint completed calls. No recurring monitoring is required; use bounded runs and review summaries at stage boundaries.

Do not launch the full cross-product merely because this document exists. Required gates are executable configuration, tests, task/reference checks, matching prepare-only identities, measured capability/cost feasibility, and no overlapping teammate assignment. Continue all authorized preparation without asking for repetitive permission. If verified resources cannot support the envelope, reduce grid breadth before adding more models or repetitions.

## Owners and deliverables

| Area | Lead | Reviewer |
|---|---|---|
| Independent-revision control and allocation intervention | Mahir | Mahika |
| Transcript/transition audit and interpretation | Mahir | Mahika |
| Fresh-task loader, label audit, reference validation | Mahika | Mahir |
| Runner identities, experiment schedules and strict merges | Mahika | Mahir |
| SAIL development/confirmation | Both, disjoint registered shards | Both |
| One Modal confirmation deployment | Mahika | Mahir |
| Report, figures, poster, explanation rehearsal | Both | Both |

Assignments are proposed coordination responsibilities, not claims that Mahika has accepted or started new runs. Changes to her owned files go through PR review.

## Course deliverables and calendar

Official guidance checked November 28: https://www.cmu-agents.com/#/project . Research should target a focused workshop-level contribution, with meaningful experiments and analysis. Training is not mandatory and negative results are valid when investigated. Report: ACL-format LaTeX PDF, target 6–9 main-text pages, maximum nine; references/appendix excluded. Required content includes abstract, introduction, related work, data, method, results, discussion, conclusion/future work, limitations, ethics, and team contributions. Repository access must work for course staff.

November 28: protocol, control implementation, offline audit, fresh-task preparation. November 29: calibration and bounded development blocks if ready. November 30: primary analysis/intervention and confirmation freeze if ready. Poster sessions December 1/3: prepare and print for the team's assigned session, leaving enough printing time; present only completed evidence and clearly mark pending extensions. Report due December 4 at 11:59 PM, with the course's allowed extension through December 7. The schedule is a target, not a guarantee all proposed cells finish; keep a complete submission from Phase 1 plus completed Phase 2 blocks at all times.

Minimum substantive improvement before closing research: peer/no-peer controls at at least two feasible budgets, stage-level failure/selection analysis, explicit reporting of the intervention outcome, and confirmation if feasible. Prioritize these over a second model, training, or adding a tool-use benchmark late in the project. A failed or incomplete extension must be disclosed, not hidden behind the original result.
