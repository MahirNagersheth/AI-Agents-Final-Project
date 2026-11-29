# Consolidated Analysis — Multi-Agent Parallelism Break-Even

**Question.** At a fixed token budget, does coordinated multi-agent parallelism beat a single agent and an independent-sampling ensemble on coding tasks, and at what N does it break even?

**Setup.** BigCodeBench, 30 frozen tasks (14 decomposable / 16 monolithic). Model: gemma-4-31B-it. Conditions: `single`, `ensemble` (independent sampling + exact-code majority vote), `coordinated` (shared-workspace peer revision, 2 rounds), `independent_revision` (same revision loop, peer drafts withheld — control). N ∈ {1,2,4,8,16}. Matched token budget split B/(3N) for revision conditions, B/N for ensemble. Docker-sandboxed, fail-closed evaluator. Paired task-level bootstrap (10,000 resamples) for CIs. Approved decomposability labels: `tasks/research_frozen.json`.

---

## Phase 1 — Accuracy sweep (audited) and latency

**Accuracy** (pass rate by N; fail-closed evaluator, 990 cells; `results/sweep-combined.jsonl`).

| Condition | N=1 | N=2 | N=4 | N=8 | N=16 |
|---|---|---|---|---|---|
| single | 0.50 | — | — | — | — |
| ensemble | 0.49 | 0.50 | 0.50 | 0.50 | 0.38 |
| coordinated | 0.47 | 0.49 | 0.34 | 0.06 | 0.00 |

Audited baseline is 0.50 pass@1 (fail-closed fix raised it from 0.40 by replaying 132 process-error cells; 85 passed). No break-even: coordination never beats single/ensemble and collapses as N grows.

**Latency** (median wall-clock s per task; self-hosted vLLM, Modal A100; `results/latency-modal.jsonl`).

| Condition | N=1 | N=2 | N=4 | N=8 | N=16 |
|---|---|---|---|---|---|
| ensemble | 19 | 20 | 20 | 40 | 72 |
| coordinated | 65 | 71 | 72 | 98 | 114 |

Single-agent ~23.5s. Ensemble is near latency-free to serving capacity (~N=4); coordination costs 3–4× at every N.

---

## Phase 2 — Budget sweep + no-communication control

### 6k budget, full 30 tasks (VERIFIED this session; `results/phase2-6k-combined.jsonl`)

Merge audit: mahika shard (15 tasks) + mahir shard (15 tasks), overlap 0, union 30, identical manifests (`source_hash b3652c80…e662c`), budget 6000, 16-cell grid matched.

| Condition | N=1 | N=2 | N=4 | N=8 | N=16 |
|---|---|---|---|---|---|
| ensemble | 0.50 | 0.53 | 0.50 | 0.50 | 0.37 |
| coordinated | 0.50 | 0.47 | 0.33 | 0.07 | 0.00 |
| independent_revision | 0.50 | 0.43 | 0.33 | 0.10 | 0.00 |
| single | 0.43 | — | — | — | — |

NOTE: single here is 0.43 (this 6k run), distinct from the 0.50 audited Phase 1 baseline.

**Paired deltas, 95% CI (SIG = CI excludes 0):**

`coordinated - ensemble` (no accuracy break-even):
- N=1: +0.00 [-0.10,+0.10] · N=2: -0.07 [-0.17,0.00]
- N=4: -0.17 [-0.30,-0.03] SIG · N=8: -0.43 [-0.60,-0.27] SIG · N=16: -0.37 [-0.53,-0.20] SIG

`coordinated - independent_revision` (communication adds nothing):
- |Δ| ≤ 0.03 at every N; never significant (intervals centered on 0).

`ensemble - single`:
- +0.07 to +0.10 (N=1–8), -0.07 at N=16; CIs touch 0.

**Cost.** Ensemble spends 3–4× fewer tokens at low N (347 vs 1,170 at N=1) with zero coordination overhead; coordinated burns an extra 826–4,000 tokens/task.

### Destructive-revision audit (`analysis/draft_audit/REPORT.md`)
Across 5,764 audited drafts, revision broke correct code 205 times and fixed broken code 7 times — a 29:1 destructive ratio. The revision loop, not coordination, drives the collapse.

### 24k budget — OPEN
Preliminary shard-0 showed the high-N collapse recovering (coordinated@8: 0.07→0.60; @16: 0.00→0.33), confirming budget starvation. Awaiting `results/phase2-24k-mahir.jsonl` (shard-1) to merge and report full-30 with CIs.

---

## Takeaways
1. No accuracy or latency break-even for coordination at matched budget.
2. Coordination is significantly worse than ensemble from N=4 (6k).
3. Peer communication adds nothing (coordinated ≈ independent_revision at every N).
4. The high-N collapse is per-agent budget starvation: it recovers at 24k (pending full confirmation).
5. Revision is destructive (29:1); the ensemble is both cheaper and more robust.

## Provenance / reproduce
- 6k: `python scripts/analyze_cohort.py results/phase2-6k-combined.jsonl`
- Labels: `tasks/research_frozen.json` (approved decomposability)
- Evaluator: fail-closed (raises EvaluationUnavailable on Docker exit≠0)

## Open items
- [ ] Mahir pushes `phase2-24k-mahir.jsonl`; merge + analyze 24k full-30 with CIs
- [ ] Add 24k recovery row to poster + report
- [ ] Confirm 24k shard manifests match (as 6k did)
