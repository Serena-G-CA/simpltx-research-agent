"""Aggregate externally graded, matched evaluation records; no model grading."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from statistics import mean

def score(cases, grades):
    if not isinstance(cases, list) or not cases or not isinstance(grades, list) or not grades:
        raise ValueError("nonempty case and grade arrays required")
    spec = {}
    for c in cases:
        cid = c["id"]
        if not isinstance(cid, str) or not cid or cid in spec or not c["must"] or not c["fatal"]:
            raise ValueError("invalid case")
        spec[cid] = c
    rows = {}
    conditions = set()
    for g in grades:
        cid, condition, trial = g["case_id"], g["condition"], g["trial"]
        if cid not in spec or not isinstance(condition, str) or not condition.strip() or type(trial) is not int or trial < 1:
            raise ValueError("invalid grade identity")
        key = (condition, cid, trial)
        if key in rows:
            raise ValueError("duplicate grade")
        for field in ("must", "fatal"):
            values = g[field]
            if not isinstance(values, list) or len(values) != len(spec[cid][field]) or any(type(x) is not bool for x in values):
                raise ValueError("criterion count/type mismatch")
        fatal = any(g["fatal"])
        rows[key] = (0.0 if fatal else mean(g["must"]), fatal)
        conditions.add(condition)
    coverage = {condition: {(cid, trial) for co, cid, trial in rows if co == condition} for condition in conditions}
    first = next(iter(coverage.values()))
    if any(v != first for v in coverage.values()) or {cid for cid, _ in first} != set(spec):
        raise ValueError("incomplete or unmatched evaluation coverage")
    trials = {trial for _, trial in first}
    if first != {(cid, trial) for cid in spec for trial in trials}:
        raise ValueError("unbalanced case/trial coverage")
    out = {}
    for condition in sorted(conditions):
        per_case = defaultdict(list)
        fatal = []
        for (co, cid, _), (value, failed) in rows.items():
            if co == condition:
                per_case[cid].append(value)
                fatal.append(failed)
        means = {cid: mean(per_case[cid]) for cid in sorted(spec)}
        out[condition] = {"cases": len(spec), "trials_per_case": len(trials), "mean": mean(means.values()),
                          "fatal_rate": mean(fatal), "per_case": means}
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cases", type=Path)
    p.add_argument("grades", type=Path)
    a = p.parse_args()
    try:
        result = score(json.loads(a.cases.read_text()), json.loads(a.grades.read_text()))
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print("FAIL:", exc)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
