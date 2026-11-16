---
name: start
description: Load context for the AI Agents Final Project at the beginning of a session or when Mahir or Mahika invokes /start, $start, or asks for project onboarding.
---

# Start a project session

Locate the repository root from this skill's location or the current Git checkout.
All paths below are relative to that root. Use the actual current files rather
than relying on previous conversation summaries.

1. Read AGENTS.md, README.md, PLAN.md, and PLAN_VALIDATION.md. Follow any applicable
   nested AGENTS.md instructions when inspecting a subdirectory.
2. Read CHANGELOG.md. If it is long, read its introduction and the latest 20
   entries, then search older entries relevant to the user's focus. Include both
   teammates' work. State when the history was sampled rather than fully read.
3. Inspect `git status --short`, the current branch, and the latest 10 commit
   summaries. Inspect relevant local code/doc diffs while excluding `.env`,
   `.env.example`, and other credential files. Do not print credential contents.
   Local Git information does not establish whether the remote is current.
4. Read core/config.py, core/types.py, providers/router.py, and eval/harness.py
   to understand the active contracts. Inspect the file tree and the entry-point
   scripts. Read the agent/task/analysis modules relevant to the requested work;
   on a general first session, inspect all four agent strategies, the task loader,
   executor, metrics, and plotting code. Avoid loading generated outputs wholesale.
5. Determine the human teammate from explicit session context or a supplied
   argument (`/start Mahir` or `/start Mahika`). Never infer it from API keys or
   USER_PREFIX. If it is unknown, finish the read-only context review and ask
   which teammate is working before making attributed edits.
6. Summarize the research goal, current implementation, recent changes by each
   teammate, relevant ownership, pending local edits, readiness blockers, and
   the next useful task. Distinguish documented plans, implemented behavior,
   and checks actually observed. Quote credit balances with their report date;
   do not describe historical balances as live balances.

Running /start alone loads context. It does not initiate edits, pulls, provider
calls, deployments, tests, or experiments. If the user also requests concrete
work, continue that authorized work after onboarding. Follow AGENTS.md logging
requirements for any edits; read-only onboarding needs no change-log entry.
Report missing files as context gaps and continue with what exists. Do not invent
research results, teammate identity, test outcomes, or synchronization status.
