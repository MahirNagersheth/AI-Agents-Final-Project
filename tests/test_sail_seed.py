import unittest
from unittest.mock import Mock,patch
from types import SimpleNamespace
from providers import router
from providers.accounts import Account

class SailSeedTests(unittest.TestCase):
    def test_both_sail_routes_omit_seed_and_other_provider_keeps_it(self):
        with patch.object(router,'_openai_generate') as send:
            router.generate('prompt',provider='sail',seed=17)
            self.assertIsNone(send.call_args.kwargs['seed'])
            account=Account('MAHIR','sail','m','m','r','s','https://example.test/v1','d',False)
            with patch.object(Account,'credentials',return_value='fake'):
                router.send_account(account,prompt='prompt',provider='sail',model='m',max_tokens=10,seed=17,tools=None)
            self.assertIsNone(send.call_args.kwargs['seed'])
            router.generate('prompt',provider='fireworks',seed=17)
            self.assertEqual(send.call_args.kwargs['seed'],17)

    def test_wire_kwargs_exclude_none_not_integer(self):
        client=Mock()
        client.chat.completions.create.return_value=SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content='ok'),finish_reason='stop')],usage=SimpleNamespace(completion_tokens=1,prompt_tokens=2))
        with patch.dict('sys.modules',{'openai':SimpleNamespace(OpenAI=Mock(return_value=client))}):
            for seed in (None,0,17):
                router._openai_generate('prompt',base_url='https://example.test/v1',api_key='fake',model='m',max_tokens=10,seed=seed,tools=None)
                self.assertEqual('seed' in client.chat.completions.create.call_args.kwargs,seed is not None)
