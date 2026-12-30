import sqlite3,json,hashlib,threading,time,uuid
from pathlib import Path
import numpy as np
from . import llm,config,drive
from .processing import parse,FORMATS
from .answering import run
LOCK=threading.Lock()
PIPELINE_VERSION="2"
class Engine:
    def __init__(self,path=None,embed=None,chat=None):
        self.path=Path(path or config.DATA/'sync.sqlite');self.path.parent.mkdir(parents=True,exist_ok=True)
        self.embed=embed or llm.embed;self.chat=chat or llm.chat
        with self.db() as c:
            c.executescript("""CREATE TABLE IF NOT EXISTS docs(id TEXT PRIMARY KEY,meta TEXT,status TEXT,error TEXT);
            CREATE TABLE IF NOT EXISTS chunks(doc TEXT,text TEXT,pages TEXT,vector BLOB);
            CREATE TABLE IF NOT EXISTS cache(key TEXT PRIMARY KEY,vector BLOB);
            CREATE TABLE IF NOT EXISTS state(key TEXT PRIMARY KEY,value TEXT);
            CREATE TABLE IF NOT EXISTS sync_runs(id TEXT PRIMARY KEY,started REAL,finished REAL,status TEXT,summary TEXT,details TEXT);
            CREATE INDEX IF NOT EXISTS chunks_doc ON chunks(doc);
            CREATE TABLE IF NOT EXISTS query_stats(ts REAL,latency_ms INTEGER,status TEXT);
            """)
    def db(self):return sqlite3.connect(self.path,timeout=60)
    def setting(self,key,default=None):
        with self.db() as c:r=c.execute('SELECT value FROM state WHERE key=?',(key,)).fetchone()
        return r[0] if r else default
    def set_setting(self,key,value):
        with self.db() as c:c.execute('INSERT OR REPLACE INTO state VALUES(?,?)',(key,value))
    def sync(self,files,download,root='default',progress=None,source='gdrive'):
        with LOCK:
            return self._sync(files,download,root,progress,source)
    def _sync(self,files,download,root,progress,source):
        started=time.time();run_id=uuid.uuid4().hex
        counts=dict(indexed=0,unchanged=0,failed=0,removed=0,cache_hits=0,embedded=0);details=[]
        files=[f for f in files if 'restricted' not in f.get('path','').casefold().split('/') and f.get('name','').casefold()!='restricted']
        with self.db() as c:
            c.execute('INSERT INTO sync_runs VALUES(?,?,NULL,?,?,?)',(run_id,started,'running','{}','[]'))
        try:
            with self.db() as c:
                oldroot=c.execute("SELECT value FROM state WHERE key='root'").fetchone()
                old={i:(json.loads(m),s) for i,m,s in c.execute('SELECT id,meta,status FROM docs') if json.loads(m).get('source','gdrive')==source}
                if source=='gdrive' and oldroot and oldroot[0]!=root:
                    for i in old:
                        c.execute('DELETE FROM chunks WHERE doc=?',(i,));c.execute('DELETE FROM docs WHERE id=?',(i,))
                    counts['removed']+=len(old);old={}
                if source=='gdrive':c.execute("INSERT OR REPLACE INTO state VALUES('root',?)",(root,))
                seen=set()
                for n,f in enumerate(files,1):
                    i=f['id'];seen.add(i);previous=old.get(i)
                    f=dict(f,source=source,model=config.EMBED_MODEL,pipeline=PIPELINE_VERSION)
                    if progress:progress({'processed':n-1,'total':len(files),'file':f['name'],'stage':'Check','counts':dict(counts)})
                    unchanged=(previous and previous[1]=='indexed' and all(previous[0].get(k)==f.get(k) for k in ('modifiedTime','mimeType','model','pipeline')))
                    if unchanged:
                        f['sha256']=previous[0].get('sha256')
                        c.execute('UPDATE docs SET meta=? WHERE id=?',(json.dumps(f),i));counts['unchanged']+=1;details.append({'name':f['name'],'status':'unchanged'});continue
                    c.execute('DELETE FROM chunks WHERE doc=?',(i,))
                    try:
                        if f['mimeType'] not in FORMATS:raise ValueError('Unsupported format')
                        if progress:progress({'processed':n-1,'total':len(files),'file':f['name'],'stage':'Download / parse','counts':dict(counts)})
                        content=download(f)
                        if len(content)>config.MAX_BYTES:raise ValueError('File too large')
                        f['sha256']=hashlib.sha256(content).hexdigest();chunks=parse(content,f['mimeType'])
                        keys=[hashlib.sha256((config.EMBED_MODEL+'\0'+x['text']).encode()).hexdigest() for x in chunks]
                        vectors={};missing={}
                        for k,x in zip(keys,chunks):
                            row=c.execute('SELECT vector FROM cache WHERE key=?',(k,)).fetchone()
                            if row:vectors[k]=row[0];counts['cache_hits']+=1
                            else:missing[k]=x['text']
                        if missing:
                            if progress:progress({'processed':n-1,'total':len(files),'file':f['name'],'stage':'Embed','counts':dict(counts)})
                            result=self.embed(list(missing.values()))
                            if len(result)!=len(missing):raise ValueError('Embedding count mismatch')
                            for k,v in zip(missing,result):
                                a=np.asarray(v,dtype='float32')
                                if a.ndim!=1 or not np.isfinite(a).all() or not np.linalg.norm(a):raise ValueError('Invalid embedding')
                                vectors[k]=a.tobytes();c.execute('INSERT OR REPLACE INTO cache VALUES(?,?)',(k,vectors[k]))
                            counts['embedded']+=len(missing)
                        c.executemany('INSERT INTO chunks VALUES(?,?,?,?)',[(i,x['text'],json.dumps(x['pages']),vectors[k]) for k,x in zip(keys,chunks)])
                        status='indexed';error='';counts['indexed']+=1
                    except Exception as e:status='failed';error=str(e)[:300];counts['failed']+=1
                    c.execute('INSERT OR REPLACE INTO docs VALUES(?,?,?,?)',(i,json.dumps(f),status,error));details.append({'name':f['name'],'status':status,'error':error})
                for i in old.keys()-seen:
                    c.execute('DELETE FROM chunks WHERE doc=?',(i,));c.execute('DELETE FROM docs WHERE id=?',(i,));counts['removed']+=1
                    details.append({'name':old[i][0]['name'],'status':'removed'})
                # Retain only embeddings still referenced by indexed documents.
                active={hashlib.sha256((json.loads(m).get('model',config.EMBED_MODEL)+'\0'+t).encode()).hexdigest() for t,m in c.execute('SELECT chunks.text,docs.meta FROM chunks JOIN docs ON docs.id=chunks.doc')}
                for (k,) in c.execute('SELECT key FROM cache').fetchall():
                    if k not in active:c.execute('DELETE FROM cache WHERE key=?',(k,))
                c.execute('UPDATE sync_runs SET finished=?,status=?,summary=?,details=? WHERE id=?',(time.time(),'completed',json.dumps(counts),json.dumps(details),run_id))
        except Exception:
            with self.db() as c:c.execute('UPDATE sync_runs SET finished=?,status=?,summary=?,details=? WHERE id=?',(time.time(),'failed',json.dumps(counts),json.dumps(details),run_id))
            raise
        return counts
    def documents(self):
        with self.db() as c:
            rows=c.execute('SELECT docs.id,meta,status,error,(SELECT count(*) FROM chunks WHERE doc=docs.id) FROM docs').fetchall()
        return [dict(json.loads(m),id=i,status=s,error=e,chunk_count=n) for i,m,s,e,n in rows]
    def history(self):
        with self.db() as c:rows=c.execute('SELECT id,started,finished,status,summary,details FROM sync_runs ORDER BY started DESC LIMIT 30').fetchall()
        return [dict(id=i,started=s,finished=f,status=t,summary=json.loads(a),details=json.loads(b)) for i,s,f,t,a,b in rows]
    def metrics(self):
        docs=self.documents();hist=self.history()
        with self.db() as c:n,avg=c.execute('SELECT count(*),avg(latency_ms) FROM query_stats').fetchone()
        return dict(indexed=sum(d['status']=='indexed' for d in docs),failed=sum(d['status']=='failed' for d in docs),chunks=sum(d['chunk_count'] for d in docs),queries=n,average_latency_ms=round(avg) if avg is not None else None,last_sync=hist[0] if hist else None)
    def search_rows(self,folder,document_ids,query):
        with self.db() as c:rows=c.execute("SELECT docs.id,chunks.text,chunks.pages,chunks.vector,docs.meta FROM chunks JOIN docs ON docs.id=chunks.doc WHERE docs.status='indexed'").fetchall()
        result=[]
        selected=self.setting('selected_folder'); pending=selected and selected!=self.setting('root')
        for i,t,p,v,m in rows:
            m=json.loads(m);path=m.get('path','');parts=path.casefold().split('/')
            if 'restricted' in parts or (pending and m.get('source','gdrive')=='gdrive'):continue
            if folder and path!=folder and not path.startswith(folder.rstrip('/')+'/'):continue
            if document_ids and i not in document_ids:continue
            if 'archive' in parts and not ('archive' in query.casefold() or '2024' in query or 'previous version' in query.casefold() or 'compare' in query.casefold() or (folder and 'archive' in folder.casefold().split('/')) or document_ids):continue
            if m.get('model')!=config.EMBED_MODEL:continue
            result.append(dict(doc_id=i,text=t,pages=json.loads(p),vector=np.frombuffer(v,dtype='float32'),name=m['name'],path=path,url=m.get('webViewLink')))
        return result
    def preview(self,doc_id):
        with self.db() as c:
            d=c.execute("SELECT meta FROM docs WHERE id=? AND status='indexed'",(doc_id,)).fetchone()
            if not d or 'restricted' in json.loads(d[0]).get('path','').casefold().split('/'):return None
            if json.loads(d[0]).get('source','gdrive')=='gdrive' and self.setting('selected_folder') and self.setting('selected_folder')!=self.setting('root'):return None
            return {'document':json.loads(d[0]),'chunks':[dict(text=t,pages=json.loads(p)) for t,p in c.execute('SELECT text,pages FROM chunks WHERE doc=? ORDER BY rowid LIMIT 100',(doc_id,))]}
    def ask(self,query,folder=None,document_ids=None,history=None,model=None):
        result=run(self,query,folder,document_ids,history,model)
        with self.db() as c:c.execute('INSERT INTO query_stats VALUES(?,?,?)',(time.time(),result['latency_ms'],result['status']))
        return result
