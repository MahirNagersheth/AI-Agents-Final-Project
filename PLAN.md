# PLAN.md — Working Plan & Division of Labor

Goal: build the break-even experiment so **Mahika and Mahir can work in parallel**, merge cleanly, and spend as **few credits** as possible.

The whole plan rests on one idea: **agree on the interfaces (the "seams") first.** Once the function signatures and the data format are fixed, each person builds behind their own seam and the pieces snap together. Nobody waits on the other.

---

## 0. The seam (build this together, first, ~1 short session)

Before splitting up, pair for one sitting and lock these three contracts. Everything else depends on them, so changing them later is what causes merge pain.

### 0.1 Provider interface — `providers/router.py`
Every agent calls the model through ONE function. Nobody calls SAIL/Fireworks/Modal directly.

```python
def generate(prompt: str, *, provider: str, model: str,
             max_tokens: int, seed: int, tools: list | None = None) -> Completion:
    """Returns Completion(text, output_tokens, latency_s, raw)."""
```

### 0.2 Agent interface — every condition is one function with the same signature
```python
def solve(task: Task, *, budget_tokens: int, n: int, seed: int) -> Result:
    """Result(code, passed, total_output_tokens, latency_s,
              coordination_tokens, messages, failure_tags)."""
```
`single`, `ensemble`, `coordinated`, `manager_worker` each implement exactly this. Because they share a signature, the eval harness runs them without knowing which is which.

### 0.3 Result schema — one JSON line per run (`results/*.jsonl`)
```json
{"task_id":"bcb_017","condition":"ensemble","n":4,"seed":1,
 "passed":true,"output_tokens":5120,"latency_s":8.3,
 "coordination_tokens":0,"failure_tags":[],"model":"<frozen-id>"}
```

Once these three are committed, the two of you never block each other again.

---

## 1. Division of labor (different files = no merge conflicts)

The split is drawn so you each **own separate files**. You only both touch `router.py` and the schema, which are frozen in step 0.

| Area | File(s) | Mahika | Mahir |
|---|---|---|---|
| Provider router | `providers/router.py` | **co-own (step 0)** | **co-own (step 0)** |
| Eval harness + metrics | `eval/harness.py`, `eval/metrics.py` | **Lead** | review |
| Task loading (BigCodeBench subset) | `tasks/` | **Lead** | review |
| `single` + `ensemble` agents | `agents/single.py`, `agents/ensemble.py` | **Lead** | review |
| `coordinated` (shared workspace) | `agents/coordinated.py` | review | **Lead** |
| `manager_worker` (optional) | `agents/manager_worker.py` | review | **Lead** |
| Failure analysis (MAST tags) | `eval/failure_tags.py` | review | **Lead** |
| Plotting / break-even curves | `analysis/plots.py` | **Lead** | support |
| Report + poster | shared | shared | shared |

Rule of thumb: **if you are editing a file the other person leads, open a PR instead of pushing to main.**

---

## 2. Order of work (what unblocks what)

```
Step 0  (together)        lock router + agent signature + result schema
   │
   ├── Mahika ───────────────────────────────┐
   │   harness → tasks → single → ensemble    │
   │                                          ├── both merge → run PILOT (5 tasks)
   └── Mahir ────────────────────────────────┘
       coordinated → manager_worker → failure_tags
                                          │
                              size full sweep from pilot cost
                                          │
                              run N-sweep → plots → report
```

Because `single`/`ensemble` (Mahika) and `coordinated` (Mahir) are independent files sharing one signature, they are built **simultaneously** and both run on the same harness the moment they land.

---

## 3. Token / credit efficiency (this is where you save the most)

These are ranked by how much they save.

1. **Sample once, subsample for free (biggest win).** The `ensemble` at N=2,4,8,16 does NOT need separate runs. Generate the largest N (say 16) ONCE per task, store all 16 samples, then compute best-of-N / vote for N=2,4,8 by subsampling that pool. One generation pass covers every point on the ensemble curve. This alone cuts ensemble cost by ~4x.

2. **Never re-run a finished cell.** Every run writes a JSONL line keyed by `(task_id, condition, n, seed)`. On start, skip any cell already in `results/`. A crash costs you nothing already done.

3. **Pilot before the sweep.** 5 tasks across conditions first. Measure real tokens/cost per cell, then size the full grid so you do not discover the budget is gone at task 25.

4. **Right provider for the job.** Bulk accuracy generation → SAIL (cheapest, largest pool). Latency and tool-use runs → Modal (self-hosted, you control it). Fireworks only for native tool calls / failover. Do not burn Fireworks on bulk runs.

5. **Cap `max_tokens` per condition** and set stop sequences. A coordinated run left uncapped can 5x its own cost in chatter. Give each condition a hard output ceiling that still fits the budget.

6. **Fixed seeds.** Deterministic reruns mean a re-run reproduces instead of costing new tokens, and your significance tests are honest.

7. **Freeze the model and the eval set early.** Changing either forces re-runs of everything already done.

---

## 4. Sync points (keep these short)

- **After step 0:** both confirm the three contracts are committed. Do not start agents before this.
- **After pilot:** 15-minute check — look at cost per cell, decide final task count and N range.
- **Before the sweep:** freeze model ID, task set, seeds, and budget. Write them at the top of `PLAN.md` so they do not drift.
- **Daily (async):** push small, pull before you start, keep PRs under a few hundred lines so review is fast.

---

## 5. Frozen decisions (fill in and do not change after the sweep starts)

```
Model ID:            <e.g. zai-org/GLM-5.2-FP8>    [decide W1]
Primary benchmark:   BigCodeBench subset
Tasks (count):       <20-30, set after pilot>
N values:            1, 2, 4, 8, 16
Seeds:               1, 2, 3
Budget per task:     <total output tokens, set after pilot>
Matched resource:    total OUTPUT tokens
```

---

## 6. First commits (so both can start today)

- **Mahika:** `providers/router.py` stub (co-owned), then `eval/harness.py` + a 2-task smoke run.
- **Mahir:** `agents/coordinated.py` scaffold against the frozen `solve()` signature, using a stub router response so you can build without spending any credits yet.

Build against stubbed responses first; spend real credits only once the harness reads a result line end to end.
