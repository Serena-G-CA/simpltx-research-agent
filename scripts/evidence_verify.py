"""Locate exact evidence in a local UTF-8 source; does not judge entailment."""
import argparse
import hashlib
import json
from pathlib import Path

def locate(path,quote,expected_sha=None):
    if not isinstance(quote,str) or not quote.strip() or len(quote)>20000:
        raise ValueError("nonempty quote up to 20000 chars")
    raw=Path(path).read_bytes()
    if len(raw)>20_000_000:
        raise ValueError("source exceeds size limit")
    sha=hashlib.sha256(raw).hexdigest()
    if expected_sha is not None and sha!=expected_sha:
        return {"status":"hash_mismatch","sha256":sha,"matches":[],"entailment":"not assessed"}
    text=raw.decode("utf-8")
    matches=[];start=0
    while True:
        i=text.find(quote,start)
        if i<0:break
        j=i+len(quote)
        matches.append({"start_line":text.count("\n",0,i)+1,"end_line":text.count("\n",0,j-1)+1,"start_char":i,"end_char":j})
        start=i+1
        if len(matches)>=100:
            break
    return {"status":"exact_match" if matches else "not_found","sha256":sha,"matches":matches,
            "match_cap":100,"entailment":"not assessed","scope":"local source identity and literal location only"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path);p.add_argument("quote");p.add_argument("--sha256")
    a=p.parse_args()
    result=locate(a.source,a.quote,a.sha256)
    print(json.dumps(result,indent=2))
    return int(result["status"]!="exact_match")
if __name__=="__main__":
    raise SystemExit(main())
