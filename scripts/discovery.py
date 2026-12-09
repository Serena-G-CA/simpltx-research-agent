"""Search and certify finite families of quadratic inequality conjectures.

Generates candidate statements from bounded rational coefficients; does not
claim novelty or completeness. Each accepted statement has an exact witness.
"""
import argparse
import itertools
import json
from fractions import Fraction
from pathlib import Path
try:
    from .proof_search import solve
except ImportError:
    from proof_search import solve

def discover(spec):
    names=spec["variables"]
    if not isinstance(names,list) or not 1<=len(names)<=4 or len(set(names))!=len(names) or any(not isinstance(n,str) or not n.isidentifier() for n in names):
        raise ValueError("one to four distinct variable names required")
    base=spec["base"]
    family=spec["direction"]
    values=spec["coefficients"]
    if not isinstance(values,list) or not 1<=len(values)<=100 or any(type(v) not in (int,str) or len(str(v))>40 for v in values):
        raise ValueError("bounded rational coefficient family required")
    budget=spec.get("max_points",1000)
    if type(budget) is not int or not 1<=budget<=10000:
        raise ValueError("counterexample budget")
    rows=[]
    for value in sorted(set(Fraction(v) for v in values)):
        goal=list(base)+[{"powers":t["powers"],"coefficient":str(value*Fraction(t["coefficient"]))} for t in family]
        result=solve({"variables":names,"goal":goal},budget)
        rows.append({"coefficient":str(value),"goal":goal,"result":result})
    return {"candidates":rows,"certified":[r["coefficient"] for r in rows if r["result"]["status"]=="PROVED"],"scope":"enumerated candidate family only; novelty and optimality not established"}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("spec",type=Path)
    a=p.parse_args();print(json.dumps(discover(json.loads(a.spec.read_text())),indent=2))
if __name__=="__main__": main()
