import os,re
from pathlib import Path
SCOPES=['https://www.googleapis.com/auth/drive.readonly']
FOLDER='application/vnd.google-apps.folder'
DOC='application/vnd.google-apps.document'
def service():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    token=Path(os.getenv('GOOGLE_TOKEN','token.json'))
    c=Credentials.from_authorized_user_file(str(token),SCOPES)
    if c.expired and c.refresh_token:
        c.refresh(Request()); token.write_text(c.to_json())
    return build('drive','v3',credentials=c,cache_discovery=False)
def authorize():
    from google_auth_oauthlib.flow import InstalledAppFlow
    c=InstalledAppFlow.from_client_secrets_file(os.getenv('GOOGLE_CLIENT','credentials.json'),SCOPES).run_local_server(port=0)
    p=Path(os.getenv('GOOGLE_TOKEN','token.json')); p.write_text(c.to_json()); p.chmod(0o600)
def folder_info(s,root):
    if not re.fullmatch(r"[A-Za-z0-9_-]{5,200}",root):raise ValueError("Invalid folder ID")
    node=s.files().get(fileId=root,fields="id,name,mimeType,parents,trashed").execute()
    if node.get("mimeType")!=FOLDER or node.get("trashed"):raise ValueError("Select an active Google Drive folder")
    current=node;seen=set()
    while current:
        if current.get("name","").casefold()=="restricted":raise ValueError("Restricted folder excluded")
        parents=current.get("parents",[])
        if not parents or parents[0] in seen:break
        seen.add(parents[0]);current=s.files().get(fileId=parents[0],fields="id,name,parents").execute()
    return node

def inventory(s,root):
    folder_info(s,root)
    visited=set()
    def walk(folder,path):
        if folder in visited:return
        visited.add(folder)
        token=None
        while True:
            r=s.files().list(q=f"'{folder}' in parents and trashed = false",fields='nextPageToken,files(id,name,mimeType,modifiedTime,webViewLink,size,md5Checksum)',pageToken=token,pageSize=100).execute()
            for f in r.get('files',[]):
                if f['name'].casefold()=='restricted': continue
                if f['mimeType']==FOLDER: yield from walk(f['id'],path+'/'+f['name'])
                else: yield dict(f,path=path)
            token=r.get('nextPageToken')
            if not token: break
    return list(walk(root,''))
def download(s,f):
    if int(f.get('size',0))>20*1024*1024: raise ValueError('File too large')
    api=s.files()
    if f['mimeType']==DOC:
        try:return api.export(fileId=f['id'],mimeType='application/vnd.openxmlformats-officedocument.wordprocessingml.document').execute()
        except Exception:return api.export(fileId=f['id'],mimeType='text/plain').execute()
    return api.get_media(fileId=f['id']).execute()
if __name__=='__main__': authorize()
