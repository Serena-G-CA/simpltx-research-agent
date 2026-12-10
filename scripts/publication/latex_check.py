"""Conservative static preflight for literal local LaTeX projects. Never executes TeX."""
import argparse
import json
import math
import re
import shutil
import subprocess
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

# Inspect final compiler diagnostics, not intermediate reruns. No TeX execution here.
LOG_CHECKS = {
    "undefined_reference": r"(?:Citation|Reference)\s+.*?undefined|There were undefined (?:references|citations)",
    "rerun_required": r"Label\(s\) may have changed|Rerun to get cross-references right|Please \(re\)run (?:Biber|BibTeX)",
    "duplicate_label": r"multiply[- ]defined labels?|Label .* multiply defined",
    "font_substitution": r"Font Warning:.*?(?:not available|substitut|undefined|not loadable)|Some font shapes were not available",
    "missing_glyph": r"Missing character:|There is no .* in font",
    "tex_error": r"^! |(?:LaTeX|Package \S+|Class \S+) Error:",
}

def format_policy(value=None):
    policy = {"engine": "pdflatex", "overfull_pt": 0.0, "forbid_type3": True,
              "allowed_fonts": [], "max_total_pages": None}
    if value is not None:
        if not isinstance(value, dict) or value.keys() - policy.keys():
            raise ValueError("invalid LaTeX policy fields")
        policy.update(value)
    n, pages = policy["overfull_pt"], policy["max_total_pages"]
    if (policy["engine"] not in ("pdflatex", "xelatex", "lualatex")
            or type(n) not in (int, float) or not math.isfinite(n) or n < 0
            or type(policy["forbid_type3"]) is not bool
            or not isinstance(policy["allowed_fonts"], list)
            or any(not isinstance(x, str) or not x.strip() for x in policy["allowed_fonts"])
            or (pages is not None and (type(pages) is not int or pages < 1))):
        raise ValueError("invalid LaTeX policy values")
    return policy

def log_issues(log, tolerance=0.0):
    # TeX wraps warnings across physical lines.
    joined = re.sub(r"\n(?:\(Font\)|\(LaTeX\)|\s{2,})\s*", " ", log)
    issues = [code for code, pattern in LOG_CHECKS.items()
              if re.search(pattern, joined, re.I | re.M)]
    for m in re.finditer(r"Overfull \\[hv]box \(([0-9.]+)pt too (?:wide|high)\)", log):
        if float(m[1]) > tolerance:
            issues.append(m[0])
    return issues

def font_rows(output):
    lines = output.splitlines()
    if len(lines) < 2 or not lines[0].startswith("name"):
        raise ValueError("unexpected pdffonts output")
    rows = []
    for line in lines[2:]:
        if not line.strip():
            continue
        # Encoding is one token; font type may contain spaces.
        m = re.fullmatch(r"(\S+)\s+(.+?)\s+(\S+)\s+(yes|no)\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*", line)
        if not m:
            raise ValueError("unrecognized pdffonts row: " + line)
        name, kind, _, embedded, _, _ = m.groups()
        rows.append({"name": re.sub(r"^[A-Z]{6}\+", "", name),
                     "type": kind, "embedded": embedded == "yes"})
    return rows

def inspect_pdf(pdf, policy=None):
    """Audit final PDF including fonts in embedded figure resources. Not a layout proof."""
    policy = format_policy(policy)
    pdf = Path(pdf)
    issues, unavailable, fonts = [], [], []
    pages = None
    log = pdf.with_suffix(".log")
    if not log.is_file():
        unavailable.append("final TeX log missing")
    else:
        issues.extend(log_issues(log.read_text(errors="replace"), policy["overfull_pt"]))
    if not pdf.is_file() or pdf.stat().st_size < 5:
        issues.append("PDF missing or empty")
    else:
        with pdf.open("rb") as f:
            if f.read(5) != b"%PDF-":
                issues.append("invalid PDF signature")
    def inspect(tool):
        exe = shutil.which(tool)
        if exe:
            try:
                p = subprocess.run([exe, str(pdf.resolve())], capture_output=True,
                                   text=True, errors="replace", timeout=30, check=False)
                if p.returncode == 0:
                    return p.stdout
                issues.append(tool + " could not read PDF")
                return None
            except (OSError, subprocess.TimeoutExpired):
                pass
        unavailable.append(tool + " unavailable")
        return None
    if not any(x.startswith(("PDF missing", "invalid PDF")) for x in issues):
        output = inspect("pdffonts")
        if output is not None:
            try:
                fonts = font_rows(output)
                if not fonts:
                    issues.append("no text fonts found")
                for f in fonts:
                    name = f["name"]
                    if not f["embedded"]:
                        issues.append("unembedded font: " + name)
                    if policy["forbid_type3"] and f["type"].lower() == "type 3":
                        issues.append("Type 3 font: " + name)
                    if policy["allowed_fonts"] and name not in policy["allowed_fonts"]:
                        issues.append("font outside allowlist: " + name)
            except ValueError as exc:
                unavailable.append(str(exc))
        output = inspect("pdfinfo")
        if output is not None:
            match = re.search(r"^Pages:\s+(\d+)\s*$", output, re.M)
            if not match:
                unavailable.append("PDF page count unavailable")
            else:
                pages = int(match[1])
                if policy["max_total_pages"] is not None and pages > policy["max_total_pages"]:
                    issues.append("total page limit exceeded")
    return {"status": "BLOCKED" if issues else "NOT_RUN" if unavailable else "PASS",
            "issues": issues, "unavailable": unavailable, "fonts": fonts, "pages": pages,
            "policy": policy, "scope": "final log and PDF font/page audit; manual visual and official template review required"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("entry",type=Path)
    p.add_argument("--pdf", action="store_true", help="also inspect compiled PDF and final log")
    p.add_argument("--policy", type=Path, help="JSON format policy for PDF audit")
    a=p.parse_args()
    try:
        report=check(a.entry)
        if a.pdf:
            policy=json.loads(a.policy.read_text()) if a.policy else None
            report["format"]=inspect_pdf(a.entry.with_suffix(".pdf"), policy)
            report["pass"] &= report["format"]["status"]=="PASS"
        print(json.dumps(report,indent=2))
        return 0 if report["pass"] else 1
    except (OSError,ValueError,UnicodeError) as exc:
        print("FAIL:",exc)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
