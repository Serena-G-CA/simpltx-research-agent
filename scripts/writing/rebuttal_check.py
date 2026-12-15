"""Validate declared rebuttal coverage, not scientific truth."""
import argparse
import json
from pathlib import Path


def validate(document):
    errors = []
    if not isinstance(document, dict):
        return ["ledger must be an object"]
    expected = document.get("concern_ids")
    rows = document.get("responses")
    if not isinstance(expected, list) or not expected or any(
        not isinstance(x, str) or not x.strip() for x in expected
    ):
        return ["concern_ids must be a nonempty list of nonblank strings"]
    if len(set(expected)) != len(expected):
        errors.append("duplicate expected concern IDs")
    if not isinstance(rows, list):
        return errors + ["responses must be a list"]
    seen = set()
    for i, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"row {i}: must be an object")
            continue
        key = row.get("id")
        if not isinstance(key, str) or not key.strip():
            errors.append(f"row {i}: missing ID")
            continue
        if key in seen:
            errors.append(f"{key}: duplicate response")
        seen.add(key)
        if key not in expected:
            errors.append(f"{key}: unexpected concern")
        def present(field):
            return isinstance(row.get(field), str) and bool(row[field].strip())
        for field in ("concern", "answer", "limitation"):
            if not present(field):
                errors.append(f"{key}: missing {field}")
        position = row.get("position")
        if position not in ("agree", "correct", "narrow", "unresolved"):
            errors.append(f"{key}: invalid position")
        status = row.get("evidence_status")
        if status not in ("existing", "newly_verified", "planned", "unavailable"):
            errors.append(f"{key}: invalid evidence status")
        if status in ("existing", "newly_verified") and not present("evidence_locator"):
            errors.append(f"{key}: missing evidence locator")
        completed = row.get("claims_completed_evidence")
        if type(completed) is not bool:
            errors.append(f"{key}: declare claims_completed_evidence as boolean")
        elif completed and status not in ("existing", "newly_verified"):
            errors.append(f"{key}: completed evidence requires verified status")
        edit = row.get("edit_status")
        if edit not in ("completed", "planned", "none"):
            errors.append(f"{key}: invalid edit status")
        elif not present("edit_locator" if edit != "none" else "no_edit_rationale"):
            errors.append(f"{key}: missing edit locator or rationale")
    for key in sorted(set(expected) - seen):
        errors.append(f"{key}: missing response")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args(argv)
    try:
        errors = validate(json.loads(args.ledger.read_text(encoding="utf-8")))
    except (OSError, UnicodeError, ValueError) as exc:
        errors = [str(exc)]
    print(json.dumps({"errors": errors, "valid": not errors,
                      "scope": "declared coverage and status only; manual evidence review required"}, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
