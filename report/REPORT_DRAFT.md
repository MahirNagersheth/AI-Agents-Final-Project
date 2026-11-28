# When does coordinated parallelism break even?

Mahir Nagersheth and Mahika Gunjkar

Working draft, November 28, 2026. Numerical results include the disclosed evaluator audit below. Related-work citations, course-format review, and teammate review remain outstanding.

## Abstract

We compare single-agent coding, independent sampling with exact-code voting, and coordinated revision under a shared 6,000-output-token ceiling. A 30-task BigCodeBench study with three replicates per setting produced 990 observations on SAIL using Gemma-4-31B-it. After diagnostic rescoring of 132 infrastructure-affected evaluations, single-agent accuracy is 50.0%; coordinated accuracy is 46.7%, 48.9%, 34.4%, 5.6%, and 0% at N=1,2,4,8,16. Paired task-bootstrap intervals indicate lower coordinated accuracy from N=4 onward. In a separate six-task Modal cohort, coordination is slower than independent sampling at every tested N and provides no observed accuracy gain. We observe no accuracy or latency break-even in these tested configurations. The findings concern this allocation and revision policy, not multi-agent systems generally.

## Research question

Parallel coding can improve coverage through independent attempts, but coordinating those attempts adds model calls, shared context, and revision stages. Under a fixed output ceiling, larger groups also receive less output per call. We ask whether coordination provides an accuracy or latency advantage over single-agent solving and independent sampling, and whether structural task decomposability changes that pattern. H1 anticipates that latency benefits may precede accuracy benefits; H2 anticipates a decomposability-dependent crossover. Neither hypothesis is established by these observations.

Related work must be added with verified citations before submission; this draft does not claim novelty over unreviewed literature.

## Methods

The primary cohort contains 30 frozen tasks: 14 labeled decomposable and 16 monolithic. Labels use a structural rubric and teammate approval. The primary analysis retains task 6 with published tests; a sensitivity analysis excludes it because a fixture issue was identified after the pilot. This discovery timing is disclosed rather than described as an outcome-blind exclusion.

Each task has three replicate identifiers and eleven settings: single at N=1, and ensemble and coordinated at N=1,2,4,8,16. Temperature is 0.7, concurrency is capped at four, and each setting has a 6,000-output-token ceiling. Independent sampling allocates the ceiling across N calls; coordination allocates it across N agents and three stages (initial generation plus two revision rounds). Thus coordinated per-call caps fall from 2,000 to 125 tokens. Coordinated N=1 is self-revision. Exact-code voting selects the final answer, breaking ties by earliest index; tests are not used as a selection oracle. Equal ceilings do not imply equal actual usage or equal input budgets.

Both SAIL shards use `google/gemma-4-31B-it` and identical study declarations. `sail-unreported-revision-study-v1` and `sail-hosted-unreported-study-v1` are explicitly unverified provider-provenance placeholders. SAIL rejects the seed argument, so replicate labels do not guarantee controlled provider randomness. The two shards cover disjoint cells on separate accounts.

Evaluation uses the shared AMD64 image `sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9` with a 30-second timeout. Original manifests and results remain immutable. The accuracy experiment ID is `29569b23ea53a9a9e0eedd54701179b02b5af13ddfa86f940186f6d02fc97d7f`.

We average replicates within tasks and bootstrap tasks for pointwise 95% intervals (2,000 resamples). Comparisons pair settings by task and replicate. These exploratory intervals are not adjusted for multiple comparisons; intervals containing zero do not establish equivalence. A formal interaction analysis would be needed to establish a decomposability effect.

### Separate latency cohort

Modal contributes 132 observations: six tasks, two replicates, and the same eleven settings. Timing measures solving, excluding evaluation. These rows are latency-eligible and contain no checkpoint replay timings. SAIL timings are excluded, and the providers are not pooled. The Modal deployment declares one A100-80GB, BF16, maximum concurrency four, model revision `842da3794eaa0b77d5f08bae87a17459d91ff475`, and serving identity `modal-gemma4-31b-a100-80gb-endpoint-v1`. The exact SAIL weights cannot be verified against that revision.

**Latency cohort selection (clarification, 2026-11-28).** The six-task latency cohort (BigCodeBench/0, 1, 2, 13, 39, 42) was chosen by a deterministic rule — the three lowest-ID tasks in each decomposability group — applied to the labels in the data file (bigcodebench_frozen.json). That labeling was later found to disagree with the approved manifest labels (research_frozen.json) on 15 of 30 tasks. The task set is fixed and was committed before any latency results were observed (configs/latency_preregistration.json). All stratified analysis uses the approved manifest labels, under which the six tasks split 3 decomposable (2, 13, 39) and 3 monolithic (0, 1, 42). The rule as originally worded does not reproduce this exact set under the approved labels; the governing fact is the fixed, pre-committed task set, not the rule text. See the [dated clarification](../configs/LATENCY_SELECTION_CLARIFICATION.md).

## Evaluator audit and correction

The original accuracy results contain 132 `process_error` evaluations, all in one contiguous block on Mahir's shard. Evaluation durations were only 0.262–0.388 seconds. The original harness discarded the return codes and stderr needed to identify the historical cause. A disconnected Docker CLI returns exit code 1, which that harness could mistakenly score as an incorrect solution.

We replayed the saved code for all 132 affected cells against the same tests, image, driver, isolation, and timeout, making no model calls. Outcomes were 85 passes, 22 syntax failures, and 25 test failures. No replay produced a process error. This supports an infrastructure interruption explanation but does not prove the exact historical cause. The reported correction overlays these evaluations only; the other 858 evaluations are not replayed. It is diagnostic rescoring, not an independent replication. Candidate or test nondeterminism remains possible.

The original single-agent score was 40.0%; corrected scoring gives 50.0%. We preserve both datasets and the audit trail. The proposed evaluator fix stops on an unverified Docker verdict, retaining a bounded diagnostic, instead of silently counting it as a model failure. That code changes the identity of future experiments and must not be used to resume the old experiment implicitly.

## Accuracy results

Each row below summarizes 90 observations. The single baseline is 50.0%.

| N | Ensemble accuracy | Coordinated accuracy | Coordinated minus single, percentage points (95% CI) |
|---|---:|---:|---:|
| 1 | 48.9% | 46.7% | −3.3 [−13.3, +4.4] |
| 2 | 50.0% | 48.9% | −1.1 [−7.8, +5.6] |
| 4 | 50.0% | 34.4% | −15.6 [−27.8, −5.6] |
| 8 | 50.0% | 5.6% | −44.4 [−62.2, −28.9] |
| 16 | 37.8% | 0.0% | −50.0 [−68.9, −33.3] |

Coordination also underperforms the matching ensemble from N=4 onward: differences are −15.6, −44.4, and −37.8 percentage points, with corresponding intervals [−28.9, −4.4], [−62.2, −28.9], and [−55.6, −21.1]. There is no observed accuracy crossover. Excluding task 6 leaves 29 tasks and 957 observations, raises the single score to 51.7%, and does not reveal a crossover.

![Audited accuracy and actual output usage](figures/audited_accuracy.png)

Mean single output usage is 342 tokens. Coordinated usage rises from 1,182 tokens at N=1 to 5,993 at N=16. Coordinated cells with truncation increase from zero at N=1–2 to 36/90, 86/90, and 90/90 at N=4,8,16. Ensemble has 44/90 truncated cells at N=16. These patterns are consistent with restricted per-call output contributing to failure, but they do not isolate a causal mechanism. Exact-code voting also limits interpretation: at N=2 all 90 cells in each voting condition tie and use the fallback rule.

Recorded accuracy-run usage totals 2,742,530 output and 13,597,460 input tokens. Actual dollar costs are unavailable. Four previously uncertain calls may have incurred unobserved charges, so recorded usage is not a complete billing reconciliation.

## Latency results

The Modal single baseline averages 23.53 seconds and achieves 58.3% accuracy. Each setting contains twelve observations from six tasks.

| N | Ensemble mean seconds | Coordinated mean seconds | Ensemble accuracy | Coordinated accuracy |
|---|---:|---:|---:|---:|
| 1 | 19.34 | 65.23 | 58.3% | 58.3% |
| 2 | 19.67 | 71.18 | 58.3% | 58.3% |
| 4 | 20.17 | 72.23 | 58.3% | 58.3% |
| 8 | 40.50 | 98.30 | 58.3% | 0.0% |
| 16 | 71.74 | 114.40 | 58.3% | 0.0% |

Coordination is slower than its matching ensemble by 45.89, 51.51, 52.06, 57.80, and 42.66 seconds. Pointwise task-bootstrap intervals for these increases are respectively [36.81,54.59], [41.57,61.35], [44.78,58.82], [48.36,65.44], and [31.58,54.44] seconds. No tested N yields a coordinated latency advantage. The small cohort and selection using data-file labels rather than approved labels limit generalization.

![Modal latency and companion accuracy](figures/modal_latency_accuracy.png)

## Limitations and interpretation

The study measures a particular revision policy, voting rule, output allocation, and selected task set. The high-N collapse does not imply that all coordination strategies fail. Task count, cohort selection, hosted-model nondeterminism, unverified SAIL revision, platform differences in evaluation, and diagnostic rescoring limit generalization. The labels describe task structure rather than whether the policy successfully exploits it; no formal interaction claim is made. Input budgets differ, and token totals do not establish monetary break-even. Modal's six tasks do not establish a universal latency result. Pointwise intervals and a finite N grid cannot identify a general crossover boundary.

Within those limits, the tested coordination policy provides no observed accuracy or latency benefit. Further paid runs are not necessary to report this negative result. Mechanism claims would require separately planned ablations rather than reinterpretation of the existing experiment.

## Reproducibility and remaining submission work

- Frozen tasks: [research_frozen.json](../tasks/research_frozen.json); original accuracy: [combined results](../results/sweep-combined.jsonl) and [manifest](../results/sweep-combined.manifest.json).
- Correction: [audit report](../analysis/process_error_audit/REPORT.md), [replays](../analysis/process_error_audit/replays.jsonl), and [summary with original and overlay analyses](../analysis/process_error_audit/summary.json).
- Latency: [raw results](../results/latency-modal.jsonl), [computed analysis](figures/modal_analysis.json), and [preregistration/amendment](../configs/latency_preregistration.json).
- Rebuild figures with `python analysis/plot_audited_results.py` in an environment containing matplotlib and the project dependencies.
- Before submission: review the scoring correction with Mahika; complete verified related-work references, stratum presentation, and transcript case studies; adapt the draft and poster to course requirements.
