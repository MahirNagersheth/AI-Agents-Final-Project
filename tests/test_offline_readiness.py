import unittest
from unittest.mock import patch
from agents import coordinated
from core.types import Completion, Result, Task
from eval.executor import Evaluation
from eval.failure_tags import tag_failure


class OfflineReadinessTests(unittest.TestCase):
    def test_context_accounting_single_agent_has_no_peers(self):
        with patch.object(coordinated.router, 'generate', return_value=Completion('def answer(): return 1', 3, 0, input_tokens=11)), patch.object(coordinated,'evaluate', return_value=Evaluation(True,'passed',0)):
            result=coordinated.solve(Task('t','','','answer'), budget_tokens=30,n=1)
        c=result.communication
        self.assertEqual(c['initial_output_tokens'],3)
        self.assertEqual(c['revision_output_tokens'],6)
        self.assertEqual(c['revision_input_tokens'],22)
        self.assertEqual(c['peer_messages'],0)
        self.assertEqual(c['peer_payload_utf8_bytes'],0)
        self.assertGreater(c['own_payload_utf8_bytes'],0)
        self.assertIsNone(c['peer_context_tokens'])

    def test_peer_bytes_account_for_fanout_and_rounds(self):
        code='def answer(): return "é"'
        with patch.object(coordinated.router,'generate',return_value=Completion(code,3,0)), patch.object(coordinated,'evaluate',return_value=Evaluation(True,'passed',0)):
            result=coordinated.solve(Task('t','','','answer'),budget_tokens=60,n=3)
        self.assertEqual(result.communication['peer_messages'],12)
        self.assertEqual(result.communication['peer_payload_utf8_bytes'],12*len(code.encode('utf-8')))
        self.assertIsNone(result.communication['revision_input_tokens'])

    def test_tags_use_observed_failures_not_token_ratio(self):
        result=Result('t','coordinated',2,1,'stub',False,100,0,coordination_tokens=90,code='answer = lambda: 1',evaluation={'status':'test_failure'})
        self.assertEqual(tag_failure(result),['observed.test_failure'])
        result.truncated_calls=1
        self.assertEqual(tag_failure(result),['observed.test_failure','context.truncated_generation'])
        for status in ['syntax_error','timeout','runtime_error','missing_entry_point','output_limit']:
            result.truncated_calls=0; result.evaluation={'status':status}
            self.assertEqual(tag_failure(result),['observed.'+status])
        result.passed=True
        self.assertEqual(tag_failure(result),[])
        result.passed=False; result.code=''
        self.assertEqual(tag_failure(result),['observed.no_output'])


if __name__ == '__main__':
    unittest.main()
