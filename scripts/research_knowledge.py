"""Retrieve bounded, source-linked research method cards; no network or model calls."""
import argparse
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("claim", "assumptions", "check", "pitfall")

def normalize(s):
    return unicodedata.normalize("NFKC", s).casefold().replace("–", "-").replace("—", "-")

def matches(query, tag):
    tag = normalize(tag)
    return bool(re.search(r"(?<!\w)" + re.escape(tag) + r"(?!\w)", query)) if tag.isascii() else tag in query

def load_cards(root=ROOT):
    root = root.resolve()
    rows = json.loads((root / "knowledge/methods.json").read_text(encoding="utf-8"))
    seen = set()
    domains = {"statistics", "forecasting", "control", "theory", "evaluation"}
    if not isinstance(rows, list) or not rows:
        raise ValueError("empty method catalog")
    for row in rows:
        if row["id"] in seen or not re.fullmatch(r"[a-z0-9-]+", row["id"]):
            raise ValueError("invalid/duplicate method ID")
        seen.add(row["id"])
        if row["domain"] not in domains or not isinstance(row["tags"], list) or not row["tags"]:
            raise ValueError("invalid domain/tags")
        if any(not isinstance(t, str) or not t.strip() for t in row["tags"]):
            raise ValueError("empty tag")
        if any(not isinstance(row[k], str) or not row[k].strip() for k in (*FIELDS, "title")):
            raise ValueError("empty method field")
        if not row["source"]["url"].startswith("https://") or not row["source"]["locator"].strip():
            raise ValueError("missing reference pointer")
    return rows

def search(query, limit=5, domain=None, budget=6000, root=ROOT):
    return rank_cards(query, load_cards(root), limit, domain, budget)

def rank_cards(query, rows, limit=5, domain=None, budget=6000):
    if not isinstance(query, str) or not query.strip() or len(query)>20000:
        raise ValueError("query must contain 1..20000 characters")
    if type(limit) is not int or not 1 <= limit <= 12 or type(budget) is not int or not 256 <= budget <= 30000:
        raise ValueError("limit 1..12 and budget 256..30000 required")
    q = normalize(query)
    if domain is not None and domain not in {r["domain"] for r in rows}:
        raise ValueError("unknown domain")
    ranked = []
    for row in rows:
        if domain and row["domain"] != domain:
            continue
        hits = sorted({t for t in row["tags"] if matches(q,t)})
        if hits:
            score = sum(1 + min(3, len(t.split())-1) for t in hits)
            ranked.append((score,row["id"],hits,row))
    output, used, omitted = [], 0, 0
    for score, _, hits, row in sorted(ranked,key=lambda x:(-x[0],x[1])):
        item = dict(row, score=score, matched_tags=hits)
        size = len(json.dumps(item,ensure_ascii=False))
        if len(output)>=limit or used+size>budget:
            omitted += 1
            continue
        output.append(item)
        used += size
    return {"results":output,"omitted":omitted,"card_chars":used,
            "scope":"Curated methodological guidance; source pointers are not independently verified theorem citations."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query")
    p.add_argument("--limit",type=int,default=5)
    p.add_argument("--domain",choices=("statistics","forecasting","control","theory","evaluation"))
    p.add_argument("--budget",type=int,default=6000)
    a=p.parse_args()
    print(json.dumps(search(a.query,a.limit,a.domain,a.budget),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
