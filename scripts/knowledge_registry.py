"""Search curated theorem sketches and benchmark protocols."""
import argparse
import json
try:
    from .research_knowledge import ROOT, load_cards
except ImportError:
    from research_knowledge import ROOT, load_cards

def load(kind,root=ROOT):
    if kind not in ("theorems","benchmarks"):
        raise ValueError("unknown registry")
    rows=json.loads((root/"knowledge"/(kind+".json")).read_text(encoding="utf-8"))
    seen=set()
    methods={c["id"] for c in load_cards(root)}
    for row in rows:
        if not row["id"] or row["id"] in seen:
            raise ValueError("duplicate/empty ID")
        seen.add(row["id"])
        if kind=="theorems":
            if row["method"] not in methods or any(not row[k].strip() for k in ("statement","assumptions","proof_sketch","counterexample","source")):
                raise ValueError("incomplete theorem")
        elif any(not row[k].strip() for k in ("url","protocol","metrics","baselines")) or row["sota"]["status"]!="not verified" or row["sota"]["value"] is not None:
            raise ValueError("incomplete or unsupported benchmark")
    return rows

def lookup(kind,query="",root=ROOT):
    return [r for r in load(kind,root) if query.casefold() in json.dumps(r,ensure_ascii=False).casefold()]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind",choices=("theorems","benchmarks"));p.add_argument("query",nargs="?",default="")
    a=p.parse_args()
    print(json.dumps(lookup(a.kind,a.query),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
