"""Evaluate public retrieval development cases; no hidden-test claims."""
import argparse
import json
import math
try:
    from .hybrid_rag import retrieve
    from .research_knowledge import search,ROOT,load_cards
except ImportError:
    from hybrid_rag import retrieve
    from research_knowledge import search,ROOT,load_cards

def metrics(ranked,relevant,k):
    if type(k) is not int or k<1 or not relevant or len(ranked)!=len(set(ranked)):
        raise ValueError("invalid ranking or relevance")
    top=ranked[:k]
    recall=len(set(top)&set(relevant))/len(relevant)
    rr=next((1/i for i,x in enumerate(top,1) if x in relevant),0.0)
    dcg=sum((2**relevant.get(x,0)-1)/math.log2(i+1) for i,x in enumerate(top,1))
    ideal=sum((2**v-1)/math.log2(i+1) for i,v in enumerate(sorted(relevant.values(),reverse=True)[:k],1))
    return {"recall":recall,"mrr":rr,"ndcg":dcg/ideal if ideal else 0.0}

def evaluate(k=5):
    if not 1<=k<=12:raise ValueError("k 1..12")
    cases=json.loads((ROOT/"evals/retrieval_cases.json").read_text())
    ids={c["id"] for c in load_cards()}
    rows=[]
    for case in cases:
        rel=case["relevant"]
        if not set(rel)<=ids or any(type(v) is not int or not 1<=v<=3 for v in rel.values()):
            raise ValueError("invalid relevance")
        for mode,fn in (("phrase",search),("bm25",retrieve)):
            ranked=[x["id"] for x in fn(case["query"],limit=k)["results"]]
            rows.append({"case":case["id"],"mode":mode,"ranked":ranked,**metrics(ranked,rel,k)})
    summary={m:{x:sum(r[x] for r in rows if r["mode"]==m)/len(cases) for x in ("recall","mrr","ndcg")} for m in ("phrase","bm25")}
    return {"k":k,"cases":len(cases),"summary":summary,"rows":rows,"scope":"authored public development cases; not held-out or semantic model evaluation"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--k",type=int,default=5)
    print(json.dumps(evaluate(p.parse_args().k),indent=2))
