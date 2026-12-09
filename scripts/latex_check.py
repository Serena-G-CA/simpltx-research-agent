"""Conservative static preflight for literal local LaTeX projects. Never executes TeX."""
import argparse
import json
import re
from pathlib import Path

COMMAND=re.compile(r"\\(input|include|bibliography|addbibresource|label|ref|eqref|autoref|cref|Cref|cite[a-zA-Z]*|includegraphics)\s*\*?\s*(?:\[[^\]\n]*\]\s*){0,2}\{([^{}\n]*)\}")
BIBKEY=re.compile(r"(?mi)^\s*@(?!comment\b|preamble\b|string\b)[A-Za-z]+\s*[\{\(]\s*([^,\s]+)\s*,")

def strip_comments(text):
    return "\n".join(re.split(r"(?<!\\)%", line, maxsplit=1)[0] for line in text.split("\n"))

def check(entry):
    entry=entry.resolve()
    root=entry.parent
    errors=[]; warnings=[]; seen=set(); active=set()
    labels={}; refs=[]; cites=[]; bibs=set(); graphics=[]; keys={}
    def issue(target,code,where,value):
        target.append(dict(code=code,location=where,value=value))
    def resolve(name,exts,where):
        if not name or any(c in name for c in "\\#{}") or Path(name).is_absolute():
            issue(warnings,"unsupported_path",where,name); return None
        p=Path(name)
        candidates=[p] if p.suffix else [Path(name+e) for e in exts]
        for rel in candidates:
            target=(root/rel).resolve()
            if not target.is_relative_to(root):
                issue(errors,"path_escape",where,name); return None
            if target.is_file():
                return target
        issue(errors,"missing_file",where,name); return None
    def walk(p):
        if p in active:
            issue(errors,"include_cycle",p.relative_to(root).as_posix(),""); return
        if p in seen:
            return
        if len(seen)>=500:
            issue(errors,"source_limit",str(p),""); return
        seen.add(p); active.add(p)
        text=strip_comments(p.read_text(encoding="utf-8"))
        # Do not parse verbatim or listings as actual LaTeX commands.
        text=re.sub(r"\\begin\{(verbatim\*?|lstlisting|minted)\}[\s\S]*?\\end\{\1\}",lambda m:"\n"*m.group().count("\n"),text)
        if re.search(r"\\(?:graphicspath|newcommand|renewcommand|def|import|subimport|inputminted|bibliographystyle)\b",text):
            issue(warnings,"macro_or_custom_resolution",p.relative_to(root).as_posix(),"manual/compile check required")
        for m in COMMAND.finditer(text):
            cmd,val=m.group(1),m.group(2).strip()
            where=p.relative_to(root).as_posix()+":"+str(text.count("\n",0,m.start())+1)
            if cmd in ("input","include"):
                target=resolve(val,[".tex"],where)
                if target is not None: walk(target)
            elif cmd in ("bibliography","addbibresource"):
                for name in val.split(","):
                    target=resolve(name.strip(),[".bib"],where)
                    if target is not None: bibs.add(target)
            elif cmd=="label":
                if val in labels: issue(errors,"duplicate_label",where,val)
                else: labels[val]=where
            elif cmd=="includegraphics":
                graphics.append((val,where))
            elif cmd.startswith("cite"):
                cites.extend((x.strip(),where) for x in val.split(","))
            else:
                refs.extend((x.strip(),where) for x in val.split(","))
        active.remove(p)
    walk(entry)
    for p in sorted(bibs):
        for key in BIBKEY.findall(strip_comments(p.read_text(encoding="utf-8"))):
            if key in keys: issue(errors,"duplicate_bibkey",p.relative_to(root).as_posix(),key)
            else: keys[key]=p
    for key,where in refs:
        if key not in labels: issue(errors,"undefined_label",where,key)
    for key,where in cites:
        if key not in keys: issue(errors if bibs else warnings,"undefined_citation" if bibs else "no_literal_bibliography",where,key)
    for val,where in graphics:
        resolve(val,[".pdf",".png",".jpg",".jpeg",".eps",".svg"],where)
    return {"scope":"literal local paths resolved from entry directory; macros, conditional compilation, bibliography semantics and rendering require separate checks",
            "files":[p.relative_to(root).as_posix() for p in sorted(seen)],"labels":len(labels),"bibkeys":len(keys),
            "errors":errors,"warnings":warnings,"pass":not errors}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("entry",type=Path)
    a=p.parse_args()
    try:
        report=check(a.entry)
        print(json.dumps(report,indent=2))
        return 0 if report["pass"] else 1
    except (OSError,ValueError,UnicodeError) as exc:
        print("FAIL:",exc)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
