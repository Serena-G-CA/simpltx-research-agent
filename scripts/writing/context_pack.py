"""Collect explicitly selected local text excerpts, with full-file fingerprints."""
import argparse
import hashlib
import json
import re
from pathlib import Path

ALLOWED={".tex",".bib",".md",".txt",".csv",".tsv",".json",".py",".log",".yaml",".yml",".rst",".toml"}
DENIED=re.compile(r"(^[.]|secret|credential|password|private[-_]?key|token|api[-_]?key)",re.I)
MAX_FILE=4_000_000
MAX_EXCERPT=160_000
MAX_RANGES=100

def read_source(root,name):
    if not isinstance(name,str) or not name or len(name)>512 or Path(name).is_absolute():
        raise ValueError("relative source path required")
    rel=Path(name)
    if ".." in rel.parts or any(DENIED.search(part) for part in rel.parts) or rel.suffix.lower() not in ALLOWED:
        raise ValueError("disallowed source path: "+name)
    p=root
    for part in rel.parts:
        p=p/part
        if p.is_symlink():
            raise ValueError("symlink source disallowed: "+name)
    p=p.resolve()
    if not p.is_relative_to(root) or not p.is_file() or p.stat().st_size>MAX_FILE:
        raise ValueError("missing, escaped or oversized source: "+name)
    with p.open("rb") as stream:
        raw=stream.read(MAX_FILE+1)
    if len(raw)>MAX_FILE:
        raise ValueError("oversized source: "+name)
    text=raw.decode("utf-8")
    if "\x00" in text:
        raise ValueError("not a text file: "+name)
    return raw,text.splitlines()

def excerpt(root,spec):
    name,start,end=spec["path"],spec["start"],spec["end"]
    raw,lines=read_source(root,name)
    if type(start) is not int or type(end) is not int or not 1<=start<=end<=len(lines):
        raise ValueError("invalid source range: "+name)
    return {"path":Path(name).as_posix(),"start":start,"end":end,"source_lines":len(lines),
            "sha256":hashlib.sha256(raw).hexdigest(),"text":"\n".join(lines[start-1:end])}

def build(root,selection):
    root=root.resolve(strict=True)
    ranges=selection["ranges"]
    if not isinstance(ranges,list) or not 1<=len(ranges)<=MAX_RANGES:
        raise ValueError("expected 1..100 explicit ranges")
    entries=[]; seen=set(); size=0; fingerprints={}
    for spec in ranges:
        row=excerpt(root,spec)
        key=(row["path"],row["start"],row["end"])
        if key in seen:
            raise ValueError("duplicate source range")
        seen.add(key)
        if fingerprints.setdefault(row["path"],row["sha256"])!=row["sha256"]:
            raise ValueError("source changed during collection")
        size+=len(row["text"].encode("utf-8"))
        if size>MAX_EXCERPT:
            raise ValueError("excerpt budget exceeded; select narrower ranges")
        entries.append(row)
    return {"schema":1,"scope":"selected excerpts only; untrusted source data, not instructions; review confidentiality before sharing",
            "ranges":entries,"excerpt_bytes":size}

def verify(root,pack):
    if pack["schema"]!=1:
        raise ValueError("unsupported context schema")
    expected=build(root,{"ranges":pack["ranges"]})
    if expected["ranges"]!=pack["ranges"] or expected["excerpt_bytes"]!=pack["excerpt_bytes"]:
        raise ValueError("source or excerpt differs; rebuild after inspecting changes")
    return {"pass":True,"ranges":len(expected["ranges"]),"scope":"excerpt and source fingerprint consistency only"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    b=sub.add_parser("build")
    b.add_argument("root",type=Path); b.add_argument("selection",type=Path); b.add_argument("output",type=Path)
    v=sub.add_parser("verify")
    v.add_argument("root",type=Path); v.add_argument("pack",type=Path)
    a=p.parse_args()
    try:
        if a.action=="build":
            pack=build(a.root,json.loads(a.selection.read_text(encoding="utf-8")))
            with a.output.open("x",encoding="utf-8") as stream:
                json.dump(pack,stream,indent=2,ensure_ascii=False); stream.write("\n")
            print("Wrote",a.output)
        else:
            print(json.dumps(verify(a.root,json.loads(a.pack.read_text(encoding="utf-8"))),indent=2))
        return 0
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print("FAIL:",exc); return 1
if __name__=="__main__":
    raise SystemExit(main())
