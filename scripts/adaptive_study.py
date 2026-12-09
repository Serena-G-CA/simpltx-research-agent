"""Bounded adaptive experiment selection with frozen independent confirmation.

The trusted evaluator returns paired observations, not model-generated claims.
The holdout is called once after selection. This is not a security sandbox.
"""
import argparse
import json
import math
import hashlib
import subprocess
import sys
from pathlib import Path
try:
    from .paired_inference import paired
    from .project import write_state
except ImportError:
    from paired_inference import paired
    from project import write_state

def run(config,out,evaluate):
    values=config["candidates"]
    if not isinstance(values,list) or not 2<=len(values)<=50 or any(type(x) not in (int,float) or not math.isfinite(x) for x in values) or len(set(values))!=len(values):
        raise ValueError("2..50 unique finite candidates required")
    trials=config["trials"]
    if type(trials) is not int or not 2<=trials<=len(values): raise ValueError("invalid trial budget")
    direction=config["direction"]
    if direction not in ("min","max"): raise ValueError("invalid direction")
    margin=config.get("margin",0)
    if type(margin) not in (int,float) or not math.isfinite(margin) or margin<0: raise ValueError("invalid margin")
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    state={"status":"RUNNING","config":config,"trials":[],"confirmation":None}
    def save(): write_state(out/"study.json",state)
    save()
    baseline=values[0];best=None;remaining=list(values[1:])
    def observed(split,candidate):
        rows=evaluate(split,baseline,candidate)
        result=paired(rows,direction,margin)
        return rows,result
    for i in range(trials):
        if i==0: x=baseline
        elif best is None: x=remaining.pop(0)
        else:
            # Prefer a neighbor of the best observed validation candidate.
            x=min(remaining,key=lambda z:(abs(z-best[0]),z));remaining.remove(x)
        row={"candidate":x,"status":"FAILED"};state["trials"].append(row);save()
        try:
            rows,result=observed("validation",x)
            if x==baseline and any(a["baseline"]!=a["candidate"] for a in rows):
                raise ValueError("baseline self comparison must agree")
            gain=float(__import__("fractions").Fraction(result["median_gain"]))
            row.update(status="OBSERVED",rows=rows,analysis=result)
            if best is None or gain>best[1]: best=(x,gain)
        except (ValueError,KeyError,TypeError,OSError,RuntimeError,subprocess.SubprocessError) as exc:
            row["error"]=type(exc).__name__
        save()
        if i==0 and best is None:
            state["status"]="BASELINE_FAILED";save();return state
    state["selected"]=best[0]
    if best[0]==baseline or best[1]<=margin:
        state["status"]="NO_VALIDATION_GAIN";save();return state
    state["status"]="FROZEN_FOR_CONFIRMATION";save()
    try:
        rows,result=observed("confirmation",best[0])
        seen={a["unit"] for t in state["trials"] for a in t.get("rows",[])}
        if seen.intersection(a["unit"] for a in rows): raise ValueError("overlapping validation and confirmation units")
        state["confirmation"]={"rows":rows,"analysis":result}
        state["status"]="CONFIRMATION_OBSERVED"
    except (ValueError,KeyError,TypeError,OSError,RuntimeError,subprocess.SubprocessError) as exc:
        state["status"]="CONFIRMATION_FAILED";state["error"]=type(exc).__name__
    save();return state

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path);p.add_argument("output",type=Path);p.add_argument("--allow-execution",action="store_true")
    a=p.parse_args()
    if not a.allow_execution: p.error("explicit trusted evaluator authorization required")
    c=json.loads(a.config.read_text());argv=c["argv"]
    if not isinstance(argv,list) or not argv or any(not isinstance(x,str) or not x for x in argv): p.error("trusted argv required")
    timeout=c.get("timeout",30)
    if type(timeout) is not int or not 1<=timeout<=300: p.error("invalid timeout")
    evaluator=Path(c["evaluator_file"]).resolve()
    if str(evaluator) not in argv or not evaluator.is_file(): p.error("explicit evaluator file required")
    digest=hashlib.sha256(evaluator.read_bytes()).hexdigest()
    def evaluate(split,baseline,candidate):
        if hashlib.sha256(evaluator.read_bytes()).hexdigest()!=digest: raise ValueError("evaluator changed")
        p=subprocess.run(argv,input=json.dumps({"split":split,"baseline":baseline,"candidate":candidate}),text=True,capture_output=True,timeout=timeout)
        if p.returncode or len(p.stdout)>1000000: raise ValueError("invalid evaluator response")
        if hashlib.sha256(evaluator.read_bytes()).hexdigest()!=digest: raise ValueError("evaluator changed")
        return json.loads(p.stdout)
    print(json.dumps(run(c,a.output,evaluate),indent=2))
if __name__=="__main__": main()
