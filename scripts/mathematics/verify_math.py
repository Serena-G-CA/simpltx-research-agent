"""Exact rational verification for supported algebra and multiple-testing calculations."""
import argparse
import json
from fractions import Fraction
from pathlib import Path

def rational(x):
    if type(x) not in (int,str) or len(str(x))>128:
        raise ValueError("use integer or rational/decimal string (no floats or booleans)")
    return Fraction(x)

def vector(x):
    if not isinstance(x,list) or not 1<=len(x)<=1000:
        raise ValueError("expected 1..1000 coefficients or values")
    return [rational(v) for v in x]

def trim(a):
    while len(a)>1 and a[-1]==0:
        a.pop()
    return a

def polynomial_product(factors):
    if not isinstance(factors,list) or not 1<=len(factors)<=20:
        raise ValueError("expected 1..20 factors")
    result=[Fraction(1)]
    for factor in factors:
        coeff=vector(factor)
        if len(result)+len(coeff)-1>1000:
            raise ValueError("polynomial degree limit")
        new=[Fraction(0)]*(len(result)+len(coeff)-1)
        for i,a in enumerate(result):
            for j,b in enumerate(coeff):
                new[i+j]+=a*b
        result=trim(new)
    return result

def adjusted_rejections(values,alpha,method):
    p=vector(values)
    a=rational(alpha)
    if not 0<a<1 or any(not 0<=x<=1 for x in p):
        raise ValueError("invalid p-value or alpha")
    order=sorted(range(len(p)),key=lambda i:(p[i],i))
    m=len(p)
    if method=="BH":
        k=max((j for j,i in enumerate(order,1) if p[i]<=a*j/m),default=0)
    elif method=="Holm":
        k=0
        for j,i in enumerate(order):
            if p[i]>a/(m-j):
                break
            k+=1
    else:
        raise ValueError("unknown testing method")
    return sorted(order[:k])

def conformal_rank(n,alpha):
    a=rational(alpha)
    if type(n) is not int or not 1<=n<=1000000000 or not 0<a<1:
        raise ValueError("invalid n or alpha")
    q=(n+1)*(1-a)
    k=-(-q.numerator//q.denominator)
    return {"rank":k,"infinite_threshold":k>n}

def verify(item):
    if not isinstance(item,dict):
        raise ValueError("check must be an object")
    kind=item["kind"]
    if kind=="polynomial_product":
        actual=polynomial_product(item["factors"])
        expected=trim(vector(item["expected"]))
        return {"pass":actual==expected,"actual":[str(v) for v in actual],"scope":"exact coefficients, ascending powers"}
    if kind in ("BH","Holm"):
        actual=adjusted_rejections(item["pvalues"],item["alpha"],kind)
        e=item["expected"]
        if not isinstance(e,list) or any(type(i) is not int for i in e) or e!=sorted(set(e)):
            raise ValueError("expected sorted unique zero-based indices")
        return {"pass":actual==e,"actual":actual,"scope":"arithmetic only, does not establish inferential assumptions"}
    if kind=="conformal_rank":
        actual=conformal_rank(item["n"],item["alpha"])
        e=item["expected"]
        if not isinstance(e,dict) or set(e)!=set(actual) or type(e["rank"]) is not int or type(e["infinite_threshold"]) is not bool:
            raise ValueError("invalid expected rank")
        return {"pass":actual==e,"actual":actual,"scope":"rank arithmetic only, does not establish exchangeability"}
    raise ValueError("unsupported check kind")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("checks",type=Path)
    a=p.parse_args()
    try:
        data=json.loads(a.checks.read_text(encoding="utf-8"))
        if not isinstance(data,list) or not 1<=len(data)<=100:
            raise ValueError("expected 1..100 checks")
        results=[verify(item) for item in data]
        print(json.dumps(results,indent=2))
        return 0 if all(x["pass"] for x in results) else 1
    except (ValueError,OSError,KeyError,TypeError,ZeroDivisionError) as exc:
        print("FAIL:",exc)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
