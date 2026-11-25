"""Pure offline configuration for Modal serving; importing does not access Modal."""
import os
import re


def serving_config(env=None):
    env = os.environ if env is None else env
    image = env.get('VLLM_IMAGE', '')
    revision = env.get('SERVE_MODEL_REVISION', '')
    if not re.fullmatch(r'[^\s]+@sha256:[0-9a-f]{64}', image):
        raise ValueError('VLLM_IMAGE must be a verified Gemma-compatible image pinned by sha256 digest')
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('SERVE_MODEL_REVISION must be the verified 40-character model commit')
    mode = env.get('SERVE_AUTH_MODE', 'proxy')
    if mode not in ('proxy', 'endpoint'):
        raise ValueError('SERVE_AUTH_MODE must be proxy or endpoint')
    cap = int(env.get('SERVE_CONCURRENCY', '4'))
    context = int(env.get('SERVE_MAX_MODEL_LEN', '8192'))
    if min(cap,context) < 1:
        raise ValueError('Serving concurrency and context must be positive')
    return dict(image=image, revision=revision, mode=mode, concurrency=cap,
                context=context, model=env.get('SERVE_MODEL_ID','google/gemma-4-12B-it'),
                gpu=env.get('SERVE_GPU','A100-40GB'))


def server_command(cfg, env=None):
    env = os.environ if env is None else env
    cmd = ['vllm','serve',cfg['model'],'--host','0.0.0.0','--port','8000',
           '--served-model-name',cfg['model'],'--revision',cfg['revision'],
           '--tokenizer-revision',cfg['revision'],'--max-model-len',str(cfg['context']),
           '--dtype','bfloat16']
    if cfg['mode'] == 'endpoint':
        key = env.get('VLLM_API_KEY','')
        if not key:
            raise ValueError('VLLM_API_KEY required in Modal vllm-endpoint secret')
        cmd += ['--api-key',key]
    return cmd
