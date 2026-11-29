# Latency cohort selection

Clarification authored by Mahika and relayed by Mahir, 2026-11-28. This supplements the original preregistration; it does not change the task set or selection-rule text.

The six-task latency cohort (BigCodeBench/0, 1, 2, 13, 39, 42) was chosen by a deterministic rule — the three lowest-ID tasks in each decomposability group — applied to the labels in the data file (bigcodebench_frozen.json). That labeling was later found to disagree with the approved manifest labels (research_frozen.json) on 15 of 30 tasks. The task set is fixed and was committed before any latency results were observed (configs/latency_preregistration.json). All stratified analysis uses the approved manifest labels, under which the six tasks split 3 decomposable (2, 13, 39) and 3 monolithic (0, 1, 42). The rule as originally worded does not reproduce this exact set under the approved labels; the governing fact is the fixed, pre-committed task set, not the rule text.

Repository check: applying the rule to the data-file labels reproduces {13,39,42} and {0,1,2}; applying it to the approved labels instead gives {2,3,4} and {0,1,6}. All 15 label disagreements were confirmed against the frozen files.
