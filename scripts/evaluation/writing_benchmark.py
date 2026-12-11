"""Freeze separated writing packages and aggregate independent blind grades."""
import argparse
import json
from pathlib import Path
from statistics import mean, median
from scripts.evaluation.real_paper_eval import freeze, digest, CONDITIONS, schedule_index

DIMENSIONS = ("fidelity", "argument", "section_function", "precision", "economy", "evidence", "readability")

def freeze_pair(writer, reference):
    writer, reference = Path(writer).resolve(), Path(reference).resolve()
    if writer.is_relative_to(reference) or reference.is_relative_to(writer):
        raise ValueError("writer and reference roots must be disjoint")
    w, r = freeze(writer), freeze(reference)
    def group(files, allowed):
        out = {}
        for name, h in files.items():
            parts = Path(name).parts
            if len(parts) != 2 or parts[1] not in allowed:
                raise ValueError("unexpected package file: " + name)
            out.setdefault(parts[0], {})[parts[1]] = h
        if any(set(v) != allowed for v in out.values()):
            raise ValueError("incomplete package")
        return out
    a = group(w, {"task.md", "facts.md"})
    b = group(r, {"reference.md", "rubric.md", "provenance.md"})
    if set(a) != set(b):
        raise ValueError("unmatched writer/reference IDs")
    for root, files in ((writer,w),(reference,r)):
        for name in files:
            if not (root/name).read_text(encoding="utf-8").strip():
                raise ValueError("empty package document")
    if set(w.values()) & set(r.values()):
        raise ValueError("identical writer and reference file")
    return {"writer":a,"reference":b,"scope":"file separation only; curator must verify semantic leakage"}

def paired_summary(deltas):
    """Paper-level descriptive effects, retaining zero scores and ties."""
    n = len(deltas)
    if not n:
        raise ValueError("empty paired comparison")
    wins = sum(d > 0 for d in deltas)
    losses = sum(d < 0 for d in deltas)
    return {"n": n, "mean_delta": mean(deltas), "median_delta": median(deltas),
            "wins": wins, "ties": n - wins - losses, "losses": losses,
            "min_delta": min(deltas), "max_delta": max(deltas)}

def score(schedule, execution, grades, blind):
    ids, papers = schedule_index(schedule)
    runs = {x["blind_id"]:x for x in execution["rows"]}
    if set(runs)!=set(ids) or len(runs)!=len(execution["rows"]):
        raise ValueError("execution coverage mismatch")
    graders = grades["graders"]
    if not isinstance(graders,list) or len(graders)<2 or any(not isinstance(g,str) or not g.strip() for g in graders) or len(set(graders))!=len(graders):
        raise ValueError("at least two distinct grader IDs required")
    blind = Path(blind).resolve()
    success=set()
    for k, row in runs.items():
        if not isinstance(k,str) or Path(k).name!=k or k in (".",".."):
            raise ValueError("invalid blind ID")
        if row["status"]=="AWAITING_GRADING":
            p=blind/(k+".txt")
            if p.is_symlink() or not p.is_file() or digest(p)!=row["sha256"]:
                raise ValueError("changed or missing output: "+k)
            success.add(k)
        elif row["status"]!="FAILED":
            raise ValueError("invalid execution status")
    by={}
    for row in grades["grades"]:
        k,g=row["blind_id"],row["grader"]
        if k not in success or g not in graders or (k,g) in by:
            raise ValueError("unexpected or duplicate grade")
        d=row["dimensions"]
        if set(d)!=set(DIMENSIONS) or any(type(v) is not int or not 0<=v<=2 for v in d.values()) or type(row["fatal"]) is not bool:
            raise ValueError("invalid score")
        if any(not isinstance(row[x],str) or not row[x].strip() for x in ("rationale","locator")):
            raise ValueError("specific rationale and locator required")
        by[k,g]=row
    if set(by)!={(k,g) for k in success for g in graders}:
        raise ValueError("incomplete grading")
    rows={}
    for k,(p,c) in ids.items():
        if k not in success:
            rows[p,c]={"score":0,"fatal":False,"failed":True,"fatal_disagreement":False,"dimensions":dict.fromkeys(DIMENSIONS,0),"grader_score_range":None}
            continue
        gs=[by[k,g] for g in graders]
        fatal=any(x["fatal"] for x in gs)
        d={m:mean(x["dimensions"][m] for x in gs) for m in DIMENSIONS}
        totals=[sum(x["dimensions"].values()) for x in gs]
        rows[p,c]={"score":0 if fatal else sum(d.values()),"fatal":fatal,"failed":False,
                   "fatal_disagreement":fatal and not all(x["fatal"] for x in gs),
                   "dimensions":d,"grader_score_range":max(totals)-min(totals)}
    per=[{"paper":p,"conditions":{c:rows[p,c] for c in CONDITIONS},
          "skill_minus_base":rows[p,"skill"]["score"]-rows[p,"base"]["score"],
          "skill_minus_alternative":rows[p,"skill"]["score"]-rows[p,"alternative"]["score"]} for p in papers]
    return {"papers":per,"paired": {c: paired_summary([row["skill_minus_"+c] for row in per])
                                    for c in ("base", "alternative")}, "summary":{c:{"mean_score":mean(rows[p,c]["score"] for p in papers),
            "failed":sum(rows[p,c]["failed"] for p in papers),"fatal":sum(rows[p,c]["fatal"] for p in papers),
            "fatal_disagreements":sum(rows[p,c]["fatal_disagreement"] for p in papers)} for c in CONDITIONS},
            "scope":"descriptive matched paper scores out of 14; grader identity and independence not certified"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    f=sub.add_parser("freeze")
    for n in ("writer","reference"): f.add_argument(n,type=Path)
    s=sub.add_parser("score")
    for n in ("schedule","execution","grades","blind"): s.add_argument(n,type=Path)
    a=p.parse_args()
    try:
        if a.action=="freeze": result=freeze_pair(a.writer,a.reference)
        else: result=score(*(json.loads(x.read_text(encoding="utf-8")) for x in (a.schedule,a.execution,a.grades)),a.blind)
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as e:
        print(json.dumps({"status":"BLOCKED","error":str(e)})); return 1
    print(json.dumps(result,indent=2)); return 0

if __name__=="__main__":
    raise SystemExit(main())
