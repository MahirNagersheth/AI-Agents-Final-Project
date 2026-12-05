# Kimi delegation on 20 frozen BigCodeBench tasks

We compared a reviewed single agent with a reviewed manager and three workers.
Each system received a 24,000-output-token cap per task. We used Kimi K3.1 Pro
with low reasoning effort. After the initial comparison, we ran two additional
replicates on the same tasks. SAIL treats the seed as a replicate identifier.

| Replicate | Single passed | Team passed | Team only | Single only | Both passed | Both failed |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 12 | 13 | 2 | 1 | 11 | 6 |
| 2 | 13 | 13 | 1 | 1 | 12 | 6 |
| 3 | 12 | 9 | 0 | 3 | 9 | 8 |

The single agent passed 37/60 attempts (61.7%) and the team passed 35/60
(58.3%). The paired team-minus-single difference was −3.3 percentage points
(95% task-bootstrap percentile interval −13.3 to +6.7, 10,000 resamples,
seed 0). Each bootstrap draw kept all three attempts for a task together.
The team passed more often on 2 tasks, equally often on 13, and less often
on 5. Its initial one-task lead did not persist across repeats.

The team averaged 3.53 times the single agent's output tokens in replicate 1.
Across replicates 2 and 3, it averaged 2,514 versus 640 output tokens per
attempt (about 3.93 times as many). These are provider-reported completion
tokens, including reasoning tokens.

For replicate 1, Docker replay of all 80 saved pre- and post-review programs
found zero pass-to-fail or fail-to-pass changes. This audit covers replicate 1.
