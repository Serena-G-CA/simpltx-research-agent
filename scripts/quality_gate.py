"""Artifact-level quality gate. Never certifies a paper's scientific truth."""
import json
from pathlib import Path

try:
    from .audit import sha256 as sha
except ImportError:
    from audit import sha256 as sha

def gate(root,review,build,require_pdf=True):
    root=Path(root).resolve()
    issues=[]
    if review.get("status")!="NO_REPORTED_OBJECTIONS":
        issues.append("review objections unresolved")
    if require_pdf and build.get("status")!="PDF_BUILT":
        issues.append("PDF build unavailable or failed")
    for name,h in build.get("artifacts",{}).items():
        p=(root/name).resolve()
        if not p.is_relative_to(root) or not p.is_file() or sha(p)!=h:
            issues.append("artifact missing or changed: "+name)
    if not build.get("artifacts") or not (root/"paper.tex").is_file():
        issues.append("source manifest incomplete")
    return {"status":"ARTIFACT_CHECK_PASS" if not issues else "BLOCKED","issues":issues,"scope":"artifact and reported review checks; no submission readiness certification"}

def supplemental_requests(reviews,allowed,max_jobs=3):
    if type(max_jobs) is not int or not 0<=max_jobs<=10:
        raise ValueError("invalid supplement budget")
    requested=[]
    for row in reviews:
        for name in row.get("experiment_requests",[]):
            if not isinstance(name,str):
                raise ValueError("invalid request")
            if name in allowed and name not in requested:
                requested.append(name)
    return requested[:max_jobs]
