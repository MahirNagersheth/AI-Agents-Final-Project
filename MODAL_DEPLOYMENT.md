# Shared Modal deployment contract

The integrated serving scaffold originated in Mahika's branch. It supports the
same explicit authentication policy as direct calls and checkpointed account
handoff. No cloud deployment or live authentication has been validated yet.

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
so. vLLM enforces the endpoint key. Missing keys fail locally; SDK deployment
tokens are never used as endpoint authentication or fallback.

All client variable names above require the `MAHIR_` or `MAHIKA_` prefix.
Read ACCOUNT_HANDOFF.md for READY, aliases, model/serving revision, deployment
identity and warm-up attestations. Neither auth mode implies readiness.

## Explicit serving pins before deployment

The old vLLM 0.6.3 pin was removed. Before any paid operation, supply:

- `VLLM_IMAGE`: a tested Gemma-compatible image as `registry/image@sha256:...`.
- `SERVE_MODEL_REVISION`: verified 40-character checkpoint commit; also pins tokenizer.
- `SERVE_MODEL_ID`: defaults to the selected candidate `google/gemma-4-12B-it`.
- `SERVE_GPU`: defaults to A100-40GB as a candidate, not a validated fit.
- `SERVE_MAX_MODEL_LEN`: default 8192; verify fit for prompts and outputs.
- `SERVE_CONCURRENCY`: default 4; match runner `MAX_CONCURRENCY`/`--concurrency`.
- `SERVE_AUTH_MODE`: proxy (default) or endpoint, as above.

The configuration parser rejects unpinned images/revisions before Modal is
imported. It validates format, not architecture support or access rights. The
exact selected model's availability, revision, architecture, runtime compatibility
and GPU fit remain live-readiness gates. No substitute model is silently chosen.

The script limits autoscaling to one container and enables configured concurrent
inputs. It uses the shared model cache and optional Hugging Face credential
secret, launches vLLM without shell interpretation, and pins model/tokenizer
revisions. It does not transfer caches between teammate workspaces. Configure
SDK credentials for the intended workspace separately; prefixed application
variables do not automatically select the Modal CLI account.

Only after those checks, `modal deploy scripts/deploy_modal_vllm.py` is a paid
operation. Warm up and calibrate the deployment, record software/GPU settings,
then mark its account ready. This integration ran only offline config/auth tests.

Sources checked November 23, 2026:
- [Modal proxy authentication](https://modal.com/docs/guide/webhook-proxy-auth)
- [Modal input concurrency](https://modal.com/docs/guide/concurrent-inputs)
- [vLLM Gemma 4 recipe](https://docs.vllm.ai/projects/recipes/en/stable/Google/Gemma4.html)

The recipe confirms modern Gemma-family support; it does not validate our exact
candidate model and GPU configuration. Record a verified image digest after
compatibility review, rather than substituting another arbitrary version pin.
