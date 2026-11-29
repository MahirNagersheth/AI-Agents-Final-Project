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
