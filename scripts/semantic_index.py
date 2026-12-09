"""Build and reuse local semantic embeddings; no automatic model download."""
import argparse
import hashlib
import json
from pathlib import Path
try:
    from .research_knowledge import load_cards
    from .hybrid_rag import retrieve, vector_rank
except ImportError:
    from research_knowledge import load_cards
    from hybrid_rag import retrieve, vector_rank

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
    p.add_argument("model",type=Path);p.add_argument("index",type=Path)
    p.add_argument("--query");p.add_argument("--limit",type=int,default=5)
    a=p.parse_args()
    ident=model_fingerprint(a.model)
    enc=encoder(a.model)
    docs=catalog()
    if a.query is None:
        result=build(docs,enc,ident)
        with a.index.open("x",encoding="utf-8") as f:
            json.dump(result,f)
        print(json.dumps({"indexed":len(docs),"model_sha256":ident}))
    else:
        print(json.dumps(query_index(a.query,json.loads(a.index.read_text()),docs,enc,ident,a.limit),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
