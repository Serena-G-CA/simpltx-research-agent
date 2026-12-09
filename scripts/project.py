"""Local, single-writer research task ledger. No model API or automatic commands."""
import argparse
import json
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

try:
    from .audit import sha256
except ImportError:
    from audit import sha256

STATES = {"PENDING", "RUNNING", "BLOCKED", "FAILED", "DONE"}
TRANSITIONS = {
    "PENDING": {"RUNNING", "BLOCKED"},
    "RUNNING": {"BLOCKED", "FAILED", "DONE"},
    "BLOCKED": {"RUNNING"},
    "FAILED": {"RUNNING"},
    "DONE": set(),
}

def now():
    return datetime.now(timezone.utc).isoformat()

def nonempty(value):
    return isinstance(value, str) and bool(value.strip())

def artifact(root, rel):
    if not nonempty(rel):
        raise ValueError("artifact path required")
    target = (root / rel).resolve()
    if Path(rel).is_absolute() or not target.is_relative_to(root):
        raise ValueError("artifact path escapes project")
    if not target.is_file():
        raise ValueError("artifact missing: " + rel)
    return {"path": target.relative_to(root).as_posix(), "sha256": sha256(target)}

def validate_plan(plan):
    if not isinstance(plan, dict) or not nonempty(plan.get("goal")):
        raise ValueError("plan requires goal")
    tasks = plan.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("plan requires tasks")
    ids = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError("task must be object")
        tid = task.get("id")
        if not isinstance(tid, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", tid) or tid in ids:
            raise ValueError("invalid or duplicate task ID")
        ids.add(tid)
        if not nonempty(task.get("objective")) or not nonempty(task.get("acceptance")):
            raise ValueError("task requires objective and acceptance")
        deps = task.get("depends_on", [])
        if not isinstance(deps, list) or not all(isinstance(x, str) for x in deps) or len(set(deps)) != len(deps):
            raise ValueError("invalid dependencies")
    graph = {t["id"]: t.get("depends_on", []) for t in tasks}
    remaining = set(ids)
    resolved = set()
    if any(d not in ids for deps in graph.values() for d in deps):
        raise ValueError("unknown dependency")
    while remaining:
        ready = {tid for tid in remaining if set(graph[tid]) <= resolved}
        if not ready:
            raise ValueError("dependency cycle")
        remaining -= ready
        resolved |= ready

def write_state(path, state):
    # Atomic replacement for interruption safety, not a multi-writer lock.
    fd, tmp = tempfile.mkstemp(prefix=".state-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(state, stream, indent=2, ensure_ascii=False, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def init(path, plan):
    validate_plan(plan)
    if path.exists():
        raise ValueError("state already exists; do not overwrite research history")
    state = {"schema_version": 1, "goal": plan["goal"], "created_at": now(),
             "tasks": [dict(id=t["id"], objective=t["objective"], acceptance=t["acceptance"],
                            depends_on=t.get("depends_on", []), status="PENDING", evidence=[], note="")
                       for t in plan["tasks"]], "history": []}
    write_state(path, state)
    return state

def load(path):
    state = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(state, dict) or state.get("schema_version") != 1:
        raise ValueError("unsupported state schema")
    validate_plan(state)
    if not isinstance(state.get("history"), list):
        raise ValueError("invalid history")
    for task in state["tasks"]:
        if task.get("status") not in STATES or not isinstance(task.get("evidence"), list):
            raise ValueError("invalid task status/evidence")
        if task["status"] == "DONE" and (not task["evidence"] or not nonempty(task.get("note"))):
            raise ValueError("DONE requires evidence and acceptance rationale")
        if task["status"] != "DONE" and task["evidence"]:
            raise ValueError("only DONE tasks may carry accepted evidence")
        for item in task["evidence"]:
            if not isinstance(item, dict) or not nonempty(item.get("path")) or not isinstance(item.get("sha256"), str) or not re.fullmatch(r"[0-9a-f]{64}", item["sha256"]):
                raise ValueError("invalid evidence entry")
    return state

def verify(path, state=None):
    state = load(path) if state is None else state
    root = path.resolve().parent
    tasks = {t["id"]: t for t in state["tasks"]}
    errors = []
    for t in tasks.values():
        if t["status"] in {"RUNNING", "DONE"} and any(tasks[d]["status"] != "DONE" for d in t["depends_on"]):
            errors.append(t["id"] + ": dependency incomplete")
        for item in t["evidence"]:
            try:
                actual = artifact(root, item["path"])
                if actual != item:
                    errors.append(t["id"] + ": evidence changed: " + item["path"])
            except (OSError, ValueError) as exc:
                errors.append(t["id"] + ": " + str(exc))
    return errors

def transition(path, tid, status, note, evidence=()):
    state = load(path)
    errors = verify(path, state)
    if errors:
        raise ValueError("; ".join(errors))
    tasks = {t["id"]: t for t in state["tasks"]}
    if tid not in tasks:
        raise ValueError("unknown task")
    task = tasks[tid]
    previous = task["status"]
    if status not in TRANSITIONS[previous]:
        raise ValueError("illegal transition: " + previous + " -> " + status)
    if not nonempty(note):
        raise ValueError("transition requires rationale")
    if status in {"RUNNING", "DONE"} and any(tasks[d]["status"] != "DONE" for d in task["depends_on"]):
        raise ValueError("dependencies not complete")
    if status == "DONE":
        if not evidence:
            raise ValueError("DONE requires evidence")
        items = [artifact(path.resolve().parent, p) for p in evidence]
        if len({x["path"] for x in items}) != len(items):
            raise ValueError("duplicate evidence")
        if any(x["path"] == path.name for x in items):
            raise ValueError("state cannot serve as its own evidence")
        task["evidence"] = items
    elif evidence:
        raise ValueError("evidence is only accepted on DONE")
    task["status"], task["note"] = status, note
    state["history"].append({"at": now(), "task": tid, "from": previous, "to": status, "note": note})
    write_state(path, state)
    return state

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("init")
    p.add_argument("state", type=Path)
    p.add_argument("plan", type=Path)
    for action in ("status", "verify"):
        p = sub.add_parser(action)
        p.add_argument("state", type=Path)
    p = sub.add_parser("advance")
    p.add_argument("state", type=Path)
    p.add_argument("task")
    p.add_argument("status", choices=sorted(STATES))
    p.add_argument("--note", required=True)
    p.add_argument("--evidence", action="append", default=[])
    a = parser.parse_args()
    try:
        if a.action == "init":
            state = init(a.state, json.loads(a.plan.read_text(encoding="utf-8")))
        elif a.action == "advance":
            state = transition(a.state, a.task, a.status, a.note, a.evidence)
        else:
            state = load(a.state)
        errors = verify(a.state, state)
        if errors:
            raise ValueError("; ".join(errors))
        if a.action == "verify":
            print("PASS: task dependencies and recorded evidence hashes only")
        else:
            print(json.dumps(state, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, TypeError, KeyError, RuntimeError) as exc:
        print("FAIL:", exc)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
