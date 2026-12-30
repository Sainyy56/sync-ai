import numpy as np
from app.engine import Engine
from app.processing import parse

def test_lifecycle(tmp_path):
    calls=[]
    def embed(t,**kw): calls.extend(t); return np.ones((len(t),3),dtype='float32')
    e=Engine(tmp_path/'db',embed=embed)
    f={'id':'1','name':'a.txt','mimeType':'text/plain','modifiedTime':'1','path':'/Policies'}
    assert e.sync([f],lambda f:b'hello world')['indexed']==1
    assert e.sync([dict(f,name='b.txt')],lambda f:None)['unchanged']==1
    assert e.documents()[0]['name']=='b.txt'
    assert e.sync([dict(f,modifiedTime='2')],lambda f:b'hello world')['indexed']==1
    assert len(calls)==1
    assert e.sync([],lambda f:None)['removed']==1
    assert e.documents()==[]
def test_restricted_and_bad(tmp_path):
    e=Engine(tmp_path/'db'); f={'id':'1','name':'x','mimeType':'image/png','modifiedTime':'1','path':'/Restricted'}
    assert e.sync([f],lambda f:None)['failed']==0
    assert e.sync([dict(f,path='/Other')],lambda f:None)['failed']==1
def test_latin(): assert 'café' in parse(b'caf\xe9','text/plain')[0]['text']
