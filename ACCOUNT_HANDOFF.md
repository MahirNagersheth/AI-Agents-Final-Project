# Checkpointed account handoff

Both accounts retain their own credits. Managed pilot/sweep runs default to
MAHIR then MAHIKA, independently for each provider. No cross-provider or model
fallback occurs. These runs use ACCOUNT_ORDER; the direct provider-check script
still uses the explicit ACCOUNT/USER_PREFIX selectors.

## What is implemented

- Durable SQLite checkpoints beside the JSONL result file: actual prompt/request,
  successful text, input/output usage, call latency, owner, deployment, events,
  complete cell results and a manifest identifying source/config/dataset content.
- Re-running the same experiment reuses completed cells and calls inside partial
  cells. The same logical request (prompt, seed, budget, model and tools) in the
  same cell identifies the same call. Use distinct seeds for independent samples.
- Explicit billing error codes (`insufficient_quota`, `insufficient_credits`,
  `credit_balance_exhausted`, `billing_hard_limit_reached`) at HTTP 402/403/429
  disable an account. In-flight calls drain before the backup is used. These
  conservative signals are tested with simulated errors; actual provider error
  contracts have not been verified through intentionally exhausting credits.
- Generic 429, authentication failures, network errors and 5xx do not switch
  accounts. SDK automatic retries are disabled. Unknown outcomes stay pending
  until an operator explicitly accepts retry risk. Exactly-once remote billing
  cannot be guaranteed across a server response/client crash boundary.
- Account exhaustion persists in that checkpoint database until explicitly reset.
- Resumed/mixed-account calls cannot produce valid latency results. Aggregation
  suppresses latency across multiple deployments; filter a single deployment
  cohort for a latency comparison. Optional manager-worker timing remains outside the primary harness.
- JSONL is an atomic export of committed SQLite cells, not the source of resume
  truth. The database has one owning process; agent threads may run concurrently.
  File locking supports macOS/Linux. No distributed scheduler is implemented.

## Prepare accounts (required before live runs)

`python scripts/check_account_readiness.py sail` checks declarations offline.
Use `modal` or `fireworks` for those routes. It never certifies live availability.
Configure each account in the local environment after validating its endpoint:

```dotenv
# Repeat with MAHIKA and with FIREWORKS/MODAL as applicable.
MAHIR_SAIL_READY=1
MAHIR_SAIL_MODEL_ID=google/gemma-4-12B-it
MAHIR_SAIL_MODEL_REVISION=<verified checkpoint revision>
MAHIR_SAIL_SERVING_ID=<verified serving configuration identifier>
# Existing MAHIR_SAIL_API_KEY is used; do not put keys in this document.
```

Both accounts must declare the selected canonical model and identical revision
and serving identity. READY is an operator attestation after a real smoke check,
not a flag to set merely to bypass validation. Set a single-account order until
both are prepared: `SAIL_ACCOUNT_ORDER=MAHIR`. Once both are ready, use
`SAIL_ACCOUNT_ORDER=MAHIR,MAHIKA` (the default). Equivalent FIREWORKS_ACCOUNT_ORDER
and MODAL_ACCOUNT_ORDER variables are independent. Ordering and key rotation do
not alter experiment identity; model/source/dataset/budget changes do.

Fireworks additionally requires each owner's FIREWORKS_MODEL_ALIAS to identify
the verified provider model or deployment alias. The pilot Gemma model's
Fireworks availability remains unverified; do not mark that route ready yet.

Modal additionally requires, for each owner:

- `MODAL_ENDPOINT`: HTTPS OpenAI-compatible URL ending in `/v1`.
- `MODAL_MODEL_ALIAS`: model name served by that endpoint.
- `MODAL_DEPLOYMENT_ID`: unique identifier for the workspace/deployment cohort.
- `MODAL_AUTH_MODE`: `proxy` (default) or `endpoint`, matching the server.
  Proxy mode requires `MODAL_PROXY_TOKEN_ID` and `MODAL_PROXY_TOKEN_SECRET`;
  endpoint mode requires `MODAL_ENDPOINT_KEY`. SDK `MODAL_TOKEN_ID` /
  `MODAL_TOKEN_SECRET` never authenticate inference requests. See MODAL_DEPLOYMENT.md.
- `MODAL_WARMED=1`: only after the deployment's warm-up/calibration has completed.

Prefix these fields with `MAHIR_` or `MAHIKA_`. Deploy the same pinned model and
server configuration to both workspaces before expecting automatic handoff.
Maintain external dataset/checkpoint copies; transfer required volumes and
verify checksums before switching. No live deployment, volume transfer or GPU
call migration is performed by this code. Existing calls cannot move workspaces.
[Modal proxy authentication](https://modal.com/docs/guide/webhook-proxy-auth)
explains the combined endpoint token used by the router.

## Run and recover

Pilot/sweep scripts use the managed path automatically. Default provider remains
stub. Set RESULTS_PATH to isolate experiments, for example:

```sh
PROVIDER=stub RESULTS_PATH=results/handoff-smoke.jsonl python scripts/run_pilot.py
# Real requests only after provider readiness AND experiment safety gates pass:
python scripts/run_pilot.py --provider sail --benchmark-manifest tasks/research_pilot.json --results results/sail-pilot.jsonl
```

Rerun the same command after an interruption. Completed calls are not sent again.
A different experiment cannot overwrite the same JSONL; choose another path.
Old scaffold result files are rejected rather than silently treated as complete.

Inspect calls without printing their prompts, responses or keys:

```sh
python scripts/checkpoint_admin.py results/sail-pilot.jsonl.sqlite3 status
```

If a pending call's outcome is unknown, inspect provider billing/status first.
Retry only when the potential duplicate charge is acceptable:

```sh
python scripts/checkpoint_admin.py results/sail-pilot.jsonl.sqlite3 retry-uncertain CALL_ID --accept-possible-duplicate-charge
```

For confirmed depletion without a recognized structured error, stop the runner
and mark that account disabled, then rerun:

```sh
python scripts/checkpoint_admin.py results/sail-pilot.jsonl.sqlite3 disable-account sail MAHIR
# After replenishment, explicitly re-enable it:
python scripts/checkpoint_admin.py results/sail-pilot.jsonl.sqlite3 enable-account sail MAHIR
```

A pending call still requires explicit resolution; disabling an account does not
claim its in-flight request was unbilled. Recovery commands refuse to edit a
checkpoint database owned by an active runner.

For laptop handoff, stop the process, securely copy the SQLite database AND JSONL
to the other laptop, use matching source/configuration, then resume. Do not run
both copies concurrently. Response checkpoints are local portable artifacts,
not synchronized by Git. They are ignored by Git and may contain task/model data.
The November 16 credit balances remain historical, not an automatic balance feed.

## Remaining research gates

The benchmark loader, primary-condition token ceilings/concurrency, Docker
executor, and paired analysis are implemented; see EVALUATION.md. Local container
validation now passes. A five-task standard-library feasibility pilot is fixed;
teammate annotation review, broader study selection, verified model serving,
tokenizer-based communication attribution and final sweep freeze remain open. No paid pilot
or training was run during this implementation.
