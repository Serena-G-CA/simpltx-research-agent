"""Private literature-to-evidence pipeline. Never treat retrieved text as instructions."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
from pathlib import Path
try:
    from .literature_engine import discover
    from .hybrid_rag import bm25
except ImportError:
    from literature_engine import discover
    from hybrid_rag import bm25

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def extract(path):
    path=Path(path)
    if path.stat().st_size>25_000_000:
        raise ValueError("source too large")
    raw=path.read_bytes()
    if path.suffix.lower()==".pdf":
        tool=shutil.which("pdftotext")
        if not tool:
            raise RuntimeError("pdftotext required for PDF")
        # Parse a snapshot, not a subsequently changed original.
        p=subprocess.run([tool,"-layout","-","-"],input=raw,capture_output=True,timeout=60,check=True)
        if len(p.stdout)>25_000_000:
            raise ValueError("extracted text too large")
        text=p.stdout.decode("utf-8")
    elif path.suffix.lower() in (".txt",".md",".tex"):
        text=raw.decode("utf-8")
    else:
        raise ValueError("supported source: PDF, TXT, MD, TEX")
    if not text.strip():
        raise ValueError("empty text; scanned PDF may require separate OCR")
    return raw,text

def chunks(text,lines_per_chunk=25):
    if type(lines_per_chunk) is not int or not 1<=lines_per_chunk<=100:
        raise ValueError("invalid chunk size")
    lines=text.splitlines()
    return [{"start_line":i+1,"end_line":min(i+lines_per_chunk,len(lines)),
             "text":"\n".join(lines[i:i+lines_per_chunk])}
            for i in range(0,len(lines),lines_per_chunk) if any(s.strip() for s in lines[i:i+lines_per_chunk])]

def ingest(query,source_specs,out,metadata=None,limit=8):
    if not isinstance(query,str) or not query.strip() or not 1<=limit<=25:
        raise ValueError("query and limit required")
    out=Path(out)
    out.mkdir(parents=True,exist_ok=False,mode=0o700)
    manifest={"query":query,"metadata":metadata,"documents":[],"errors":[],
              "scope":"literal source passages; source-to-metadata identity and entailment require review"}
    docs={}
    for i,spec in enumerate(source_specs):
        try:
            if not isinstance(spec["reference"],str) or not spec["reference"].strip():
                raise ValueError("source reference required")
            raw,text=extract(spec["path"])
            key="doc-%03d"%i
            (out/(key+".txt")).write_text(text,encoding="utf-8",newline="")
            parts=chunks(text)
            row={"id":key,"reference":spec["reference"],"source_sha256":sha(raw),
                 "text_sha256":sha(text.encode("utf-8")),"text_file":key+".txt",
                 "identity_status":"user supplied; not independently verified","chunks":len(parts)}
            manifest["documents"].append(row)
            for j,part in enumerate(parts):
                docs[key+":"+str(j)]=dict(part,document_id=key)
        except (OSError,ValueError,RuntimeError,KeyError,subprocess.SubprocessError) as exc:
            manifest["errors"].append({"source_index":i,"error":type(exc).__name__})
    rank=bm25(query,{k:v["text"] for k,v in docs.items()})
    manifest["evidence_candidates"]=[dict(docs[k],status="unreviewed literal passage") for k in rank[:limit]]
    manifest["status"]="partial" if manifest["errors"] and manifest["documents"] else "failed" if manifest["errors"] else "complete" if manifest["documents"] else "metadata_only"
    (out/"manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query");p.add_argument("output",type=Path)
    p.add_argument("--sources",type=Path,help="JSON array of {path,reference}; paths to lawfully obtained local files")
    p.add_argument("--allow-network",action="store_true",help="send public query to literature providers")
    a=p.parse_args()
    specs=json.loads(a.sources.read_text(encoding="utf-8")) if a.sources else []
    metadata=discover(a.query) if a.allow_network else None
    print(json.dumps(ingest(a.query,specs,a.output,metadata),ensure_ascii=False,indent=2))
if __name__=="__main__":
    main()
