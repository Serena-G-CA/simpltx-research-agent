"""BM25 and optional local embedding-vector reciprocal-rank fusion."""
import argparse
import collections
import json
import math
import re
from pathlib import Path
try:
    from .research_knowledge import load_cards, ROOT
except ImportError:
    from research_knowledge import load_cards, ROOT

def tokens(s):
    return re.findall(r"[a-z0-9]+|[\u3400-\u9fff]",s.casefold())

def bm25(query,docs):
    counts={k:collections.Counter(tokens(v)) for k,v in docs.items()}
    avg=sum(map(lambda c:sum(c.values()),counts.values()))/max(1,len(counts))
    terms=sorted(set(tokens(query)))
    out={}
    for t in terms:
        df=sum(t in c for c in counts.values())
        idf=math.log(1+(len(counts)-df+.5)/(df+.5))
        for k,c in counts.items():
            f=c[t]
            if f:
                out[k]=out.get(k,0)+idf*f*2.2/(f+1.2*(.25+.75*sum(c.values())/max(avg,1)))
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

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query");p.add_argument("--embeddings",type=Path);p.add_argument("--limit",type=int,default=5)
    a=p.parse_args()
    e=json.loads(a.embeddings.read_text()) if a.embeddings else None
    print(json.dumps(retrieve(a.query,e,a.limit),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
