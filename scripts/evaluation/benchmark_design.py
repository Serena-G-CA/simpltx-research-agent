"""Audit a proposed benchmark and describe matched pilot observations.

Structural checks cannot establish novelty, construct validity or independence.
No providers are called and no hidden confirmation data should enter this tool.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from statistics import mean


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def digest(value):
    return isinstance(value, str) and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def number(value):
    return type(value) in (int, float) and math.isfinite(value)


def unique_rows(rows, key):
    require(isinstance(rows, list) and rows, f"nonempty {key} list required")
    result = {}
    for row in rows:
        require(isinstance(row, dict) and nonempty(row.get(key)), f"missing {key}")
        name = row[key]
        require(name == name.strip() and name not in result, f"duplicate or invalid {key}: {name}")
        result[name] = row
    return result


def validate(spec):
    require(isinstance(spec, dict) and type(spec.get("version")) is int and spec["version"] == 1,
            "unsupported design version")
    for key in ("question", "construct", "gap", "falsifier", "population", "sampling",
                "independent_unit", "budget", "scoring_rule", "failure_rule",
                "leakage_review", "confirmation_plan", "data_rights", "countersearch"):
        require(nonempty(spec.get(key)), f"missing {key}")
    prior = unique_rows(spec.get("closest_work"), "source")
    for row in prior.values():
        for key in ("locator", "limitation", "difference"):
            require(nonempty(row.get(key)), f"missing closest-work {key}")
    metrics = unique_rows(spec.get("metrics"), "id")
    require(spec.get("primary_metric") in metrics, "unknown primary metric")
    for m in metrics.values():
        require(m.get("direction") in ("higher", "lower"), "invalid metric direction")
        require(number(m.get("min")) and number(m.get("max")) and m["min"] < m["max"],
                "invalid finite metric bounds")
        for key in ("definition", "gaming_test"):
            require(nonempty(m.get(key)), f"missing metric {key}")
    models = unique_rows(spec.get("models"), "id")
    roles = []
    for m in models.values():
        require(m.get("role") in ("simple", "strong", "shortcut", "candidate"), "invalid model role")
        require(nonempty(m.get("version")) and nonempty(m.get("protocol")), "missing model version/protocol")
        roles.append(m["role"])
    require({"simple", "strong", "shortcut"} <= set(roles), "simple, strong and shortcut controls required")
    cases = unique_rows(spec.get("cases"), "id")
    families, hashes = {}, set()
    for c in cases.values():
        split = c.get("split")
        require(split in ("development", "pilot"), "only development/pilot allowed; keep confirmation private")
        require(nonempty(c.get("family")) and nonempty(c.get("slice")) and nonempty(c.get("source")),
                "missing case family, slice or provenance")
        family = c["family"].strip().casefold()
        require(families.get(family, split) == split, "case family crosses splits")
        families[family] = split
        h = c.get("input_sha256")
        require(digest(h) and h not in hashes, "invalid or duplicate case input digest")
        hashes.add(h)
    require(set(families.values()) == {"development", "pilot"}, "both development and pilot required")
    return {"cases": cases, "models": models, "metrics": metrics}


def fingerprint(spec):
    validate(spec)
    canonical = json.dumps(spec, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def pilot(spec, observations, expected_sha256):
    require(digest(expected_sha256) and fingerprint(spec) == expected_sha256,
            "design differs from externally recorded fingerprint")
    design = validate(spec)
    cases = {k: c for k, c in design["cases"].items() if c["split"] == "pilot"}
    models, metrics = design["models"], design["metrics"]
    require(isinstance(observations, list), "observations must be a list")
    records = {}
    for row in observations:
        require(isinstance(row, dict), "observation must be an object")
        case, model = row.get("case"), row.get("model")
        require(isinstance(case, str) and isinstance(model, str) and case in cases and model in models,
                "unknown or non-pilot case/model")
        key = (case, model)
        require(key not in records, "duplicate observation")
        require(digest(row.get("artifact_sha256")), "missing observation artifact digest")
        status = row.get("status")
        require(status in ("ok", "failed"), "invalid status")
        values = row.get("values")
        if status == "ok":
            require(isinstance(values, dict) and values.keys() == metrics.keys(), "missing/extra metric")
            for name, value in values.items():
                m = metrics[name]
                require(number(value) and m["min"] <= value <= m["max"], "out-of-range metric")
        else:
            require(values == {} and nonempty(row.get("reason")), "failed run needs reason and no scores")
        records[key] = row
    require(len(records) == len(cases) * len(models), "missing pilot observations; record failures explicitly")
    result = []
    for slice_name in [None] + sorted({c["slice"] for c in cases.values()}):
        ids = [k for k, c in cases.items() if slice_name is None or c["slice"] == slice_name]
        for name, m in metrics.items():
            summaries, contrasts = {}, []
            for model in models:
                vals = [records[c, model]["values"][name] for c in ids if records[c, model]["status"] == "ok"]
                summaries[model] = {
                    "attempted": len(ids), "failed": len(ids) - len(vals),
                    "mean_success_only": mean(vals) if vals else None,
                    "floor_count": sum(x == m["min"] for x in vals),
                    "ceiling_count": sum(x == m["max"] for x in vals),
                }
            for reference in (k for k, v in models.items() if v["role"] == "strong"):
                for model in models:
                    if model == reference:
                        continue
                    pairs = [(records[c, model]["values"][name], records[c, reference]["values"][name])
                             for c in ids if records[c, model]["status"] == records[c, reference]["status"] == "ok"]
                    sign = 1 if m["direction"] == "higher" else -1
                    contrasts.append({"model": model, "reference": reference, "attempted": len(ids),
                                      "complete_pairs": len(pairs),
                                      "mean_advantage_complete_pairs": mean(sign * (a-b) for a,b in pairs) if pairs else None})
            result.append({"slice": slice_name, "metric": name, "models": summaries, "contrasts": contrasts})
    return {"design_sha256": expected_sha256, "stage": "EXPLORATORY_PILOT",
            "results": result, "scope": "Descriptive only. Missingness may bias complete pairs; no independent confirmation, semantic leakage check, artifact authentication or novelty certification."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec", type=Path)
    p.add_argument("--observations", type=Path)
    p.add_argument("--expected-sha256")
    a = p.parse_args()
    try:
        spec = json.loads(a.spec.read_text(encoding="utf-8"))
        if a.observations is None:
            require(a.expected_sha256 is None, "expected fingerprint is only used with observations")
            output = {"stage": "DESIGN_CHECKED", "design_sha256": fingerprint(spec),
                      "scope": "Structural checks only; record fingerprint independently before pilot."}
        else:
            output = pilot(spec, json.loads(a.observations.read_text(encoding="utf-8")), a.expected_sha256)
        print(json.dumps(output, indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, OSError, OverflowError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
