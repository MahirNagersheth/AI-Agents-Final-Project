import threading
import unittest
from unittest.mock import patch
from agents.reviewed import solve
from core.types import Task, Completion
from eval.executor import Evaluation


class ReviewedTests(unittest.TestCase):
    def test_parallel_distinct_assignments_and_matched_review(self):
        prompts = {}
        workers = threading.Barrier(3)
        assignments = ['alpha', 'beta', 'gamma']

        def generate(prompt, *, seed, max_tokens, **kwargs):
            prompts[seed] = prompt
            if 'Divide implementation' in prompt:
                text = 'Delegation brief follows.\n\n```json\n["alpha", "beta", "gamma"]\n```'
            elif 'your assignment:' in prompt:
                workers.wait(timeout=5)
                text = prompt.splitlines()[-1] + ' result'
            else:
                text = 'def answer(): return ' + ('2' if 'Review the following' in prompt else '1')
            return Completion(text, max_tokens, 0.0, raw={'call_id': str(seed)})

        task = Task('fixture', 'Return two.', 'assert answer()==2', 'answer')
        with patch('agents.execution.router.generate', side_effect=generate), \
             patch('agents.reviewed.evaluate', return_value=Evaluation(True, 'passed', 0)):
            for cond,n,seed in [('manager_team',4,1),('strong_single',1,2)]:
                result = solve(task,condition=cond,n=n,budget_tokens=24000,seed=seed)
                self.assertEqual(result.total_output_tokens,24000)
                self.assertEqual(result.communication['before_review'],'def answer(): return 1')
                self.assertEqual(result.communication['after_review'],result.code)
                self.assertEqual(result.code,'def answer(): return 2')
        self.assertEqual(prompts[105],prompts[201])
        for idx,assignment in enumerate(assignments):
            self.assertIn('Do not define answer', prompts[101+idx])
            self.assertTrue(prompts[101+idx].endswith(assignment))
            self.assertIn(assignment+' result',prompts[104])
