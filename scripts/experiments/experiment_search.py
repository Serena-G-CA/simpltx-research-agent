"""Bounded parameter search using a frozen, trusted evaluator and validation-only metric."""
import json
import hashlib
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

def run(config,inputs,out,runner=None,resume=False):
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
    identity=hashlib.sha256(json.dumps([config,str(inputs),frozen,eh,digest(Path(__file__))],sort_keys=True).encode()).hexdigest()
    rng=random.Random(config.get("seed",17))
    def save():
        write_state(out/"ledger.json",state)
    if resume:
        state=json.loads((out/"ledger.json").read_text())
        if state.get("identity")!=identity or state["status"]=="INTEGRITY_FAILURE":
            raise ValueError("validation checkpoint identity changed")
        rows=state["trials"]
        if len(rows)>n or not isinstance(state["deadline"],(int,float)) or not math.isfinite(state["deadline"]):
            raise ValueError("invalid validation checkpoint")
        best=None;seen=set()
        for i,row in enumerate(rows):
            if row["trial"]!=i or row["status"] not in ("KEEP","DISCARD","CRASH","RUNNING"):
                raise ValueError("invalid checkpoint trial")
            work=out/("trial-%03d"%i)
            request=work/"request.json"
            expected={"parameters":row["parameters"],"inputs":str(inputs),"split":"validation","seed":config.get("seed",17)}
            if work.is_symlink() or request.is_symlink() or digest(request)!=row["request_sha256"] or json.loads(request.read_text())!=expected:
                raise ValueError("validation request changed")
            if i==0:
                proposed=dict(baseline)
            else:
                choices=unseen_neighbors(best["parameters"] if best else baseline,space,seen)
                if not choices:raise ValueError("invalid checkpoint trajectory")
                proposed=rng.choice(choices)
            key=json.dumps(proposed,sort_keys=True)
            if key!=json.dumps(row["parameters"],sort_keys=True) or key in seen:
                raise ValueError("invalid checkpoint proposal")
            seen.add(key)
            if row["status"] in ("KEEP","DISCARD"):
                metric=work/"metrics.json"
                if metric.is_symlink() or digest(metric)!=row["metrics_sha256"]:
                    raise ValueError("validation metrics changed")
                observed=json.loads(metric.read_text())
                value=observed[config["metric"]]
                if observed["split"]!="validation" or type(value) not in (int,float) or not math.isfinite(value) or value!=row["value"]:
                    raise ValueError("invalid checkpoint metric")
                keep=best is None or (value<best["value"] if config["direction"]=="min" else value>best["value"])
                if keep!=(row["status"]=="KEEP"):
                    raise ValueError("invalid checkpoint selection")
                if keep:best={k:v for k,v in row.items() if k!="seconds"}
            elif row["status"]=="RUNNING":
                if i!=len(rows)-1:raise ValueError("nonterminal interrupted trial")
                row.update(status="CRASH",error="Interrupted")
        if (best or None)!=state["best"]:
            raise ValueError("checkpoint incumbent changed")
        if state["status"] in ("COMPLETE","NO_VALID_RESULT"):
            return state
        state["status"]="RUNNING"
        save()
    else:
        out.mkdir(parents=True,exist_ok=False,mode=0o700)
        rows=[];seen=set();best=None
        state={"identity":identity,"deadline":time.time()+budget,"status":"RUNNING","split":"validation","direction":config["direction"],"metric":config["metric"],"evaluator_sha256":eh,"input_hashes":frozen,"trials":rows,"best":None,"scope":"validation search; not confirmatory evidence"}
        save()
    deadline=time.monotonic()+max(0,state["deadline"]-time.time())
    for i in range(len(rows),n):
        remaining=deadline-time.monotonic()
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
        row={"trial":i,"parameters":candidate,"status":"RUNNING","request_sha256":digest(work/"request.json")}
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
            row.update(status="CRASH",error=type(e).__name__)
        row["seconds"]=time.monotonic()-t
        if freeze(inputs)!=frozen or digest(evaluator)!=eh:
            state["status"]="INTEGRITY_FAILURE";save();return state
        save()
    state.setdefault("stop_reason","trial_budget")
    state["status"]="COMPLETE" if best else "NO_VALID_RESULT";save();return state
