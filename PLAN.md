# PLAN.md — Working Plan & Division of Labor

Goal: build the break-even experiment so **Mahika and Mahir can work in parallel**, merge cleanly, and spend as **few credits** as possible.

Current status (November 27): **the full 990-cell SAIL accuracy study is complete, merged and analyzed**. No observed coordinated accuracy crossover at any tested N; at N≥4 paired pointwise intervals favor the baselines. See analysis/completed_sweep/REPORT.md. The frozen study, original hypotheses and task-6 primary/sensitivity policy are unchanged. Earlier sections below retain the original development plan and historical decisions.

## Current remaining work — results-driven update

1. **Mahika: finish and archive the separate Modal latency cohort.** A read-only account check found `break-even-vllm` deployed with one task/container; that proves the endpoint is active, not that the cohort is running or complete. No Modal result files are on main yet. Share the run JSONL, manifest, exact serving/image pins, warmup evidence and deployment identity. Keep the preselected six tasks, three conditions, N=1/2/4/8/16 and two replicates (132 expected cells) unless an explicit documented amendment is necessary. Do not launch a second endpoint or duplicate her run. Shut down compute after completion.
2. **Both: resolve the latency preregistration discrepancy before interpretation.** `configs/latency_preregistration.json` lists task 42 as decomposable and task 2 as monolithic; approved labels and `tasks/latency_cohort.json` correctly say the reverse. The written "3 lowest-ID" rule does not describe the chosen set. Numerically lowest IDs would be decomposable 2/3/4 and monolithic 0/1/6, whereas the committed cohort is 13/39/42/0/1/2. Confirm which task manifest her actual run used and record a dated clarification/deviation. If already running, preserve its original artifacts and do not silently replace tasks, rewrite preregistration history or rerun solely to match the wording. Correctly labeled, the existing six tasks still form a 3/3 split. Any amendment must disclose whether outcomes were already viewed.
3. **Mahir: process-error audit completed; team review and prospective evaluator fix remain.** See analysis/process_error_audit/REPORT.md: all 132 cells replayed, 85 additional passes, audited single accuracy 50%, no coordinated crossover. Original artifacts are preserved. Replace original-score figures in final deliverables and disclose the correction. Before future experiments, fix Docker-unavailable detection to fail closed. Historical audit scope: The combined accuracy study contains 132 process-error rows, 12 per condition/N setting. Review saved code and failure diagnostics; re-evaluate selected saved solutions in the frozen image if needed. Distinguish generated-code errors from environment/fixture faults before attributing everything to model capability. Keep original scores; publish any corrections as separate audited results with a sensitivity analysis.
4. **Both: analyze completed Modal data separately.** Validate coverage and identity, single warmed deployment, concurrency and eligible latency flags. Report paired task-level accuracy and wall-clock latency together, including truncation and checkpoint replay exclusions. Six tasks mean wide uncertainty; do not pool these latencies with SAIL or claim exact cross-provider weights equivalence. Report speed differences alongside accuracy rather than treating fast incorrect outputs as useful break-even.
5. **Write now; finalize after latency and error review.** Draft Methods and full accuracy Results from the committed analysis. Include task-cluster uncertainty, task-6 sensitivity, token usage, frequent selection ties, hosted-revision uncertainty, convenience-sample limits and Mac/WSL execution differences. Frame high-N degradation as consistent with per-call budget starvation, not causal proof or a universal statement about multi-agent systems. Update report/poster figures after the remaining checks.
6. **Optional only: a separately versioned larger-budget ablation.** This could distinguish per-call budget limits from other strategy effects. It is not required to finish and is not authorized or launched by this plan update. Define its question and budget before any extra spending.

Completion criteria: both cohorts archived and audited; accuracy/latency conclusions and uncertainty reported; known fixture/process-error limits disclosed; final report/poster complete; paid deployments stopped. No retrospective changes to the completed study's labels, budget, task set or success criteria.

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
              coordination_tokens, failure_tags)."""
```
`single`, `ensemble`, `coordinated`, `manager_worker` each implement exactly this. Because they share a signature, the eval harness runs them without knowing which is which.

### 0.3 Result schema — one JSON line per run (`results/*.jsonl`)
```json
{"task_id":"bcb_017","condition":"ensemble","n":4,"seed":1,
 "passed":true,"total_output_tokens":5120,"latency_s":8.3,
 "coordination_tokens":0,"failure_tags":[],"model":"<frozen-id>"}
```

The current schema is provisional. Before freezing it, add experiment identity, provider, budget, execution settings, token usage, and transcript/artifact references. Version schema changes together with their producers and consumers.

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

1. **Equal output-token ceilings for the primary experiment.** Give every condition the same total ceiling B. Single gets B; ensemble at N divides B across N calls; coordinated divides B across drafts and revision rounds. Count every model response, including manager planning and integration. Record actual output usage separately: a ceiling does not force a model to consume B. Remove the single-agent-only 1,536-token restriction or select a common feasible B. Track truncation and handle integer remainders without exceeding B.

2. **Run each N separately for the primary ensemble curve.** Subsampling a pool generated with B/N_max tokens per sample gives smaller N only N*B/N_max tokens. It therefore cannot answer the fixed-budget question. Pool reuse is allowed only for a separately labeled fixed-per-sample-budget secondary analysis, with actual per-sample usage and outputs retained. Do not count reused samples multiple times as new API expenditure.

3. **Resume by complete experiment identity.** Persist a manifest containing provider, model/revision and serving configuration, dataset/test hashes, budget, prompts/strategy versions, sampling parameters, concurrency, and code revision. Use `(experiment_id, task_id, condition, n, seed)` for completed cells. Separate stub, Sail, Fireworks, and Modal runs. Persist completed calls if recovery within a cell is required; cell-level skipping alone does not recover interrupted calls.

4. **Pilot before the sweep.** Use the three shipped tasks only for pipeline smoke checks. Run the research pilot on five representative benchmark tasks, including both decomposability strata. Measure actual input/output usage, retries, dollar charges and GPU runtime, truncation, pass rate, and elapsed time. Size the full grid from these measurements and confirmed available credits. The November 16 balances below were supplied by Mahir; refresh them before spending and do not assume credits transfer between accounts.

5. **Control the provider and model.** Use one verified model family/version and document provider aliases, tokenizer, quantization, context limits, and sampling settings. Analyze provider cohorts separately. Prefer one provider for the primary accuracy comparison; Modal is required for controlled latency measurements. Do not silently fail over within a measured run. Verify tool support against current provider capabilities instead of treating README claims as permanent facts.

6. **Real concurrency and real timing.** Execute independent calls concurrently with a fixed concurrency cap shared across conditions. Record actual wall-clock solve time, per-call timings, and evaluation time separately. Fix Modal GPU type/count, vLLM configuration, warm-up policy, and background load. Do not substitute max(call latency) for measured wall-clock time. Label waves when N exceeds concurrency capacity.

7. **Seeds and reproducibility.** Freeze and record seeds and sampling parameters, but do not promise deterministic hosted-model outputs. Archive prompts, responses, usage, errors, and environment metadata. Use repeated seeds and paired task-level uncertainty estimates; the same task across seeds is not an independent new benchmark task.

8. **Selection and coordination definitions.** Freeze the same selection rule for ensemble and coordinated outputs. Exact-code majority voting often ties on real programs; define deterministic tie handling and report tie rates. Never use hidden test results to choose a candidate. Label oracle best-of-N/pass@N separately if reported. Define coordination output explicitly and record peer-context input tokens separately; not all revised solution tokens are communication overhead.

9. **Benchmark and analysis.** Freeze task IDs and tests before the sweep, label decomposability without looking at outcomes, and use an isolated execution environment for generated code. Define accuracy crossover against the single baseline at N=1 and against ensemble at the same N. Report paired effect sizes and uncertainty, both strata, and 'no observed crossover' where appropriate. Define latency crossover separately and report accuracy alongside speed; do not infer it from an accuracy-only helper.

---

## 4. Sync points (keep these short)

- **After step 0:** both confirm the three contracts are committed. Do not start agents before this.
- **After pilot:** 15-minute check — look at cost per cell, decide final task count and N range.
- **Before the sweep:** freeze model ID, task set, seeds, and budget. Write them at the top of `PLAN.md` so they do not drift.
- **Daily (async):** pull before starting, push small reviewed changes, and append a CHANGELOG.md entry for every coherent edit batch following AGENTS.md. Each entry names Mahir or Mahika, the assistant, date/time with timezone, files, change, rationale, and checks. Include the entry in the same commit.

---

## 5. Frozen decisions (fill in and do not change after the sweep starts)

```
Model:               google/gemma-4-31B-it
Primary benchmark:   tasks/research_frozen.json (30 approved tasks)
N values:            1, 2, 4, 8, 16 (single only N=1)
Replicate IDs:       1, 2, 3 (SAIL receives no seed parameter)
Budget per cell:     6000 total output tokens; report actual usage
Conditions:          single, ensemble, coordinated
Provider cohorts:    SAIL accuracy; Modal latency kept separate
Concurrency cap:     4; temperature 0.7
SAIL revision:       sail-unreported-revision-study-v1 (placeholder)
SAIL serving:        sail-hosted-unreported-study-v1 (placeholder)
Evaluator:           shared AMD64 image; 30-second timeout on both hosts
Selection rule:      existing exact-code majority; ties choose earliest candidate
Task 6:              published tests in primary; exclusion sensitivity analysis
Hashes/experiment:   configs/sweep_frozen.json and EVALUATOR_HANDOFF.md
Launch gate:         both evaluator reports pass and prepare-only IDs match
```

---

## 6. First commits (so both can start today)

- **Mahika:** `providers/router.py` stub (co-owned), then `eval/harness.py` + a 2-task smoke run.
- **Mahir:** `agents/coordinated.py` scaffold against the frozen `solve()` signature, using a stub router response so you can build without spending any credits yet.

Build against stubbed responses first; spend real credits only once the harness reads a result line end to end.


## 7. Readiness gates and implementation order

1. **Shared contracts (both):** finalize the experiment manifest, usage and artifact schema, model mappings, budget allocation, selection rule, and timing definitions. The current scaffold is not a frozen interface.
2. **Implementation:** Mahika fixes single/ensemble accounting, resume identity, benchmark loading, isolated evaluation, and paired analysis. Mahir implements actual coordinated/worker concurrency, revision state, coordination accounting, and evidence-based failure tags. Both integrate provider concurrency controls and deployment authentication.
3. **Offline validation:** check global ceilings, actual usage totals, concurrency behavior, provider/config isolation in resume, no reference-solution leakage, executor failures/timeouts, and saved artifacts. Verify the full stub pipeline.
4. **Bounded provider checks:** verify the chosen model on each intended provider and the Modal endpoint authentication. Record failures explicitly. Provider success must not be inferred from a stub response.
5. **Five-task paid pilot:** proceed once gates 1–4 pass. Use measured cost to set final task count, N range, and seeds. Manager-worker remains optional; defer it if it delays the three primary conditions.
6. **Freeze and sweep:** commit the manifest and benchmark split, run isolated provider cohorts, and archive the evidence required for the report. Produce uncertainty-aware accuracy and latency analyses.

The README timeline is a target, not evidence these gates are complete. Aim to
finish setup by Nov 18 and the pilot by Nov 25; reduce scope if the readiness
gates cannot be met before the Nov 26–30 sweep window. Preserve report time on
Dec 1–3. Confirm the course dates independently before treating them as deadlines.


## 8. Available credits — reported November 16, 2026

| Teammate | Sail | Modal | Fireworks |
|---|---:|---:|---:|
| Mahir | 500 | 181.5 | 200 |
| Mahika | 500 | 270 | 200 |
| **Combined** | **1,000** | **451.5** | **400** |

Source: Mahir's reported balances, not a provider dashboard check. Units are
provider credits; USD equivalence and expiry were not supplied. Treat each
account balance separately when scheduling runs. These totals replace the old
approximate Modal balance of 390. Final pilot/sweep allocations remain unset
until model choice and measured cost per cell are available.


## 9. Team decisions — November 22, 2026

Primary scope is single, ensemble, coordinated. Manager-worker is deferred and
removed from default pilot/sweep conditions; its code remains available.

Select `google/gemma-4-12B-it` for pilot validation. Mahir's Sail `/v1/models`
returned this exact ID on November 22. This is a candidate selection, not a
claim of successful inference or a frozen checkpoint revision. Its relatively
small parameter count makes self-hosting a practical candidate compared with
the much larger Sail alternatives; actual GPU/context/concurrency fit must be
measured. Validate Modal and inspect pilot accuracy before freezing the study.
A matching Fireworks deployment has not been verified: do not substitute a
different model or silently fail over to Fireworks. The goal is a sound study,
not spending all provider balances.

Sources reviewed: [Sail models](https://docs.sailresearch.com/models),
[Google model card](https://huggingface.co/google/gemma-4-12B-it).

Accounts remain separate; use balances cumulatively with Mahir first and Mahika
next per provider. Balances are not merged or transferred. See ACCOUNT_HANDOFF.md
for selection commands, readiness requirements, and checkpoint semantics.

## 10. Offline readiness — November 22, 2026

Pilot task manifest: tasks/research_pilot.json, BigCodeBench v0.1.1 IDs
0/1/4/5/6. Labels are assisted, pre-outcome annotations under the documented
rubric; Mahika review is pending. This is a standard-library feasibility subset,
not a representative full-benchmark sample. The full sweep remains unfrozen.

Local Docker reference validation passes all five tasks (31 tests), rejects
five negative controls and passes isolation/timeout probes. The base image is
pinned by digest. Local automated checks cover tests, budget/provenance and
byte-identical 42-cell resume. Communication reports revision output and exact
payload bytes separately; token attribution awaits a frozen tokenizer. Failure
tags report observed evaluator outcomes; MAST causal labels require transcript
review. See EVALUATION.md and validation/evaluator-pilot-v1.json.

## 11. November 26 sweep preparation

The reviewed SAIL seed fix is on main. SAIL seed values are local replicate
labels, not server-side RNG controls. Pursue 31B after Mahika reported persistent
12B unavailability; model/serving freeze still depends on calibration and actual
provider mapping. Do not reuse 12B readiness declarations or relabel its outputs.
The public 31B revision and prospective runtime image are recorded in
configs/modal31_calibration.json; they do not prove Sail serves those exact pins.

Schema-3 task sharding retains a full-study manifest/grid on both laptops, with
strict merging and coverage audits. See SWEEP_RUNBOOK.md. Thirty candidate
references pass 173 tests in the expanded local science evaluator, all 30
negative controls fail, and isolation checks pass. Draft assisted structural
labels await teammate review; the research sweep is not frozen or launched.
Mahika's paid pilot artifacts were absent from GitHub files/releases/Actions
when checked; her reported findings are not independently verified yet.
