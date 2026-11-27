"""Bounded authenticated HTTP check with CPU model prefetch and ephemeral GPU app.

No public credential is printed or persisted. Both --execute and explicit Modal
SDK credentials are needed. The app stops when this program exits normally.
"""
import argparse
import json
from pathlib import Path
import sys
import time
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def prefetch_model(cfg):
    from huggingface_hub import snapshot_download
    started=time.perf_counter()
    snapshot_download(cfg['model'],revision=cfg['revision'],
                      cache_dir='/root/.cache/huggingface/hub',
                      allow_patterns=['*.json','*.safetensors','*.model','*.jinja','tokenizer*'])
    # Modal commits attached volumes on successful function completion.
    return {'prefetch_s':time.perf_counter()-started}


def serve_endpoint(cfg):
    from scripts.modal_gateway import launch
    launch(cfg)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--execute',action='store_true')
    p.add_argument('--output',default='results/modal-endpoint-validation.json')
    a=p.parse_args()
    base=json.loads((ROOT/'configs/modal31_calibration.json').read_text())
    cfg={'image':base['image'],'model':base['model'],'revision':base['revision'],
         'gpu':base['gpu'],'context':8192,'concurrency':4,'mode':'endpoint'}
    if not a.execute:
        print(json.dumps(cfg,indent=2));return 0
    import modal,secrets,urllib.request,urllib.error
    from concurrent.futures import ThreadPoolExecutor
    key=secrets.token_urlsafe(32)
    app=modal.App('finql-endpoint-validation')
    cache=modal.Volume.from_name('hf-cache',create_if_missing=True)
    image=modal.Image.from_registry(cfg['image'],setup_dockerfile_commands=[
        'RUN ln -sf /usr/bin/python3.12 /usr/local/bin/python'
    ]).dockerfile_commands('ENTRYPOINT []').env({'HF_HOME':'/root/.cache/huggingface'})
    prefetch=app.function(image=image,cpu=2,memory=4096,timeout=900,retries=0,
        volumes={'/root/.cache/huggingface':cache},max_containers=1)(prefetch_model)
    # Pass nonsecret serving configuration through the image environment.
    endpoint_image=image.env({'FINQL_SERVING_CONFIG':json.dumps(cfg)}).add_local_python_source('scripts')
    endpoint=app.function(image=endpoint_image,gpu=cfg['gpu'],cpu=2,memory=8192,
        timeout=600,max_containers=1,scaledown_window=15,
        volumes={'/root/.cache/huggingface':cache},secrets=[modal.Secret.from_dict({'VLLM_API_KEY':key})])(
        modal.concurrent(max_inputs=4)(modal.web_server(port=8000,startup_timeout=600)(serve_from_environment)))
    output=Path(a.output);output.parent.mkdir(parents=True,exist_ok=True)
    record={'configuration':cfg,'passed':False,'scope':'Authenticated short and representative HTTP requests, not a full research latency study'}
    def request(url,path,token=None,payload=None,timeout=180):
        headers={'Content-Type':'application/json'}
        if token is not None:headers['Authorization']='Bearer '+token
        req=urllib.request.Request(url+path,data=json.dumps(payload).encode() if payload is not None else None,headers=headers)
        start=time.perf_counter()
        try:
            with urllib.request.urlopen(req,timeout=timeout) as response:
                return response.status,json.load(response),time.perf_counter()-start
        except urllib.error.HTTPError as exc:
            return exc.code,{},time.perf_counter()-start
    try:
        with modal.enable_output(), app.run():
            Path(str(output)+'.app.json').write_text(json.dumps({'app_id':app.app_id}))
            record['prefetch']=prefetch.remote(cfg)
            url=endpoint.get_web_url()
            record['auth_checks']={}
            for label,path,token in [('missing','/v1/models',None),('wrong','/v1/models','deliberately-wrong'),('admin_missing','/invocations',None),('admin_valid','/invocations',key)]:
                status,_,_=request(url,path,token)
                record['auth_checks'][label]=status
            deadline=time.monotonic()+600
            while True:
                status,body,_=request(url,'/v1/models',key,timeout=30)
                if status==200:break
                if status!=503 or time.monotonic()>deadline:raise RuntimeError('Endpoint failed readiness')
                time.sleep(5)
            record['model_ids']=[m['id'] for m in body.get('data',[])]
            def generate(prompt,max_tokens):
                status,body,elapsed=request(url,'/v1/chat/completions',key,{'model':cfg['model'],'messages':[{'role':'user','content':prompt}], 'max_tokens':max_tokens,'temperature':0,'seed':1})
                return {'status':status,'elapsed_s':elapsed,'usage':body.get('usage'),
                        'has_output':bool(body.get('choices') and body['choices'][0].get('message',{}).get('content'))}
            record['warmup']=generate('Reply with OK.',16)
            from tasks.loader import load_bigcodebench_subset
            tasks=load_bigcodebench_subset(manifest_path=ROOT/'tasks/research_draft.json')
            prompts=[t.prompt for t in sorted(tasks,key=lambda t:len(t.prompt),reverse=True)[:4]]
            start=time.perf_counter()
            with ThreadPoolExecutor(max_workers=4) as pool:
                record['representative_batch']=list(pool.map(lambda p:generate(p,128),prompts))
            record['batch_wall_s']=time.perf_counter()-start
            record['representative_task_ids']=[t.id for t in sorted(tasks,key=lambda t:len(t.prompt),reverse=True)[:4]]
            record['passed']=(record['auth_checks']=={'missing':401,'wrong':401,'admin_missing':401,'admin_valid':404}
                and cfg['model'] in record['model_ids'] and record['warmup']['status']==200
                and all(r['status']==200 and r['has_output'] and r['usage'] for r in record['representative_batch']))
    except Exception as exc:
        record['error_type']=type(exc).__name__
        record['error']='Validation failed; inspect local logs (credentials are not stored in this report).'
    finally:
        output.write_text(json.dumps(record,indent=2)+'\n')
    print(json.dumps(record,indent=2))
    return 0 if record['passed'] else 1


def serve_from_environment():
    import os,json
    serve_endpoint(json.loads(os.environ['FINQL_SERVING_CONFIG']))

if __name__=='__main__':raise SystemExit(main())
