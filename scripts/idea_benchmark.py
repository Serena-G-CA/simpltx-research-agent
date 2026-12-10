"""Validate development catalog and a separately maintained private holdout index.

Metadata verification and family assignments are curator attestations. This
tool checks structure and explicit overlap, not semantic duplicates or blindness.
Never print private holdout identities in public reports.
"""
import argparse
import datetime as dt
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
CATALOG=ROOT/"evals"/"idea-reconstruction"/"catalog.json"
TARGETS={"theory":(15,10),"algorithm":(15,10),"empirical":(12,8),"agent":(9,6),"robotics":(9,6)}
STATUSES={"metadata_verified","problem_prepared","exploratory_comparison","retrospective_analysis","controlled_comparison"}


def validate(catalog, holdout=None):
    cutoff=dt.date.fromisoformat(catalog["cutoff"])
    expected={k:{"development":v[0],"holdout":v[1]} for k,v in TARGETS.items()}
    if catalog["targets"]!=expected or catalog.get("version")!=1:
        raise ValueError("unexpected benchmark design")
    counts={k:{"development":0,"holdout":0,"exploratory_comparison":0,"retrospective_analysis":0,"controlled_comparison":0} for k in TARGETS}
    ids, urls, titles, families=set(),set(),set(),{}
    for split,rows in (("development",catalog["development"]),("holdout",[] if holdout is None else holdout)):
        if not isinstance(rows,list):
            raise ValueError("expected case list")
        for r in rows:
            for field in ("id","domain","title","venue","url","family","checked_on"):
                if not isinstance(r[field],str) or not r[field].strip():
                    raise ValueError("missing case metadata")
            domain=r["domain"]
            if r["split"]!=split or domain not in TARGETS or r["status"] not in STATUSES:
                raise ValueError("invalid split, domain or status")
            if split=="holdout" and r["status"] in ("exploratory_comparison","retrospective_analysis"):
                raise ValueError("exposed case cannot be holdout")
            parsed=urlsplit(r["url"])
            if parsed.scheme!="https" or not parsed.hostname or parsed.query or parsed.fragment:
                raise ValueError("canonical HTTPS primary record required")
            checked=dt.date.fromisoformat(r["checked_on"])
            if type(r["year"]) is not int or not 1900<=r["year"]<=checked.year or checked>cutoff:
                raise ValueError("invalid publication or verification date")
            url=(parsed.hostname.lower().removeprefix("www."),parsed.path.replace("/beta/","/").rstrip("/"))
            title=" ".join(r["title"].casefold().split())
            family=r["family"].strip().casefold()
            if r["id"] in ids or url in urls or title in titles:
                raise ValueError("duplicate paper or ID")
            if family in families and families[family]!=split:
                raise ValueError("paper family crosses development and holdout")
            ids.add(r["id"]);urls.add(url);titles.add(title);families[family]=split
            counts[domain][split]+=1
            if r["status"] in ("exploratory_comparison","retrospective_analysis","controlled_comparison"):
                counts[domain][r["status"]]+=1
            if counts[domain][split]>expected[domain][split]:
                raise ValueError("domain quota exceeded")
    return {"target_total":100,"development_registered":sum(x["development"] for x in counts.values()),
            "holdout_registered":sum(x["holdout"] for x in counts.values()) if holdout is not None else None,
            "exploratory_comparisons":sum(x["exploratory_comparison"] for x in counts.values()),
            "controlled_comparisons":sum(x["controlled_comparison"] for x in counts.values()),
            "retrospective_analyses":sum(x["retrospective_analysis"] for x in counts.values()),
            "domains":counts,"holdout_index_supplied":holdout is not None,
            "scope":"Catalog and curator labels only; no scientific evaluation or leakage certification."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--catalog",type=Path,default=CATALOG)
    p.add_argument("--private-holdout",type=Path,help="outside the repository; aggregate output only")
    a=p.parse_args()
    hidden=None
    if a.private_holdout:
        if a.private_holdout.resolve().is_relative_to(ROOT):
            p.error("private holdout index must remain outside repository")
        hidden=json.loads(a.private_holdout.read_text(encoding="utf-8"))
    print(json.dumps(validate(json.loads(a.catalog.read_text(encoding="utf-8")),hidden),indent=2))


if __name__=="__main__":
    main()
