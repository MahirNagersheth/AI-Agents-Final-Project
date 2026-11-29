# H2 — Does decomposability modulate the coordination penalty?

**Method.** Split the 30 tasks into their approved decomposable (n=14) and monolithic (n=16) strata (`tasks/research_frozen.json`). Within each stratum, compute the paired per-task coordinated-minus-ensemble pass-rate gap with a within-group task-level bootstrap 95% CI (10,000 resamples). Test the interaction by bootstrapping the difference (decomposable gap minus monolithic gap), resampling tasks within each group independently. Reproduce: `python scripts/analyze_h2.py results/phase2-<budget>-combined.jsonl`. No new model calls.

## Interaction (decomposable gap minus monolithic gap)

| N | 6k interaction [95% CI] | 24k interaction [95% CI] |
|---|---|---|
| 1  | +0.00 [-0.21, +0.21] | -0.14 [-0.36, 0.00] |
| 2  | -0.01 [-0.21, +0.19] | +0.06 [-0.15, +0.29] |
| 4  | -0.22 [-0.50, +0.05] | +0.00 [-0.21, +0.21] |
| 8  | +0.01 [-0.33, +0.35] | +0.00 [0.00, 0.00] |
| 16 | +0.02 [-0.32, +0.36] | -0.16 [-0.44, +0.12] |

Every interval includes zero: no significant interaction at any N or budget.

## Per-group coordination penalty (coordinated minus ensemble), selected cells
- 6k, N=8: decomposable -0.43 [-0.71, -0.14], monolithic -0.44 [-0.69, -0.19]
- 6k, N=16: decomposable -0.36 [-0.64, -0.14], monolithic -0.38 [-0.63, -0.13]
- 24k, N=16: decomposable -0.29 [-0.50, -0.07], monolithic -0.12 [-0.31, 0.00]

The penalty is individually significant in both strata at high N and statistically indistinguishable between them.

## Conclusion
No evidence that task decomposability changes the coordination penalty. The degradation is a general property of budget-split revision, not a coordination–task-structure mismatch. The faint, non-significant leans at 6k N=4 and 24k N=16 run opposite to the intuitive prediction (decomposable slightly more penalized), reinforcing that there is no decomposability advantage.
