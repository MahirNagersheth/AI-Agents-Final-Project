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


def _owner(provider: str) -> str:
    owner = os.environ.get(f"{provider.upper()}_ACCOUNT", USER_PREFIX).upper()
    if owner not in {"MAHIR", "MAHIKA"}:
        raise ValueError(f"{provider.upper()}_ACCOUNT must be MAHIR or MAHIKA")
    return owner


SAIL_ACCOUNT = _owner("sail")
FIREWORKS_ACCOUNT = _owner("fireworks")
MODAL_ACCOUNT = _owner("modal")


def _env(owner: str, suffix: str, default: str = "") -> str:
    return os.environ.get(f"{owner}_{suffix}", default)


SAIL_API_KEY = _env(SAIL_ACCOUNT, "SAIL_API_KEY")
SAIL_BASE_URL = _env(SAIL_ACCOUNT, "SAIL_BASE_URL", "https://api.sailresearch.com/v1")
SAIL_MODEL = _env(SAIL_ACCOUNT, "SAIL_MODEL")
FIREWORKS_API_KEY = _env(FIREWORKS_ACCOUNT, "FIREWORKS_API_KEY")
FIREWORKS_BASE_URL = _env(FIREWORKS_ACCOUNT, "FIREWORKS_BASE_URL", "https://api.fireworks.ai/inference/v1")
MODAL_TOKEN_ID = _env(MODAL_ACCOUNT, "MODAL_TOKEN_ID")
MODAL_TOKEN_SECRET = _env(MODAL_ACCOUNT, "MODAL_TOKEN_SECRET")
MODAL_ENDPOINT = _env(MODAL_ACCOUNT, "MODAL_ENDPOINT")
PRIMARY_CONDITIONS = ["single", "ensemble", "coordinated"]
FIXED_N = {"single": 1, "strong_single": 1, "manager_team": 4}
CONDITION_CHOICES = PRIMARY_CONDITIONS + ["independent_revision", "strong_single", "manager_team"]
# Selected for pilot validation; checkpoint revision/serving settings not frozen.
PILOT_MODEL_ID = "google/gemma-4-31B-it"


# --- Frozen experiment decisions (edit after pilot, then stop) ---
FROZEN = {
    "model_id": os.environ.get("MODEL_ID", PILOT_MODEL_ID),   # the ONE model used everywhere
    "default_provider": os.environ.get("PROVIDER", "stub"),  # stub | sail | fireworks | modal
    "benchmark": "bigcodebench-subset",
    "n_values": [1, 2, 4, 8, 16],
    "seeds": [1, 2, 3],
    "budget_tokens": 6000,      # total OUTPUT tokens per task (matched resource)
    "max_concurrency": int(os.environ.get("MAX_CONCURRENCY", "4")),
    "temperature": 0.7,
    "executor": os.environ.get("EVAL_BACKEND", "docker"),
    "eval_image": os.environ.get("EVAL_IMAGE", "ai-agents-eval:local"),
    "input_usd_per_million": None,
    "output_usd_per_million": None,
    "exec_timeout_s": 30,
}

# Opt in for the prospective Kimi calibration; the manifest records the mode.
if os.environ.get("KIMI_REASONING_EFFORT"):
    if FROZEN["model_id"] != "moonshotai/Kimi-K3.1-Pro":
        raise ValueError("KIMI_REASONING_EFFORT requires the Kimi pilot model")
    if os.environ["KIMI_REASONING_EFFORT"] != "low":
        raise ValueError("Only low effort has been probed for this calibration")
    FROZEN["reasoning_effort"] = "low"
