"""Matched reviewed programs: one author or a manager with three workers."""
import json
import re
from time import perf_counter

from agents.base import build_prompt, extract_code
from agents.execution import generate_batch
from core import config
from core.types import Result
from eval.executor import evaluate

PLAN = (
    "Write a delegation brief in plain English. Give each worker a distinct substantive "
    "implementation responsibility. For each assignment describe its inputs, expected "
    "output and interface to the other work. Leave implementation to the workers. "
    "Describe one internally callable helper per worker and name its interface. "
    "Exclude code snippets and pseudocode. You own the public entry point, wrapper, integration and review. "
    'Return exactly three distinct nonempty assignment strings as JSON: ["first assignment", "second assignment", "third assignment"].'
)
STAGES = {'manager_team': [('plan', 2000), ('worker1', 3000), ('worker2', 3000),
                           ('worker3', 3000), ('integrate', 5000), ('review', 8000)],
          'strong_single': [('draft', 16000), ('review', 8000)]}


def solve(task, *, condition, n, budget_tokens, seed, provider=None, model=None):
    if budget_tokens != 24000 or n != config.FIXED_N[condition]:
        raise ValueError('Reviewed conditions require the registered N and 24000 tokens')
    model = model or config.FROZEN['model_id']
    caps = dict(STAGES[condition])
    trace = []
    start = perf_counter()

    def batch(names, prompts):
        seeds = [seed * 100 + list(caps).index(name) for name in names]
        replies = generate_batch(prompts, [caps[name] for name in names], seeds,
                                 provider=provider, model=model)
        for name, reply in zip(names, replies):
            trace.append(dict(stage=name, cap=caps[name], input_tokens=reply.input_tokens,
                              output_tokens=reply.output_tokens, finish_reason=reply.finish_reason,
                              call_id=reply.call_id))
        return [r.text for r in replies]

    prompt = build_prompt(task)
    assignments = []
    if condition == 'manager_team':
        raw, = batch(['plan'], [task.prompt + '\nDivide implementation into three complementary contributions. ' + PLAN])
        fences = re.findall(r'^```(?:json)?[^\S\n]*\n(.*?)^```[ \t]*$', raw.strip(), re.I | re.M | re.S)
        if len(fences) > 1:
            raise ValueError('Manager returned multiple fenced plans')
        assignments = json.loads(fences[0] if fences else raw.strip())
        if isinstance(assignments, list):
            assignments = [item.get('contribution') or item.get('task') if isinstance(item, dict) else item
                           for item in assignments]
        if (not isinstance(assignments, list) or len(assignments) != 3
                or not all(isinstance(a, str) and a.strip() for a in assignments)
                or len({a.strip().casefold() for a in assignments}) != 3):
            raise ValueError('Manager returned an invalid assignment list')
        worker_scope = (
            f'\nThe specification above is context for a manager-led team. The manager owns '
            f'the public function {task.entry_point}. Implement only your assigned contribution '
            f'as an internal helper. Do not define {task.entry_point}, write a full solution, '
            'or implement the other helpers. Return just your helper code for your assignment:\n'
        )
        workers = batch(['worker1', 'worker2', 'worker3'],
                        [task.prompt + worker_scope + assignment for assignment in assignments])
        board = json.dumps(list(zip(assignments, workers)), ensure_ascii=False)
        draft, = batch(['integrate'], [prompt + '\nIntegrate these assigned contributions into one complete program:\n' + board])
    else:
        draft, = batch(['draft'], [prompt])
    before = extract_code(draft)
    reviewed, = batch(['review'], [prompt + '\nReview the following complete draft for correctness. Return your complete final program.\n' + before])
    after = extract_code(reviewed)
    elapsed = perf_counter() - start
    verdict = evaluate(after, task)
    return Result(task.id, condition, n, seed, model, verdict.passed,
                  sum(s['output_tokens'] for s in trace), elapsed, code=after,
                  evaluation=verdict.to_dict(), communication=dict(
                      assignments=assignments, before_review=before, after_review=after, stages=trace))
