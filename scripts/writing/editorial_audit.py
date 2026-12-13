"""Check frozen editorial inventories and revision mappings, not scientific entailment."""
import argparse
import hashlib
import json
from pathlib import Path

def digest(raw):
    return hashlib.sha256(raw).hexdigest()

def unique(text, quote):
    if not isinstance(quote, str) or not quote.strip():
        return False
    start = text.find(quote)
    return start >= 0 and text.find(quote, start + 1) == -1

def index(rows, *, allow_empty=False):
    if not isinstance(rows, list) or (not rows and not allow_empty):
        raise ValueError("claims list required (nonempty for baseline claims)")
    result = {}
    for row in rows:
        key = row["id"]
        if not isinstance(key, str) or not key.strip() or key in result:
            raise ValueError("empty or duplicate claim ID")
        result[key] = row
    return result

def check_evidence(key, item, root, cache, errors):
    evidence = item.get("evidence")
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

def audit(baseline, revised, inventory, mapping, evidence_root):
    root = Path(evidence_root).resolve()
    original, edited = Path(baseline).read_bytes(), Path(revised).read_bytes()
    before, after = original.decode("utf-8"), edited.decode("utf-8")
    expected, actual = index(inventory["claims"]), index(mapping["claims"])
    additions = index(mapping.get("new_claims", []), allow_empty=True)
    errors, review = [], []
    for key in sorted(additions.keys() & (expected.keys() | actual.keys())):
        errors.append(key + ": new claim ID conflicts with existing claim")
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
        check_evidence(key, item, root, cache, errors)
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
    for key, item in additions.items():
        quote = item["quote"]
        if not unique(after, quote) or quote in seen_after:
            errors.append(key + ": missing, ambiguous or reused new claim passage")
        if isinstance(quote, str):
            if quote and quote in before:
                errors.append(key + ": new claim passage already occurs in baseline")
            start = after.find(quote)
            if start >= 0 and quote:
                for previous in seen_after:
                    pos = after.find(previous)
                    if previous and pos >= 0 and start < pos + len(previous) and pos < start + len(quote):
                        errors.append(key + ": new claim overlaps a mapped passage")
                        break
            seen_after.add(quote)
        reason = item.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            errors.append(key + ": new claim requires a reason")
        check_evidence(key, item, root, cache, errors)
    return {"status": "BLOCKED" if errors else "STRUCTURAL_PASS",
            "errors": errors, "changed_claims_for_semantic_review": review,
            "tracked_claims": len(expected),
            "new_claim_inventory_declared": "new_claims" in mapping,
            "new_claims_for_semantic_review": sorted(additions),
            "scope": "literal provenance and inventory accounting only; undeclared claims, coverage and entailment require review"}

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
