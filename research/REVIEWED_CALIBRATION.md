# Single-agent and manager-team calibration

Use one invocation for both conditions, with separate cell identities at N=1 and N=4. With the existing SAIL account/model declarations, shared evaluator and concurrency four:

```sh
python scripts/run_sweep.py --provider sail --benchmark-manifest tasks/reviewed_calibration.json \
  --conditions strong_single manager_team --n 1 4 --budget 24000 --seeds 1 \
  --results results/reviewed-calibration.jsonl
```

The two development tasks (2 and 39) were chosen from the previous research grid. Both systems receive the same task, use text generation only, and submit one full draft to the same review instruction. Tests run in Docker after review. Strong single gets 16,000 draft and 8,000 review tokens. The team gets 2,000 for planning, 3,000 per worker, 5,000 for integration, and 8,000 for review. Workers execute in parallel with a shared barrier before integration. Distinct assignment strings are checked automatically. Review the semantic division of work manually.

For each row read `task_id`, `communication.before_review`, `communication.after_review`, `communication.assignments`, and `communication.stages`. Each stage includes its role, cap, call ID, input/output usage and finish reason. Checkpoint requests and responses retain the plan, worker contributions and integration prompt. The default experiment answer is the reviewed program; Mahika can score or select the two saved programs offline. The two-task calibration is for trace inspection. Task eligibility, label approval and joint review precede any fresh-task launch.

## Calibration handoff

The [four exported cells](../results/reviewed-calibration-final.jsonl) include both programs and per-stage accounting. The [call-level traces](../results/reviewed-calibration-traces.jsonl) contain each worker prompt and completion in order of role. Both systems passed task 2 and failed task 39. Treat these as integration checks. In task 2 the manager provided distinct assignments as code snippets. Review whether that is the intended manager role, whether worker contributions are complementary, what the integrator used, and what the final reviewer actually changed. Both teammates should inspect the failed task as well as the passing task before choosing an evaluation configuration. Two earlier calibration attempts stopped on alternative assignment JSON formats; the final run uses a more explicit prompt and accepts strings and supported object forms.

## Worker scope calibration

The first prose-only planning attempt stopped after three completed calls (847 output tokens). The manager placed a valid JSON array inside a fenced block after an English introduction. We updated the parser and covered that response format with a regression test. The next complete calibration showed why a prose-only planning instruction was insufficient. The managers gave distinct briefs on both tasks, but all six workers returned full implementations of `task_func`. Both task 2 reviews returned identical code. Both task 39 reviews added a comment. The before- and after-review outcomes matched in all four cells. [Programs](../results/reviewed-prose-v2.jsonl) · [Worker traces](../results/reviewed-prose-traces.jsonl) · [Docker verdicts](../results/reviewed-prose-verdicts.jsonl)

We then assigned ownership of the public entry point to the manager and instructed each worker to implement only its own internal helper. The two development tasks, single-agent and review instructions, evaluator, and stage caps stayed fixed. Each complete calibration has its own experiment ID. The runs are for inspecting behavior and must stay separate from the fresh comparison.

Reproduce the saved-version scoring from the repository root, with the pinned evaluator image already loaded. This command uses Docker and makes zero provider calls.

```sh
python scripts/score_review_versions.py results/reviewed-scoped.jsonl
```

### Final two-task check

| Task | System | Measured output tokens | Before review | After review |
|---|---|---:|---|---|
| BigCodeBench/2 | Strong single | 550 | Pass | Pass |
| BigCodeBench/2 | Manager + three workers | 1,605 | Fail | Fail |
| BigCodeBench/39 | Strong single | 869 | Fail | Fail |
| BigCodeBench/39 | Manager + three workers | 2,044 | Fail | Fail |

All six workers returned internal helpers. Both integration requests contained the three actual worker replies alongside their assignments. Each of the 16 call IDs resolves to its saved request and response. The stage caps sum to 24,000 per cell, measured output equals the sum of the stage usage, and the saved final program matches the one submitted. Each of the eight Docker rescoring runs executed five tests. All four final verdicts reproduced. [Programs and stage accounting](../results/reviewed-scoped.jsonl) · [Manifest](../results/reviewed-scoped.jsonl.manifest.json) · [Full traces](../results/reviewed-scoped-traces.jsonl) · [Paired verdicts and program hashes](../results/reviewed-scoped-verdicts.jsonl)

- **Task 2.** Workers handled random dictionary generation, sorting by mean, and reconstruction of the ordered dictionary. The manager integrated all three, including the generator's choice to sample a subset of keys. The published tests expect every supplied letter. The single agent included all letters. Both reviewers returned their original programs byte for byte.
- **Task 39.** The workers supplied statistics, plotting, and styling helpers. The manager used helper functions in the integrated draft. Its review rewrote them into one function and explicitly handled an empty significant series. Both versions still supplied full color names where the fixture checks the literal short codes. The single-agent review preserved the same syntax tree and outcome.

For joint review, inspect the modest third assignment on task 2 and the manager's rewrite on task 39. The former shows how little work some three-way splits offer, and the latter shows why both versions matter to the offline selector. These development outcomes do not estimate comparative accuracy.

Mahir verified that the dataset checksum matches the fresh candidate manifest, all 20 candidate tasks load, and none overlap the prior 30. Mahika still owns the reference/control eligibility checks and human labels. After joint trace review and approval of the final task list, freeze the fresh manifest and compare prepare-only experiment IDs before launching either shard.
