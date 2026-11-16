"""Central config. Reads .env, holds the frozen experiment decisions.

Fill FROZEN after the pilot. Changing it mid-sweep forces re-runs.
"""
from __future__ import annotations

import os

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass  # dotenv optional; env vars may be set another way


# --- Which credentials do we have? (prefix lets each teammate use their own) ---
USER_PREFIX = os.environ.get("USER_PREFIX", "MAHIKA")


def _env(suffix: str, default: str = "") -> str:
    return os.environ.get(f"{USER_PREFIX}_{suffix}", default)


SAIL_API_KEY = _env("SAIL_API_KEY")
SAIL_BASE_URL = _env("SAIL_BASE_URL", "https://api.sailresearch.com/v1")
SAIL_MODEL = _env("SAIL_MODEL")

FIREWORKS_API_KEY = _env("FIREWORKS_API_KEY")
FIREWORKS_BASE_URL = _env("FIREWORKS_BASE_URL", "https://api.fireworks.ai/inference/v1")

MODAL_TOKEN_ID = _env("MODAL_TOKEN_ID")
MODAL_TOKEN_SECRET = _env("MODAL_TOKEN_SECRET")
# The vLLM web endpoint you deploy on Modal (OpenAI-compatible). Set after deploy.
MODAL_ENDPOINT = _env("MODAL_ENDPOINT", "")


# --- Frozen experiment decisions (edit after pilot, then stop) ---
FROZEN = {
    "model_id": SAIL_MODEL or "stub-model",   # the ONE model used everywhere
    "default_provider": os.environ.get("PROVIDER", "stub"),  # stub | sail | fireworks | modal
    "benchmark": "bigcodebench-subset",
    "n_values": [1, 2, 4, 8, 16],
    "seeds": [1, 2, 3],
    "budget_tokens": 6000,      # total OUTPUT tokens per task (matched resource)
    "per_call_max_tokens": 1536,
    "exec_timeout_s": 10,
}
