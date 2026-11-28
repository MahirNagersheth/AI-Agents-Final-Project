"""Docker-isolated evaluation; local execution is restricted to trusted fixtures."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import json
import os
import signal
import subprocess
import sys
import tempfile
import threading
import time
from uuid import uuid4

from core import config


class EvaluationUnavailable(RuntimeError):
    """Infrastructure failure: must not be recorded as an incorrect solution."""


@dataclass
class Evaluation:
    passed: bool
    status: str
    elapsed_s: float
    tests_run: int = 0
    detail: str = ''

    def to_dict(self):
        return asdict(self)


# The candidate and tests are data; neither is interpolated into shell/code strings.
DRIVER = r'''
import io, json, sys, traceback, types, unittest
payload = json.load(sys.stdin)
module = types.ModuleType('candidate')
sys.modules['candidate'] = module
ns = module.__dict__
result = {'passed': False, 'status': 'runtime_error', 'tests_run': 0, 'detail': ''}
try:
    exec(compile(payload['code'], 'solution.py', 'exec'), ns)
    if not callable(ns.get(payload['entry_point'])):
        result['status'] = 'missing_entry_point'
    else:
        exec(compile(payload['tests'], 'tests.py', 'exec'), ns)
        if payload['kind'] == 'unittest':
            suite = unittest.TestSuite()
            for value in list(ns.values()):
                if isinstance(value, type) and issubclass(value, unittest.TestCase) and value is not unittest.TestCase:
                    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(value))
            if suite.countTestCases() == 0:
                result['status'] = 'invalid_tests'
            else:
                outcome = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
                result.update(passed=outcome.wasSuccessful(), tests_run=outcome.testsRun,
                              status='passed' if outcome.wasSuccessful() else 'test_failure')
        else:
            result.update(passed=True, status='passed', tests_run=1)
except AssertionError:
    result['status'] = 'test_failure'
except SyntaxError:
    result['status'] = 'syntax_error'
except ImportError as exc:
    result.update(status='dependency_error', detail=type(exc).__name__)
except BaseException as exc:
    result['detail'] = type(exc).__name__
print(payload['marker'] + json.dumps(result))
'''


def docker_command(image, name):
    return ['docker', 'run', '--rm', '--pull=never', '-i', '--name', name,
            '--network=none', '--read-only', '--cap-drop=ALL',
            '--security-opt=no-new-privileges', '--pids-limit=64',
            '--memory=1g', '--memory-swap=1g', '--cpus=1',
            '--ulimit', 'nofile=256:256', '--user=65534:65534',
            '--tmpfs', '/tmp:rw,noexec,nosuid,size=128m', '--workdir=/tmp',
            '--env', 'HOME=/tmp', '--env', 'MPLBACKEND=Agg', '--log-driver=none', image, 'python', '-I', '-c', DRIVER]


def executor_identity(tasks, provider):
    if provider == 'stub' and all(t.trusted_fixture for t in tasks):
        return {'backend': 'trusted-local', 'python': sys.version}
    if config.FROZEN['executor'] != 'docker':
        raise EvaluationUnavailable('Real generation requires the Docker executor')
    try:
        image = config.FROZEN['eval_image']
        result = subprocess.run(['docker', 'image', 'inspect', '--format', '{{.Id}}', image],
                                capture_output=True, text=True, timeout=10, check=True)
    except (OSError, subprocess.SubprocessError):
        raise EvaluationUnavailable('Start Docker and build the evaluator image before generation') from None
    return {'backend': 'docker', 'image_id': result.stdout.strip()}


def _bounded_run(command, payload, cwd, timeout):
    # Minimal local environment. No credentials are forwarded to candidate processes.
    env = {k: os.environ[k] for k in ('PATH', 'DOCKER_HOST', 'DOCKER_CONTEXT', 'DOCKER_CONFIG') if k in os.environ}
    # Docker CLI may need HOME for context discovery; Docker never inherits it
    # into the container. Trusted-local fixtures receive no HOME or API keys.
    if command[0] == 'docker' and 'HOME' in os.environ:
        env['HOME'] = os.environ['HOME']
    with tempfile.TemporaryFile() as input_file:
        input_file.write(payload.encode())
        input_file.seek(0)
        proc = subprocess.Popen(command, stdin=input_file, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, cwd=cwd, env=env, start_new_session=True)
        output = bytearray()
        exceeded = threading.Event()
        def drain():
            while True:
                chunk = proc.stdout.read(4096)
                if not chunk:
                    break
                room = max(0, 262144 - len(output))
                output.extend(chunk[:room])
                if len(chunk) > room:
                    exceeded.set()
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    break
        reader = threading.Thread(target=drain, daemon=True)
        reader.start()
        timed_out = False
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
        finally:
            # Kill any child processes left holding the pipe by a fixture.
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
            reader.join(timeout=2)
            proc.stdout.close()
        return proc.returncode, output.decode(errors='replace'), timed_out, exceeded.is_set()


def evaluate(code, task, timeout_s=None):
    timeout = config.FROZEN['exec_timeout_s'] if timeout_s is None else timeout_s
    if timeout <= 0:
        raise ValueError('Evaluation timeout must be positive')
    if not code.strip():
        return Evaluation(False, 'no_output', 0)
    if task.test_kind not in ('asserts', 'unittest') or not task.test_code.strip():
        raise EvaluationUnavailable('Task has no valid test definition')
    local = task.trusted_fixture
    if not local and config.FROZEN['executor'] != 'docker':
        raise EvaluationUnavailable('Untrusted candidate requires Docker isolation')
    name = 'agents-eval-' + uuid4().hex
    marker = 'EVAL_' + uuid4().hex + ':'
    payload = json.dumps(dict(code=code, tests=task.test_code, entry_point=task.entry_point,
                              kind=task.test_kind, marker=marker))
    image = config.FROZEN['eval_image']
    command = [sys.executable, '-I', '-c', DRIVER] if local else docker_command(image, name)
    start = time.perf_counter()
    try:
        with tempfile.TemporaryDirectory() as temp:
            status, output, timed_out, overflow = _bounded_run(command, payload, temp, timeout)
    except OSError:
        raise EvaluationUnavailable('Evaluator process could not start') from None
    finally:
        if not local:
            try:
                subprocess.run(['docker', 'rm', '-f', name], capture_output=True, timeout=10)
            except (OSError, subprocess.SubprocessError):
                pass
    elapsed = time.perf_counter() - start
    if timed_out:
        return Evaluation(False, 'timeout', elapsed)
    if overflow:
        return Evaluation(False, 'output_limit', elapsed)
    if not local and status in (125, 126, 127):
        raise EvaluationUnavailable(
            f'Docker image/runtime could not execute the evaluator; exit={status}; '
            f'output_tail={output[-2000:]!r}')
    records = [line[len(marker):] for line in output.splitlines() if line.startswith(marker)]
    if status != 0 or len(records) != 1:
        if not local:
            # A CLI disconnect (including exit 1) is not an incorrect solution.
            # Nor can an unstructured container crash be reliably attributed to
            # the candidate. Stop on an unverified verdict instead of scoring it.
            raise EvaluationUnavailable(
                f'Unverified Docker evaluation; exit={status}; records={len(records)}; '
                f'output_tail={output[-2000:]!r}')
        return Evaluation(False, 'process_error', elapsed)
    try:
        data = json.loads(records[0])
    except json.JSONDecodeError:
        if not local:
            raise EvaluationUnavailable(
                f'Invalid Docker evaluation record; output_tail={output[-2000:]!r}') from None
        return Evaluation(False, 'invalid_result', elapsed)
    if data['status'] in ('dependency_error', 'invalid_tests'):
        raise EvaluationUnavailable('Evaluator dependency or test-definition failure: ' + data['status'])
    return Evaluation(data['passed'], data['status'], elapsed, data['tests_run'], data['detail'])


def run_tests(code, task, timeout_s=None):
    return evaluate(code, task, timeout_s).passed
