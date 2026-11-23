"""Shared budget allocation and bounded parallel sampling for primary conditions."""
from concurrent.futures import ThreadPoolExecutor
from core import config
from providers import router


def allocate_budget(budget, calls):
    if (type(budget) is not int or type(calls) is not int or calls < 1 or budget < calls):
        raise ValueError('Budget must provide at least one token per scheduled call')
    quotient, remainder = divmod(budget, calls)
    return [quotient + (i < remainder) for i in range(calls)]


def generate_batch(prompts, caps, seeds, *, provider, model, concurrency=None):
    concurrency = config.FROZEN['max_concurrency'] if concurrency is None else concurrency
    if type(concurrency) is not int or concurrency < 1:
        raise ValueError('Concurrency must be a positive integer')
    if not prompts or len(prompts) != len(caps) or len(prompts) != len(seeds):
        raise ValueError('Each call requires a prompt, budget and seed')
    def call(args):
        prompt, cap, seed = args
        completion = router.generate(prompt, provider=provider, model=model, max_tokens=cap, seed=seed)
        if type(completion.output_tokens) is not int or not 0 <= completion.output_tokens <= cap:
            raise ValueError('Provider returned invalid or over-budget token usage')
        return completion
    with ThreadPoolExecutor(max_workers=min(concurrency, len(prompts))) as pool:
        return list(pool.map(call, zip(prompts, caps, seeds)))
