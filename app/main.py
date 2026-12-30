import os,re,json,threading,asyncio,uuid,mimetypes,hashlib
from pathlib import Path
from fastapi import FastAPI,HTTPException,UploadFile,File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import StreamingResponse
from pydantic import BaseModel,Field
from starlette.concurrency import run_in_threadpool
from .engine import Engine
from . import drive,config
from .processing import FORMATS,DOCX,XLSX
app=FastAPI(title='Sync AI',version='2.0');engine=Engine()
sync_lock=threading.Lock();active=None
class Question(BaseModel):
    query:str=Field(min_length=1,max_length=2000)
    folder:str|None=None
    document_ids:list[str]|None=None
    history:list[dict]=Field(default_factory=list,max_length=12)
    model:str|None=None
class Folder(BaseModel):
    folder:str
def root_id():return engine.setting('selected_folder') or os.getenv('DRIVE_FOLDER_ID') or engine.setting('root')
@app.get('/api/settings')
def settings():
    return {'folder_id':root_id(),'indexed_folder':engine.setting('root'),'token_present':Path(os.getenv('GOOGLE_TOKEN','token.json')).is_file(),'model':config.CHAT_MODEL}
@app.get('/api/models')
def models():
    import httpx
    try:
        r=httpx.get(config.OLLAMA_URL+'/api/tags',timeout=5);r.raise_for_status()
        return {'models':[x['name'] for x in r.json()['models'] if 'embed' not in x['name'].lower()],'default':config.CHAT_MODEL}
    except Exception:return {'models':[],'default':config.CHAT_MODEL}
@app.post('/api/folder')
async def folder(body:Folder):
    value=body.folder.strip();m=re.search(r'/folders/([A-Za-z0-9_-]+)',value)
    root=m.group(1) if m else value
    if not re.fullmatch(r'[A-Za-z0-9_-]{5,200}',root):raise HTTPException(400,'Invalid folder ID or link')
    try: info=await run_in_threadpool(lambda:drive.folder_info(drive.service(),root))
    except Exception as e:raise HTTPException(400,'Could not verify folder; check Drive permissions') from e
    engine.set_setting('selected_folder',root);return {'id':root,'name':info['name']}
def perform_sync(root,callback=None):
    s=drive.service();return engine.sync(drive.inventory(s,root),lambda f:drive.download(s,f),root,callback)
@app.post('/sync-drive')
async def sync():
    root=root_id()
    if not root:raise HTTPException(400,'Set a Drive folder')
    if not sync_lock.acquire(False):raise HTTPException(409,'Sync already running')
    try:return await run_in_threadpool(perform_sync,root)
    except Exception as e:raise HTTPException(502,'Drive synchronization failed; check credentials and logs') from e
    finally:sync_lock.release()
@app.post('/api/sync/start')
def start():
    global active
    root=root_id()
    if not root:raise HTTPException(400,'Set a Drive folder')
    if not sync_lock.acquire(False):raise HTTPException(409,'Sync already running')
    active={'status':'running','stage':'Inventory','processed':0,'total':None}
    def work():
        global active
        try:
            result=perform_sync(root,lambda p:active.update(p))
            active=dict(status='completed',counts=result)
        except Exception:active={'status':'failed','error':'Drive synchronization failed; check credentials and folder'}
        finally:sync_lock.release()
    threading.Thread(target=work,daemon=True).start()
    return {'status':'started'}
@app.get('/api/sync/status')
def status():return dict(active) if active else {'status':'idle'}
@app.get('/api/sync/history')
def history():return engine.history()
@app.get('/api/metrics')
def metrics():return engine.metrics()
@app.post('/api/upload')
async def upload(files:list[UploadFile]=File(...)):
    if len(files)>20:raise HTTPException(400,'Upload at most 20 files')
    items=[];data={};total=0
    for file in files:
        name=Path(file.filename or 'file').name;ext=Path(name).suffix.lower()
        mime={'.docx':DOCX,'.xlsx':XLSX,'.md':'text/markdown','.txt':'text/plain','.csv':'text/csv','.pdf':'application/pdf'}.get(ext,file.content_type)
        if mime not in FORMATS:raise HTTPException(400,f'Unsupported file: {name}')
        content=await file.read(config.MAX_BYTES+1)
        if len(content)>config.MAX_BYTES:raise HTTPException(400,'File too large')
        total+=len(content)
        if total>100*1024*1024:raise HTTPException(400,'Batch exceeds 100 MB')
        i='local-'+hashlib.sha256(name.encode()).hexdigest()[:24];data[i]=content
        items.append({'id':i,'name':name,'mimeType':mime,'modifiedTime':hashlib.sha256(content).hexdigest(),'path':'/Local files'})
    # Keep prior local files; incoming replacements are the only files downloaded again.
    if not sync_lock.acquire(False):raise HTTPException(409,'Sync already running')
    try:
        existing=[d for d in engine.documents() if d.get('source')=='local' and d['id'] not in data]
        directory=config.DATA/'local_files';directory.mkdir(parents=True,exist_ok=True)
        for i,content in data.items(): (directory/i).write_bytes(content)
        return await run_in_threadpool(engine.sync,existing+items,lambda f:(directory/f['id']).read_bytes(), 'local',None,'local')
    finally:sync_lock.release()
def answer(q):
    if q.model and q.model not in models()['models']:raise HTTPException(400,'Select an installed chat model')
    return engine.ask(q.query,q.folder,q.document_ids,q.history,q.model)
@app.post('/ask')
async def ask(q:Question):
    try:return await run_in_threadpool(answer,q)
    except HTTPException:raise
    except Exception as e:raise HTTPException(503,'Search or local model unavailable') from e
@app.post('/api/ask/stream')
async def stream(q:Question):
    # Never expose unverified model tokens. Stream verified result only, with progress events.
    async def events():
        yield json.dumps({'type':'status','text':'Retrieving and verifying evidence…'})+'\n'
        task=asyncio.create_task(run_in_threadpool(answer,q))
        try:
            result=await task
            yield json.dumps({'type':'result','result':result},ensure_ascii=False)+'\n'
        except Exception:yield json.dumps({'type':'error','text':'Search or local model unavailable'})+'\n'
    return StreamingResponse(events(),media_type='application/x-ndjson')
@app.get('/documents')
def docs():return engine.documents()
@app.get('/api/documents/{doc_id}')
def preview(doc_id:str):
    r=engine.preview(doc_id)
    if r is None:raise HTTPException(404,'Document not available')
    return r
app.mount('/',StaticFiles(directory=config.ROOT/'static',html=True),name='ui')
