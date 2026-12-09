"""Grade public synthetic file-level revision exercises; no candidate code execution."""
import argparse
import csv
import json
import re
from decimal import Decimal
from pathlib import Path
try:
    from .latex_check import check
except ImportError:
    from latex_check import check

ROOT=Path(__file__).resolve().parents[1]/"evals/paper_tasks"
TASKS=("numbers","references")

def safe_read(root,name):
    p=(root/name).resolve()
    if not p.is_relative_to(root) or not p.is_file() or (root/name).is_symlink():
        raise ValueError("missing or unsafe file: "+name)
    return p.read_bytes()

def grade(task,candidate):
    candidate=candidate.resolve()
    if task not in TASKS:
        raise ValueError("unknown task")
    source=ROOT/task/"input"
    checks={}
    try:
        text=safe_read(candidate,"main.tex").decode("utf-8")
        preflight=check(candidate/"main.tex")
        checks["static_preflight"]=preflight["pass"]
        if task=="numbers":
            checks["frozen_data"]=safe_read(candidate,"results.csv")==safe_read(source,"results.csv")
            with (source/"results.csv").open(newline="",encoding="utf-8") as stream:
                data={r["method"]:Decimal(r["accuracy"]) for r in csv.DictReader(stream)}
            expected=100*(data["new"]-data["baseline"])
            for tag in ("abstract","results"):
                lines=[line for line in text.splitlines() if "% AUDIT:"+tag in line]
                matches=re.findall(r"(?<![\w.])([+-]?\d+(?:\.\d+)?)\s+percentage points",lines[0]) if len(lines)==1 else []
                checks[tag]=len(matches)==1 and Decimal(matches[0])==expected
        else:
            checks["frozen_bibliography"]=safe_read(candidate,"refs.bib")==safe_read(source,"refs.bib")
            checks["frozen_method"]=safe_read(candidate,"method.tex")==safe_read(source,"method.tex")
            checks["correct_reference"]=r"\ref{eq:loss}" in text
            checks["correct_citation"]=r"\cite{example2020}" in text
    except (OSError,ValueError,UnicodeError) as exc:
        return {"task":task,"pass":False,"checks":checks,"error":str(exc)}
    return {"task":task,"pass":all(checks.values()),"checks":checks,
            "scope":"fixture-specific checks, not semantic grading or TeX compilation"}

def verify():
    return all(grade(t,ROOT/t/"reference")["pass"] and not grade(t,ROOT/t/"input")["pass"] for t in TASKS)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    sub.add_parser("verify")
    g=sub.add_parser("grade")
    g.add_argument("task",choices=TASKS); g.add_argument("candidate",type=Path)
    a=p.parse_args()
    if a.action=="verify":
        rows=[{"task":t,"reference":grade(t,ROOT/t/"reference"),"unrevised":grade(t,ROOT/t/"input")} for t in TASKS]
        print(json.dumps(rows,indent=2))
        return 0 if verify() else 1
    result=grade(a.task,a.candidate)
    print(json.dumps(result,indent=2))
    return 0 if result["pass"] else 1
if __name__=="__main__":
    raise SystemExit(main())
