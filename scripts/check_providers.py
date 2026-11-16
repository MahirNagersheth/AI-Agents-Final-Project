"""Ping each provider with a tiny prompt to confirm your keys work.

    python scripts/check_providers.py            # checks stub (always) + any configured
    python scripts/check_providers.py sail        # check one provider
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from providers import router  # noqa: E402
from core import config  # noqa: E402


def check(provider: str):
    try:
        comp = router.generate("Reply with the single word: ok",
                               provider=provider, max_tokens=8, seed=0)
        print(f"[ OK ] {provider:10s} -> {comp.text.strip()[:40]!r} "
              f"({comp.output_tokens} tok, {comp.latency_s:.2f}s)")
    except Exception as e:
        print(f"[FAIL] {provider:10s} -> {type(e).__name__}: {e}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        check(sys.argv[1])
    else:
        check("stub")
        if config.SAIL_API_KEY:
            check("sail")
        if config.FIREWORKS_API_KEY:
            check("fireworks")
        if config.MODAL_ENDPOINT:
            check("modal")
        print("\n(Only stub runs with no keys. Fill .env to test the real providers.)")
