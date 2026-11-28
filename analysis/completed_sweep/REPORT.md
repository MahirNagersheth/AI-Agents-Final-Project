# Full SAIL accuracy study

**Audit update:** the figures below describe the immutable original scores.
The process-error audit recovered 85 passing solutions from 132 affected cells;
single accuracy is 50% in the audited overlay, not 40%. Use
[the audit report](../process_error_audit/REPORT.md) and its summary.json for
updated comparisons and disclose the rescoring. Original artifacts remain intact.

No observed coordinated accuracy crossover against either baseline at any tested
N. Single achieves 40.0%; ensemble remains 40.0% through N=8. Coordination adds
output/input usage without an observed accuracy gain, and deteriorates sharply
as its fixed budget is divided across more agents and revision rounds.

## Design and integrity

990 unique cells = 30 frozen tasks × 3 replicate IDs × 11 condition/N settings.
Both 495-cell shards have identical manifests and disjoint coverage. Primary
analysis retains task 6 with published tests. One shared AMD64 evaluator, a
30-second evaluation limit and concurrency 4 were used. SAIL Gemma 31B revision
and serving strings are explicitly unverified placeholders; replicate IDs are
not provider-side random seeds. Conditions share a 6,000-output-token ceiling,
not equal realized usage. No row exceeded that ceiling.

## Accuracy and usage

Each row below has 90 task/replicate observations. Single: 36/90 passes (40.0%),
mean 342 output tokens and 268 input tokens per cell.

| N | Ensemble accuracy | Coordinated accuracy | Ensemble output tokens | Coordinated output tokens | Coordinated cells with truncation |
|---:|---:|---:|---:|---:|---:|
| 1 | 40.0% | 35.6% | 348 | 1,182 | 0/90 |
| 2 | 40.0% | 37.8% | 694 | 2,378 | 0/90 |
| 4 | 40.0% | 24.4% | 1,392 | 4,585 | 36/90 |
| 8 | 40.0% | 2.2% | 2,779 | 5,851 | 86/90 |
| 16 | 27.8% | 0.0% | 4,927 | 5,993 | 90/90 |

## Paired uncertainty

Effects below are coordinated minus baseline, in percentage points. Intervals
are 95% percentile bootstraps of 30 task-level paired means (2,000 replicates),
not 90 independently sampled observations. Each comparison has all 90 pairs.

| N | Effect vs single | 95% CI | Effect vs matching ensemble | 95% CI |
|---:|---:|---:|---:|---:|
| 1 | -4.4 | [-14.4, +4.4] | -4.4 | [-13.3, +1.1] |
| 2 | -2.2 | [-10.0, +4.4] | -2.2 | [-7.8, +2.2] |
| 4 | -15.6 | [-27.8, -5.6] | -15.6 | [-28.9, -4.4] |
| 8 | -37.8 | [-56.7, -22.2] | -37.8 | [-55.6, -22.2] |
| 16 | -40.0 | [-57.8, -24.4] | -27.8 | [-44.4, -13.3] |

At N=1–2, the intervals include zero: no clear difference, not proof of equality.
At N=4/8/16, intervals exclude zero in the negative direction. These are
pointwise exploratory intervals, not multiplicity-adjusted significance claims.
A degenerate [0,0] accuracy interval for coordinated N=16 reflects no observed
successes in this small sample, not certainty of zero population accuracy.

## What explains the high-N collapse?

The implementation allocates B/(3N) output tokens per call across an initial
draft and two revision rounds: 2,000, 1,000, 500, 250 and 125 tokens at N=1/2/4/8/16.
Ensemble instead allocates B/N: 6,000 down to 375. Coordinated N=1 is self-revision,
not multi-agent collaboration. At N=8 and 16, 73/90 and 78/90 cells respectively
have syntax errors, alongside near-universal truncated calls. Ensemble N=16
also truncates at least one call in 44/90 cells and loses accuracy.

This is strong descriptive evidence consistent with per-call budget starvation,
but not a causal isolation of truncation from prompt design, revision behavior
or selection. A larger-budget ablation would be a new experiment. Do not claim
that multi-agent systems generally fail or that all revision output is wasted
communication. Existing exact-code voting also ties frequently: at N=2 all
90 ensemble and coordinated cells tie, so earliest-candidate selection matters.

## Decomposability and task-6 sensitivity

There are 14 decomposable and 16 monolithic tasks. Neither stratum shows a
coordinated point-estimate crossover against its single baseline. At N=4,
coordinated accuracy is 16.7% on decomposable tasks versus single's 38.1%; on
monolithic tasks it is 31.3% versus 41.7%. The labels do not rescue the observed
trend, but separate subgroup results do not establish absence of an interaction.
No formal between-stratum interaction test was performed.

Task 6 fails all 33 cells. Excluding it leaves 957 cells across 29 tasks:
single and ensemble N=1–8 become 41.4%; coordinated becomes 36.8%, 39.1%, 25.3%,
2.3%, 0.0%; ensemble N=16 becomes 28.7%. There is still no observed crossover.
Full paired sensitivity intervals are in analysis.json. This exclusion is a
secondary sensitivity analysis motivated by a fixture defect discovered after
the pilot; original scores remain unchanged.

## Limits and next step

Total saved output usage is 2,742,530 tokens. Total saved input usage is 13,597,460 tokens; per-condition means
are recorded in analysis.json. At N=16 coordination consumes about 81,931 input
tokens per cell versus ensemble's 4,285: about 19.1 times as many. No dollar
prices were available for any cell. Usage excludes uncertain originals that may
have been processed/billed before connection failures; see the recovery audit.
Repeated calls served from checkpoints are not counted as new saved responses.

All 990 SAIL rows are ineligible for controlled latency analysis. No speed or
latency break-even claim follows from these data. Use Mahika's preselected Modal
cohort for that question and keep provider cohorts separate.

The 30 tasks are a convenience subset with task-family clustering, not a random
sample of the full benchmark. The same image runs emulated on Mac and natively
on WSL; references passed, but host-dependent runtime effects remain a limitation.
The dataset contains 132 process errors (12 in each of the 11 settings), alongside
216 syntax errors and 347 test failures. Those process errors have not been
individually adjudicated here; the known task-6 fixture issue need not be the
only benchmark limitation. Preserve test outcomes and investigate separately.

Reproduce: `python analysis/analyze_completed_sweep.py` (requires matplotlib).
The script verifies full-grid coverage and experiment IDs, computes the primary
and task-6-excluded reports, and generates accuracy_tokens_truncation.png.
