# Independent check of the Phase 1 selector

Both shard checkpoints and the pinned audit cache supplied labels for all 5,580 observed transitions. After deduplication within task, all 4,647 ordered pairs received out-of-fold predictions across 30 held-out tasks. There were no conflicting task/code verdicts. The best possible choice using hidden test outcomes would pass on 797 pairs.

| Rule | Passing pairs | Mean pass rate with equal task weights |
|---|---:|---:|
| Keep original | 790 | 16.20% |
| Trained selector | 788 | 16.16% |
| Keep original when revision loses syntax, otherwise take revision | 779 | 15.90% |
| Take revision | 592 | 12.01% |

Task-paired selector effects in percentage points with pointwise bootstrap intervals (10,000 resamples):
- Against original: −0.035 [−0.180, +0.075].
- Against syntax: +0.260 [−0.187, +0.848].
- Against revision: +4.160 [+1.917, +6.649].

Keeping the original is a strong baseline for future offline comparisons. This retrospective diagnostic scores consecutive versions of an individual agent's program. Task-level final voting and fresh-task accuracy require separate evaluation.

The review packet contains all seven repairs, 20 regressions and 20 preserved passes chosen by ascending SHA-256 of task, N, seed, agent index and destination stage within each group. Each JSON line records both call IDs, cached evaluator statuses, parse flags and a unified diff. The frozen tests are in the combined Phase 1 manifest keyed by task ID. Full code can be recovered via those call IDs. Each teammate should independently annotate the observable change and mark uncertain causes before comparing labels.

For a both-parse repair inspect BigCodeBench/2, N=4, seed=3, agent 3, revision 1. The revised code iterates over the supplied letters instead of drawing a sample, and the cached test outcome switches from fail to pass. For a both-parse regression inspect BigCodeBench/116, N=4, seed=3, agent 1, revision 1. The call to the normal sampler switches from positional to keyword arguments and the recorded test outcome switches from pass to fail. The diff establishes what changed; isolating the exact failing assertion requires replay. The two teammates' annotations remain pending.

Reproduce from the repository root with Python, numpy and scikit-learn (tested with scikit-learn 1.6.1) using `python analysis/selector_review/reproduce.py`. This uses Mahika’s estimator and tie rule. The local sklearn numerical backend emitted matrix-multiply warnings during fitting. See summary.json for full counts and effect estimates.

The published task 2 fixture's test_case_5 requires all supplied letters as keys; sampling ten of 26 cannot satisfy it. Task 116's test_mock_random_normal asserts a positional call to the mocked sampling function; equivalent keyword arguments change that mock assertion. These examples distinguish a meaningful output-coverage change from a fixture's calling-convention sensitivity. A sensitivity check using sklearn’s liblinear solver also selected 788 passing pairs.
