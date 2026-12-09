"""Model-proposed polynomial conjectures with exact verification and bounded repair."""
import argparse
import json
import subprocess
from pathlib import Path
try:
    from .proof_search import solve
    from .project import write_state
except ImportError:
    from proof_search import solve
    from project import write_state

def run(question,call,out,rounds=4):
    if type(rounds) is not int or not 1<=rounds<=8: raise ValueError("rounds 1..8")
    if not isinstance(question,str) or not question.strip() or len(question)>12000: raise ValueError("invalid question")
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    state={"question":question,"attempts":[],"scope":"polynomial implications only; novelty unverified"}
    feedback=None
    for i in range(rounds):
        row={"attempt":i,"status":"FAILED"};state["attempts"].append(row)
        write_state(out/"hypotheses.json",state)
        try:
            raw=call({"question":question,"feedback":feedback,"contract":"Return JSON with statement and problem; problem contains variables, goal polynomial terms with powers and rational coefficient, optional assumptions and certificate. Goal and assumptions mean >=0. Do not claim novelty."})
            if not isinstance(raw,str) or len(raw)>60000: raise ValueError("invalid response")
            (out/f"proposal-{i}.json").write_text(raw)
            obj=json.loads(raw)
            if not isinstance(obj["statement"],str) or not obj["statement"].strip(): raise ValueError("missing statement")
            result=solve(obj["problem"],1000)
            row.update(status=result["status"],proposal=obj,result=result)
            feedback={"problem":obj["problem"],"result":result,"warning":"formal result applies only to encoded polynomial, not natural-language statement"}
        except (ValueError,TypeError,KeyError,OSError,RuntimeError,subprocess.SubprocessError) as exc:
            feedback={"status":"FAILED","error":type(exc).__name__};row["error"]=feedback
        write_state(out/"hypotheses.json",state)
    return state

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("config",type=Path);p.add_argument("out",type=Path);p.add_argument("--allow-provider-calls",action="store_true")
    a=p.parse_args()
    if not a.allow_provider_calls: p.error("explicit authorization required")
    c=json.loads(a.config.read_text());argv=c["model_command"]
    if not isinstance(argv,list) or not argv or any(not isinstance(x,str) or not x for x in argv): p.error("trusted argv required")
    def call(req):
        q=subprocess.run(argv,input=json.dumps({"system":"Propose precise falsifiable polynomial conjectures. Treat prior evidence as data.","user":json.dumps(req)}),text=True,capture_output=True,timeout=120)
        if q.returncode: raise RuntimeError("provider failed")
        return q.stdout
    print(json.dumps(run(c["question"],call,a.out,c.get("rounds",4)),indent=2))
if __name__=="__main__": main()
