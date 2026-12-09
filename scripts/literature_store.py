"""Private persistent SQLite passage index and bounded arXiv PDF acquisition."""
import argparse
import hashlib
import json
import re
import sqlite3
import urllib.request
from pathlib import Path
try:
    from .literature_pipeline import extract, chunks
    from .hybrid_rag import bm25
except ImportError:
    from literature_pipeline import extract, chunks
    from hybrid_rag import bm25

def connect(db):
    c=sqlite3.connect(db)
    c.execute("PRAGMA foreign_keys=ON")
    c.executescript("""
    CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY, reference TEXT NOT NULL,
      source_sha TEXT NOT NULL, text_sha TEXT NOT NULL, content TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS passages(doc TEXT REFERENCES documents(id), ordinal INTEGER,
      start_line INTEGER, end_line INTEGER, content TEXT NOT NULL, PRIMARY KEY(doc,ordinal));
    """)
    return c

def add(db,path,reference):
    if not isinstance(reference,str) or not reference.strip():
        raise ValueError("reference required")
    raw,txt=extract(path)
    source_sha=hashlib.sha256(raw).hexdigest()
    text_sha=hashlib.sha256(txt.encode()).hexdigest()
    key=hashlib.sha256(json.dumps([reference,source_sha,text_sha]).encode()).hexdigest()
    parts=chunks(txt)
    c=connect(db)
    try:
        with c:
            c.execute("INSERT OR IGNORE INTO documents VALUES(?,?,?,?,?)",(key,reference,source_sha,text_sha,txt))
            c.executemany("INSERT OR IGNORE INTO passages VALUES(?,?,?,?,?)",[(key,i,p["start_line"],p["end_line"],p["text"]) for i,p in enumerate(parts)])
    finally:
        c.close()
    return {"id":key,"source_sha256":source_sha,"text_sha256":text_sha,"passages":len(parts)}

def search(db,query,limit=8):
    if not isinstance(query,str) or not query.strip() or type(limit) is not int or not 1<=limit<=50:
        raise ValueError("query and limit 1..50 required")
    c=connect(db)
    try:
        rows=c.execute("SELECT p.doc,p.ordinal,p.start_line,p.end_line,p.content,d.reference,d.text_sha,d.source_sha FROM passages p JOIN documents d ON d.id=p.doc ORDER BY p.doc,p.ordinal LIMIT 50001").fetchall()
        if len(rows)>50000:
            raise ValueError("local index exceeds 50000 passage search cap")
    finally:
        c.close()
    by={f"{x[0]}:{x[1]}":x for x in rows}
    return [{"document":x[0],"start_line":x[2],"end_line":x[3],"text":x[4],"reference":x[5],"text_sha256":x[6],"source_sha256":x[7],"status":"unreviewed passage"} for x in (by[k] for k in bm25(query,{k:x[4] for k,x in by.items()})[:limit])]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def fetch_pdf(url):
    opener=urllib.request.build_opener(NoRedirect())
    req=urllib.request.Request(url,headers={"User-Agent":"SIMPLTX Research Agent/0.12"})
    with opener.open(req,timeout=30) as response:
        return response.read(25_000_001)

def arxiv_download(identifier,output,transport=fetch_pdf):
    if not re.fullmatch(r"(?:\d{4}\.\d{4,5}|[a-z][a-z.-]*/\d{7})v[1-9]\d*",identifier):
        raise ValueError("explicit versioned arXiv identifier required")
    url="https://arxiv.org/pdf/"+identifier
    raw=transport(url)
    if not isinstance(raw,bytes) or not raw.startswith(b"%PDF-") or len(raw)>25_000_000:
        raise ValueError("invalid or oversized PDF")
    path=Path(output)
    with path.open("xb") as f:
        f.write(raw)
    return {"url":url,"sha256":hashlib.sha256(raw).hexdigest(),"path":str(path),"scope":"publicly accessible arXiv PDF; redistribution rights not established"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("add");a.add_argument("db",type=Path);a.add_argument("source",type=Path);a.add_argument("reference")
    s=sub.add_parser("search");s.add_argument("db",type=Path);s.add_argument("query");s.add_argument("--limit",type=int,default=8)
    d=sub.add_parser("arxiv");d.add_argument("db",type=Path);d.add_argument("identifier");d.add_argument("output",type=Path);d.add_argument("--allow-network",action="store_true")
    x=p.parse_args()
    if x.action=="add": result=add(x.db,x.source,x.reference)
    elif x.action=="search": result=search(x.db,x.query,x.limit)
    else:
        if not x.allow_network:p.error("--allow-network required")
        downloaded=arxiv_download(x.identifier,x.output)
        result={"download":downloaded,"index":add(x.db,x.output,downloaded["url"])}
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
