"""Check explicit manuscript excerpts against hashed keyed CSV evidence."""
import argparse
import csv
import hashlib
import json
from decimal import Decimal, InvalidOperation, localcontext
from pathlib import Path

def checked_file(root, name, sha):
    if not isinstance(name,str) or not name or Path(name).is_absolute():
        raise ValueError("relative artifact path required")
    p=(root/name).resolve()
    if not p.is_relative_to(root) or not p.is_file():
        raise ValueError("missing artifact or path escape")
    if hashlib.sha256(p.read_bytes()).hexdigest()!=sha:
        raise ValueError("artifact hash mismatch: "+name)
    return p

def number(value):
    if type(value) not in (str,int) or len(str(value))>80:
        raise ValueError("use decimal strings or integers")
    d=Decimal(value)
    if not d.is_finite() or abs(d.adjusted())>100:
        raise ValueError("invalid numeric magnitude")
    return d

def lookup(root, src):
    p=checked_file(root,src["path"],src["sha256"])
    where=src["where"]
    if not isinstance(where,dict) or not where or not all(isinstance(k,str) and isinstance(v,str) for k,v in where.items()):
        raise ValueError("nonempty string key mapping required")
    with p.open(encoding="utf-8",newline="") as stream:
        reader=csv.DictReader(stream)
        fields=reader.fieldnames or []
        if len(set(fields))!=len(fields) or not set(where)<=set(fields) or src["column"] not in fields:
            raise ValueError("invalid CSV columns")
        matches=[row for row in reader if all(row.get(k)==v for k,v in where.items())]
    if len(matches)!=1 or None in matches[0]:
        raise ValueError("expected exactly one valid evidence row")
    return number(matches[0][src["column"]])

def check(root, c):
    m=c["manuscript"]
    lines=checked_file(root,m["path"],m["sha256"]).read_text(encoding="utf-8").splitlines()
    a,b=m["line_start"],m["line_end"]
    if type(a) is not int or type(b) is not int or not 1<=a<=b<=len(lines):
        raise ValueError("invalid line range")
    quote=m["quote"]
    literal=c["literal"]
    if not isinstance(quote,str) or not quote.strip() or quote not in "\n".join(lines[a-1:b]):
        raise ValueError("quote not found at locator")
    import re
    if not isinstance(literal,str) or not literal or not re.search(r"(?<![\w.])"+re.escape(literal)+r"(?![\w.])",quote):
        raise ValueError("reported numeric literal absent from quote")
    reported=number(literal)
    tol=number(c.get("absolute_tolerance","0"))
    if not 0<=tol<=Decimal("0.5"):
        raise ValueError("invalid tolerance")
    op,unit,inputs=c["operation"],c["unit"],c["inputs"]
    if not isinstance(unit,str) or not unit.strip() or not isinstance(inputs,list) or len(inputs)!=(1 if op=="identity" else 2):
        raise ValueError("invalid unit or input count")
    v=[lookup(root,s) for s in inputs]
    with localcontext() as ctx:
        ctx.prec=50
        if op=="identity":
            actual=v[0]
        elif op=="difference":
            actual=v[0]-v[1]
        elif op=="percentage_points":
            if unit!="percentage_points" or any(not 0<=x<=1 for x in v):
                raise ValueError("percentage points require proportions")
            actual=100*(v[0]-v[1])
        elif op=="relative_percent":
            if unit!="percent" or v[1]<=0:
                raise ValueError("relative percent requires positive reference")
            actual=100*(v[0]-v[1])/v[1]
        else:
            raise ValueError("unsupported operation")
        error=abs(actual-reported)
    return {"id":c["id"],"pass":error<=tol,"reported":str(reported),"actual":str(actual),"unit":unit,"absolute_error":str(error)}

def audit(path):
    claims=json.loads(path.read_text(encoding="utf-8"))["claims"]
    if not isinstance(claims,list) or not 1<=len(claims)<=1000:
        raise ValueError("expected 1..1000 mapped claims")
    seen=set()
    results=[]
    for c in claims:
        cid=c["id"]
        if not isinstance(cid,str) or not cid.strip() or cid in seen:
            raise ValueError("invalid or duplicate claim ID")
        seen.add(cid)
        try:
            results.append(check(path.resolve().parent,c))
        except (ValueError,OSError,KeyError,TypeError,InvalidOperation,ZeroDivisionError) as exc:
            results.append({"id":cid,"pass":False,"error":str(exc)})
    return {"scope":"mapped arithmetic and artifact integrity only; not semantic or scientific validation",
            "passed":sum(x["pass"] for x in results),"total":len(results),"claims":results}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mapping",type=Path)
    a=p.parse_args()
    try:
        result=audit(a.mapping)
        print(json.dumps(result,indent=2))
        return 0 if result["passed"]==result["total"] else 1
    except (ValueError,OSError,KeyError,TypeError,InvalidOperation) as exc:
        print("FAIL:",exc)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
