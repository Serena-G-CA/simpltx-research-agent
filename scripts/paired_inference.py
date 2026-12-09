"""Exact paired sign tests and multiplicity adjustment for frozen comparisons."""
import argparse
import json
import math
from fractions import Fraction
from pathlib import Path
from statistics import median

def paired(rows, direction="max", margin=0):
    if direction not in ("min", "max") or type(margin) not in (int,float) or not math.isfinite(margin) or margin < 0:
        raise ValueError("invalid direction or margin")
    if not isinstance(rows,list) or not rows:
        raise ValueError("nonempty paired observations required")
    ids=set()
    differences=[]
    for row in rows:
        unit=row["unit"]
        if not isinstance(unit,str) or not unit.strip() or unit in ids:
            raise ValueError("independent unit IDs must be unique")
        ids.add(unit)
        a,b=row["baseline"],row["candidate"]
        if any(type(x) not in (int,float) or not math.isfinite(x) for x in (a,b)):
            raise ValueError("finite observations required")
        d=(Fraction(str(b))-Fraction(str(a)))*(1 if direction=="max" else -1)
        differences.append(d)
    shifted=[d-Fraction(str(margin)) for d in differences]
    wins=sum(d>0 for d in shifted)
    losses=sum(d<0 for d in shifted)
    n=wins+losses
    p=Fraction(sum(math.comb(n,k) for k in range(wins,n+1)),2**n) if n else Fraction(1)
    return {"units":len(rows),"wins":wins,"losses":losses,"ties":len(rows)-n,
            "median_gain":str(median(differences)),"p_one_sided":str(p),
            "scope":"conditional sign test; independent units and prespecified margin required"}

def holm(pvalues):
    if not pvalues:
        raise ValueError("at least one comparison required")
    values={k:Fraction(v) for k,v in pvalues.items()}
    if any(not 0<=v<=1 for v in values.values()):
        raise ValueError("p-values must lie in [0,1]")
    result={}
    previous=Fraction(0)
    for i,(k,p) in enumerate(sorted(values.items(),key=lambda item:item[1])):
        previous=max(previous,min(Fraction(1),p*(len(values)-i)))
        result[k]=str(previous)
    return result

def evaluate(spec):
    if spec.get("split")!="confirmation":
        raise ValueError("independent confirmation split required")
    comparisons=spec["comparisons"]
    if not isinstance(comparisons,dict) or not comparisons:
        raise ValueError("nonempty comparison family required")
    results={k:paired(v["rows"],v["direction"],v["margin"]) for k,v in comparisons.items()}
    adjusted=holm({k:v["p_one_sided"] for k,v in results.items()})
    for k,v in results.items():
        v["p_holm"]=adjusted[k]
    return results

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec",type=Path)
    args=parser.parse_args()
    print(json.dumps(evaluate(json.loads(args.spec.read_text())),indent=2))
