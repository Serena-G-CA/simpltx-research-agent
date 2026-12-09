"""Build a reproducible local submission ZIP from a trusted, compiled paper.

No automatic submission or claim of venue compliance.
"""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

ALLOWED={".tex",".bib",".bst",".cls",".sty",".pdf",".png",".jpg",".jpeg",".svg",".eps",".csv",".md"}
def bundle(root,out,venue,page_limit=None):
    root=Path(root).resolve();out=Path(out).resolve()
    if out.is_relative_to(root) or out.exists(): raise ValueError("fresh output outside source required")
    if not isinstance(venue,str) or not venue.strip(): raise ValueError("venue required")
    if page_limit is not None and (type(page_limit) is not int or not 1<=page_limit<=100): raise ValueError("invalid page limit")
    pdf=root/"main.pdf";tex=root/"main.tex"
    if not pdf.is_file() or not tex.is_file(): raise ValueError("main.tex and main.pdf required")
    files={}
    for p in sorted(root.rglob("*")):
        if p.is_symlink(): raise ValueError("symlink not permitted")
        if not p.is_file() or p.suffix.lower() not in ALLOWED: continue
        if any(x.startswith(".") for x in p.relative_to(root).parts): continue
        if p.stat().st_size>50_000_000: raise ValueError("file too large")
        files[p.relative_to(root).as_posix()]=p.read_bytes()
    if sum(map(len,files.values()))>150_000_000: raise ValueError("archive budget")
    if not files["main.pdf"].startswith(b"%PDF-"): raise ValueError("invalid PDF signature")
    pages=None
    try:
        from pypdf import PdfReader
        import io
        pages=len(PdfReader(io.BytesIO(files["main.pdf"])).pages)
    except ImportError: pass
    status="MANUAL_REVIEW_REQUIRED"
    if pages is not None and page_limit is not None and pages>page_limit: status="PAGE_LIMIT_EXCEEDED"
    manifest={"venue":venue,"page_count":pages,"page_limit":page_limit,"status":status,"files":{k:hashlib.sha256(v).hexdigest() for k,v in files.items()},"scope":"total PDF page count only; anonymization, visual and scientific checks required"}
    with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted({**files,"submission-manifest.json":json.dumps(manifest,indent=2).encode()}.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("root",type=Path);p.add_argument("out",type=Path);p.add_argument("--venue",required=True);p.add_argument("--page-limit",type=int)
    a=p.parse_args();print(json.dumps(bundle(a.root,a.out,a.venue,a.page_limit),indent=2))
if __name__=="__main__": main()
