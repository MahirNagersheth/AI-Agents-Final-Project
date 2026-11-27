"""One short-lived 31B GPU feasibility check, never a benchmark or deployed server.

Requires explicit --execute, Modal SDK credentials and the checked-in image/model
pins. One A100-80GB, no retries, bounded startup/function duration; no endpoint.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


def probe(cfg):
    import time
    import importlib.metadata
    import torch
    from vllm import LLM,SamplingParams
    started=time.perf_counter()
    try:
        llm=LLM(model=cfg['model'],revision=cfg['revision'],tokenizer_revision=cfg['revision'],
                dtype='bfloat16',max_model_len=cfg['max_model_len'],
                max_num_seqs=cfg['max_num_seqs'],gpu_memory_utilization=.9,
                enforce_eager=True,limit_mm_per_prompt={'image':0,'audio':0,'video':0})
        loaded=time.perf_counter()
        prompt=[{'role':'user','content':'Reply with the word OK.'}]
        params=SamplingParams(max_tokens=cfg['output_tokens_per_probe'],temperature=0)
        llm.chat([prompt],params,use_tqdm=False)
        warm=time.perf_counter()
        results=llm.chat([prompt]*cfg['max_num_seqs'],params,use_tqdm=False)
        end=time.perf_counter()
        return {'passed':len(results)==cfg['max_num_seqs'] and all(r.outputs and r.outputs[0].token_ids for r in results),
                'load_s':loaded-started,'warmup_s':warm-loaded,'batch_s':end-warm,
                'total_s':end-started,'output_tokens':[len(r.outputs[0].token_ids) for r in results],
                'vllm_version':importlib.metadata.version('vllm'),
                'gpu':torch.cuda.get_device_name(0),'gpu_total_bytes':torch.cuda.get_device_properties(0).total_memory,
                'note':'Short-prompt engine feasibility only; not endpoint authentication, long-context capacity, research latency or cost certification.'}
    except Exception as exc:
        return {'passed':False,'error_type':type(exc).__name__,'detail':str(exc)[:1500],
                'total_s':time.perf_counter()-started}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--execute',action='store_true')
    parser.add_argument('--output',default='results/modal31-calibration.json')
    args=parser.parse_args()
    cfg=json.loads((ROOT/'configs/modal31_calibration.json').read_text())
    if not args.execute:
        print(json.dumps(cfg,indent=2));return 0
    import modal
    app=modal.App('finql-31b-feasibility')
    image=modal.Image.from_registry(cfg['image'], setup_dockerfile_commands=[
        'RUN ln -sf /usr/bin/python3.12 /usr/local/bin/python']).dockerfile_commands('ENTRYPOINT []')

    remote_probe=app.function(image=image,gpu=cfg['gpu'],cpu=2,memory=8192,
                  timeout=cfg['function_timeout_s'],startup_timeout=cfg['startup_timeout_s'],
                  max_containers=1,retries=0,scaledown_window=2)(probe)
    output=Path(args.output);output.parent.mkdir(parents=True,exist_ok=True)
    with modal.enable_output(), app.run():
        Path(str(output)+'.app.json').write_text(json.dumps({'app_id':app.app_id}))
        result=remote_probe.remote(cfg)
    output.write_text(json.dumps({'configuration':cfg,'result':result},indent=2)+'\n')
    print(json.dumps(result,indent=2))
    return 0 if result['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
