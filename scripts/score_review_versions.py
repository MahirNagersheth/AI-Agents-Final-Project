"""Score both saved program versions with the run's frozen Docker tests and image."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import config
from core.types import Task
from eval.executor import evaluate
from providers.checkpoints import digest


def score(path):
    manifest = json.loads(Path(str(path) + '.manifest.json').read_text())
    identity = digest(manifest)
    executor = manifest['executor']
    if executor['backend'] != 'docker' or not executor['image_id'].startswith('sha256:'):
        raise ValueError('Expected a pinned Docker evaluator')
    tasks = {task['id']: Task(**task) for task in manifest['tasks']}
    config.FROZEN.update(executor='docker', eval_image=executor['image_id'])
    for line in path.read_text().splitlines():
        row = json.loads(line)
        task = tasks[row['task_id']]
        if task.trusted_fixture or row['experiment_id'] != identity:
            raise ValueError('Expected an isolated task from this manifest')
        versions = row['communication']
        if versions['after_review'] != row['code']:
            raise ValueError('Submitted program differs from saved final version')
        result = {name: row[name] for name in ('experiment_id', 'task_id', 'condition', 'n', 'seed')}
        for key in ('before_review', 'after_review'):
            code = versions[key]
            verdict = evaluate(code, task, timeout_s=manifest['config']['exec_timeout_s'])
            result[key] = dict(sha256=hashlib.sha256(code.encode()).hexdigest(),
                               passed=verdict.passed, status=verdict.status,
                               tests_run=verdict.tests_run, detail=verdict.detail)
        result['original_final_status'] = row['evaluation']['status']
        yield result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results', type=Path)
    for item in score(parser.parse_args().results):
        print(json.dumps(item), flush=True)
