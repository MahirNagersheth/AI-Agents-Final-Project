"""Deploy the frozen model on Modal as an OpenAI-compatible vLLM endpoint.

This is what unblocks the LATENCY half of the study: a self-hosted endpoint you
control, so wall-clock timing reflects your architecture and not a shared
provider's queue. Accuracy runs can stay on SAIL; use this for latency cohorts.

--------------------------------------------------------------------------------
ONE-TIME SETUP (do these before `modal deploy`)
--------------------------------------------------------------------------------
1. Install + authenticate Modal (uses YOUR Modal account = your GPU credits):
       pip install modal
       modal token new                      # or: set MAHIKA_MODAL_TOKEN_ID/SECRET

2. gemma-4-12B-it is GATED on Hugging Face. Accept the license on its model page
   with your HF account, create an HF token, and store it as a Modal secret:
       modal secret create huggingface HF_TOKEN=hf_xxx

3. Pick the endpoint API key that callers must present, and store it as a secret.
   This is the endpoint auth, SEPARATE from your Modal SDK tokens:
       modal secret create vllm-endpoint VLLM_API_KEY=choose-a-long-random-string

--------------------------------------------------------------------------------
DEPLOY
--------------------------------------------------------------------------------
       modal deploy scripts/deploy_modal_vllm.py

Modal prints a URL like  https://<you>--break-even-vllm-serve.modal.run
Your OpenAI base_url is that URL + "/v1". Put these in your .env (own prefix):
       MAHIKA_MODAL_ENDPOINT=https://<you>--break-even-vllm-serve.modal.run/v1
       MAHIKA_MODAL_ENDPOINT_KEY=<the same VLLM_API_KEY you chose above>

Then verify and run latency cohorts:
       PROVIDER=modal python scripts/check_providers.py modal
       PROVIDER=modal CONCURRENCY=8 python scripts/run_sweep.py

--------------------------------------------------------------------------------
NOTES
--------------------------------------------------------------------------------
- Keep SERVING config (GPU type, dtype, max-model-len, vLLM version) FIXED across
  all latency runs and record it; it is part of the frozen experiment identity.
- Cold starts add startup latency. scaledown_window keeps the container warm
  between calls; warm the endpoint and discard the first calls before timing.
- A 12B model in bf16 fits on one A100-40GB. L40S (48GB) is a cheaper option;
  measure both only as separately labeled latency cohorts, never mixed.
"""
from __future__ import annotations

import modal

# ---- FROZEN serving configuration (record these in PLAN.md section 5) --------
MODEL_ID = "google/gemma-4-12B-it"
VLLM_VERSION = "0.6.3"          # pin it; changing it is a new latency cohort
GPU = "A100-40GB"              # one card holds a 12B model in bf16
MAX_MODEL_LEN = 8192
PORT = 8000
SCALEDOWN_WINDOW = 300         # seconds to stay warm after the last request
# -----------------------------------------------------------------------------

app = modal.App("break-even-vllm")

# Model weights are cached on a Volume so they download once, not per cold start.
hf_cache = modal.Volume.from_name("hf-cache", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install(f"vllm=={VLLM_VERSION}", "huggingface_hub[hf_transfer]")
    .env({"HF_HUB_ENABLE_HF_TRANSFER": "1", "HF_HOME": "/root/.cache/huggingface"})
)


@app.function(
    image=image,
    gpu=GPU,
    volumes={"/root/.cache/huggingface": hf_cache},
    secrets=[
        modal.Secret.from_name("huggingface"),     # HF_TOKEN (gated model access)
        modal.Secret.from_name("vllm-endpoint"),   # VLLM_API_KEY (endpoint auth)
    ],
    timeout=60 * 60,
    scaledown_window=SCALEDOWN_WINDOW,
)
@modal.web_server(port=PORT, startup_timeout=60 * 15)
def serve():
    """Launch vLLM's OpenAI-compatible server guarded by VLLM_API_KEY."""
    import os
    import subprocess

    cmd = [
        "vllm", "serve", MODEL_ID,
        "--host", "0.0.0.0", "--port", str(PORT),
        "--served-model-name", MODEL_ID,
        "--max-model-len", str(MAX_MODEL_LEN),
        "--api-key", os.environ["VLLM_API_KEY"],   # callers must send this key
        "--dtype", "bfloat16",
    ]
    subprocess.Popen(" ".join(cmd), shell=True)


@app.local_entrypoint()
def main():
    """`modal run` prints how to wire the endpoint into your .env."""
    print("Deploy with:  modal deploy scripts/deploy_modal_vllm.py")
    print("Then set in .env:")
    print("  MAHIKA_MODAL_ENDPOINT=<printed-url>/v1")
    print("  MAHIKA_MODAL_ENDPOINT_KEY=<your VLLM_API_KEY>")
    print(f"Serving model: {MODEL_ID}  on {GPU}  (vLLM {VLLM_VERSION})")
