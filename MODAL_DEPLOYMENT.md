# Shared Modal deployment contract

The integrated serving scaffold originated in Mahika's branch. It supports the
same explicit authentication policy as direct calls and checkpointed account
handoff. The pinned 31B model has passed a bounded GPU feasibility check;
see the measured scope below before treating any account as ready.

## Authentication (choose consistently on server and client)

Default: `SERVE_AUTH_MODE=proxy` on deployment; set each owner's
`MAHIR_MODAL_AUTH_MODE=proxy` / `MAHIKA_MODAL_AUTH_MODE=proxy` (also the default).
The server requires Modal proxy authentication. Clients send the owner's
`MODAL_PROXY_TOKEN_ID` and `MODAL_PROXY_TOKEN_SECRET` as the combined bearer
credential. No vLLM endpoint key is required in this mode.

Alternative matching Mahika's original approach: `SERVE_AUTH_MODE=endpoint`;
set each owner's `MODAL_AUTH_MODE=endpoint` and `MODAL_ENDPOINT_KEY` to the
vLLM API key. The Modal `vllm-endpoint` secret contains that key as
`VLLM_API_KEY`. The web function does not require proxy authentication in this
mode; a workspace policy may forbid deployment without it. Use proxy mode if
so. An authenticated gateway exposes only model listing and non-streaming
chat completions; vLLM binds to loopback behind it and also receives the key
through its environment. Missing keys fail locally; SDK deployment
tokens are never used as endpoint authentication or fallback.

All client variable names above require the `MAHIR_` or `MAHIKA_` prefix.
Read ACCOUNT_HANDOFF.md for READY, aliases, model/serving revision, deployment
identity and warm-up attestations. Neither auth mode implies readiness.

## Explicit serving pins before deployment

The old vLLM 0.6.3 pin was removed. Before any paid operation, supply:

- `VLLM_IMAGE`: a tested Gemma-compatible image as `registry/image@sha256:...`.
- `SERVE_MODEL_REVISION`: verified 40-character checkpoint commit; also pins tokenizer.
- `SERVE_MODEL_ID`: defaults to the selected candidate `google/gemma-4-31B-it`.
- `SERVE_GPU`: defaults to A100-80GB as a tested with the bounded settings below.
- `SERVE_MAX_MODEL_LEN`: default 8192; verify fit for prompts and outputs.
- `SERVE_CONCURRENCY`: default 4; match runner `MAX_CONCURRENCY`/`--concurrency`.
- `SERVE_AUTH_MODE`: proxy (default) or endpoint, as above.

The configuration parser rejects unpinned images/revisions before Modal is
imported. It validates format, not architecture support or access rights. The
exact selected model's availability, revision, architecture, runtime compatibility
and GPU fit remain live-readiness gates. No substitute model is silently chosen.

The script limits autoscaling to one container and enables configured concurrent
inputs. It uses the shared model cache and optional Hugging Face credential
secret (set `HF_SECRET_NAME` only for models that need it), launches vLLM
without shell interpretation, and pins model/tokenizer
revisions. It does not transfer caches between teammate workspaces. Configure
SDK credentials for the intended workspace separately; prefixed application
variables do not automatically select the Modal CLI account.

Only after those checks, `modal deploy scripts/deploy_modal_vllm.py` is a paid
operation. Warm up and calibrate the deployment, record software/GPU settings,
then mark its account ready. An ephemeral validation does not set READY.

Sources checked November 23, 2026:
- [Modal proxy authentication](https://modal.com/docs/guide/webhook-proxy-auth)
- [Modal input concurrency](https://modal.com/docs/guide/concurrent-inputs)
- [vLLM Gemma 4 recipe](https://docs.vllm.ai/projects/recipes/en/stable/Google/Gemma4.html)

The recipe confirms modern Gemma-family support; it does not validate our exact
candidate model and GPU configuration. Record a verified image digest after
compatibility review, rather than substituting another arbitrary version pin.

November 26 compatibility fixes: the official vLLM registry image requires a
`python` alias and an empty Docker ENTRYPOINT for Modal's function launcher.
The scaffold now applies both. The candidate serving command matches the
calibration's text-only settings: eager execution, 0.9 GPU memory utilization,
max-num-seqs equal to concurrency, no image/audio/video inputs. CPU/memory
requests are 2 cores/8 GiB. These settings must be recorded in serving identity;
a calibration is not proof that a persistent endpoint is warmed or authenticated.

## November 26 measured feasibility

A bounded ephemeral check loaded the pinned 31B model on one A100-SXM4-80GB
using the recorded vLLM image (runtime 0.19.1.dev6+g6d4a8e6d2), BF16, eager
execution, text-only inputs, context 8192 and max-num-seqs 4. Model load took
370.67 s, warm-up 8.37 s, and a four-short-prompt batch 3.86 s. Each response
used two output tokens. These are feasibility measurements, not benchmark
latencies or a long-context guarantee. The app was stopped after completion.
See validation/modal31-feasibility.json. Total billing was not independently
verified; recorded runtime is not the whole bill. No persistent endpoint or
ready flag was created. The remaining live step is endpoint auth/warm-up and
representative workload calibration under a separately recorded serving ID.

## Endpoint validation procedure

`python scripts/validate_modal_endpoint.py --execute` runs a temporary endpoint
using the calibration pins and a random in-memory bearer key. It first caches
public weights using a CPU function in the selected workspace, then checks
missing/wrong credentials, blocked administrative routes, model listing, warmup,
and four concurrent long dataset prompts with 128 output tokens each. This is
not a full-budget study or a substitute for a frozen latency cohort. The script
stops its ephemeral app on normal exit; when launching it under an external
timeout, use its `.app.json` sidecar to explicitly stop the app in a finally block.
No credential is written to the report or command arguments.

The gateway is necessary because vLLM API-key protection alone does not cover
all server routes. See [vLLM security guidance](https://docs.vllm.ai/en/v0.19.1/usage/security/).
Optional local HTTP tests require FastAPI and httpx; the validation environment
used FastAPI 0.115.12 and httpx 0.28.1. Production dependencies come from the
pinned vLLM image. Endpoint mode supports non-streaming study requests only.

## November 26 HTTP validation result

The endpoint-mode gateway passed a live check on Mahir's workspace. Missing and
wrong bearer keys returned 401; an administrative route returned 401 without a
key and 404 with a valid key. Model listing and warmup succeeded. Four concurrent
prompts (the longest by character count in the draft dataset; IDs 77, 117, 124,
13) each returned 128 output tokens in a batch wall time of 8.97 s. Input counts
were 341–382 tokens. Outputs were not scored or inspected; this is infrastructure
evidence, not accuracy or full-budget latency evidence. The app was stopped and
Modal reported zero tasks. See validation/modal-endpoint-validation.json.

CPU prefetch took 311.33 s; the cached GPU weight load subsequently took 27.50 s
and used 57.82 GiB according to vLLM logs. These timings exclude other startup
and teardown work. Total billing remains unverified. The workspace cache is
retained for reuse; no live endpoint or READY setting was left behind. Proxy
authentication remains covered by offline tests, not by this endpoint-mode test.
