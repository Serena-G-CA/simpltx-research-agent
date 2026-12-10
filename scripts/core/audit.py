"""Dependency-free structural checks. These are not scientific validation."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

STATUSES = {"observed", "derived", "reported", "hypothesized", "not verified"}
FIELDS = {"claim_id", "claim", "status", "source", "locator", "limitations"}

def audit_skill(root):
    errors = []
    skill = root / "SKILL.md"
    if not skill.is_file():
        return ["missing SKILL.md"]
    body = skill.read_text(encoding="utf-8")
    if not body.startswith("---\n") or not re.search(r"^name: simpltx-research-agent$", body, re.M):
        errors.append("invalid skill front matter/name")
    if not re.search(r"^description: .+", body, re.M):
        errors.append("missing description")
    for target in sorted({p.rstrip(".") for p in re.findall(r"(?:references|templates)/[\w.-]+", body)}):
        if not (root / target).is_file():
            errors.append("missing referenced file: " + target)
    for path in ("README.md", "evals/cases.json", "scripts/core/audit.py"):
        if not (root / path).is_file():
            errors.append("missing required file: " + path)
    return errors

def audit_claims(path):
    errors, seen = [], set()
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if not FIELDS.issubset(reader.fieldnames or []):
            return ["missing claim ledger columns"]
        for i, row in enumerate(reader, 2):
            if None in row or any(row.get(k) is None for k in FIELDS):
                errors.append(f"row {i}: malformed CSV")
                continue
            cid = row["claim_id"].strip()
            status = row["status"].strip().lower()
            if not cid or cid in seen or not row["claim"].strip():
                errors.append(f"row {i}: empty or duplicate ID/claim")
            seen.add(cid)
            if status not in STATUSES:
                errors.append(f"row {i}: invalid status")
            if status in {"observed", "derived", "reported"} and not all(row[k].strip() for k in ("source", "locator")):
                errors.append(f"row {i}: supported claim needs source and locator")
            if status in {"hypothesized", "not verified"} and not row["limitations"].strip():
                errors.append(f"row {i}: uncertain claim needs limitations")
    if not seen:
        errors.append("no claim rows; template is not evidence")
    return errors

def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def snapshot_files(root, *, symlink_error="symlink in package", empty_error="empty package"):
    root = Path(root)
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(symlink_error)
        if path.is_file():
            files[path.relative_to(root).as_posix()] = sha256(path)
    if not files:
        raise ValueError(empty_error)
    return files


def audit_run(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return ["manifest must be an object"]
    errors = []
    if not isinstance(data.get("run_id"), str) or data["run_id"].strip() in ("", "replace-me"):
        errors.append("missing real run_id")
    status = data.get("status")
    code = data.get("exit_code")
    if status not in ("PASS", "FAIL", "NOT_RUN"):
        errors.append("invalid run status")
    if status == "PASS" and (type(code) is not int or code != 0):
        errors.append("PASS requires exit code 0")
    if status == "FAIL" and (type(code) is not int or code == 0):
        errors.append("FAIL requires nonzero exit code")
    if status == "NOT_RUN":
        errors.append("run was not executed; cannot verify success")
    command = data.get("command")
    if not isinstance(command, list) or not command or not all(isinstance(x, str) and x for x in command):
        errors.append("command must be a nonempty argv list")
    if not isinstance(data.get("environment"), dict) or not data["environment"]:
        errors.append("missing environment metadata")
    if not isinstance(data.get("seeds"), list):
        errors.append("seeds must be a list; use empty for deterministic runs")
    root = path.resolve().parent
    for group in ("inputs", "outputs"):
        items = data.get(group)
        if not isinstance(items, list):
            errors.append(f"{group} must be a list")
            continue
        if group == "outputs" and status == "PASS" and not items:
            errors.append("PASS requires at least one output artifact")
        seen_paths = set()
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("path"), str) or not isinstance(item.get("sha256"), str):
                errors.append(f"invalid {group} artifact")
                continue
            rel = Path(item["path"])
            target = (root / rel).resolve()
            if rel.is_absolute() or not target.is_relative_to(root):
                errors.append("artifact path escapes manifest directory")
            elif target in seen_paths:
                errors.append("duplicate artifact: " + str(rel))
            elif not target.is_file():
                errors.append("artifact missing: " + str(rel))
            elif sha256(target) != item["sha256"].lower():
                errors.append("hash mismatch: " + str(rel))
            seen_paths.add(target)
    if status == "FAIL":
        errors.append("run reported failure; cannot verify success")
    return errors

def locate(path,quote,expected_sha=None):
    if not isinstance(quote,str) or not quote.strip() or len(quote)>20000:
        raise ValueError("nonempty quote up to 20000 chars")
    with Path(path).open('rb') as stream:
        raw=stream.read(20_000_001)
    if len(raw)>20_000_000:
        raise ValueError("source exceeds size limit")
    sha=hashlib.sha256(raw).hexdigest()
    if expected_sha is not None and sha!=expected_sha:
        return {"status":"hash_mismatch","sha256":sha,"matches":[],"entailment":"not assessed"}
    text=raw.decode("utf-8")
    matches=[];start=0
    while True:
        i=text.find(quote,start)
        if i<0:break
        j=i+len(quote)
        matches.append({"start_line":text.count("\n",0,i)+1,"end_line":text.count("\n",0,j-1)+1,"start_char":i,"end_char":j})
        start=i+1
        if len(matches)>=100:
            break
    return {"status":"exact_match" if matches else "not_found","sha256":sha,"matches":matches,
            "match_cap":100,"entailment":"not assessed","scope":"local source identity and literal location only"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=("skill", "claims", "run", "locate"))
    parser.add_argument("path", type=Path)
    parser.add_argument("quote", nargs="?")
    parser.add_argument("--sha256")
    args = parser.parse_args()
    if args.kind == "locate":
        if args.quote is None:
            parser.error("locate requires a quotation")
        try:
            result = locate(args.path, args.quote, args.sha256)
        except (OSError, ValueError) as exc:
            print("FAIL:", exc)
            return 1
        print(json.dumps(result, indent=2))
        return int(result["status"] != "exact_match")
    if args.quote is not None or args.sha256 is not None:
        parser.error("quote and --sha256 require locate")
    try:
        errors = {"skill": audit_skill, "claims": audit_claims, "run": audit_run}[args.kind](args.path)
    except (OSError, ValueError, TypeError, RuntimeError) as exc:
        errors = [str(exc)]
    for error in errors:
        print("FAIL:", error)
    if not errors:
        print("PASS: structural checks only; scientific validity not established")
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
