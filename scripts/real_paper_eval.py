"""Freeze private paper packages and aggregate blinded, independently assigned scores."""
import argparse
import hashlib
import json
import random
from pathlib import Path

DIMENSIONS=("claims","math_experiment","evidence","revision","prose")
CONDITIONS=("base","skill","alternative")

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def freeze(root):
    root=Path(root).resolve()
    if not root.is_dir():
        raise ValueError("package must be a directory")
    files={}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("symlink in package")
        if p.is_file():
            files[p.relative_to(root).as_posix()]=digest(p)
    if not files:
        raise ValueError("empty package")
    return files

def plan(papers,seed=17):
    if not papers or len(set(papers))!=len(papers) or any(not isinstance(x,str) or not x.strip() for x in papers):
        raise ValueError("unique paper IDs required")
    jobs=[(p,c) for p in sorted(papers) for c in CONDITIONS]
    random.Random(seed).shuffle(jobs)
    return [{"blind_id":"case-%04d"%i,"paper":p,"condition":c} for i,(p,c) in enumerate(jobs,1)]

def score(schedule,grades):
    keys={x["blind_id"] for x in schedule}
    pairs={(x["paper"],x["condition"]) for x in schedule}
    papers=sorted({x["paper"] for x in schedule})
    if not papers or len(keys)!=len(schedule) or pairs!={(p,c) for p in papers for c in CONDITIONS} or len(pairs)!=len(schedule):
        raise ValueError("invalid or incomplete schedule")
    by={}
    for row in grades:
        k=row["blind_id"]
        if k not in keys or k in by:
            raise ValueError("unknown or duplicate grade")
        if row["status"] not in ("scored","failed") or type(row["fatal"]) is not bool:
            raise ValueError("invalid status or fatal flag")
        if row["status"]=="scored":
            d=row["dimensions"]
            if set(d)!=set(DIMENSIONS) or any(type(v) is not int or not 0<=v<=2 for v in d.values()):
                raise ValueError("invalid dimensions")
            if not row["rationale"].strip():
                raise ValueError("rationale required")
            value=sum(d.values()) if not row["fatal"] else 0
        else:
            value=0
        by[k]=(value,row["fatal"],row["status"]=="failed")
    if set(by)!=keys:
        raise ValueError("missing grades; explicitly mark failed attempts")
    mapped={(x["paper"],x["condition"]):by[x["blind_id"]] for x in schedule}
    result=[]
    for p in papers:
        s={c:mapped[p,c][0] for c in CONDITIONS}
        result.append({"paper":p,"scores":s,"skill_minus_base":s["skill"]-s["base"],"skill_minus_alternative":s["skill"]-s["alternative"]})
    summary={c:{"mean_score":sum(mapped[p,c][0] for p in papers)/len(papers),
                "fatal":sum(mapped[p,c][1] for p in papers),"failed":sum(mapped[p,c][2] for p in papers)} for c in CONDITIONS}
    return {"papers":result,"summary":summary,"scope":"descriptive paired scores; no inference of model superiority"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    f=sub.add_parser("freeze");f.add_argument("package",type=Path)
    j=sub.add_parser("plan");j.add_argument("papers",nargs="+");j.add_argument("--seed",type=int,default=17)
    s=sub.add_parser("score");s.add_argument("schedule",type=Path);s.add_argument("grades",type=Path)
    a=p.parse_args()
    result=freeze(a.package) if a.action=="freeze" else plan(a.papers,a.seed) if a.action=="plan" else score(json.loads(a.schedule.read_text()),json.loads(a.grades.read_text()))
    print(json.dumps(result,indent=2))
if __name__=="__main__":
    main()
