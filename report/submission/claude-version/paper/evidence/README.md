# Numerical evidence accompanying the paper

The Phase 2 and fresh-task CSVs contain the task-level outcomes and usage columns used in the figures and paired comparisons. A row is one submitted program produced by one condition for one task, agent count, and replicate. The four Phase 2 shard exports contribute 960 rows; the merged fresh export contributes 40. Join treatment comparisons within budget and task. The fresh review verdicts contain the before- and after-review program hashes and test status. The remaining files are the archived summary outputs and Phase 1 audit notes. Repository-relative links within the audit notes refer to the original project layout.

The source revision used for these extracts is 546a937; the shard 0 checkpoint is archived on b88e04e. The paper reports a separate Docker sensitivity for BigCodeBench/843 using seeds 0–99, inclusive. It retains the frozen suite results in all primary analyses.

Phase 3 is the fresh 20-task delegation study. phase3-stage-usage.csv gives input and output usage for each of its 160 recorded calls. Sum output_tokens for stage review within each condition to recover the final review totals. Join fresh20-cells.csv by task ID to compare realized usage for the two conditions.
