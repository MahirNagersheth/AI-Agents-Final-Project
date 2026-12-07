"""The ONE place that talks to a model. Every agent calls generate().

Providers:
  - stub      : no network, no credits. Deterministic. For building the pipeline.
  - sail      : OpenAI-compatible. Bulk accuracy runs. NO native tool calling.
  - fireworks : OpenAI-compatible. Native tool calling + failover.
  - modal     : your self-hosted vLLM endpoint. Latency + tool use.

Swap providers by passing provider=... ; nothing else in the codebase changes.
"""
from __future__ import annotations

import hashlib
import time
from contextlib import contextmanager
import threading

from core.types import Completion
from core import config


# ------------------------------------------------------------------ stub
def _stub_generate(prompt: str, *, seed: int, max_tokens: int) -> Completion:
    """Deterministic fake model. Returns the reference solution embedded in the
    prompt when present (so the executor runs real pass/fail), and sometimes a
    buggy variant, chosen by a hash of (prompt, seed) so some cells pass and
    some fail. This exercises the PLUMBING only — it is not a research result.
    """
    h = int(hashlib.sha256(f"{prompt}|{seed}".encode()).hexdigest(), 16)
    # The task loader puts a hidden "#REF:\n<code>" block in the stub prompt.
    ref = ""
    if prompt.endswith('Return exactly three distinct nonempty assignment strings as JSON: ["first assignment", "second assignment", "third assignment"].'):
        return Completion(text='["Implement input handling","Implement core computation","Handle output formatting"]',
                          output_tokens=min(max_tokens, 20), latency_s=0.001)
    if "#REF:" in prompt:
        # take the LAST reference block, bounded by #ENDREF, so peer text in a
        # revision prompt does not leak into the extracted solution
        ref = prompt.rsplit("#REF:", 1)[1]
        if "#ENDREF" in ref:
            ref = ref.split("#ENDREF", 1)[0]
    ref = ref.strip("\n")
    text = ref
    # ~30% of the time, inject a bug so pass rates are not trivially 100%.
    if ref and (h % 10) < 3:
        text = ref.replace("return", "return None  #", 1)
    tokens = min(max_tokens, max(1, len(text.split())))
    time.sleep(0.0)  # stub latency is ~0; real latency only matters on modal
    return Completion(text=f"```python\n{text}\n```",
                      output_tokens=tokens, latency_s=0.001, raw={"stub": True})


# ------------------------------------------------------------- openai-compatible
def _openai_generate(prompt, *, base_url, api_key, model, max_tokens, seed, tools):
    from openai import OpenAI  # imported lazily so stub mode needs no install
    client = OpenAI(base_url=base_url, api_key=api_key, max_retries=0, timeout=120.0)
    t0 = time.perf_counter()
    kwargs = dict(model=model,
                  messages=[{"role": "user", "content": prompt}],
                  max_tokens=max_tokens, temperature=config.FROZEN["temperature"])
    # Some providers (SAIL) reject the `seed` parameter. Send it only when given;
    # callers pass seed=None for providers that do not support it.
    if model == "moonshotai/Kimi-K3.1-Pro" and "reasoning_effort" in config.FROZEN:
        kwargs["reasoning_effort"] = config.FROZEN["reasoning_effort"]
    if seed is not None:
        kwargs["seed"] = seed
    if tools:
        kwargs["tools"] = tools
    try:
        resp = client.chat.completions.create(**kwargs)
    finally:
        client.close()
    latency = time.perf_counter() - t0
    text = resp.choices[0].message.content or ""
    if resp.usage is None or resp.usage.completion_tokens is None:
        raise ValueError("Provider omitted actual token usage")
    usage = resp.usage
    metadata = {
        "response_model": getattr(resp, "model", None),
        "service_tier": getattr(resp, "service_tier", None),
        "usage": usage.model_dump(exclude_none=True)
                 if hasattr(usage, "model_dump")
                 else {"completion_tokens": usage.completion_tokens,
                       "prompt_tokens": usage.prompt_tokens},
    }
    return Completion(text=text, provider_metadata=metadata,
                      output_tokens=usage.completion_tokens,
                      latency_s=latency, raw=resp, input_tokens=resp.usage.prompt_tokens,
                      finish_reason=resp.choices[0].finish_reason)


_SESSION = None
_SESSION_LOCK = threading.Lock()


@contextmanager
def checkpoint_session(session):
    global _SESSION
    if not _SESSION_LOCK.acquire(blocking=False):
        raise RuntimeError("Only one experiment session per process is supported")
    _SESSION = session
    try:
        yield
    finally:
        _SESSION = None
        _SESSION_LOCK.release()


def send_account(account, *, prompt, provider, model, max_tokens, seed, tools):
    if account.provider != provider or account.model != model:
        raise ValueError("Account/model mismatch")
    if provider == 'stub':
        return _stub_generate(prompt, seed=seed, max_tokens=max_tokens)
    return _openai_generate(prompt, base_url=account.endpoint,
                            api_key=account.credentials(), model=account.alias,
                            max_tokens=max_tokens,
                            seed=None if provider == 'sail' else seed, tools=tools)



# ------------------------------------------------------------------ public API
def generate(prompt: str, *, provider: str | None = None, model: str | None = None,
             max_tokens: int = 1024, seed: int = 0, tools: list | None = None
             ) -> Completion:
    provider = provider or config.FROZEN["default_provider"]
    model = model or config.FROZEN["model_id"]

    if provider != 'stub' and '#REF:' in prompt:
        raise ValueError('Reference-bearing stub prompt cannot be sent to a real provider')
    if _SESSION is not None:
        return _SESSION.generate(prompt=prompt, provider=provider, model=model,
                                 max_tokens=max_tokens, seed=seed, tools=tools)
    if provider == "stub":
        return _stub_generate(prompt, seed=seed, max_tokens=max_tokens)

    if provider == "sail":
        if tools:
            raise ValueError("SAIL does not support native tool calling; "
                             "use provider='fireworks' or 'modal' for tool use.")
        # SAIL rejects the `seed` parameter, so do not send it.
        return _openai_generate(prompt, base_url=config.SAIL_BASE_URL,
                                api_key=config.SAIL_API_KEY, model=model,
                                max_tokens=max_tokens, seed=None, tools=None)

    if provider == "fireworks":
        return _openai_generate(prompt, base_url=config.FIREWORKS_BASE_URL,
                                api_key=config.FIREWORKS_API_KEY, model=model,
                                max_tokens=max_tokens, seed=seed, tools=tools)

    if provider == "modal":
        if not config.MODAL_ENDPOINT:
            raise ValueError("Set MAHIKA_MODAL_ENDPOINT to your deployed vLLM URL.")
        return _openai_generate(prompt, base_url=config.MODAL_ENDPOINT,
                                api_key=_modal_proxy_key(), model=model,
                                max_tokens=max_tokens, seed=seed, tools=tools)

    raise ValueError(f"Unknown provider: {provider}")


def _modal_proxy_key():
    # Backwards-compatible helper name; direct and managed routes share policy.
    from providers.accounts import modal_credentials
    return modal_credentials(config.MODAL_ACCOUNT)
