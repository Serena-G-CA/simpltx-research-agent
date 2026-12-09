"""Extract candidate scientific assertions and verify evidence bindings to frozen local files."""
import argparse
import hashlib
import json
import re
from pathlib import Path
try:
    from .evidence_verify import locate
except ImportError:
    from evidence_verify import locate

PATTERNS={
    "theory":r"\b(theorem|lemma|proposition|guarantee|prove|convergence|bound)\b|定理|证明|保证",
    "empirical":r"\b(outperform|improv\w*|reduc\w*|accuracy|significant\w*)\b|\d+(?:\.\d+)?\s*(?:%|pp\b)|提升|降低",
    "novelty":r"\b(first|novel|state.of.the.art|unprecedented)\b|首次|首创",
}
def candidates(path,limit=100):
    if type(limit) is not int or not 1<=limit<=500:
        raise ValueError("limit 1..500")
    raw=Path(path).read_bytes()
    if len(raw)>20_000_000:
        raise ValueError("source too large")
    text=raw.decode()
    result=[]
    for i,line in enumerate(text.splitlines(),1):
        kinds=[k for k,p in PATTERNS.items() if re.search(p,line,re.I)]
        if kinds:
            result.append({"claim_id":f"L{i}","line":i,"text":line,"kinds":kinds,"status":"candidate; manual review required"})
    return {"source_sha256":hashlib.sha256(raw).hexdigest(),"claims":result[:limit],"omitted":max(0,len(result)-limit)}

def audit(root,items):
    root=Path(root).resolve()
    if not isinstance(items,list) or not items:
        raise ValueError("nonempty claim list required")
    seen=set();out=[]
    for item in items:
        key=item["claim_id"]
        if not isinstance(key,str) or not key.strip() or key in seen or not item["claim"].strip():
            raise ValueError("invalid claim")
        seen.add(key)
        results=[]
        for e in item["evidence"]:
            rel=Path(e["path"]); path=(root/rel).resolve()
            if rel.is_absolute() or not path.is_relative_to(root):
                raise ValueError("evidence escapes root")
            if not re.fullmatch(r"[0-9a-f]{64}",e["sha256"]):
                raise ValueError("expected SHA-256 required")
            result=locate(path,e["quote"],e["sha256"])
            results.append({"path":str(rel),**result})
        status="unbound" if not results else "location_verified" if all(x["status"]=="exact_match" for x in results) else "binding_failed"
        out.append({"claim_id":key,"claim":item["claim"],"status":status,"evidence":results,"scientific_support":"not assessed"})
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    e=sub.add_parser("extract");e.add_argument("source",type=Path)
    a=sub.add_parser("audit");a.add_argument("root",type=Path);a.add_argument("ledger",type=Path)
    x=p.parse_args()
    result=candidates(x.source) if x.action=="extract" else audit(x.root,json.loads(x.ledger.read_text()))
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(x.action=="audit" and any(r["status"]!="location_verified" for r in result))
if __name__=="__main__":
    raise SystemExit(main())
