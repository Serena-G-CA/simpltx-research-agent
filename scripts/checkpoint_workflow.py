"""Checkpointed stages with hash-verified outputs and preserved failed attempts."""
import json
import hashlib
from pathlib import Path
try:
    from .project import write_state
except ImportError:
    from project import write_state

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def snapshot(root):
    rows={}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():raise ValueError("symlink output")
        if p.is_file():rows[p.relative_to(root).as_posix()]=digest(p)
    if not rows:raise ValueError("empty stage output")
    return rows

def verify_completed(root, state):
    for name, row in state["stages"].items():
        if row["status"] != "DONE":
            continue
        work = root / row["directory"]
        if (work.parent != root or work.is_symlink()
                or not work.resolve().is_relative_to(root)
                or not work.name.startswith(name + "-attempt-")
                or snapshot(work) != row["hashes"]):
            raise ValueError("completed stage artifacts changed: " + name)

def run(root,identity,stages,resume=False):
    root=Path(root).resolve();statefile=root/"checkpoint.json"
    names=list(stages)
    if not names or any(not isinstance(n,str) or not n.isidentifier() for n in names):
        raise ValueError("stage identifiers required")
    if resume:
        state=json.loads(statefile.read_text())
        if state["identity"]!=identity or state["order"]!=names:
            raise ValueError("workflow identity changed")
        verify_completed(root, state)
    else:
        root.mkdir(parents=True,exist_ok=False,mode=0o700)
        state={"identity":identity,"order":names,"stages":{},"status":"RUNNING"}
        write_state(statefile,state)
    for name,fn in stages.items():
        if state["stages"].get(name,{}).get("status")=="DONE":continue
        attempt=1+len(list(root.glob(name+"-attempt-*")))
        work=root/f"{name}-attempt-{attempt:03d}";work.mkdir()
        row={"status":"RUNNING","directory":work.name}
        state["stages"][name]=row;state["status"]="RUNNING";write_state(statefile,state)
        try:
            verify_completed(root, state)
            previous={k:root/v["directory"] for k,v in state["stages"].items() if v["status"]=="DONE"}
            result=fn(work,previous)
            verify_completed(root, state)
            if not isinstance(result,dict) or result.get("ok") is not True:
                raise RuntimeError("stage did not satisfy acceptance contract")
            (work/"stage-result.json").write_text(json.dumps(result,indent=2))
            row.update(status="DONE",hashes=snapshot(work))
        except Exception as exc:
            row.update(status="FAILED",error=type(exc).__name__)
            state["status"]="BLOCKED";write_state(statefile,state);return state
        write_state(statefile,state)
    state["status"]="COMPLETE";write_state(statefile,state);return state
