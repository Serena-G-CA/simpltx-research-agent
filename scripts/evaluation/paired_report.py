"""Descriptive paired model comparison with dataset-family grouping."""
import argparse
import json
from pathlib import Path

def summarize_pairs(rows, families):
    pairs={}
    for row in rows:
        if row["task"] not in families or row["mode"] not in ("base","skill") or type(row["passed"]) is not bool:
            raise ValueError("invalid result row")
        key=(row["model"],row["task"],row["trial"])
        pair=pairs.setdefault(key,{})
        if row["mode"] in pair:
            raise ValueError("duplicate paired outcome")
        pair[row["mode"]]=row["passed"]
    results={}
    for (model,task,trial),pair in pairs.items():
        if set(pair)!={"base","skill"}:
            raise ValueError("incomplete pair")
        family=results.setdefault(model,{}).setdefault(families[task],{"win":0,"loss":0,"both_pass":0,"both_fail":0})
        family["both_pass" if all(pair.values()) else "both_fail" if not any(pair.values()) else "win" if pair["skill"] else "loss"]+=1
    for model,data in results.items():
        if set(data)!=set(families.values()):
            raise ValueError("missing family coverage")
        coverage={(t,k) for (m,t,k) in pairs if m==model}
        trials={k for t,k in coverage}
        if coverage!={(t,k) for t in families for k in trials}:
            raise ValueError("unbalanced task/trial coverage")
        for family,counts in data.items():
            counts["pairs"]=sum(counts.values())
            counts["delta"]=(counts["win"]-counts["loss"])/counts["pairs"]
    return {m:{"families":d,"family_macro_delta":sum(v["delta"] for v in d.values())/len(d),
               "n_families":len(d),"inference":"descriptive only; correlated tasks/trials are not independent families"} for m,d in results.items()}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("results",type=Path)
    a=p.parse_args()
    try:
        doc=json.loads(a.results.read_text(encoding="utf-8"))
        if doc["status"]!="COMPLETE" or len(doc["calls"])!=doc["planned_calls"]:
            raise ValueError("comparison incomplete")
        root=Path(__file__).resolve().parents[2]
        tasks=json.loads((root/"benchmark/tasks.json").read_text(encoding="utf-8"))
        print(json.dumps(summarize_pairs(doc["calls"],{t["id"]:t["dataset"] for t in tasks}),indent=2))
        return 0
    except (ValueError,OSError,KeyError,TypeError) as exc:
        print("FAIL:",exc)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
