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
| Phase 3 SAIL | 20 fresh eligible tasks × 2 reviewed systems = 40 cells at 24k. Both authors contributed 20 cells. |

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

**Decomposability (H2).** Approved labels divide these tasks into 14 decomposable and 16 monolithic. At 24k and N=16 the peer-minus-ensemble gap was −4/14 on decomposable tasks and −2/16 on monolithic tasks. At N=8 it was zero in both groups. These descriptive contrasts do not establish a stratum-dependent crossover. Phase 3 then tested explicit division of labor on 20 fresh tasks.

## Phase 3: Explicit delegation on fresh tasks

The executed Phase 3 comparison assigned a manager three workers with separate implementation tasks, then compared it with one coding agent. Both systems received a final review step and the same 24k output cap. Mahika and Mahir each ran 10 of the 20 eligible tasks under both conditions. The team passed 13/20 and the single agent passed 12/20. Both passed 12 tasks, both failed seven, and the only discordant task was 843. Its published sentence-length check depends on a random draw and a word-count requirement absent from the prompt. The paired difference was +5 percentage points (exact McNemar p = 1.0). [Frozen grid](research/FRESH20_GRID.md) · [Merged results and case traces](https://github.com/MahirNagersheth/AI-Agents-Final-Project/tree/546a937/analysis/fresh20)

The team used more input and output on every task. It averaged 2.59 times the single agent's output and used a median of 1,081 extra output tokens per task. Across both systems, the final review consumed 16,861 of 50,969 output tokens (33.1%). It edited 22 of 40 programs, with zero changes to the published-test verdict. An earlier Phase 3 proposal considered a 60-task weighted-allocation study. The final frozen study answers the explicit-delegation question on 20 tasks.

## Scope and delivery

Phase 1 established accuracy and deployment-specific latency baselines (990 accuracy and 132 timing cells). Phase 2 tested budget and peer access (480 cells at each of two budgets). Phase 3 tested fresh-task delegation (40 cells). Together these studies comprise 2,122 scoring cells. Both teammates contributed 995 accuracy cells apiece, and Mahika ran the 132-cell timing cohort. Pilot, calibration, and Docker replays have separate diagnostic roles.

The [report, print poster, and editable sources](report/submission/) cover all three phases. The source archive includes the underlying outcome tables and token accounting. A [proposed second-model replication](research/KIMI_REPLICATION.md) addresses transfer to Kimi; it is outside these reported Gemma results.

## Reproduce

From the repository root, run `python analysis/phase2/summarize.py` and `python analysis/phase2/plot.py` (matplotlib required for the plot). The summary script strictly merges the four published shards by budget, verifies cell coverage, pairs identical task sets, and writes input hashes, counts, truncation, usage, interval estimates and stratum differences. [Machine-readable results](analysis/phase2/summary.json) · [Phase 1 scoring overlay](analysis/process_error_audit/summary.json)
