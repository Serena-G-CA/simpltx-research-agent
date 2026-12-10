"""Freeze a paired confirmation design and reject incomplete or altered result sets."""
import argparse
import hashlib
import json
from pathlib import Path
from fractions import Fraction
import math
try:
    from .paired_inference import evaluate
except ImportError:
    from paired_inference import evaluate


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def freeze(design):
    if set(design) != {"candidate_sha256", "dataset_sha256", "alpha", "comparisons"}:
        raise ValueError("unexpected design fields")
    for key in ("candidate_sha256", "dataset_sha256"):
        value = design[key]
        if not isinstance(value, str) or len(value) != 64 or any(c not in "0123456789abcdef" for c in value):
            raise ValueError("invalid artifact fingerprint")
    alpha = Fraction(str(design["alpha"]))
    if not 0 < alpha < 1:
        raise ValueError("alpha must be in (0,1)")
    family = design["comparisons"]
    if not isinstance(family, dict) or not family:
        raise ValueError("empty comparison family")
    for name, spec in family.items():
        if not name.strip() or set(spec) != {"units", "direction", "margin"}:
            raise ValueError("invalid comparison")
        units = spec["units"]
        if not isinstance(units, list) or not units or any(not isinstance(u, str) or not u.strip() for u in units) or len(set(units)) != len(units):
            raise ValueError("unique independent units required")
        margin = spec["margin"]
        if spec["direction"] not in ("min", "max") or type(margin) not in (int, float) or not math.isfinite(margin) or margin < 0:
            raise ValueError("invalid direction or margin")
    return {"design": design, "design_sha256": digest(design)}


def confirm(frozen, observed, expected_sha):
    if frozen != freeze(frozen["design"]) or frozen["design_sha256"] != expected_sha:
        raise ValueError("design fingerprint mismatch")
    design = frozen["design"]
    if set(observed) != {"candidate_sha256", "dataset_sha256", "comparisons"}:
        raise ValueError("unexpected observation fields")
    for key in ("candidate_sha256", "dataset_sha256"):
        if observed[key] != design[key]:
            raise ValueError("artifact fingerprint mismatch")
    if set(observed["comparisons"]) != set(design["comparisons"]):
        raise ValueError("comparison family mismatch")
    comparisons = {}
    for name, spec in design["comparisons"].items():
        rows = observed["comparisons"][name]
        if not isinstance(rows, list) or any(set(row) != {"unit", "baseline", "candidate"} for row in rows):
            raise ValueError("invalid observations")
        if sorted(row["unit"] for row in rows) != sorted(spec["units"]):
            raise ValueError("confirmation units mismatch")
        comparisons[name] = {"rows": rows, "direction": spec["direction"], "margin": spec["margin"]}
    results = evaluate({"split": "confirmation", "comparisons": comparisons})
    for result in results.values():
        result["reject_null"] = Fraction(result["p_holm"]) <= Fraction(str(design["alpha"]))
    return {"design_sha256": expected_sha, "observations_sha256": digest(observed), "results": results,
            "scope": "Integrity checks only; hashes do not establish chronology, independence or artifact authenticity."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    f = sub.add_parser("freeze")
    f.add_argument("design", type=Path)
    c = sub.add_parser("confirm")
    c.add_argument("frozen", type=Path)
    c.add_argument("observed", type=Path)
    c.add_argument("--expected-sha", required=True)
    args = parser.parse_args()
    def read(path):
        return json.loads(path.read_text(encoding="utf-8"))
    try:
        result = freeze(read(args.design)) if args.command == "freeze" else confirm(read(args.frozen), read(args.observed), args.expected_sha)
        print(json.dumps(result, indent=2))
    except (ValueError, TypeError, KeyError, OSError, AttributeError, OverflowError) as exc:
        parser.exit(1, f"FAIL: {exc}\n")


if __name__ == "__main__":
    main()
