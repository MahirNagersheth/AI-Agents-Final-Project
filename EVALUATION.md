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
annotate `decomposability` by task ID with `{"label": true, "rationale": "..."}`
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

Docker CLI was available during implementation, but its daemon was stopped.
Container command restrictions were tested with mocks; an actual image build
and live container validation remain outstanding.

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
bills or unknown failed-request charges. Revision-output tokens retain their
legacy label and are not a validated communication-overhead metric.

## Outstanding research work

- Build/run Docker and validate benchmark reference solutions inside it.
- Review the candidate tasks, annotate strata, and freeze the research pilot.
- Verify matching model revisions/endpoints and Modal warm-up/serving settings.
- Run paid pilot, size/freeze the sweep, then produce real results/report/poster.
- Refine communication accounting and validate heuristic failure tags.

On Mahir's machine, existing user NumPy and Matplotlib wheels have mixed CPU
architectures. Use a clean virtual environment with architecture-matched
dependencies on each laptop; the existing user packages were left unchanged.
