# When does coordinated parallelism break even?

Status: planning outline retained. Completed-run results and the evaluator correction are now in [REPORT_DRAFT.md](REPORT_DRAFT.md); review and final citations remain pending.
Authors: Mahir Nagersheth and Mahika Gunjkar.

## Abstract (complete after experiments)

Question: under equal output-token ceilings, does coordinated multi-agent
coding outperform a single agent and independent sampling? Report benchmark
scope, verified model, task/seed counts, paired effect sizes and uncertainty,
then state observed or absent crossovers. Do not substitute stub figures.

## Motivation and hypotheses

H1: latency benefits may appear before accuracy benefits.
H2: task decomposability may shift the crossover. Keep the structural rubric
separate from whether a debate policy actually exploits decomposition.
Verify citations and course requirements before the final submission.

## Methods

Three primary conditions: single, independent ensemble, coordinated debate.
Each gets the same total output ceiling B; report actual use and truncation.
Ensemble N values use independent runs. Debate uses two revision rounds with
own-state retention. Selection uses normalized exact-code majority and an
earliest-index tie rule, without test-based selection. Shared concurrency cap;
measured solve time excludes evaluation. Manager-worker is out of primary scope.

Pilot v1: five standard-library BigCodeBench v0.1.1 tasks, fixed IDs/checksum and
assisted decomposability labels (two decomposable, three monolithic). Describe
selection bias and annotation review. Record final full-set changes before runs.
Reference solutions passed container tests; these are evaluator checks, not
model accuracy observations. Explain Docker restrictions and remaining limits.

Fill in verified model revision/tokenizer, provider aliases, sampling settings,
GPU/count, quantization, serving version, warm-up/load policy, concurrency, N,
seeds, B, dataset/image/source hashes and experiment IDs before the sweep.

## Analysis plan

Compare coordinated with single at N=1 and ensemble at matching N. Pair by task
and seed, average seeds within task, bootstrap tasks for pointwise 95% intervals.
Show both task strata, unmatched pairs and task counts. Small pilot strata
cannot establish H2. Report observed crossovers and no observed crossover;
pointwise intervals are not a multiple-testing-adjusted crossover estimator.

Analyze latency only for verified warmed Modal cohorts; exclude replayed and
mixed-account cells. Account handoff preserves compatible accuracy cohorts but
does not merge deployment timings. Plot accuracy alongside any speedup.

Track actual input/output use, truncations, ties, token price assumptions and
unknown costs. GPU runtime/billing is separate. Revision output is not a
communication measure; peer UTF-8 bytes and message counts are exact, peer
input token attribution is pending tokenizer freeze. Observed failure tags
are not MAST root-cause labels; review transcripts for causal claims.

## Results placeholders

- Table 1: final experimental configuration and task/stratum counts.
- Figure 1: accuracy versus N with task-bootstrap intervals, all and each stratum.
- Table 2: paired accuracy effects against both baselines, CIs and paired counts.
- Figure 2: Modal solve time versus N by deployment; show accuracy and exclusions.
- Table 3: tokens, costs, truncation/tie rates and revision/peer-context accounting.
- Case studies: verified failure transcripts, annotation evidence and uncertainty.

## Limitations and conclusion

Discuss selection bias, small task counts, exact-code voting ties, hosted-model
nondeterminism, input-budget differences, serving effects, structural labels,
checkpoint timing exclusions and incomplete billing observations. State only
conclusions supported by the eventual measured results.

## Reproducibility appendix

Link frozen manifests, source commit, image digest, environment pins, run commands,
checkpoint semantics and anonymized selected traces. Never include credentials.
