"""Check issue continuity and explicit resolution evidence across paper versions."""
import argparse
import json
import re
from pathlib import Path
try:
    from .context_pack import excerpt
except ImportError:
    from context_pack import excerpt

STATUSES={"OPEN","BLOCKED","RESOLVED"}
SEVERITIES={"BLOCKER","MAJOR","MINOR"}

def nonempty(x):
    return isinstance(x,str) and bool(x.strip())

def index(doc):
    if not isinstance(doc,dict) or not nonempty(doc.get("version")):
        raise ValueError("version required")
    rows=doc.get("issues")
    if not isinstance(rows,list) or len(rows)>1000:
        raise ValueError("issue array required, max 1000")
    result={}
    for row in rows:
        if not isinstance(row,dict):
            raise ValueError("invalid issue")
        key=row.get("id")
        if not isinstance(key,str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}",key) or key in result:
            raise ValueError("invalid or duplicate issue ID")
        if row.get("severity") not in SEVERITIES or row.get("status") not in STATUSES or not nonempty(row.get("finding")):
            raise ValueError("invalid issue metadata: "+key)
        if not nonempty(row.get("disposition")) or not isinstance(row.get("evidence"),list) or len(row["evidence"])>20:
            raise ValueError("disposition and evidence array required: "+key)
        seen=set()
        for item in row["evidence"]:
            if not isinstance(item,dict) or not nonempty(item.get("path")) or not isinstance(item.get("sha256"),str) or not re.fullmatch(r"[0-9a-f]{64}",item["sha256"]) or not nonempty(item.get("quote")):
                raise ValueError("invalid evidence: "+key)
            a,b=item.get("start"),item.get("end")
            if type(a) is not int or type(b) is not int or not 1<=a<=b:
                raise ValueError("invalid evidence locator: "+key)
            ident=(item["path"],a,b)
            if ident in seen:
                raise ValueError("duplicate evidence locator: "+key)
            seen.add(ident)
        if row["status"]=="RESOLVED" and not row["evidence"]:
            raise ValueError("resolved issue requires evidence: "+key)
        result[key]=row
    return result

def check(root,previous,current):
    old,new=index(previous),index(current)
    if previous["version"]==current["version"]:
        raise ValueError("revision versions must differ")
    root=root.resolve(strict=True)
    errors=[]; closed=[]; reopened=[]
    for key in sorted(old.keys()-new.keys()):
        errors.append(key+": prior issue omitted")
    for key,row in new.items():
        prev=old.get(key)
        if prev and prev["finding"]!=row["finding"]:
            errors.append(key+": finding changed; preserve original ID/finding and record disposition")
        if prev and prev["severity"]!=row["severity"] and not nonempty(row.get("severity_rationale")):
            errors.append(key+": severity change needs rationale")
        if row["status"]=="RESOLVED":
            for ev in row["evidence"]:
                try:
                    actual=excerpt(root,ev)
                    if actual["sha256"]!=ev["sha256"] or ev["quote"] not in actual["text"]:
                        raise ValueError("stale hash or missing quote")
                except (OSError,ValueError,KeyError,TypeError) as exc:
                    errors.append(key+": "+str(exc))
            if prev and prev["status"]!="RESOLVED":
                before={(x["path"],x["sha256"]) for x in prev["evidence"]}
                after={(x["path"],x["sha256"]) for x in row["evidence"]}
                if not after-before:
                    errors.append(key+": no new or changed evidence for closure")
                closed.append(key)
        elif prev and prev["status"]=="RESOLVED":
            reopened.append(key)
    return {"pass":not errors,"from":previous["version"],"to":current["version"],"errors":errors,
            "closure_candidates":sorted(closed),"reopened":sorted(reopened),
            "open":[key for key in sorted(new) if new[key]["status"]!="RESOLVED"],
            "scope":"issue continuity and evidence location/integrity only; scientific closure requires judgment"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("previous",type=Path);p.add_argument("current",type=Path)
    a=p.parse_args()
    try:
        result=check(a.root,json.loads(a.previous.read_text(encoding="utf-8")),json.loads(a.current.read_text(encoding="utf-8")))
        print(json.dumps(result,indent=2))
        return 0 if result["pass"] else 1
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print("FAIL:",exc);return 1
if __name__=="__main__":
    raise SystemExit(main())
