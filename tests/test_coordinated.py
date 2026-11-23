from eval.executor import Evaluation
import threading
import time
import unittest
from unittest.mock import patch

from agents import coordinated
from core.types import Completion, Task


class CoordinatedTests(unittest.TestCase):
    def test_parallel_rounds_state_order_and_real_timing(self):
        barrier = threading.Barrier(2)
        lock = threading.Lock()
        completed = set()
        active = 0
        peak = 0
        prompts = {}

        def generate(prompt, **kw):
            nonlocal active, peak
            index = kw['seed'] - 1000
            round_id, agent = divmod(index, 100)
            with lock:
                if round_id:
                    self.assertTrue({(round_id - 1, 0), (round_id - 1, 1)} <= completed)
                active += 1
                peak = max(peak, active)
                prompts[(round_id, agent)] = prompt
            barrier.wait(timeout=3)  # fails if calls are accidentally sequential
            time.sleep(0.01 if agent == 0 else 0.002)
            with lock:
                completed.add((round_id, agent))
                active -= 1
            return Completion(f'```python\ndef answer(): return {round_id * 10 + agent}\n```', 7, 999)

        task = Task('test', 'Return an integer', '', 'answer')
        with patch.object(coordinated.router, 'generate', side_effect=generate), \
                patch.object(coordinated, 'evaluate', return_value=Evaluation(True, 'passed', 0)):
            result = coordinated.solve(task, budget_tokens=600, n=2, seed=1,
                                       max_concurrency=2)
        self.assertEqual(peak, 2)
        self.assertEqual(result.total_output_tokens, 42)
        self.assertEqual(result.code, 'def answer(): return 20')
        self.assertIn('Your previous solution:\ndef answer(): return 0', prompts[(1, 0)])
        self.assertIn('def answer(): return 1', prompts[(1, 0)])
        self.assertGreaterEqual(result.latency_s, 0.03)
        self.assertLess(result.latency_s, 10)  # does not use fake provider timing

    def test_serial_cap_and_error_propagation(self):
        active = 0
        def generate(prompt, **kwargs):
            nonlocal active
            active += 1
            self.assertEqual(active, 1)
            time.sleep(0.001)
            active -= 1
            return Completion('def answer(): return 1', 1, 0)
        task = Task('test', 'Return one', '', 'answer')
        with patch.object(coordinated.router, 'generate', side_effect=generate), \
                patch.object(coordinated, 'evaluate', return_value=Evaluation(True, 'passed', 0)):
            coordinated.solve(task, budget_tokens=600, n=3, max_concurrency=1)
        with patch.object(coordinated.router, 'generate', side_effect=RuntimeError('provider')):
            with self.assertRaisesRegex(RuntimeError, 'provider'):
                coordinated.solve(task, budget_tokens=600, n=2)

    def test_invalid_concurrency_or_agent_count(self):
        task = Task('test', '', '', 'answer')
        for kwargs in ({'n': 0}, {'n': 2, 'max_concurrency': 0}, {'n': True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                coordinated.solve(task, budget_tokens=600, **kwargs)


if __name__ == '__main__':
    unittest.main()
