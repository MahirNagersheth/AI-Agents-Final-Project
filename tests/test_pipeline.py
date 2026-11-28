from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from agents import single, ensemble, coordinated
from agents.base import vote_details
from agents.execution import allocate_budget
from core import config
from core.types import Task, Completion
from eval.executor import evaluate, Evaluation, EvaluationUnavailable, docker_command
from eval.metrics import paired_effects, break_even_n, report_results
from tasks.loader import load_bigcodebench_subset


class AgentTests(unittest.TestCase):
    def test_exact_budget_including_remainders(self):
        self.assertEqual(allocate_budget(11, 3), [4,4,3])
        for budget, calls in [(0,1),(2,3),(True,1),(10,0)]:
            with self.assertRaises(ValueError):
                allocate_budget(budget,calls)

    def test_single_full_budget_and_truncation(self):
        task = Task('fixture','Return one','','answer')
        with patch('providers.router.generate', return_value=Completion('def answer(): return 1',2000,999,finish_reason='length')) as generate, \
             patch.object(single,'evaluate',return_value=Evaluation(True,'passed',.2)):
            result=single.solve(task,budget_tokens=6000)
        self.assertEqual(generate.call_args.kwargs['max_tokens'],6000)
        self.assertEqual(result.total_output_tokens,2000)
        self.assertEqual(result.truncated_calls,1)
        self.assertLess(result.latency_s,10)
        self.assertEqual(result.evaluation['elapsed_s'],.2)

    def test_ensemble_parallel_budget_and_usage(self):
        barrier=threading.Barrier(2)
        caps=[]
        def generate(prompt,**kw):
            caps.append(kw['max_tokens'])
            barrier.wait(timeout=3)
            return Completion('def answer(): return 1',2,999)
        task=Task('fixture','Return one','','answer')
        with patch.dict(config.FROZEN,{'max_concurrency':2}), \
             patch('providers.router.generate',side_effect=generate), \
             patch.object(ensemble,'evaluate',return_value=Evaluation(True,'passed',0)):
            result=ensemble.solve(task,budget_tokens=11,n=2)
        self.assertEqual(sorted(caps),[5,6])
        self.assertEqual(result.total_output_tokens,4)
        self.assertLess(result.latency_s,10)

    def test_coordinated_budget_is_same_total(self):
        caps=[]
        def generate(prompt,**kw):
            caps.append(kw['max_tokens'])
            return Completion('def answer(): return 1',1,0)
        with patch('providers.router.generate',side_effect=generate), \
             patch.object(coordinated,'evaluate',return_value=Evaluation(True,'passed',0)):
            coordinated.solve(Task('t','','','answer'),budget_tokens=101,n=4)
        self.assertEqual(len(caps),12)
        self.assertEqual(sum(caps),101)

    def test_tie_policy_and_no_oracle(self):
        vote=vote_details(['a  ','b','b','a'])
        self.assertEqual(vote,{'code':'a','tied':True})


class ExecutorTests(unittest.TestCase):
    def test_docker_disconnection_and_missing_verdict_stop_scoring(self):
        task = replace(self.task(), trusted_fixture=False)
        for status, output in [(1, 'failed to connect to the docker API'),
                               (0, ''), (137, 'container terminated')]:
            with self.subTest(status=status), \
                 patch('eval.executor._bounded_run', return_value=(status, output, False, False)), \
                 patch('eval.executor.subprocess.run'):
                with self.assertRaises(EvaluationUnavailable) as caught:
                    evaluate('def answer(): return 1', task)
                self.assertIn('Unverified Docker evaluation', str(caught.exception))
                self.assertIn(f'exit={status}', str(caught.exception))

    def test_docker_diagnostic_is_bounded_and_valid_failures_still_score(self):
        task = replace(self.task(), trusted_fixture=False)
        with patch('eval.executor._bounded_run', return_value=(1, 'x'*10000, False, False)), \
             patch('eval.executor.subprocess.run'):
            with self.assertRaises(EvaluationUnavailable) as caught:
                evaluate('def answer(): return 1', task)
            self.assertLess(len(str(caught.exception)), 2200)
        def result(command, payload, cwd, timeout):
            marker = json.loads(payload)['marker']
            return 0, marker + json.dumps(dict(passed=False, status='test_failure', tests_run=1, detail='')), False, False
        with patch('eval.executor._bounded_run', side_effect=result), \
             patch('eval.executor.subprocess.run'):
            self.assertEqual(evaluate('def answer(): return 2', task).status, 'test_failure')

    def task(self,tests='assert answer()==1',kind='asserts'):
        return Task('fixture','',''+tests,'answer',test_kind=kind,trusted_fixture=True)

    def test_unittest_is_executed(self):
        tests='import unittest\nclass TestCases(unittest.TestCase):\n def test_answer(self): self.assertEqual(answer(),1)'
        good=evaluate('def answer(): return 1',self.task(tests,'unittest'))
        bad=evaluate('def answer(): return 2',self.task(tests,'unittest'))
        self.assertTrue(good.passed)
        self.assertEqual(good.tests_run,1)
        self.assertEqual(bad.status,'test_failure')

    def test_empty_unittest_not_a_pass(self):
        with self.assertRaises(EvaluationUnavailable):
            evaluate('def answer(): return 1',self.task('import unittest','unittest'))

    def test_failure_timeout_and_output_limit(self):
        self.assertEqual(evaluate('def answer(:',self.task()).status,'syntax_error')
        self.assertEqual(evaluate('while True: pass',self.task(),timeout_s=.2).status,'timeout')
        self.assertEqual(evaluate('while True: print("x"*10000)',self.task()).status,'output_limit')

    def test_no_inherited_api_keys(self):
        code='import os\ndef answer(): return int("FAKE_TEST_API_KEY" not in os.environ)'
        with patch.dict(os.environ,{'FAKE_TEST_API_KEY':'secret-fixture'}):
            self.assertTrue(evaluate(code,self.task()).passed)

    def test_docker_limits_and_infrastructure_failure(self):
        command=docker_command('image','name')
        for required in ['--network=none','--read-only','--cap-drop=ALL','--memory=1g','--pids-limit=64','--user=65534:65534']:
            self.assertIn(required,command)
        self.assertNotIn('-v',command)  # no host filesystem mounts
        task=replace(self.task(),trusted_fixture=False)
        with patch('eval.executor._bounded_run',return_value=(125,'',False,False)), \
             patch('eval.executor.subprocess.run'):
            with self.assertRaises(EvaluationUnavailable):
                evaluate('def answer(): return 1',task)


class BenchmarkTests(unittest.TestCase):
    def test_hash_order_no_solution_leak_and_labels(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            rows=[dict(task_id=f't/{i}',instruct_prompt='Write a function.',code_prompt='def answer():',
                       complete_prompt='def answer():\n """Return one."""',canonical_solution='HIDDEN_CANONICAL',
                       test='HIDDEN_TEST',entry_point='answer') for i in range(2)]
            data='\n'.join(json.dumps(r) for r in rows).encode()
            (root/'data.jsonl').write_bytes(data)
            manifest=dict(dataset='bigcode/bigcodebench',version='v0.1.1',data_file='data.jsonl',
                          sha256=hashlib.sha256(data).hexdigest(),task_ids=['t/1','t/0'],prompt_mode='instruct',
                          decomposability={'t/1':{'value':True,'reason':'Two separable operations'}})
            path=root/'manifest.json';path.write_text(json.dumps(manifest))
            tasks=load_bigcodebench_subset(manifest_path=path)
            self.assertEqual([t.id for t in tasks],['t/1','t/0'])
            self.assertTrue(tasks[0].decomposable)
            self.assertIsNone(tasks[1].decomposable)
            self.assertFalse(tasks[0].trusted_fixture)
            self.assertNotIn('HIDDEN',tasks[0].prompt)
            self.assertEqual(tasks[0].test_kind,'unittest')
            (root/'data.jsonl').write_bytes(data+b' ')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                load_bigcodebench_subset(manifest_path=path)


class AnalysisTests(unittest.TestCase):
    def rows(self):
        rows=[]
        for task,passed in [('a',True),('b',False)]:
            for seed in [1,2,3]:
                for cond,n in [('single',1),('ensemble',2),('coordinated',2)]:
                    rows.append(dict(task_id=task,seed=seed,condition=cond,n=n,passed=passed if cond=='coordinated' else False,
                                     total_output_tokens=10,latency_s=1,latency_valid=False,
                                     experiment_id='fixture',decomposable=task=='a'))
        return rows

    def test_paired_single_baseline_and_task_clusters(self):
        effect=paired_effects(self.rows(),baseline='single',repeats=200)[0]
        self.assertEqual(effect['paired_tasks'],2)
        self.assertEqual(effect['paired_cells'],6)
        self.assertEqual(effect['baseline_n'],1)
        self.assertEqual(effect['effect'],.5)
        self.assertEqual(effect['ci95'],[0,1])
        report=report_results(self.rows(),repeats=200)
        self.assertEqual(report['strata']['all']['observed_accuracy_crossover']['single'],2)
        self.assertEqual(report['latency_cohorts'],{})
        json.dumps(report,allow_nan=False)

    def test_missing_pairs_and_duplicates(self):
        rows=self.rows()[1:]
        self.assertEqual(paired_effects(rows,baseline='single',repeats=20)[0]['unmatched_cells'],1)
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            report_results(rows+[rows[0]])
