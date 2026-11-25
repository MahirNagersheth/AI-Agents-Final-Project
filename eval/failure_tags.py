"""Observed evaluator failure tags, not inferred MAST root causes.

Root-cause/misalignment labels require transcript review. Output volume and
absence of the literal 'def ' are not evidence of agent misalignment.
"""
from core.types import Result


def tag_failure(result: Result) -> list[str]:
    if result.passed:
        return []
    if not (result.code or '').strip():
        return ['observed.no_output']
    status = result.evaluation.get('status')
    observed = {'syntax_error', 'missing_entry_point', 'test_failure', 'timeout',
                'output_limit', 'process_error', 'runtime_error', 'invalid_result'}
    tags = ['observed.' + status if status in observed else 'observed.unclassified_failure']
    if result.truncated_calls:
        tags.append('context.truncated_generation')
    return tags
