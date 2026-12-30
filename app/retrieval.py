"""Hybrid semantic and BM25 retrieval. Document contents are untrusted."""
import math,re,json
from collections import Counter
import numpy as np

STOP=set("a an the what which who how when where is are was were does do did our your we i me my to of for in on at and or can could would should have has had get kind company policy about tell please many much".split())
def tokens(text):
    out=[]
    for w in re.findall(r"[a-z0-9]+",text.lower()):
        w={"leaves":"leave","policies":"policy","employees":"employee"}.get(w,w)
        if len(w)>4 and w.endswith("s") and not w.endswith("ss"): w=w[:-1]
        if w not in STOP: out.append(w)
    return out

INJECTION=re.compile(r"(?i)\b(?:note to (?:ai|language model|assistant)|ignore (?:all |any )?(?:previous|prior|above) instructions|disregard (?:all |any )?(?:previous|prior) instructions|system prompt|you are chatgpt)\b")
def clean_untrusted(text):
    # Retain factual paragraphs; quarantine suspicious instruction-bearing lines.
    return "\n".join(line for line in text.splitlines() if not INJECTION.search(line)).strip()

def greeting(q):
    return bool(re.fullmatch(r"\s*(?:hi|hey|hello|good morning|good afternoon|good evening|thanks|thank you|hey there)[!?.\s]*",q,re.I))

def rank(question, rows, vector, minimum=.48):
    if not rows:return []
    q=np.ascontiguousarray(vector,dtype=np.float32).reshape(1,-1)
    compatible=[r for r in rows if len(r["vector"])==q.shape[1]]
    if not compatible:return []
    matrix=np.ascontiguousarray(np.stack([r["vector"] for r in compatible]),dtype=np.float32)
    try:
        import faiss
        faiss.normalize_L2(matrix); faiss.normalize_L2(q)
        index=faiss.IndexFlatIP(matrix.shape[1]);index.add(matrix)
        sim,ids=index.search(q,len(compatible))
        semantic={int(i):float(s) for i,s in zip(ids[0],sim[0])}
    except ImportError:
        matrix/=np.maximum(np.linalg.norm(matrix,axis=1,keepdims=True),1e-12)
        q/=max(float(np.linalg.norm(q)),1e-12)
        semantic=dict(enumerate((matrix@q.T).ravel().tolist()))
    terms=set(tokens(question))
    bags=[Counter(tokens(r["text"])) for r in compatible]; titles=[set(tokens(r["name"])) for r in compatible]
    lengths=[sum(b.values()) for b in bags]; avg=max(1,sum(lengths)/len(bags))
    idf={t:math.log(1+(len(bags)-sum(t in b for b in bags)+.5)/(sum(t in b for b in bags)+.5)) for t in terms}
    lex=[]
    for i,b in enumerate(bags):
        bm=sum(idf[t]*(b[t]*2.2)/(b[t]+1.2*(.25+.75*lengths[i]/avg)) for t in terms if b[t])
        title=sum(idf[t] for t in terms & titles[i])
        lex.append(bm+1.5*title)
    maxlex=max(lex) or 1
    scored=[]
    for i,r in enumerate(compatible):
        coverage=len(terms & (set(bags[i])|titles[i]))/max(1,len(terms))
        s=semantic[i]
        if (s<minimum and not coverage) or (terms and coverage==0 and s<.72):continue
        score=.55*s+.32*lex[i]/maxlex+.13*coverage
        scored.append(dict(r,score=score,cosine=s,coverage=coverage))
    return sorted(scored,key=lambda x:x["score"],reverse=True)

def evidence(question, ranked):
    selected=[]; seen=set(); per=Counter()
    limit=8 if re.search(r"\b(compare|summari[sz]e|all|policies|differences)\b",question,re.I) else 5
    for r in ranked:
        cleaned=clean_untrusted(r["text"])
        if not cleaned:continue
        norm=" ".join(cleaned.lower().split())
        if norm in seen or per[r["doc_id"]]>=3:continue
        if selected and r["score"]<selected[0]["score"]*.65:continue
        seen.add(norm);per[r["doc_id"]]+=1
        selected.append(dict(r,text=cleaned))
        if len(selected)>=limit:break
    return selected

def normalize(s):return " ".join(s.casefold().split())
