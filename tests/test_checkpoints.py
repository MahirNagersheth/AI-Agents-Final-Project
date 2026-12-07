import json
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

from core.types import Completion
from providers.accounts import Account, load_accounts
from providers.checkpoints import Store, Session, RecoveryRequired, AccountsExhausted
from eval.harness import run
from tasks.loader import load_sample_tasks


class HTTPFailure(Exception):
    def __init__(self, status, code):
        self.status_code = status
        self.body = {'error': {'code': code, 'message': 'sensitive provider text'}}


def account(owner, provider='sail'):
    return Account(owner, provider, 'model', 'model', 'rev', 'server', 'https://example.com', owner, True)


def request(seed=1):
    return dict(prompt='hello', provider='sail', model='model', max_tokens=10, seed=seed, tools=None)


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / 'run.sqlite3'
        self.store = Store(self.path)

    def tearDown(self):
        self.store.close()
        self.tmp.cleanup()

    def session(self, send, provider='sail'):
        return Session(self.store, {'provider': provider},
                       [account('MAHIR', provider), account('MAHIKA', provider)], send)

    def test_exhaustion_restart_and_provenance(self):
        calls = []
        def send(a, **kw):
            calls.append(a.owner)
            if a.owner == 'MAHIR':
                raise HTTPFailure(429, 'insufficient_quota')
            return Completion('ok', 3, 0.2, input_tokens=4)
        session = self.session(send)
        with session.cell(['task', 1]):
            self.assertEqual(session.generate(**request()).text, 'ok')
            self.assertTrue(session.provenance()['account_handoff'])
        self.assertEqual(calls, ['MAHIR', 'MAHIKA'])
        self.store.close()
        self.store = Store(self.path)
        resumed = self.session(send)
        with resumed.cell(['task', 1]):
            self.assertEqual(resumed.generate(**request()).input_tokens, 4)
            self.assertTrue(resumed.provenance()['checkpoint_replayed'])
            self.assertFalse(resumed.provenance()['latency_valid'])
        self.assertEqual(len(calls), 2)
        with resumed.cell(['task', 2]):
            resumed.generate(**request())
        self.assertEqual(calls[-1], 'MAHIKA')
        self.assertNotIn('sensitive provider text', self.path.read_bytes().decode(errors='ignore'))

    def test_usage_breakdown_survives_replay_without_double_counting(self):
        metadata = {"response_model": "pilot-model", "service_tier": None,
                    "usage": {"completion_tokens": 9,
                              "completion_tokens_details": {"reasoning_tokens": 4}}}
        send = unittest.mock.Mock(return_value=Completion(
            "ok", 9, 0.1, input_tokens=2, provider_metadata=metadata))
        session = self.session(send)
        with session.cell(["pilot"]):
            session.generate(**request())
        resumed = self.session(send)
        with resumed.cell(["pilot"]):
            replay = resumed.generate(**request())
            self.assertEqual(replay.provider_metadata, metadata)
            self.assertEqual(replay.output_tokens, 9)
        send.assert_called_once()

    def test_unknown_outcome_blocks_until_explicit_retry(self):
        session = self.session(lambda *a, **kw: (_ for _ in ()).throw(TimeoutError()))
        with session.cell(['task']):
            with self.assertRaises(RecoveryRequired):
                session.generate(**request())
        with self.store.connect() as db:
            call_id = db.execute('SELECT id FROM calls').fetchone()[0]
        send = unittest.mock.Mock(return_value=Completion('ok', 1, 0.1))
        resumed = self.session(send)
        with resumed.cell(['task']):
            with self.assertRaises(RecoveryRequired):
                resumed.generate(**request())
            send.assert_not_called()
            self.store.resolve(call_id)
            resumed.generate(**request())
            send.assert_called_once()

    def test_no_handoff_for_rate_limit_auth_or_server_error(self):
        for status, code in [(429, 'rate_limit_exceeded'), (401, 'invalid_api_key'), (500, 'error')]:
            send = unittest.mock.Mock(side_effect=HTTPFailure(status, code))
            session = self.session(send)
            with session.cell([status]):
                with self.assertRaises(RecoveryRequired):
                    session.generate(**request())
            self.assertEqual(send.call_count, 1)
            self.assertFalse(self.store.disabled('sail', 'MAHIR'))

    def test_concurrent_handoff_drains_inflight(self):
        barrier = threading.Barrier(2)
        drained = threading.Event()
        def send(a, **kw):
            if a.owner == 'MAHIR':
                barrier.wait(timeout=3)
                if kw['seed'] == 1:
                    raise HTTPFailure(402, 'insufficient_credits')
                time.sleep(0.03)
                drained.set()
            else:
                self.assertTrue(drained.is_set())
            return Completion('ok', 1, 0.1)
        session = self.session(send)
        with session.cell(['parallel']):
            with ThreadPoolExecutor(max_workers=2) as pool:
                responses = list(pool.map(lambda seed: session.generate(**request(seed)), [1, 2]))
            self.assertEqual(len(responses), 2)
            self.assertEqual(session.provenance()['accounts_used'], ['MAHIKA', 'MAHIR'])

    def test_all_exhausted_and_single_writer(self):
        with self.assertRaises(RuntimeError):
            Store(self.path)
        session = self.session(lambda *a, **kw: (_ for _ in ()).throw(HTTPFailure(402, 'insufficient_credits')))
        with session.cell(['task']):
            with self.assertRaises(AccountsExhausted):
                session.generate(**request())
        self.assertTrue(self.store.disabled('sail', 'MAHIKA'))

    def test_readiness_mismatch_and_proxy_auth(self):
        env = {'MODAL_ACCOUNT_ORDER': 'MAHIR,MAHIKA'}
        for owner in ['MAHIR', 'MAHIKA']:
            for k, v in {'READY':'1', 'MODEL_ID':'model', 'MODEL_ALIAS':'served',
                         'MODEL_REVISION':'rev', 'SERVING_ID':'gpu-vllm-config',
                         'ENDPOINT':'https://example.com/v1', 'DEPLOYMENT_ID':owner,
                         'PROXY_TOKEN_ID':'wk-test', 'PROXY_TOKEN_SECRET':'ws-test'}.items():
                env[f'{owner}_MODAL_{k}'] = v
        with patch.dict('os.environ', env, clear=True):
            accounts = load_accounts('modal', 'model')
            self.assertEqual(accounts[0].credentials(), 'wk-test.ws-test')
            self.assertNotIn('wk-test', json.dumps(accounts[0].public()))
            with patch.dict('os.environ', {'MAHIKA_MODAL_MODEL_REVISION':'different'}):
                with self.assertRaises(ValueError):
                    load_accounts('modal', 'model')


class HarnessTests(unittest.TestCase):
    def test_resume_and_configuration_isolation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = str(Path(temp) / 'results.jsonl')
            tasks = load_sample_tasks(for_stub=True)[:1]
            kwargs = dict(provider='stub', results_path=path, budget_tokens=100, verbose=False)
            run(tasks, ['single', 'ensemble', 'coordinated'], [1, 2], [1], **kwargs)
            rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
            self.assertEqual(len(rows), 5)
            self.assertTrue(all(r['call_ids'] and not r['latency_valid'] for r in rows))
            with patch('providers.router.send_account', side_effect=AssertionError('must not regenerate')):
                run(tasks, ['single', 'ensemble', 'coordinated'], [1, 2], [1], **kwargs)
            kwargs['budget_tokens'] = 101
            with self.assertRaisesRegex(ValueError, 'different/legacy'):
                run(tasks, ['single'], [1], [1], **kwargs)

    def test_partial_cell_resumes_without_repaying_completed_calls(self):
        from providers import router
        with tempfile.TemporaryDirectory() as temp:
            path = str(Path(temp) / 'results.jsonl')
            tasks = load_sample_tasks(for_stub=True)[:1]
            original = router.send_account
            count = 0
            def interrupted(account, **request):
                nonlocal count
                count += 1
                if count == 2:
                    raise HTTPFailure(429, 'rate_limit_exceeded')
                return original(account, **request)
            args = (tasks, ['ensemble'], [2], [1])
            kwargs = dict(provider='stub', results_path=path, budget_tokens=100, verbose=False)
            with patch.object(router, 'send_account', side_effect=interrupted):
                with self.assertRaises(RecoveryRequired):
                    run(*args, **kwargs)
            with patch.object(router, 'send_account', wraps=original) as send:
                run(*args, **kwargs)
                self.assertEqual(send.call_count, 1)
            row = json.loads(Path(path).read_text())
            self.assertTrue(row['checkpoint_replayed'])


class MetricsTests(unittest.TestCase):
    def test_cached_or_mixed_deployment_latencies_are_not_averaged(self):
        from eval.metrics import aggregate
        import math
        base = dict(experiment_id='one', condition='single', n=1, passed=True,
                    total_output_tokens=2, latency_s=10, latency_valid=True,
                    deployments_used=['mahir'])
        cached = dict(base, latency_s=0.01, latency_valid=False)
        self.assertEqual(aggregate([base, cached])[('single', 1)]['avg_latency'], 10)
        other = dict(base, deployments_used=['mahika'])
        self.assertTrue(math.isnan(aggregate([base, other])[('single', 1)]['avg_latency']))
        with self.assertRaises(ValueError):
            aggregate([base, dict(base, experiment_id='two')])
