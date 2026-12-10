"""Local SQLite research memory; evidence references are not scientific certification."""
import argparse
import json
import os
import re
import sqlite3
from pathlib import Path

from scripts.core.audit import sha256 as digest

def connect(db):
    db=Path(db)
    if db.is_symlink():
        raise ValueError("memory database cannot be a symlink")
    if not db.exists():
        fd=os.open(db,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    con=sqlite3.connect(db)
    con.execute("CREATE TABLE IF NOT EXISTS notes (id INTEGER PRIMARY KEY, project TEXT NOT NULL, claim TEXT NOT NULL, status TEXT NOT NULL, evidence TEXT NOT NULL, sha TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP)")
    return con

def add(db,project,claim,status,evidence):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",project) or not isinstance(claim,str) or not 1<=len(claim.strip())<=20000:
        raise ValueError("valid project and claim required")
    if status not in ("hypothesis","observed","contradicted","unresolved"):
        raise ValueError("invalid status")
    evidence=Path(evidence).resolve()
    if not evidence.is_file():
        raise ValueError("evidence file required")
    con=connect(db)
    try:
        with con:
            cur=con.execute("INSERT INTO notes(project,claim,status,evidence,sha) VALUES(?,?,?,?,?)",(project,claim,status,str(evidence),digest(evidence)))
            return cur.lastrowid
    finally:
        con.close()

def search(db,query,projects,limit=20,verified_only=False):
    if not isinstance(projects,list) or not projects or any(not re.fullmatch(r"[A-Za-z0-9_-]{1,100}",p) for p in projects):
        raise ValueError("explicit project scope required")
    if type(limit) is not int or not 1<=limit<=100:
        raise ValueError("limit 1..100")
    terms=set(re.findall(r"\w+",query.casefold()))
    if not terms:
        raise ValueError("nonempty search required")
    con=connect(db)
    try:
        sql="SELECT id,project,claim,status,evidence,sha FROM notes WHERE project IN ("+",".join("?" for _ in projects)+")"
        rows=[]
        for i,p,c,s,e,h in con.execute(sql,projects):
            relevance=len(terms & set(re.findall(r"\w+",c.casefold())))
            if not relevance:continue
            path=Path(e)
            try: integrity="MATCH" if path.is_file() and digest(path)==h else "STALE"
            except OSError: integrity="UNAVAILABLE"
            if verified_only and integrity!="MATCH":continue
            rows.append({"id":i,"project":p,"claim":c,"status":s,"evidence":e,"sha256":h,"integrity":integrity,"relevance":relevance})
        return sorted(rows,key=lambda r:(-r["relevance"],-r["id"]))[:limit]
    finally:
        con.close()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("db");s=p.add_subparsers(dest="action",required=True)
    a=s.add_parser("add");a.add_argument("project");a.add_argument("claim");a.add_argument("status");a.add_argument("evidence")
    q=s.add_parser("search");q.add_argument("query");q.add_argument("--project",action="append",required=True);q.add_argument("--verified-only",action="store_true")
    x=p.parse_args()
    print(json.dumps(add(x.db,x.project,x.claim,x.status,x.evidence) if x.action=="add" else search(x.db,x.query,x.project,verified_only=x.verified_only),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
