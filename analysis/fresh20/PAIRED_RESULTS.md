# Fresh 20-task paired results

The reviewed team passed 13/20 and the reviewed single agent passed 12/20. Both passed 12 and both failed seven. Only the team passed BigCodeBench/843.

Team minus single was +5 percentage points (95% paired task bootstrap interval 0 to +15 points, 10,000 resamples, seed 1). With one discordant pair, the two-sided exact McNemar p-value is 1.0. Each task had one replicate.

| System | Mean input tokens | Mean output tokens | Decomposable passes | Monolithic passes |
|---|---:|---:|---:|---:|
| strong_single | 931.0 | 709.2 | 7/14 | 5/6 |
| manager_team | 3374.8 | 1839.2 | 8/14 | 5/6 |

## Before and after review

| System | Passed both versions | Repaired by review | Broken by review | Failed both versions |
|---|---:|---:|---:|---:|
| Strong single | 12 | 0 | 0 | 8 |
| Manager + three workers | 13 | 0 | 0 | 7 |

All 40 post-review verdicts reproduced under the frozen Docker evaluator. The program text changed in 22 of 40 cells. Every pair had the same binary outcome, including the two systems’ respective pairs on BigCodeBench/843. The team's one additional pass was already present before review. Any selector restricted to these two saved versions necessarily has the same pass count as always taking the draft or always taking the reviewed program on this cohort.

The [paired verdicts](../results/fresh20-review-verdicts.jsonl) include task and condition, experiment ID, seed, and each program’s SHA-256, test count and status. Join to the merged export on experiment ID, task ID, condition, N and seed. To reproduce, run `python scripts/score_review_versions.py results/fresh20-merged.jsonl` with the pinned Docker image loaded.
