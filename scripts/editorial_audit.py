"""Check frozen editorial inventories and revision mappings, not scientific entailment."""
import argparse
import hashlib
import json
from pathlib import Path

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def unique(text, quote):
    return isinstance(quote, str) and bool(quote.strip()) and text.count(quote) == 1

def index(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("nonempty claims list required")
    result = {}
    for row in rows:
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError("empty or duplicate claim ID")
        result[key] = row
    return result

def audit(baseline, revised, inventory, mapping, evidence_root):
    root = Path(evidence_root).resolve()
    original, edited = Path(baseline).read_bytes(), Path(revised).read_bytes()
    before, after = original.decode("utf-8"), edited.decode("utf-8")
    expected, actual = index(inventory["claims"]), index(mapping["claims"])
    errors, review = [], []
    if digest(original) != inventory["baseline_sha256"]:
        errors.append("baseline snapshot mismatch")
    if digest(edited) != mapping["revised_sha256"]:
        errors.append("revision snapshot mismatch")
    for key in sorted(expected.keys() - actual.keys()):
        errors.append(key + ": missing revision decision")
    for key in sorted(actual.keys() - expected.keys()):
        errors.append(key + ": unregistered claim decision")
    seen_before, seen_after = set(), set()
    cache = {}
    for key, item in expected.items():
        quote = item["quote"]
        required = item["required"]
        if type(required) is not bool:
            raise ValueError("required must be boolean")
        if not unique(before, quote) or quote in seen_before:
            errors.append(key + ": missing, ambiguous or reused baseline passage")
        if isinstance(quote, str):
            seen_before.add(quote)
        evidence = item["evidence"]
        if not isinstance(evidence, list) or not evidence:
            errors.append(key + ": missing evidence")
            evidence = []
        for entry in evidence:
            rel = Path(entry["path"])
            path = (root / rel).resolve()
            if rel.is_absolute() or not path.is_relative_to(root) or not path.is_file():
                errors.append(key + ": invalid evidence path")
                continue
            if path not in cache:
                raw = path.read_bytes()
                cache[path] = (digest(raw), raw.decode("utf-8"))
            sha, body = cache[path]
            if sha != entry["sha256"] or not unique(body, entry["quote"]):
                errors.append(key + ": evidence snapshot or exact passage mismatch")
        if key not in actual:
            continue
        decision = actual[key]
        disposition, new = decision["disposition"], decision["quote"]
        reason = decision["reason"]
        if not isinstance(reason, str) or not isinstance(new, str):
            raise ValueError("quote and reason must be strings")
        if disposition not in ("retained", "weakened", "removed"):
            errors.append(key + ": invalid disposition")
            continue
        if disposition == "removed":
            if new or required or (isinstance(quote, str) and quote and quote in after):
                errors.append(key + ": removed claim is required or still has a literal passage")
        else:
            if not unique(after, new) or new in seen_after:
                errors.append(key + ": missing, ambiguous or reused revision passage")
            seen_after.add(new)
            if disposition == "weakened" and new == quote:
                errors.append(key + ": weakening has no textual change")
        if disposition != "retained" or new != quote:
            if not reason.strip():
                errors.append(key + ": changed claim requires a reason")
            review.append(key)
    return {"status": "BLOCKED" if errors else "STRUCTURAL_PASS",
            "errors": errors, "changed_claims_for_semantic_review": review,
            "tracked_claims": len(expected),
            "scope": "literal provenance and inventory accounting only; coverage, new claims and entailment require review"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "revised", "inventory", "mapping"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--evidence-root", required=True, type=Path)
    a = parser.parse_args()
    try:
        result = audit(a.baseline, a.revised, json.loads(a.inventory.read_text(encoding="utf-8")),
                       json.loads(a.mapping.read_text(encoding="utf-8")), a.evidence_root)
    except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        result = {"status": "BLOCKED", "errors": [str(exc)]}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return int(result["status"] != "STRUCTURAL_PASS")

if __name__ == "__main__":
    raise SystemExit(main())
