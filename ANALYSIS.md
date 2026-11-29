# When does coordinated parallelism break even on coding tasks?

Increasing the output ceiling from 6,000 to 24,000 tokens let eight-agent peer revision solve 15 of 30 tasks, up from two. At the higher budget the ensemble solved the same 15 tasks. At sixteen agents, peer revision recovered to nine passes while the ensemble reached fifteen. Across both budgets we found no tested agent count at which peer revision demonstrably outperformed both baselines. The separate six-task timing study found coordination slower at every tested group size.

## Question and evidence

We compared a single Gemma-4-31B-it answer, independent samples with exact-code voting, and two rounds of coordinated revision followed by the same vote. Phase 2 added self-revision, in which each agent sees its own previous answer. Peer revision also exposes other agents’ drafts and asks the agent to critique them. At N=1 there is no peer to consult. Each group receives the same total output ceiling B. Ensemble candidates receive B/N tokens per call and revision candidates approximately B/(3N). Actual usage varies. All agents solve the entire task.

| Evidence | Size and purpose |
|---|---|
| Phase 1 SAIL | 30 approved BigCodeBench tasks × 3 replicates × 11 settings = 990 cells at 6k. Primary accuracy sweep. |
| Phase 1 Docker replay | All 450 coordinated cells. Measures changes between draft stages and checks which candidate the vote selected. |
| Phase 1 Modal | Six preselected tasks × 2 replicates × 11 settings = 132 timed cells. One warmed A100-80GB deployment, concurrency four. |
| Phase 2 SAIL | Same 30 tasks × 1 replicate × 16 settings = 480 cells **per budget**, 960 total. Both budgets have complete, disjoint teammate shards. |

SAIL replicate IDs are local labels. The provider does not expose a pinned model revision. The Phase 2 observations at each budget were collected in separate runs. Only the Modal cohort supports deployment timing comparisons.

## Phase 1 — audited accuracy, revisions and latency

| Passes as a percentage | N=1 | N=2 | N=4 | N=8 | N=16 |
|---|---:|---:|---:|---:|---:|
| Single | 50.0 | — | — | — | — |
| Ensemble | 48.9 | 50.0 | 50.0 | 50.0 | 37.8 |
| Coordinated | 46.7 | 48.9 | 34.4 | 5.6 | 0.0 |

The original evaluator recorded 132 consecutive process errors as failures. Replaying those saved answers against the frozen tests and image recovered 85 passes, moving the single baseline from 40% to 50%. The exact historical cause is uncertain. The primary analysis retains task 6 with its published fixture. Excluding it yields the same crossover conclusion. The evaluator fix applies to subsequent runs. At N=4, the audited coordinated-minus-ensemble gap was −15.6 percentage points (pointwise 95% task-bootstrap interval −28.9 to −4.4). [Scoring audit](analysis/process_error_audit/REPORT.md)

Across 5,580 observed agent-level transitions, revision broke 205 of 790 passing drafts (26.0%) and repaired 7 of 4,790 failing drafts (0.15%). The final vote missed an available passing final candidate in two of 450 cells. The denominators matter because failed drafts greatly outnumbered passing drafts. These transitions share agents, rounds and tasks. They describe the behavior of the 6k peer policy. [Draft audit](analysis/draft_audit/REPORT.md)

| Mean solve time in seconds, Modal | N=1 | N=2 | N=4 | N=8 | N=16 |
|---|---:|---:|---:|---:|---:|
| Ensemble | 19.34 | 19.67 | 20.17 | 40.50 | 71.74 |
| Coordinated | 65.23 | 71.18 | 72.23 | 98.30 | 114.40 |

Single averaged 23.53 seconds. Peer revision took 1.6–3.6 times as long as the matching ensemble. Both achieved 7/12 passes through N=4. At N=8 and 16, coordinated scored 0/12 and ensemble retained 7/12. This addresses H1 on the six-task deployment at 6k. A 24k latency comparison remains open. [Modal analysis](report/figures/modal_analysis.json) · [Mahika’s cohort selection clarification](configs/LATENCY_SELECTION_CLARIFICATION.md)

## Phase 2 — full 6k and 24k results

Counts are passes out of 30. Each entry shows **6k → 24k**. The Phase 2 single-agent result at 6k was 13/30, while the three-replicate Phase 1 baseline was 50%.

| Condition | N=1 | N=2 | N=4 | N=8 | N=16 |
|---|---:|---:|---:|---:|---:|
| Single | 13 → 14 | — | — | — | — |
| Ensemble | 15 → 15 | 16 → 16 | 15 → 14 | 15 → 15 | 11 → 15 |
| Peer revision | 15 → 13 | 14 → 15 | 10 → 14 | 2 → 15 | 0 → 9 |
| Self-revision | 15 → 14 | 13 → 16 | 10 → 14 | 3 → 13 | 0 → 11 |

![Phase 2 task pass counts for the same 30 tasks at each budget](report/figures/phase2_budget.png)

**Accuracy against the ensemble.** Paired effects below are peer minus ensemble in percentage points. Mahika’s analyzer averages within task, pairs by task ID, and resamples 30 tasks 10,000 times with seed zero. Intervals are pointwise and exploratory across the tested settings.

| N | 6k difference [95% interval] | 24k difference [95% interval] |
|---:|---:|---:|
| 1 | 0.0 [−10.0, +10.0] | −6.7 [−16.7, 0.0] |
| 2 | −6.7 [−16.7, 0.0] | −3.3 [−13.3, +6.7] |
| 4 | −16.7 [−30.0, −3.3] | 0.0 [−10.0, +10.0] |
| 8 | −43.3 [−60.0, −26.7] | 0.0 [0.0, 0.0] |
| 16 | −36.7 [−53.3, −20.0] | −20.0 [−33.3, −6.7] |

At 24k and N=8 both methods passed exactly the same tasks, so resampling the observed pairs always returns zero. With one generation replicate, this interval cannot quantify how a new generation would differ. At 24k, peer revision exceeded single by one task at N=2 and N=8. Neither pointwise interval excluded zero.

**Peer access.** The peer-minus-self difference ranged from −3.3 to +3.3 points at 6k and from −6.7 to +6.7 at 24k. Every interval included zero. At 24k, the difference was +6.7 [0.0, +16.7] at N=8 and −6.7 [−16.7, 0.0] at N=16. These data support no detectable accuracy benefit from peer access in the tested settings. Establishing practical equivalence would require a prespecified margin and enough precision.

**Budget pressure.** At N=8 the larger budget raised peer revision accuracy by 43.3 points [+26.7, +60.0] and self-revision by 33.3 [+16.7, +50.0]. Cells with at least one truncated peer-revision call fell from 29/30 to 0/30. At N=16 they fell from 30/30 to 19/30 as peer accuracy rose by 30.0 points [+13.3, +46.7]. This combination supports per-call output pressure as a contributor to the 6k collapse. Both budgets used uniform stage allocation. The runs cannot determine which revision stage benefits most from extra output.

**Resource use.** At 6k and N=1, the ensemble averaged 347 output tokens per cell versus 1,170 for self-critique in the coordinated condition. At N=16 the corresponding means were 4,938 and 5,993. Revision output includes generated solution code. Peer message bytes, input usage and output usage measure different resources. Dollar costs remain unknown.

**Decomposability (H2).** Approved labels divide these tasks into 14 decomposable and 16 monolithic. At 24k and N=16 the peer-minus-ensemble gap was −4/14 on decomposable tasks and −2/16 on monolithic tasks. At N=8 it was zero in both groups. These descriptive contrasts do not establish a stratum-dependent crossover. Testing explicit division of labor would require agents assigned distinct subtasks.

## Scope and delivery

The completed contribution is a fixed-budget baseline comparison, a matched peer-access control, a two-budget sensitivity study, a functional draft audit and a deployment-specific timing measurement. The selected tasks, one model, hosted revision uncertainty, single Phase 2 replicate and repeated use of the development cohort limit generalization. The 12k intermediate grid, final-stage-weighted allocation, fresh-task confirmation and expanded Modal cohort in the Phase 2 plan remain proposals. The current evidence can support a submission even if those extensions do not finish. [Research plan](research/PHASE2_PLAN.md)

| Deliverable | What is ready | What remains |
|---|---|---|
| Research report | Audited scores, paired effects, budget comparison, draft transitions and Modal timing | Integrate this analysis into the ACL LaTeX paper. Complete verified related work, concrete examples, ethics, limitations and both authors’ contributions. Compile and review the 6–9-page main text and submit the PDF. |
| Poster and presentation | Budget comparison figure, accuracy and latency figures, revision counts | Assemble and print the poster for the assigned Dec 1 or 3 session. Both teammates should be able to explain the controls, correction and uncertainty. |
| Reproducibility | Four Phase 2 shards and manifests, frozen task labels, both audit reports and analysis code | Check staff access through a credential-free submission copy and verify final report numbers against the archived results. |

The course report is due Dec 4 at 11:59 PM. [Course guidance](https://www.cmu-agents.com/#/project)

## Reproduce

From the repository root, run `python analysis/phase2/summarize.py` and `python analysis/phase2/plot.py` (matplotlib required for the plot). The summary script strictly merges the four published shards by budget, verifies cell coverage, pairs identical task sets, and writes input hashes, counts, truncation, usage, interval estimates and stratum differences. [Machine-readable results](analysis/phase2/summary.json) · [Phase 1 scoring overlay](analysis/process_error_audit/summary.json)
