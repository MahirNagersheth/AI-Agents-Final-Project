import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from core import config
from providers.accounts import Account, modal_credentials
from providers import router
from scripts.modal_config import serving_config, server_command
from tasks.loader import load_bigcodebench_subset
from eval.metrics import significance_report


class IntegrationTests(unittest.TestCase):
    def test_endpoint_and_proxy_auth_never_fall_back_to_sdk(self):
        with patch.dict('os.environ', {'MAHIR_MODAL_AUTH_MODE':'endpoint',
                'MAHIR_MODAL_ENDPOINT_KEY':'test-key','MAHIR_MODAL_TOKEN_SECRET':'sdk-fake'},clear=True):
            self.assertEqual(modal_credentials('MAHIR'),'test-key')
        with patch.dict('os.environ', {'MAHIR_MODAL_AUTH_MODE':'endpoint',
                'MAHIR_MODAL_TOKEN_SECRET':'sdk-fake'},clear=True):
            with self.assertRaises(ValueError): modal_credentials('MAHIR')
        with patch.dict('os.environ', {'MAHIR_MODAL_PROXY_TOKEN_ID':'id',
                'MAHIR_MODAL_PROXY_TOKEN_SECRET':'secret'},clear=True):
            self.assertEqual(modal_credentials('MAHIR'),'id.secret')
        with patch.dict('os.environ', {'MAHIR_MODAL_AUTH_MODE':'invalid'},clear=True):
            with self.assertRaises(ValueError): modal_credentials('MAHIR')

    def test_direct_and_managed_modal_routes_use_same_endpoint_key(self):
        account=Account('MAHIR','modal','m','m','rev','serving','https://example.test/v1','d',False)
        with patch.dict('os.environ',{'MAHIR_MODAL_AUTH_MODE':'endpoint','MAHIR_MODAL_ENDPOINT_KEY':'test-key'},clear=True), patch.object(config,'MODAL_ACCOUNT','MAHIR'), patch.object(config,'MODAL_ENDPOINT',account.endpoint), patch.object(router,'_openai_generate') as send:
            router.generate('prompt',provider='modal',model='m')
            self.assertEqual(send.call_args.kwargs['api_key'],'test-key')
            router.send_account(account,prompt='prompt',provider='modal',model='m',max_tokens=2,seed=0,tools=None)
            self.assertEqual(send.call_args.kwargs['api_key'],'test-key')

    def test_serving_pins_auth_and_shell_argument_boundaries(self):
        base={'VLLM_IMAGE':'vllm/vllm-openai@sha256:'+'a'*64,'SERVE_MODEL_REVISION':'b'*40}
        cfg=serving_config(base)
        self.assertEqual(cfg['mode'],'proxy')
        self.assertNotIn('--api-key',server_command(cfg,{}))
        cfg=serving_config(dict(base,SERVE_AUTH_MODE='endpoint'))
        key='fake key; with shell characters'
        cmd=server_command(cfg,{'VLLM_API_KEY':key})
        self.assertNotIn(key,cmd)
        self.assertNotIn('--api-key',cmd)
        self.assertEqual(cmd[cmd.index('--revision')+1],'b'*40)
        with self.assertRaises(ValueError): server_command(cfg,{})
        for bad in ({},dict(base,VLLM_IMAGE='vllm:latest'),dict(base,SERVE_MODEL_REVISION='main'),dict(base,SERVE_AUTH_MODE='bad')):
            with self.assertRaises(ValueError): serving_config(bad)

    def test_imported_candidates_never_leak_references_or_promote_labels(self):
        root=Path(__file__).resolve().parents[1]
        tasks=load_bigcodebench_subset(manifest_path=root/'tasks/mahika_candidate.json')
        self.assertEqual(len(tasks),30)
        for task in tasks:
            self.assertNotIn('#REF:',task.prompt)
            self.assertNotIn('_suite =',task.test_code)
            self.assertFalse(task.trusted_fixture)
            self.assertIsNone(task.decomposable)
            self.assertEqual(task.test_kind,'unittest')

    def test_significance_report_matches_seeds_and_single_n1(self):
        def row(task,condition,n,seed):
            return dict(task_id=task,condition=condition,n=n,seed=seed,passed=True,
                        total_output_tokens=1,latency_s=1,latency_valid=False)
        rows=[row('t','coordinated',2,1),row('t','single',1,1),row('t','ensemble',2,2)]
        report=significance_report(rows,iters=20)
        self.assertIn('vs single@1: effect=0.0',report)
        self.assertIn('vs ensemble@2: effect=None',report)
        self.assertIn('no adjusted significance claim',report)

if __name__=='__main__':
    unittest.main()
