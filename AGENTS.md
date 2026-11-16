# Project working instructions

Read PLAN.md and PLAN_VALIDATION.md before changing experiment behavior.
Follow the ownership table in PLAN.md; use a PR for changes to the other teammate's files.

## Required change logging — every teammate and assistant

For every completed batch of repository edits, append an entry to CHANGELOG.md
before committing or handing work back. This covers code, documentation,
configuration, dependencies, tests, and changes to these instructions.
Read-only reviews and pulls do not require an entry unless files are edited.

Record the human teammate (Mahir or Mahika), assistant/tool name, actual date and
time with timezone, files changed, what changed, a brief engineering rationale,
and validation performed or explicitly not performed. Rationale means a concise
decision explanation, not private internal reasoning. Never log credentials,
secret values, sensitive diffs, or complete environment files.

Use the teammate identified in the conversation; do not infer authorship from
USER_PREFIX, credential ownership, or an unknown Git identity. If unknown, ask.
Use the actual assistant name; do not invent its model/version.

Preferred command (from repository root):

```sh
python3 scripts/log_change.py --author Mahir --assistant Codex \
  --summary 'Describe the completed change' --reason 'Explain its purpose' \
  --files path/to/file.py --validation 'Describe checks and their outcome'
```

Replace Mahir with Mahika for her work. Include the log entry in the same commit
as the change. Entries are append-only: preserve both teammates' entries during
merges, deduplicate only identical entry IDs, and add corrections as new entries.
One entry covers a coherent edit batch; do not recursively log the log update.
If the helper is unavailable, append the same fields manually with a real timestamp.
Never claim checks ran if they did not. Log partial or blocked work accurately.

This is an assistant workflow requirement, not automatic enforcement. Configure
other tools to read this file before they edit the repository.

## Session onboarding

When the user invokes `/start`, `$start`, or asks to load project context, read
and follow `.agents/skills/start/SKILL.md`. It applies to both Mahir and Mahika.
