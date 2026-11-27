# Evaluation workflow

The non-training pipeline supports single, independent ensemble and coordinated
conditions. No training is required by this study: the remaining paid work is
model deployment/inference and evaluation. Use this guide together with
ACCOUNT_HANDOFF.md. Do not treat stub outputs as research findings.

## Offline verification

From the repository root with requirements installed:

```sh
PROVIDER=stub python3 -m unittest discover -s tests -v
python3 scripts/run_pilot.py --provider stub --results results/smoke.jsonl
python3 scripts/run_pilot.py --provider stub --results results/smoke.jsonl
python3 analysis/plots.py results/smoke.jsonl --out-dir results/smoke-plots
```

The pilot smoke grid has 42 cells (three sample tasks, two seeds, N=1/2/4,
single at N=1 only). The second invocation resumes without new generation.
Use a new result path after source/config/task changes. Results and SQLite
checkpoints are ignored by Git. JSON summaries include paired effects, task-level
bootstrap intervals, observed crossovers and unknown cost counts. Figures label
stub data and suppress ineligible latency. An observed crossover is exploratory,
not a significance claim or a guarantee beyond tested N.

## Benchmark preparation

`tasks/pilot_candidate.json` pins five standard-library BigCodeBench tasks from
the official v0.1.1 release. It is an integration candidate, not a representative
research split. Restore its ignored data cache on another laptop with:

```sh
python3 scripts/prepare_benchmark.py --restore tasks/pilot_candidate.json
```

Restoration verifies the committed SHA-256. Loading also checks hashes, IDs and
order; model prompts exclude canonical solutions and hidden tests. The release
was selected explicitly because the upstream documented v0.1.4 asset was not
available during setup. Do not silently change versions. To create another
subset, use `prepare_benchmark.py --version VERSION --ids ID ... --data NEW_PATH
--manifest NEW_MANIFEST`. See `--help` for offline snapshot input.

Before the research pilot, select representative tasks covering both strata and
annotate `decomposability` by task ID with `{"value": true, "reason": "..."}`
or false, based on task structure before seeing outcomes. Missing labels stay
unknown and are excluded from H2 strata. Keep the candidate manifest unchanged
as integration evidence and create a separate research manifest. The full
20–30 task selection follows pilot cost measurements.

## Isolated evaluator

Start Docker Desktop and build the standard-library evaluator:

```sh
docker build -t ai-agents-eval:local eval/docker
```

The harness resolves the image to its immutable local ID before any generation.
Containers have no network or host mounts, run as nonroot with dropped
capabilities, a read-only root filesystem, a bounded temporary filesystem,
CPU/memory/PID limits and timeout/output caps. API credentials are not passed
into containers. Only shipped trusted stub fixtures execute locally. This is
research evaluation isolation, not a guarantee against deliberately adversarial
code or test manipulation. The tests and candidate share an interpreter.

Unittest classes are actually discovered and executed. Missing dependencies,
empty unittest suites and Docker launch failures abort instead of silently
scoring the model as incorrect. Candidate assertions, syntax errors, timeouts
and runtime failures are scored failures with diagnostics. Select an image with
pinned dependencies when expanding beyond standard-library tasks, and validate
reference solutions inside that image before paid inference. Reference code
must never be added to model prompts.

Local Docker validation is now complete. All five reference solutions passed
(31 tests); all five negative controls failed. Nonroot/read-only filesystem,
network denial, environment filtering and timeout checks passed. Run
`python3 scripts/validate_evaluator.py` to reproduce; evidence is in
`validation/evaluator-pilot-v1.json`. The Docker base image is digest-pinned.
These checks do not establish a security boundary against every possible attack.

## Real pilot and measurement rules

After the evaluator, dataset strata and provider readiness are verified:

```sh
python3 scripts/run_pilot.py --provider sail --benchmark-manifest tasks/research_pilot.json --results results/sail-pilot.jsonl
```

This is a paid command; it was not run during setup. `run_sweep.py` shares the
same options. Real pilots require five benchmark tasks; the sample fixtures
cannot run through real providers. Account setup is in ACCOUNT_HANDOFF.md.

Every condition receives ceiling B: single uses one call, ensemble splits B
across N concurrent calls, coordinated splits B across N times three calls.
Integer remainders are retained. Actual output usage must fit each allocation.
The shared concurrency cap defaults to four. Each N is generated separately.
Selection is exact code after trailing-whitespace normalization, with earliest
agent index breaking ties; hidden tests never select a winner. Results record
ties, truncation, evaluation status, actual input/output usage and provenance.
Solve wall time excludes test execution. Only verified, warmed Modal deployments
qualify for latency; cached and mixed-account cells are excluded. Comparisons
pair task and seed, average seeds within task, and bootstrap tasks. Latency is
analyzed within deployment cohorts. Missing prices stay unknown; optional
input/output USD-per-million config rates estimate token cost only, not GPU
bills or unknown failed-request charges. The `communication` record separates initial/revision output, total revision
input and exact UTF-8 peer/own payload bytes. Peer token attribution remains
null until a frozen tokenizer is available; bytes are never called tokens.
The legacy `coordination_tokens` field is retained for compatibility only.
Failure tags report observed evaluator status and truncation context, not MAST
root causes or conclusions drawn from token ratios.

## Outstanding research work

- Mahika reviews the pre-outcome pilot labels in tasks/ANNOTATION.md; pilot v1
  task IDs/checksum and assisted labels are fixed in tasks/research_pilot.json.
- Verify matching model revisions/endpoints and Modal warm-up/serving settings.
- Run paid pilot, size/freeze the sweep, then produce real results/report/poster.
- Add tokenizer-based peer-input attribution after model/tokenizer freeze;
  manually review real failure transcripts before making MAST claims.

On Mahir's machine, existing user NumPy and Matplotlib wheels have mixed CPU
architectures. Use a clean virtual environment with architecture-matched
dependencies on each laptop; the existing user packages were left unchanged.

## Reproducible local setup and deliverable drafts

Use Python 3.11 in a clean environment (offline checks also passed on local
Python 3.9). The plotting dependency snapshot is version-pinned, not a
cross-platform hashed lock; real provider packages remain in requirements.txt.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-offline.lock
.venv/bin/python scripts/check_offline.py
.venv/bin/python scripts/prepare_benchmark.py --restore tasks/research_pilot.json
docker build -t ai-agents-eval:local eval/docker
.venv/bin/python scripts/validate_evaluator.py
```

The automated local check runs tests plus a temporary 42-cell stub grid and
verifies byte-identical resume. It does not require credentials or Docker.
No hosted CI workflow is enabled, so pushing does not spend CI minutes.
`report/REPORT_OUTLINE.md` and `report/POSTER_OUTLINE.md` provide methods and
figure placeholders without invented findings. Provider/model validation and
pilot/sweep expenditure remain separate gates.

## Integrated teammate branch

INTEGRATION.md records the branch reconciliation. Mahika's 30-task snapshot is
available through `--benchmark-manifest tasks/mahika_candidate.json` for future
sweep preparation. It requires dependency/reference validation and label review;
it is not accepted by the five-task pilot command. Real generation never sees
its stored reference field. `python3 -m eval.metrics RESULTS.jsonl` now includes
her report interface backed by the matched-seed task-bootstrap implementation.
See MODAL_DEPLOYMENT.md for the shared endpoint/proxy authentication contract.

## November 26: task-sharded runs

Read SWEEP_RUNBOOK.md before splitting the study. Both machines pass the full
manifest and identical grid, then use --shard-index/--shard-count. Schema 3
manifests include the full grid; artifacts from older source versions are not
silently migrated. scripts/merge_results.py performs strict compatibility and
coverage checks. Native Windows remains unsupported; use WSL2 with Docker.

The science evaluator adds pinned Python packages and unzip for the imported
30-task candidate set. Use `docker build -t ai-agents-eval-science:local
eval/docker-science`, then `EVAL_IMAGE=ai-agents-eval-science:local python3
scripts/validate_evaluator.py --manifest tasks/research_draft.json --output
results/candidate-validation.json`. Distribute one image artifact between
laptops; independently built or cross-architecture images may differ in identity.
