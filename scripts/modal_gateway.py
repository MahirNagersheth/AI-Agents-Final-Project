"""Minimal authenticated gateway for study endpoints; vLLM stays on loopback."""
import hmac


def create_app(key, backend='http://127.0.0.1:8001'):
    from fastapi import FastAPI,Request
    from fastapi.responses import Response,JSONResponse
    import httpx
    if not key:
        raise ValueError('Endpoint gateway requires a key')
    app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)

    @app.middleware('http')
    async def authenticate(request:Request,call_next):
        supplied=request.headers.get('authorization','')
        if not hmac.compare_digest(supplied.encode(),('Bearer '+key).encode()):
            return JSONResponse({'error':'unauthorized'},status_code=401)
        return await call_next(request)

    @app.api_route('/{path:path}',methods=['GET','POST','PUT','DELETE','PATCH','OPTIONS'])
    async def forward(path:str,request:Request):
        allowed={'v1/models':'GET','v1/chat/completions':'POST'}
        if path not in allowed or request.method != allowed[path]:
            return JSONResponse({'error':'not_found'},status_code=404)
        body=await request.body()
        if len(body)>4*1024*1024:
            return JSONResponse({'error':'request_too_large'},status_code=413)
        # Research calls are non-streaming; reject streaming rather than buffer it.
        if request.method=='POST':
            import json
            try:
                payload=json.loads(body)
                if not isinstance(payload,dict):raise ValueError()
            except (ValueError,TypeError):
                return JSONResponse({'error':'invalid_json'},status_code=400)
            if payload.get('stream'):
                return JSONResponse({'error':'streaming_not_supported'},status_code=400)
        try:
            async with httpx.AsyncClient(timeout=180) as client:
                response=await client.request(request.method,backend+'/'+path,
                    content=body,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
            return Response(content=response.content,status_code=response.status_code,
                            media_type='application/json')
        except httpx.HTTPError:
            return JSONResponse({'error':'backend_unavailable'},status_code=503)
    return app


def launch(cfg):
    import os,subprocess
    from scripts.modal_config import server_command
    cmd=server_command(cfg)
    if cfg['mode']=='proxy':
        subprocess.Popen(cmd,shell=False)
        return
    # Neither the key nor a shell expression appears in the command arguments.
    cmd[cmd.index('--host')+1]='127.0.0.1'
    cmd[cmd.index('--port')+1]='8001'
    subprocess.Popen(cmd,shell=False)
    import threading,uvicorn
    app=create_app(os.environ['VLLM_API_KEY'])
    threading.Thread(target=uvicorn.run,kwargs={'app':app,'host':'0.0.0.0','port':8000,
                                               'access_log':False},daemon=True).start()
