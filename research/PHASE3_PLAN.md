# Phase 3 — Can a better allocation preserve correct code during revision?

**Status, November 28.** Proposed by Mahir for team review. The team has seen Phase 1 and 2 outcomes. Freeze the protocol, prompts, code, eligible task list and analysis before generating held-out answers.

## Who does what

Start the first two columns in parallel. These checklists describe the work to do and the evidence each teammate hands over.

| Stage | Mahir | Mahika |
|---|---|---|
| Prepare | Implement uniform and weighted allocation through the sweep CLI for peer and self revision. Run an offline five-arm smoke test and share the invocation, per-call caps, and a checkpoint that resumes correctly. | Build the list of 60 eligible unseen tasks, check IDs and hashes against prior cohorts, and run references and negative controls in the pinned evaluator. Share the manifest, checksum, eligibility ledger and validation report. |
| Assess feasibility | Estimate model calls, input/output usage and runtime per arm from the earlier N=8 records. Record the spend limit for your SAIL account. | Estimate the precision of the primary paired difference at 60 tasks using plausible task-level disagreement rates informed by Phase 2. Document assumptions because weighted revision has no observed outcomes yet. Record the spend limit for your SAIL account. |
| Audit revisions | Recover the seven repairs and the fixed samples of regressions and preserved passes. Prepare paired code diffs and test evidence. Label the cases independently. | Independently label the same cases before seeing Mahir’s labels. Compare annotations together and record disagreements and adjudication. |
| Execute after freeze | Run **SAIL shard 1 of 2 on MAHIR**, checkpoint locally, and publish the named results and manifest. | Run **SAIL shard 0 of 2 on MAHIKA**, checkpoint locally, and publish the named results and manifest. |
| Analyze and write | Write up the intervention and two audited examples with their tests. Cross-check the effect sizes against the archived results. | Strictly merge both shards and generate the five-arm table, paired intervals and figure. Document sampling and evaluator limitations. |

**Joint handoff before the first held-out model call.** Review the rubric labels, smoke-test output and precision estimate. Agree on the minimum accuracy gain that would justify adopting weighted revision, and record it in percentage points before seeing outcomes. Commit the manifest and analysis settings, compare prepare-only IDs, and check that each shard owns 30 tasks and 450 cells under the full design. Together the shards should cover 900 unique cells with zero overlap. Both teammates review the final claim and its uncertainty for the paper and poster.

**Provider assignments.** Both use SAIL for the accuracy comparison. If the intervention improves accuracy and time permits, Mahika leads one warmed Modal latency comparison on a preselected subset and Mahir checks paired timings and accuracy. Fireworks credits are available for a separately scoped model or provider replication after the primary analysis. Budget and register either extension before launching it.

## Motivation and prediction

At eight agents and a 6,000-token total output ceiling, coordinated revision passed 2/30 development tasks and encountered a length stop on 29/30. At 24,000 tokens it passed 15/30 and encountered none. Across the full Phase 1 revision grid, 205/790 initially passing transitions lost correctness and 7/4,790 failing transitions repaired an answer. These results motivate a narrower test. At fixed total budget, does moving output capacity into the final stage improve selected-answer accuracy on fresh tasks? More final-stage room could prevent incomplete outputs. Shorter early drafts could also remove information needed for a successful revision.

## Experiment and controls

Use Gemma-4-31B-it on SAIL, eight agents, two revision rounds, temperature 0.7, concurrency four, and B=6,000 for every condition. Use the existing pinned evaluator, 30-second timeout, published tests, same prompts within each peer-access condition, and the existing exact-code vote with earliest-agent tie handling. Include five arms.

| Arm | Draft / first revision / final revision per agent | Question |
|---|---|---|
| Uniform peer | 250 / 250 / 250 | Current coordination policy |
| Weighted peer | 187 or 188 / 187 or 188 / 375 | Does final-stage allocation improve coordination? |
| Uniform self | 250 / 250 / 250 | Independent revision baseline |
| Weighted self | Same caps as weighted peer | Does allocation also help without peer access? |
| Ensemble | One 750-token call | Does the resulting policy beat independent sampling? |

For weighted revision, allocate exactly 1,500 / 1,500 / 3,000 tokens across stages. Give four agents 188 draft tokens and four 187, then reverse the assignments in revision one. Every agent has a 750-token total. Rotate which four get the extra draft token by replicate, identically in peer and self arms. Unused output allowance expires at each call. Log actual usage, caps, finish reasons, peer inputs and selected candidate. Budget matching controls output ceilings only.

## Sequence and spending

1. **Mahir — implement and validate offline.** Test the runner through its public CLI. Verify per-agent and per-stage sums, retained own draft, peer isolation, voting order, separate condition identities, and checkpoint/resume. Reconstruct transitions for a stub run. Preserve Phase 1/2 source and experiment identities in their historical artifacts.
2. **Mahika — freeze the held-out sample in parallel.** Pin the BigCodeBench release and candidate pool. Exclude every pilot, development and latency task by ID and check prompt/test hashes for duplicates. Order eligible tasks by SHA-256 of a fixed public salt (`finql-phase3-v1`) plus task ID. Record each attempted task and outcome-blind exclusion reason. Validate published references and negative controls in the pinned image, excluding tasks that require unavailable dependencies or violate sandbox constraints. Take the first 60 eligible tasks. Both teammates review structural labels before generation. Publish IDs, labels, selection ledger, hashes and any eligibility shortfall. This sample tests transfer within the eligible benchmark population.
3. **Optional development block.** Use the existing 30 tasks and one replicate per arm to check feasibility and characterize the intervention. Reproduce contemporary controls. Hold the proposed N, budget and weighting fixed for confirmation. Disclose any subsequent design change and freeze it before opening held-out outputs. If time is tight, omit the development block and run the five frozen arms directly on fresh tasks.
4. **Both — execute confirmation.** Target 60 fresh tasks × three local replicate IDs × five arms. Randomize condition order in saved task/replicate blocks. Use two disjoint task shards and one SAIL account per teammate. Verify equal prepare-only IDs and full disjoint coverage. Stop on infrastructure failures or uncertain calls and retain completed responses. Lock the sample and number of replicates before launch. Record actual spend and any incomplete blocks.
5. **Both — analyze and publish.** Validate the strict merge, archive manifests and aggregate paired estimates, then update the consolidated analysis, report and poster. Show completed evidence at the assigned poster session. If confirmation finishes later, add it to the paper with its actual completion date.

| Block | Cells | Model calls before retries | Maximum allocated output |
|---|---:|---:|---:|
| Optional development | 150 | 3,120 | 0.90M tokens |
| Held-out confirmation | 900 | 18,720 | 5.40M tokens |
| Both | 1,050 | 21,840 | 6.30M tokens |

Four revision arms each use 24 calls, and the ensemble uses eight per task/replicate block. Before launch estimate input tokens, charges and wall time from completed Phase 2 N=8 records and current balances on each account. Record a per-account spend ceiling and reserve time for the submission. More provider credits alone do not establish feasibility before the deadline. If only one paid study fits, prioritize the held-out block. Any sample-size reduction must precede outcome inspection.

## Analysis commitments

**Primary endpoint.** On fresh tasks, compare weighted peer minus uniform peer in selected-answer pass rate. Pair by task and replicate, average replicates within task, and bootstrap tasks with 10,000 resamples and fixed seed zero. Report the effect in percentage points, its two-sided 95% interval, and paired task count. A lower bound above zero supports improvement for this setting. An interval spanning zero is inconclusive about direction. Report a negative effect just as prominently. Estimate expected precision from development task variation before freezing sample size.

**Secondary comparisons.** Report weighted self minus uniform self, weighted peer minus weighted self, weighted peer minus ensemble, and the allocation-by-peer-access interaction (difference of the two allocation effects). Show descriptive pointwise intervals and label these exploratory. Display all five arm means. A gain over uniform peer alone does not establish an advantage over the ensemble.

**Mechanisms.** Measure final-stage truncation, syntax failures, pass-to-fail and fail-to-pass transitions with their respective denominators, tie frequency, and whether a passing final candidate was available when voting selected a failure. Replay hidden tests offline after selection. Cache exact task/code/test/image matches while retaining occurrence counts and stage/agent links. Report input and output usage separately. SAIL wall time informs scheduling only. The primary study does not measure Phase 3 serving latency.

## Qualitative audit and delivery

Mahir reconstructs before/after code and failing test evidence from saved Phase 1 checkpoints. Review all seven repairs, plus 20 regressions and 20 preserved passes selected by fixed hash order on task, replicate, N, agent and round. Archive the sampling rule and identifiers before coding. Both teammates independently label visible changes such as incomplete output, removed edge-case handling or an altered API call. Permit multiple labels and an unclear category. Record agreement before adjudication, preserve disagreements, and report sample denominators. Show one repair and one regression with the relevant code diff and test outcome. This stratified sample supports examples and within-group descriptions.

**Ready for the paper** when the team can trace each claim to a frozen manifest, paired result table, uncertainty estimate or annotated transition. Deliver the five-arm accuracy and usage table, a paired-effect figure, two audited examples, and a reproducibility appendix with task eligibility and deviations. Disclose the outcome-informed choice of N=8, single model, hosted randomness, benchmark selection, and limits of the fixed-budget comparison. Keep the existing 6k/24k and Modal results as the historical context. A 12k sweep, second model and expanded latency study remain lower-priority extensions.
