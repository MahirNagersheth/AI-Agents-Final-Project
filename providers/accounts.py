"""Validated account routes. Credentials are resolved at dispatch, never persisted."""
from dataclasses import dataclass
import os


@dataclass(frozen=True)
class Account:
    owner: str
    provider: str
    model: str
    alias: str
    revision: str
    serving: str
    endpoint: str
    deployment: str
    warmed: bool

    def credentials(self):
        prefix = f'{self.owner}_{self.provider.upper()}'
        if self.provider == 'modal':
            return modal_credentials(self.owner)
        key = os.environ.get(prefix + '_API_KEY', '')
        if not key:
            raise ValueError(f'{prefix}_API_KEY missing')
        return key

    def public(self):
        # Endpoint is not persisted (URLs can contain credential query parameters).
        return {k: getattr(self, k) for k in
                ('owner', 'provider', 'model', 'alias', 'revision', 'serving', 'deployment', 'warmed')}


def load_accounts(provider, model):
    if provider == 'stub':
        return []
    if provider not in ('sail', 'fireworks', 'modal'):
        raise ValueError('Unknown provider')
    order = os.environ.get(provider.upper() + '_ACCOUNT_ORDER', 'MAHIR,MAHIKA').split(',')
    if not order or any(x not in ('MAHIR', 'MAHIKA') for x in order) or len(set(order)) != len(order):
        raise ValueError('Account order must contain unique MAHIR/MAHIKA names')
    accounts = []
    for owner in order:
        prefix = f'{owner}_{provider.upper()}'
        def env(name):
            return os.environ.get(prefix + '_' + name, '')
        if env('READY') != '1':
            raise ValueError(f'{prefix}_READY=1 required after endpoint/model validation')
        if env('MODEL_ID') != model or not env('MODEL_REVISION') or not env('SERVING_ID'):
            raise ValueError(f'{prefix} requires matching MODEL_ID, MODEL_REVISION and SERVING_ID')
        defaults = {'sail': 'https://api.sailresearch.com/v1',
                    'fireworks': 'https://api.fireworks.ai/inference/v1'}
        endpoint = env('ENDPOINT') if provider == 'modal' else env('BASE_URL') or defaults[provider]
        if not endpoint or not endpoint.startswith('https://'):
            raise ValueError(f'{prefix} requires an HTTPS endpoint')
        if provider in ('modal', 'fireworks') and not env('MODEL_ALIAS'):
            raise ValueError(f'{prefix}_MODEL_ALIAS must identify the verified deployment model')
        if provider == 'modal' and not env('DEPLOYMENT_ID'):
            raise ValueError(f'{prefix}_DEPLOYMENT_ID required')
        account = Account(owner, provider, model, env('MODEL_ALIAS') or model,
                          env('MODEL_REVISION'), env('SERVING_ID'), endpoint,
                          env('DEPLOYMENT_ID') or provider, env('WARMED') == '1')
        account.credentials()
        accounts.append(account)
    if len({(a.revision, a.serving) for a in accounts}) != 1:
        raise ValueError('Handoff accounts must use the same model revision and serving configuration')
    return accounts


def modal_credentials(owner):
    """Explicit endpoint authentication; never falls back to deployment SDK tokens."""
    prefix = owner + '_MODAL'
    mode = os.environ.get(prefix + '_AUTH_MODE', 'proxy')
    if mode == 'endpoint':
        key = os.environ.get(prefix + '_ENDPOINT_KEY', '')
        if not key:
            raise ValueError(prefix + '_ENDPOINT_KEY required for endpoint authentication')
        return key
    if mode != 'proxy':
        raise ValueError(prefix + '_AUTH_MODE must be proxy or endpoint')
    key = os.environ.get(prefix + '_PROXY_TOKEN_ID', '')
    secret = os.environ.get(prefix + '_PROXY_TOKEN_SECRET', '')
    if not key or not secret:
        raise ValueError(prefix + ' requires endpoint proxy credentials, not SDK tokens')
    return key + '.' + secret
