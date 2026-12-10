"""Current-year-first DBLP screening, not proof of acceptance or relevance."""
import datetime as dt
import json
import re
import urllib.parse
try:
    from .literature_engine import fetch
except ImportError:
    from literature_engine import fetch

VENUES = ("NeurIPS", "ICML", "ICLR", "AAAI", "IJCAI", "AISTATS", "UAI", "KDD",
          "ACL", "EMNLP", "CVPR", "ICCV", "ECCV", "ICRA", "IROS", "CoRL",
          "JMLR", "TMLR", "IEEE Trans. Pattern Anal. Mach. Intell.",
          "IEEE Trans. Robotics", "IEEE Robotics Autom. Lett.", "Nature Machine Intelligence")

def search(query, venues=VENUES, years=2, limit=80, transport=fetch, today=None):
    today = today or dt.date.today()
    if not isinstance(query, str) or not query.strip() or len(query)>500:
        raise ValueError("explicit public search terms required")
    if not 1 <= years <= 5 or not 1 <= limit <= 100 or not venues:
        raise ValueError("invalid search bounds")
    allowed = {v.casefold() for v in venues}
    records, requests, errors = {}, [], []
    for year in range(today.year, today.year-years-1, -1):
        q = f"{query} year:{year}:"
        url = "https://dblp.org/search/publ/api?" + urllib.parse.urlencode(
            {"q": q, "format": "json", "h": limit, "c": 0})
        requests.append(url)
        try:
            hits = json.loads(transport(url))["result"]["hits"]
            for hit in hits.get("hit", []):
                i = hit["info"]
                if str(i.get("year")) != str(year) or str(i.get("venue","")).casefold() not in allowed:
                    continue
                if i.get("type") not in ("Conference and Workshop Papers", "Journal Articles"):
                    continue
                key = i["key"]
                if key.startswith("journals/corr/"):
                    continue
                records[key] = i
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append({"year": year, "error": type(exc).__name__})
    return {"retrieved_on":today.isoformat(), "queries":requests, "errors":errors,
            "status":"partial" if errors else "screened",
            "candidates":sorted(records.values(),key=lambda x:(-int(x["year"]),x["key"])),
            "scope":"bounded DBLP metadata screening; check official main-track proceedings, publisher, relevance and exact dates; not exhaustive"}

def main():
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query"); p.add_argument("--venue",action="append")
    p.add_argument("--allow-network",action="store_true")
    a=p.parse_args()
    if not a.allow_network: p.error("authorize public query transmission")
    print(json.dumps(search(a.query,a.venue or VENUES),ensure_ascii=False,indent=2))

if __name__ == "__main__":
    main()
