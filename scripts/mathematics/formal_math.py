"""Optional SymPy polynomial identity verification and trusted Lean source checking."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
from fractions import Fraction

def polynomial_identity(item):
    import sympy as s
    names=item["variables"]
    if not isinstance(names,list) or not 1<=len(names)<=8 or len(set(names))!=len(names) or any(not isinstance(n,str) or not n.isascii() or not n.isidentifier() for n in names):
        raise ValueError("invalid variables")
    xs=[s.Symbol(n) for n in names]
    def poly(terms):
        if not isinstance(terms,list) or len(terms)>1000:
            raise ValueError("term cap")
        coefficients={}
        for t in terms:
            ex=t["powers"]; val=t["coefficient"]
            if not isinstance(ex,list) or len(ex)!=len(xs) or any(type(e) is not int or not 0<=e<=32 for e in ex):
                raise ValueError("invalid exponents")
            if type(val) not in (int,str) or len(str(val))>128:
                raise ValueError("rational coefficient required")
            q=Fraction(val)
            key=tuple(ex)
            coefficients[key]=coefficients.get(key,Fraction(0))+q
        return s.Poly.from_dict({k:s.Rational(v.numerator,v.denominator) for k,v in coefficients.items() if v},xs,domain=s.QQ)
    diff=poly(item["left"])-poly(item["right"])
    return {"pass":diff.is_zero,"difference":str(diff.as_expr()),"scope":"polynomial identity over rationals only"}

def lean_check(path,allow_execution=False):
    if not allow_execution:
        raise ValueError("explicit execution authorization required; only trusted local Lean source")
    path=Path(path).resolve()
    if path.suffix!=".lean" or not path.is_file():
        raise ValueError("Lean source file required")
    tool=shutil.which("lean")
    if not tool:
        return {"status":"NOT_RUN","reason":"lean executable unavailable"}
    # Compiler acceptance is not a no-axiom certificate: inspect dependencies and #print axioms.
    p=subprocess.run([tool,str(path)],cwd=path.parent,capture_output=True,text=True,timeout=60)
    return {"status":"compiler_pass" if p.returncode==0 else "compiler_fail","exit_code":p.returncode,"stdout":p.stdout[-20000:],"stderr":p.stderr[-20000:],"scope":"compiler result only; inspect sorry, axioms, imports, theorem correspondence"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    s=sub.add_parser("sympy");s.add_argument("check",type=Path)
    l=sub.add_parser("lean");l.add_argument("source",type=Path);l.add_argument("--allow-execution",action="store_true")
    a=p.parse_args()
    if a.action=="sympy":
        try: result=polynomial_identity(json.loads(a.check.read_text()))
        except ImportError: result={"status":"NOT_RUN","reason":"SymPy not installed"}
    else: result=lean_check(a.source,a.allow_execution)
    print(json.dumps(result,indent=2))
    return int(not(result.get("pass") or result.get("status")=="compiler_pass"))
if __name__=="__main__":
    raise SystemExit(main())
