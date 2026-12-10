"""Finite rational linear hypotheses and validation-only adaptive decisions.

No eval, generated code execution, or claim of proof over an infinite domain.
"""
import argparse
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

def rational(x):
    if type(x) not in (str,int) or len(str(x))>100:
        raise ValueError("bounded exact rational required")
    return Fraction(x)

def falsify(hypothesis, max_points=10000):
    domains=hypothesis["domains"]
    if not isinstance(domains,dict) or not 1<=len(domains)<=8 or any(not isinstance(k,str) or not k.isidentifier() for k in domains):
        raise ValueError("one to eight named variables required")
    if type(max_points) is not int or not 1<=max_points<=100000:
        raise ValueError("bounded search required")
    names=sorted(domains)
    if any(not isinstance(domains[k],list) or not domains[k] or len(domains[k])>1000 for k in names):
        raise ValueError("explicit finite domains required")
    values=[list(dict.fromkeys(map(rational,domains[k]))) for k in names]
    def parse(rule):
        if rule["op"] not in ("<=","<","==",">=",">"):
            raise ValueError("invalid relation")
        if not set(rule["coefficients"])<=set(names):
            raise ValueError("unknown variable")
        return ([rational(rule["coefficients"].get(k,0)) for k in names],rule["op"],rational(rule["rhs"]))
    def holds(rule,point):
        weights,op,rhs=rule
        lhs=sum(w*x for w,x in zip(weights,point))
        return {"<=":lhs<=rhs,"<":lhs<rhs,"==":lhs==rhs,">=":lhs>=rhs,">":lhs>rhs}[op]
    assumptions=list(map(parse,hypothesis.get("assumptions",[])))
    claim=parse(hypothesis["claim"])
    visited=eligible=0
    for point in itertools.islice(itertools.product(*values),max_points):
        visited+=1
        if not all(holds(a,point) for a in assumptions):
            continue
        eligible+=1
        if not holds(claim,point):
            return {"status":"COUNTEREXAMPLE","point":dict(zip(names,map(str,point))),"visited":visited,"eligible":eligible}
    total=math.prod(map(len,values))
    status="NO_ELIGIBLE_POINT" if not eligible and visited==total else "FINITE_GRID_ONLY" if visited==total else "BUDGET_EXHAUSTED"
    return {"status":status,"visited":visited,"eligible":eligible,"total":total,"scope":"finite enumeration; not a general proof"}

def decide(ledger, direction, min_gain, max_trials):
    """Recommend a next action without using held-out outcomes or changing protocol."""
    if ledger.get("split")!="validation" or direction not in ("min","max"):
        raise ValueError("validation only")
    if type(max_trials) is not int or max_trials<1 or type(min_gain) not in (int,float) or not math.isfinite(min_gain) or min_gain<0:
        raise ValueError("invalid decision thresholds")
    rows=ledger["trials"]
    if not isinstance(rows,list) or any(r.get("status") not in ("KEEP","DISCARD","CRASH") for r in rows):
        raise ValueError("invalid trial ledger")
    good=[r for r in rows if r["status"]!="CRASH"]
    if any(type(r.get("value")) not in (int,float) or not math.isfinite(r["value"]) for r in good):
        raise ValueError("nonfinite observed metric")
    gain=None
    if rows and rows[0]["status"]!="CRASH" and good:
        baseline=rows[0]["value"]
        gain=(baseline-min(r["value"] for r in good)) if direction=="min" else (max(r["value"] for r in good)-baseline)
    if not rows:
        action="RUN_BASELINE"
    elif rows[0]["status"]=="CRASH":
        action="STOP_NO_VALID_BASELINE" if len(rows)>=max_trials else "REPAIR_BASELINE"
    elif gain is not None and gain>0 and gain>=min_gain and len(good)>1 and len(rows)<=max_trials:
        action="FREEZE_FOR_INDEPENDENT_CONFIRMATION"
    elif len(rows)>=max_trials:
        action="STOP_NO_DECISIVE_GAIN"
    elif rows[-1]["status"]=="CRASH":
        action="DIAGNOSE_FAILURE"
    else:
        action="CONTINUE_VALIDATION"
    return {"action":action,"gain":gain,"attempts":len(rows),"remaining":max(0,max_trials-len(rows)),"scope":"validation decision only; independent confirmation required"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("hypothesis",type=Path);p.add_argument("--max-points",type=int,default=10000)
    a=p.parse_args();print(json.dumps(falsify(json.loads(a.hypothesis.read_text()),a.max_points),indent=2))
if __name__=="__main__":
    main()
