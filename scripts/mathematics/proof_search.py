"""Exact polynomial implications using a restricted certificate calculus.

A certificate is a sum of polynomial squares and nonnegative multiples of
assumptions. Failure to find a certificate is not evidence of falsity.
"""
from fractions import Fraction
from itertools import product
import argparse
import json
from pathlib import Path

def polynomial(terms, n):
    if not isinstance(terms, list) or len(terms)>256:
        raise ValueError("invalid term count")
    out={}
    for t in terms:
        p=tuple(t["powers"])
        c=t["coefficient"]
        if len(p)!=n or any(type(e) is not int or not 0<=e<=12 for e in p):
            raise ValueError("invalid powers")
        if type(c) not in (int,str) or len(str(c))>80:
            raise ValueError("invalid rational")
        out[p]=out.get(p,Fraction(0))+Fraction(c)
    return {p:c for p,c in out.items() if c}

def add(a,b,scale=1):
    out=dict(a)
    for p,c in b.items(): out[p]=out.get(p,0)+scale*c
    return {p:c for p,c in out.items() if c}

def mul(a,b):
    if len(a)*len(b)>65536: raise ValueError("product budget exceeded")
    out={}
    for p,c in a.items():
        for q,d in b.items():
            k=tuple(x+y for x,y in zip(p,q))
            out[k]=out.get(k,0)+c*d
    return {p:c for p,c in out.items() if c}

def evaluate(a,x):
    from math import prod
    return sum((c*prod(v**e for v,e in zip(x,p)) for p,c in a.items()),Fraction(0))

def quadratic_certificate(goal,n):
    if any(sum(p)>2 for p in goal): return None
    zero=(0,)*n
    def unit(i):
        return tuple(int(j==i) for j in range(n))
    units=[unit(i) for i in range(n)]
    # Homogeneous matrix with an extra constant coordinate.
    A=[[Fraction(0) for _ in range(n+1)] for _ in range(n+1)]
    A[n][n]=goal.get(zero,Fraction(0))
    for i,u in enumerate(units):
        A[i][n]=A[n][i]=goal.get(u,Fraction(0))/2
        for j,v in enumerate(units):
            p=tuple(a+b for a,b in zip(u,v))
            A[i][j]=goal.get(p,Fraction(0))/(1 if i==j else 2)
    terms=[]
    for k in range(n+1):
        d=A[k][k]
        if d<0: return None
        if d==0:
            if any(A[k][j] for j in range(k+1,n+1)): return None
            continue
        v=[Fraction(0)]*k+[Fraction(1)]+[A[k][j]/d for j in range(k+1,n+1)]
        terms.append({"weight":str(d),"square":[{"powers":list(units[i] if i<n else zero),"coefficient":str(c)} for i,c in enumerate(v) if c]})
        for i in range(k+1,n+1):
            for j in range(k+1,n+1):
                A[i][j]-=d*v[i]*v[j]
    return terms


def solve(problem, max_points=10000):
    names=problem["variables"]
    if not isinstance(names,list) or not 1<=len(names)<=6 or len(set(names))!=len(names) or any(not isinstance(x,str) or not x.isidentifier() for x in names):
        raise ValueError("invalid variables")
    if type(max_points) is not int or not 1<=max_points<=100000: raise ValueError("invalid budget")
    n=len(names)
    goal=polynomial(problem["goal"],n)
    raw=problem.get("assumptions",[])
    if len(raw)>32: raise ValueError("assumption cap")
    assumptions=[polynomial(a,n) for a in raw]
    # Exact constructive proof by matching positive monomials, assumption
    # multiples, or a supplied sum-of-squares certificate.
    cert=problem.get("certificate")
    generated=False
    if cert is None:
        cert=quadratic_certificate(goal,n)
        generated=cert is not None
    if cert is not None:
        if not isinstance(cert,list) or len(cert)>32: raise ValueError("certificate cap")
        total={}
        for item in cert:
            sq=polynomial(item["square"],n)
            weight=Fraction(str(item.get("weight",1)))
            if weight<0: raise ValueError("negative certificate weight")
            term=mul(sq,sq)
            idx=item.get("assumption")
            if idx is not None:
                if type(idx) is not int or not 0<=idx<len(assumptions): raise ValueError("invalid assumption")
                term=mul(term,assumptions[idx])
            total=add(total,term,weight)
        if total==goal:
            return {"status":"PROVED","method":"automatic quadratic SOS" if generated else "exact SOS certificate","certificate":cert,"scope":"real polynomial implication with assumptions >= 0"}
    if all(c>0 and all(e%2==0 for e in p) for p,c in goal.items()):
        return {"status":"PROVED","method":"nonnegative even monomials","scope":"all real inputs"}
    for i,a in enumerate(assumptions):
        if a and set(a)==set(goal):
            p=next(iter(a)); ratio=goal[p]/a[p]
            if ratio>=0 and all(goal[k]==ratio*v for k,v in a.items()):
                return {"status":"PROVED","method":"nonnegative assumption multiple","assumption":i}
    domain=problem.get("grid",["-2","-1","-1/2","0","1/2","1","2"])
    if not isinstance(domain,list) or not 1<=len(domain)<=32 or any(type(v) not in (int,str) or len(str(v))>40 for v in domain):
        raise ValueError("invalid grid")
    values=list(dict.fromkeys(Fraction(v) for v in domain))
    from itertools import islice
    visited=0
    for x in islice(product(values,repeat=n),max_points):
        visited+=1
        if all(evaluate(a,x)>=0 for a in assumptions) and evaluate(goal,x)<0:
            return {"status":"COUNTEREXAMPLE","point":dict(zip(names,map(str,x))),"goal_value":str(evaluate(goal,x)),"visited":visited}
    return {"status":"UNRESOLVED","visited":visited,"scope":"finite rational search; not a proof"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("problem",type=Path);p.add_argument("--max-points",type=int,default=10000)
    a=p.parse_args()
    print(json.dumps(solve(json.loads(a.problem.read_text()),a.max_points),indent=2))
if __name__=="__main__": main()
