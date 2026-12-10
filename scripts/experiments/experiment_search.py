"""Bounded parameter search using a frozen, trusted evaluator and validation-only metric."""
import json
import math
import random
import time
import subprocess
from pathlib import Path
from scripts.evaluation.real_paper_eval import freeze
from scripts.core.project import write_state

from scripts.core.audit import sha256 as digest

def unseen_neighbors(center,space,seen):
    choices={}
    for k in sorted(space):
        for value in space[k]:
            trial=dict(center, **{k:value})
            key=json.dumps(trial,sort_keys=True)
            if key not in seen:
                choices[key]=trial
    return list(choices.values())

def run(config,inputs,out,runner=None):
    inputs=Path(inputs).resolve();out=Path(out).resolve()
    if out==inputs or out.is_relative_to(inputs) or inputs.is_relative_to(out):
        raise ValueError("disjoint input/output directories required")
    argv=config["argv"]
    if not isinstance(argv,list) or not argv or any(not isinstance(x,str) or not x for x in argv):
        raise ValueError("trusted evaluator argv required")
    space=config["space"];baseline=config["baseline"]
    if not isinstance(space,dict) or not space or set(space)!=set(baseline):
        raise ValueError("baseline must cover parameter space")
    for k,vs in space.items():
        if not isinstance(vs,list) or not vs or any(type(v) not in (str,int,float,bool) or (type(v)==float and not math.isfinite(v)) for v in vs) or baseline[k] not in vs:
            raise ValueError("finite scalar search space required")
    n=config["trials"];timeout=config["timeout"];budget=config["wall_seconds"]
    if any(type(x) is not int or x<1 for x in (n,timeout,budget)) or n>100 or timeout>3600 or budget>86400:
        raise ValueError("bounded trials, timeout and total wall budget required")
    if config["direction"] not in ("min","max") or config["split"]!="validation":
        raise ValueError("selection requires validation split and direction")
    frozen=freeze(inputs)
    evaluator=Path(config["evaluator_file"]).resolve()
    if not evaluator.is_file() or str(evaluator) not in argv:
        raise ValueError("evaluator file must be an explicit argv element")
    eh=digest(evaluator)
    out.mkdir(parents=True,exist_ok=False,mode=0o700)
    rng=random.Random(config.get("seed",17))
    rows=[];seen=set();best=None
    started=time.monotonic()
    state={"status":"RUNNING","split":"validation","direction":config["direction"],"metric":config["metric"],"evaluator_sha256":eh,"input_hashes":frozen,"trials":rows,"best":None,"scope":"validation search; not confirmatory evidence"}
    def save():
        write_state(out/"ledger.json",state)
    save()
    for i in range(n):
        remaining=budget-(time.monotonic()-started)
        if remaining<timeout:
            state["stop_reason"]="wall_budget"
            break
        if freeze(inputs)!=frozen or digest(evaluator)!=eh:
            state["status"]="INTEGRITY_FAILURE";save();return state
        if i==0:
            candidate=dict(baseline)
        else:
            choices=unseen_neighbors(best["parameters"] if best else baseline,space,seen)
            if not choices:
                state["stop_reason"]="local_neighborhood_exhausted"
                break
            candidate=rng.choice(choices)
        seen.add(json.dumps(candidate,sort_keys=True))
        work=out/("trial-%03d"%i);work.mkdir()
        request={"parameters":candidate,"inputs":str(inputs),"split":"validation","seed":config.get("seed",17)}
        (work/"request.json").write_text(json.dumps(request,indent=2))
        row={"trial":i,"parameters":candidate,"status":"CRASH"}
        rows.append(row);save()
        t=time.monotonic()
        try:
            if runner is None:
                with (work/"stdout.log").open("w") as stdout,(work/"stderr.log").open("w") as stderr:
                    p=subprocess.run(argv,cwd=work,input=json.dumps(request),text=True,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
                rc=p.returncode
            else:
                rc=runner(argv,work,request,timeout)
            if rc!=0:raise ValueError("nonzero evaluator exit")
            metric_file=work/"metrics.json"
            if metric_file.is_symlink() or not metric_file.is_file() or metric_file.stat().st_size>1000000:
                raise ValueError("missing or oversized metrics")
            m=json.loads(metric_file.read_text())
            value=m[config["metric"]]
            if m["split"]!="validation" or type(value) not in (int,float) or not math.isfinite(value):
                raise ValueError("invalid metric")
            row.update(value=value,metrics_sha256=digest(metric_file))
            if best is None or (value<best["value"] if config["direction"]=="min" else value>best["value"]):
                row["status"]="KEEP";best=dict(row);state["best"]=best
            else:row["status"]="DISCARD"
        except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as e:
            row["error"]=type(e).__name__
        row["seconds"]=time.monotonic()-t
        if freeze(inputs)!=frozen or digest(evaluator)!=eh:
            state["status"]="INTEGRITY_FAILURE";save();return state
        save()
    state.setdefault("stop_reason","trial_budget")
    state["status"]="COMPLETE" if best else "NO_VALID_RESULT";save();return state
