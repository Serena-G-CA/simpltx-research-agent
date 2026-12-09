"""Build explicit scientific reasoning obligations, not automatic proof or novelty certification."""
import argparse
import json
try:
    from .knowledge_graph import investigate
    from .research_gap import propose
except ImportError:
    from knowledge_graph import investigate
    from research_gap import propose

def obligations(question):
    p=investigate(question,budget=20000)
    cards=p["direct"]+p["related"]
    return {"question":question,"steps":[{"method":c["id"],"claim":c["claim"],"assumptions":c["assumptions"],"counterexample_prompt":c["pitfall"],"verification":c["check"],"source":c["source"]["url"],"status":"unresolved"} for c in cards],
        "candidate_gaps":propose(question)["hypotheses"],"novelty_status":"not established"}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("question");a=p.parse_args()
    print(json.dumps(obligations(a.question),ensure_ascii=False,indent=2))
