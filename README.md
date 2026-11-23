# Break-Even Point for Multi-Agent Parallelism

An empirical study of **when coordinated multi-agent parallelism overtakes a single agent and a plain independent-sampling ensemble** on coding tasks, at a fixed total token budget.

Course: 11-768 AI Agents (CMU, Fall 2026)
Team: Mahika Gunjkar, Mahir

---

## Research question

At a fixed total output-token budget, at what number of parallel agents *N* does **coordinated** multi-agent parallelism overtake (a) a single agent and (b) an **independent-sampling** ensemble, on coding tasks with automated unit-test scoring?

We measure the crossover on two axes separately:
- **Accuracy** (unit-test pass rate)
- **Latency** (wall-clock, under controlled concurrency)

**Hypotheses**
- **H1** — Parallelism wins on latency well before it wins on accuracy, if it ever does.
- **H2** — The break-even *N* shifts with task decomposability: lower for splittable tasks, higher or absent for monolithic ones.

---

## Conditions

| Condition | Coordination | Role |
|---|---|---|
| `single` | — | Baseline single agent at budget *B* |
| `ensemble` | none | *N* independent agents, exact-code majority vote; earliest-agent tie break (parallelism without coordination) |
| `coordinated` | shared workspace | *N* agents that exchange messages / share state |
| `manager_worker` *(optional)* | hierarchical | Sequential coordination contrast |

The **ensemble** condition is the critical control: it isolates coordination from "just more samples."

---

## Fairness rules (read before implementing anything)

1. **One frozen model across every condition and every provider.** Decide it in week 1 and do not change it.
2. **Match total output tokens** across conditions, not wall-clock and not dollars. State the controlled resource explicitly.
3. **Measure latency only on the self-hosted Modal endpoint** under a fixed concurrency limit. Do not report latency from SAIL (throughput-optimized, queue-driven) or shared APIs.

---

## Metrics logged per run

- Unit-test pass / resolve rate
- Total output tokens and estimated cost
- Latency (Modal only)
- Revision-output usage, peer-message counts and peer-context UTF-8 bytes (token attribution pending)
- Observed evaluator failure status; MAST root causes require transcript review

---

## Providers and credits

| Provider | Role | Credits |
|---|---|---|
| **Modal** | Self-hosted vLLM endpoint for latency-critical and tool-using runs + unit-test eval sandbox | 451.5 credits |
| **SAIL** | Bulk accuracy-only generation (largest pool, cheap open models). **No native tool calling; not for latency.** | 1,000 credits |
| **Fireworks** | Native tool-calling path and failover for the Modal endpoint | 400 credits |

Balances reported by Mahir on **November 16, 2026**; not independently checked
against provider dashboards.

| Teammate | Sail | Modal | Fireworks |
|---|---:|---:|---:|
| Mahir | 500 | 181.5 | 200 |
| Mahika | 500 | 270 | 200 |
| **Combined** | **1,000** | **451.5** | **400** |

Amounts are provider credits as reported; no USD conversion is assumed. Combined
figures are planning totals across separate accounts, not evidence of pooled or
transferable balances. Track spending by provider and teammate.

---

## Setup

### 1. Clone and create the environment

```bash
git clone <your-repo-url>
cd break-even-multi-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure credentials

Copy the template and fill in your own keys (see **Where to find each credential** below):

```bash
cp .env.example .env
```

This private repository currently tracks `.env` and `.env.example` by the
owners’ explicit sharing choice. Do not print credential values in logs or
results; repository access grants access to those tracked credentials.

### 3. Smoke test

```bash
python scripts/run_pilot.py --provider stub --results results/smoke.jsonl
```

---

## `.env.example`

```dotenv
# --- SAIL (bulk accuracy generation) ---
MAHIKA_SAIL_API_KEY=
MAHIKA_SAIL_BASE_URL=https://api.sailresearch.com/v1
MAHIKA_SAIL_MODEL=

# --- Fireworks (native tool calling + failover) ---
MAHIKA_FIREWORKS_API_KEY=

# --- Modal (self-hosted vLLM + eval sandbox) ---
MAHIKA_MODAL_TOKEN_ID=
MAHIKA_MODAL_TOKEN_SECRET=
```

The shared environment has separate teammate sections. Prefix convention (`MAHIKA_` / `MAHIR_`) lets a shared router pick whichever pool has credits left.

---

## Where to find each credential

| Variable | Where it comes from |
|---|---|
| `MAHIKA_SAIL_API_KEY` | app.sailresearch.com → sign in → **API Keys** → create key (shown once; copy immediately) |
| `MAHIKA_SAIL_BASE_URL` | Fixed: `https://api.sailresearch.com/v1` (already filled) |
| `MAHIKA_SAIL_MODEL` | SAIL model catalog / Models page → copy the exact model ID string (e.g. `zai-org/GLM-5.2-FP8`) |
| `MAHIKA_FIREWORKS_API_KEY` | fireworks.ai → account menu → **API Keys** → create key |
| `MAHIKA_MODAL_TOKEN_ID` | Run `modal token new` locally, or Modal dashboard → **Settings → API Tokens**; ID starts with `ak-` |
| `MAHIKA_MODAL_TOKEN_SECRET` | Paired with the token ID above; starts with `as-`. Shown once at creation |

---

## Repository layout (planned)

```
.
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── providers/            # unified router over SAIL / Fireworks / Modal
│   └── router.py
├── agents/
│   ├── single.py
│   ├── ensemble.py
│   ├── coordinated.py
│   └── manager_worker.py
├── eval/
│   ├── harness.py        # runs tasks, executes unit tests
│   └── metrics.py        # tokens, cost, latency, coordination overhead
├── scripts/
│   ├── check_providers.py
│   └── run_pilot.py      # 5 tasks x conditions, sizes the full sweep
├── tasks/                # benchmark task definitions (BigCodeBench subset)
└── results/              # logged runs (gitignored except summaries)
```

---

## Timeline

| Week | Dates | Goal |
|---|---|---|
| W1 | Nov 12–18 | Setup, single-agent baseline, 5-task pilot to measure cost per task |
| W2 | Nov 19–25 | Implement ensemble + coordinated parallel; token / cost / latency logging |
| W3 | Nov 26–30 | Freeze eval set; run the N-sweep with seeds; analyze curves and failures |
| W4 | Dec 1–3 | Report, poster figures, reproducibility check; present at poster session |

**Pilot first.** Run 5 tasks across conditions, measure cost per task, then size the full grid (target ~20–30 tasks, 3 seeds) against remaining credits.

---

## References

1. D. Tran and D. Kiela. *Single-Agent LLMs Outperform Multi-Agent Systems on Multi-Hop Reasoning Under Equal Thinking Token Budgets.* arXiv:2604.02460, 2026.
2. Y. Du, S. Li, A. Torralba, J. B. Tenenbaum, I. Mordatch. *Improving Factuality and Reasoning in Language Models through Multiagent Debate.* ICML, 2023. arXiv:2305.14325.
3. J. Li, Q. Zhang, Y. Yu, Q. Fu, D. Ye. *More Agents Is All You Need.* TMLR, 2024. arXiv:2402.05120.
4. M. Cemri et al. *Why Do Multi-Agent LLM Systems Fail?* NeurIPS, 2025. arXiv:2503.13657.

## Plan validation and shared change log

Read [PLAN_VALIDATION.md](PLAN_VALIDATION.md) for the scaffold audit and
[PLAN.md](PLAN.md) for corrected experiment rules and readiness gates.
Every coding assistant used by Mahir or Mahika must follow [AGENTS.md](AGENTS.md)
and append what changed, why, the actual date/time, and validation to
[CHANGELOG.md](CHANGELOG.md). Use `python3 scripts/log_change.py --help` for the
entry helper. Codex, Cursor, and Claude Code entry-point instructions are included;
configure other assistants to read AGENTS.md explicitly. Both teammates must pull
these files for the instructions to apply locally.

## Start a session

After pulling the repository, open it as your project and invoke `/start Mahir`
or `/start Mahika`. The shared instructions are in
[the start skill](.agents/skills/start/SKILL.md). Claude Code and Cursor have
repository command wrappers; Codex can use `$start` where skill discovery is
available, or the `/start` instruction routed by AGENTS.md. Reload the project
if a newly pulled command does not appear in your tool's menu.

The skill reads the plan, validation notes, shared change log, Git state, and
relevant code, then summarizes current context and next steps. It performs
read-only onboarding; it does not automatically pull or spend credits.

## Account handoff and recovery

Pilot and sweep runners checkpoint responses and completed cells in a local
SQLite database beside their JSONL output. Prepared accounts are tried in
MAHIR,MAHIKA order per provider, with explicit exhaustion detection and recovery
for uncertain calls. See [ACCOUNT_HANDOFF.md](ACCOUNT_HANDOFF.md) before real use.
`python scripts/check_account_readiness.py modal` performs an offline readiness
check. Live deployments and model compatibility still need verification.

## Non-training evaluation workflow

See [EVALUATION.md](EVALUATION.md) for offline tests, checkpointed pilot/sweep
commands, benchmark snapshot restoration, Docker setup and paired analysis.
The local Docker evaluator and five-task reference checks pass. Pilot task IDs
and assisted labels are fixed; teammate label review, model checks and paid
inference remain pending. No model training is part of this experiment plan.
