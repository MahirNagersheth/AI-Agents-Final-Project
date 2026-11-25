# Mahir / Mahika branch reconciliation — November 23, 2026

Merged Mahika's 32b5135 into mahir/checkpointed-account-handoff for one combined
review PR. Both histories and Mahika's original changelog entry are preserved.
No main-branch merge, paid inference or cloud deployment was performed.

| Contribution | Combined implementation |
|---|---|
| Independent N ensemble budget fix | Keep separate runs plus exact remainder allocation, positive budget/N checks, measured usage and shared concurrency from the tested harness. |
| BigCodeBench loader/frozen tasks | Preserve all 30 tasks in bigcodebench_frozen.json. mahika_candidate.json pins their bytes; unified loader strips the known unittest wrapper and never sends reference fields. |
| Freeze helper | Offline snapshot importer with no-overwrite behavior; official releases still use prepare_benchmark.py. Unverified heuristic strata stay unknown until reviewed. |
| Significance analysis/report | Preserve significance_report interface using matched task/seed effects and task-cluster CIs; single uses N=1. No uncentered-bootstrap p-values or adjusted multiple-N significance claim. |
| Headless evaluation | Set MPLBACKEND=Agg inside the bounded Docker executor, retaining isolation and environment filtering. |
| Modal deployment/endpoint key | Retain scaffold and support explicit endpoint/proxy modes across managed and direct calls. Remove SDK-secret fallback, shell interpolation and unsupported vLLM pin. Require verified image/model pins before deployment. |

The original secondary fixed-per-sample helper is not included in the primary
registry: it reported allocated rather than measured usage and lacked valid
latency. The study remains single/ensemble/coordinated at fixed total ceilings.

Mahika's committed 30 tasks are candidates, not an approved sweep. Their snapshot
has a recorded hash and source commit, but its upstream revision is not independently
verified. Network/library-heavy tasks need reference validation inside an expanded
pinned image. Existing five-task pilot and its validation remain separate.
Do not promote library-count heuristics into the H2 labels without review.

No external PR approval/comment has been sent. Review the combined PR, then merge
it to main once both teammates agree; Mahika's PR will be included by ancestry.
Remaining deployment settings are documented in MODAL_DEPLOYMENT.md.

Validation: 35 offline tests pass, including endpoint/proxy credential selection,
SDK fallback rejection, pinned deployment config and argument boundaries,
30-task loading without reference leakage, and matched-seed report behavior.
The 42-cell stub check resumes byte-identically. All 30 imported test suites
parse; their full dependency/reference execution is still pending. The existing
five-task Docker validation passes 31 reference tests, rejects five negative
controls and passes isolation/timeout probes. Evidence is recorded in
validation/evaluator-integration.json. No API calls or cloud deployment ran.
