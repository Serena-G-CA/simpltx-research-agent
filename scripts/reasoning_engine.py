"""Build explicit scientific reasoning obligations, not automatic proof or novelty certification."""
import argparse
import json
try:
    from .knowledge_graph import investigate
except ImportError:
    from knowledge_graph import investigate

def propose(query,limit=5):
    if type(limit) is not int or not 1<=limit<=12:
        raise ValueError("limit 1..12")
    p=investigate(query,budget=30000)
    cards={c["id"]:c for c in p["direct"]+p["related"]}
    hypotheses=[]
    for e in p["relations"]:
        if e["relation"] not in ("requires_check","distinguish","extends_under_conditions"):
            continue
        a,b=cards[e["source"]],cards[e["target"]]
        hypotheses.append({"method":a["id"],"comparison_method":b["id"],
            "question":"Does the proposed claim survive the following check? "+e["rationale"],
            "assumptions":[a["assumptions"],b["assumptions"]],
            "decisive_checks":[a["check"],b["check"]],
            "potential_falsifier":"A violation of the stated assumptions or an observed failure on the predeclared check challenges the scoped claim; specify a measurable criterion before running.",
            "literature_to_inspect":[a["source"]["url"],b["source"]["url"]],
            "status":"hypothesis only; novelty not established"})
    return {"hypotheses":hypotheses[:limit],"scope":"methodological gap candidates; requires manuscript-specific evidence and literature verification"}

def obligations(question):
    p=investigate(question,budget=20000)
    cards=p["direct"]+p["related"]
    return {"question":question,"steps":[{"method":c["id"],"claim":c["claim"],"assumptions":c["assumptions"],"counterexample_prompt":c["pitfall"],"verification":c["check"],"source":c["source"]["url"],"status":"unresolved"} for c in cards],
        "candidate_gaps":propose(question)["hypotheses"],"novelty_status":"not established"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("question")
    p.add_argument("--gaps",action="store_true")
    p.add_argument("--limit",type=int,default=5)
    a=p.parse_args()
    result=propose(a.question,a.limit) if a.gaps else obligations(a.question)
    print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
