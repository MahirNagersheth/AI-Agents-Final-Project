# Fresh 20-task paired results

The reviewed team passed 13/20 and the reviewed single agent passed 12/20. Both passed 12 and both failed seven. Only the team passed BigCodeBench/843.

Team minus single was +5 percentage points (95% paired task bootstrap interval 0 to +15 points, 10,000 resamples, seed 1). With one discordant pair, the two-sided exact McNemar p-value is 1.0. Each task had one replicate.

| System | Mean input tokens | Mean output tokens | Decomposable passes | Monolithic passes |
|---|---:|---:|---:|---:|
| strong_single | 931.0 | 709.2 | 7/14 | 5/6 |
| manager_team | 3374.8 | 1839.2 | 8/14 | 5/6 |
