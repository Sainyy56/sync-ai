import io,csv,zipfile
import pymupdf
from . import ocr
from .chunker import chunk_pages
from .drive import DOC
from .retrieval import clean_untrusted
DOCX='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
XLSX='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
FORMATS={'application/pdf','text/plain','text/csv','text/markdown',DOC,DOCX,XLSX}
def decode(data):
    try:return data.decode('utf-8-sig')
    except UnicodeDecodeError:return data.decode('latin-1')
def parse(data,mime):
    pages=[]
    if mime==DOC and data.startswith(b"PK"):mime=DOCX
    if mime=='application/pdf':
        with pymupdf.open(stream=data,filetype='pdf') as doc:
            if doc.needs_pass:raise ValueError('Password protected PDF')
            for i,p in enumerate(doc,1):
                t=p.get_text(sort=True)
                if len(t.strip())<30 and p.get_image_info():t=ocr.recognize(p)
                if t.strip():
                    # Extract table rows with column labels for exact numeric lookup.
                    try:
                        for table in p.find_tables().tables:
                            rows=table.extract()
                            if len(rows)>1:
                                t+='\n'+'\n'.join(' | '.join(f'{h}: {v}' for h,v in zip(rows[0],row) if h and v) for row in rows[1:])
                    except Exception:pass
                    pages.append({'page':i,'text':t})
    elif mime in (DOCX,XLSX):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(x.file_size for x in z.infolist())>80*1024*1024:raise ValueError('Office document expanded size limit')
        if mime==DOCX:
            from docx import Document
            d=Document(io.BytesIO(data)); lines=[p.text for p in d.paragraphs]
            for table in d.tables:
                rows=[[c.text for c in r.cells] for r in table.rows]
                if rows:
                    header=rows[0]
                    lines.extend(' | '.join(f'{h}: {v}' for h,v in zip(header,row)) for row in rows[1:])
            pages=[{'page':1,'text':'\n'.join(lines)}]
        else:
            from openpyxl import load_workbook
            w=load_workbook(io.BytesIO(data),read_only=True,data_only=True)
            for i,s in enumerate(w,1):
                rows=s.iter_rows(values_only=True);header=next(rows,()); lines=[s.title]
                for n,row in enumerate(rows):
                    if n>=10000:raise ValueError('Spreadsheet row limit')
                    lines.append(' | '.join(f'{h}: {v}' for h,v in zip(header,row) if v is not None))
                pages.append({'page':i,'text':'\n'.join(lines)})
    elif mime in ('text/plain',DOC,'text/markdown','text/csv'):
        text=decode(data)
        # Google Docs plain-text exports preserve tab delimiters in many tables.
        if mime=='text/csv':
            rows=list(csv.reader(io.StringIO(text)))
            if rows:text='\n'.join(' | '.join(f'{h}: {v}' for h,v in zip(rows[0],row)) for row in rows[1:])
        pages=[{'page':1,'text':text}]
    else:raise ValueError('Unsupported format')
    pages=[dict(p,text=clean_untrusted(p['text'])) for p in pages]
    chunks=chunk_pages(pages)
    if not chunks:raise ValueError('Empty document')
    return chunks
