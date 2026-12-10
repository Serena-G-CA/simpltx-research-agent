"""BM25, local semantic index and reciprocal-rank fusion without automatic model downloads."""
import argparse
import collections
import hashlib
import json
import math
import re
from pathlib import Path
from scripts.research.research_knowledge import load_cards, ROOT

def tokens(s):
    return re.findall(r"[a-z0-9]+|[\u3400-\u9fff]",s.casefold())

def bm25(query,docs):
    terms=sorted(set(tokens(query)))
    if not terms:
        return []
    postings={t:[] for t in terms}
    lengths={}
    for k,text in docs.items():
        words=tokens(text)
        lengths[k]=len(words)
        for t,f in collections.Counter(w for w in words if w in postings).items():
            postings[t].append((k,f))
    avg=max(1,sum(lengths.values())/max(1,len(lengths)))
    out={}
    for t,rows in postings.items():
        df=len(rows)
        idf=math.log(1+(len(lengths)-df+.5)/(df+.5))
        for k,f in rows:
            out[k]=out.get(k,0)+idf*f*2.2/(f+1.2*(.25+.75*lengths[k]/avg))
    return sorted(out,key=lambda k:(-out[k],k))

def vector_rank(query,docs):
    def norm(v):
        if not isinstance(v,list) or not v or any(type(x) not in (int,float) or not math.isfinite(x) for x in v):
            raise ValueError("invalid vector")
        n=math.hypot(*v)
        if not n or not math.isfinite(n):
            raise ValueError("invalid vector norm")
        return [x/n for x in v]
    q=norm(query)
    out={}
    for k,v in docs.items():
        if len(v)!=len(q):
            raise ValueError("dimension mismatch")
        out[k]=sum(a*b for a,b in zip(q,norm(v)))
    return sorted((k for k in out if out[k]>0),key=lambda k:(-out[k],k))

def retrieve(query,embedding=None,limit=5,root=ROOT):
    if not query.strip() or type(limit) is not int or not 1<=limit<=12:
        raise ValueError("nonempty query; limit 1..12")
    cards={c["id"]:c for c in load_cards(root)}
    docs={k:" ".join([c["title"]," ".join(c["tags"]+c["tags"]),c["claim"],c["assumptions"],c["check"],c["pitfall"]]) for k,c in cards.items()}
    lex=bm25(query,docs)
    sem=[]
    if embedding is not None:
        if embedding["query_text"]!=query or not embedding["model"].strip() or set(embedding["documents"])!=set(cards):
            raise ValueError("embedding query/model/catalog mismatch")
        sem=vector_rank(embedding["query"],embedding["documents"])
    scores={}
    for ranking in (lex,sem):
        for i,k in enumerate(ranking,1):
            scores[k]=scores.get(k,0)+1/(60+i)
    return {"mode":"hybrid" if embedding is not None else "bm25",
            "embedding_model":embedding["model"] if embedding is not None else None,
            "results":[dict(cards[k],rrf_score=scores[k]) for k in sorted(scores,key=lambda k:(-scores[k],k))[:limit]],
            "scope":"retrieval ranking, not evidence strength; supplied vectors are not independently authenticated"}

def catalog():
    return {c["id"]:json.dumps(c,sort_keys=True,ensure_ascii=False) for c in load_cards()}

def fingerprint(docs):
    return hashlib.sha256(json.dumps(docs,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def model_fingerprint(path):
    path=Path(path).resolve()
    if not path.is_dir():
        raise ValueError("provide a local sentence-transformers model directory")
    h=hashlib.sha256()
    for p in sorted(path.rglob("*")):
        if p.is_symlink():
            raise ValueError("model snapshot must not contain symlinks")
        if p.is_file():
            h.update(json.dumps(p.relative_to(path).as_posix()).encode())
            with p.open("rb") as f:
                for b in iter(lambda:f.read(1024*1024),b""):
                    h.update(b)
    return h.hexdigest()

def encoder(path):
    from sentence_transformers import SentenceTransformer
    model=SentenceTransformer(str(Path(path).resolve()),local_files_only=True,trust_remote_code=False)
    return lambda texts:model.encode(texts,normalize_embeddings=True,show_progress_bar=False).tolist()

def build(docs,encode,model_id):
    keys=sorted(docs)
    values=encode([docs[k] for k in keys])
    if len(values)!=len(keys):
        raise ValueError("embedding count mismatch")
    vectors=dict(zip(keys,values))
    if not keys:
        raise ValueError("empty corpus")
    vector_rank(values[0],vectors)
    return {"model":model_id,"catalog_sha256":fingerprint(docs),"documents":vectors}

def query_index(query,index,docs,encode,model_id,limit=5):
    if index["model"]!=model_id or index["catalog_sha256"]!=fingerprint(docs) or set(index["documents"])!=set(docs):
        raise ValueError("stale index or different model; rebuild")
    q=encode([query])
    if len(q)!=1:
        raise ValueError("query embedding count mismatch")
    return retrieve(query,{"model":model_id,"query_text":query,"query":q[0],"documents":index["documents"]},limit)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query",nargs="?")
    p.add_argument("--embeddings",type=Path)
    p.add_argument("--model",type=Path,help="explicit local embedding model directory")
    p.add_argument("--index",type=Path,help="local embedding index snapshot")
    p.add_argument("--limit",type=int,default=5)
    a=p.parse_args()
    if a.model or a.index:
        if not a.model or not a.index or a.embeddings:
            p.error("--model and --index required together, without --embeddings")
        ident=model_fingerprint(a.model)
        enc=encoder(a.model)
        docs=catalog()
        if a.query is None:
            result=build(docs,enc,ident)
            with a.index.open("x",encoding="utf-8") as f:
                json.dump(result,f)
            result={"indexed":len(docs),"model_sha256":ident}
        else:
            result=query_index(a.query,json.loads(a.index.read_text()),docs,enc,ident,a.limit)
    else:
        if a.query is None:
            p.error("query required")
        e=json.loads(a.embeddings.read_text()) if a.embeddings else None
        result=retrieve(a.query,e,a.limit)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
