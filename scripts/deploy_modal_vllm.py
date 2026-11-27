"""Mahika's Modal serving scaffold, integrated with shared account authentication.

PAID operation: modal deploy scripts/deploy_modal_vllm.py
Read MODAL_DEPLOYMENT.md first. No unverified default image/model revision.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.modal_config import serving_config

# Validate pins before importing Modal or declaring cloud resources.
cfg = serving_config()
import modal

app = modal.App('break-even-vllm')
hf_cache = modal.Volume.from_name('hf-cache', create_if_missing=True)
image = modal.Image.from_registry(cfg['image'], setup_dockerfile_commands=[
    'RUN ln -sf /usr/bin/python3.12 /usr/local/bin/python'
]).dockerfile_commands('ENTRYPOINT []').env({'HF_HOME':'/root/.cache/huggingface','VLLM_IMAGE':cfg['image'],'SERVE_MODEL_REVISION':cfg['revision'],'SERVE_MODEL_ID':cfg['model'],'SERVE_GPU':cfg['gpu'],'SERVE_MAX_MODEL_LEN':str(cfg['context']),'SERVE_CONCURRENCY':str(cfg['concurrency']),'SERVE_AUTH_MODE':cfg['mode']}).add_local_python_source('scripts')
import os
secrets = []
if os.environ.get('HF_SECRET_NAME'):
    secrets.append(modal.Secret.from_name(os.environ['HF_SECRET_NAME']))
if cfg['mode'] == 'endpoint':
    secrets.append(modal.Secret.from_name('vllm-endpoint'))


@app.function(image=image, gpu=cfg['gpu'], cpu=2, memory=8192, max_containers=1,
              volumes={'/root/.cache/huggingface':hf_cache}, secrets=secrets,
              timeout=3600, scaledown_window=300)
@modal.concurrent(max_inputs=cfg['concurrency'])
@modal.web_server(port=8000, startup_timeout=900,
                  requires_proxy_auth=cfg['mode'] == 'proxy')
def serve():
    from scripts.modal_gateway import launch
    launch(cfg)
