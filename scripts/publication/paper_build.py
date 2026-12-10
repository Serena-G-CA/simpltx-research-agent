"""Deterministic evidence figure and escaped LaTeX report; no raw model TeX execution."""
import csv
import json
import math
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape
from scripts.core.audit import sha256

def tex(s):
    table={"\\":r"\textbackslash{}","{":r"\{","}":r"\}","$":r"\$","&":r"\&","#":r"\#","%":r"\%","_":r"\_","^":r"\textasciicircum{}","~":r"\textasciitilde{}"}
    return "".join(table.get(c,c) if ord(c)<128 else "?" for c in str(s))

def figure(ledger,out):
    rows=[r for r in ledger["trials"] if r["status"] in ("KEEP","DISCARD")]
    if not rows:raise ValueError("no observed metrics")
    vals=[r["value"] for r in rows];lo=min(vals);hi=max(vals);span=hi-lo or 1
    pts=[]
    for r in rows:
        x=65+500*r["trial"]/max(1,len(ledger["trials"])-1)
        y=225-180*(r["value"]-lo)/span
        pts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{ "#315c83" if r["status"]=="KEEP" else "#9b9b9b"}"/>')
    svg='<svg xmlns="http://www.w3.org/2000/svg" width="620" height="290" viewBox="0 0 620 290"><rect width="620" height="290" fill="white"/><g font-family="Times New Roman,serif" font-size="13" fill="#222"><path d="M65 35V225H565" fill="none" stroke="#333"/><text x="315" y="275" text-anchor="middle">Validation trial</text><text x="12" y="20">'+escape(str(ledger["metric"]))+'</text><text x="57" y="49" text-anchor="end">'+format(hi,".4g")+'</text><text x="57" y="229" text-anchor="end">'+format(lo,".4g")+'</text><text x="65" y="245">0</text><text x="565" y="245" text-anchor="end">'+str(len(ledger["trials"])-1)+'</text><text x="325" y="20">Blue: retained; gray: discarded</text>'+''.join(pts)+'</g></svg>'
    Path(out).write_text(svg,encoding="utf-8")

def report(draft,ledger,out,compile_pdf=False,compiler=None):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    figure(ledger,out/"validation.svg")
    rows=[r for r in ledger["trials"] if r["status"] in ("KEEP","DISCARD")]
    with (out/"validation.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f);w.writerow(["trial","validation_metric","decision"])
        w.writerows((r["trial"],r["value"],r["status"]) for r in rows)
    body="\n\n".join(tex(p) for p in draft.split("\n\n"))
    direction=ledger.get("direction")
    if direction in ("min","max"):
        from scripts.publication.publication_assets import metric_cells
        cells=metric_cells([r["value"] for r in rows],direction,6)
    else:
        cells=[format(r["value"],".8g") for r in rows]
    tab="\n".join(f'{r["trial"]} & {cells[i]} & {tex(r["status"])} \\\\' for i,r in enumerate(rows))
    source=r"""\documentclass[11pt]{article}
\usepackage[margin=1in]{geometry}
\usepackage{booktabs}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\begin{document}
\section*{Research draft}
"""+body+r"""
\section*{Observed validation search}
Selection results are exploratory, not held-out confirmation.
\begin{center}\begin{tabular}{rrl}\toprule Trial & Metric & Decision\\\midrule
"""+tab+r"""
\bottomrule\end{tabular}\end{center}
\begin{center}
\begin{tikzpicture}
\begin{axis}[width=0.85\linewidth,height=5cm,xlabel={Validation trial},ylabel={"""+tex(ledger["metric"])+r"""},grid=major]
\addplot[only marks,mark=*,blue!60!black] table[x=trial,y=validation_metric,col sep=comma]{validation.csv};
\end{axis}
\end{tikzpicture}
\end{center}
\end{document}
"""
    (out/"paper.tex").write_text(source,encoding="ascii")
    status={"status":"SOURCE_READY","scope":"escaped draft and observed validation figure; no scientific certification"}
    if compile_pdf:
        tool=shutil.which("pdflatex") if compiler is None else "fixture"
        if not tool:status.update(status="NOT_RUN",reason="pdflatex unavailable")
        else:
            for _ in range(2):
                if compiler is None:
                    p=subprocess.run([tool,"-no-shell-escape","-interaction=nonstopmode","-halt-on-error","paper.tex"],cwd=out,capture_output=True,timeout=120)
                    rc=p.returncode;log=p.stdout+p.stderr
                else:rc,log=compiler(out)
                with (out/"compile.log").open("ab") as f:f.write(log)
                if rc:break
            pdf=out/"paper.pdf"
            status["status"]="PDF_BUILT" if rc==0 and pdf.is_file() and pdf.read_bytes().startswith(b"%PDF-") else "COMPILE_FAILED"
    status["artifacts"]={p.name:sha256(p) for p in out.iterdir() if p.is_file()}
    (out/"build.json").write_text(json.dumps(status,indent=2))
    return status

def gate(root,review,build,require_pdf=True):
    root=Path(root).resolve()
    issues=[]
    if review.get("status")!="NO_REPORTED_OBJECTIONS":
        issues.append("review objections unresolved")
    if require_pdf and build.get("status")!="PDF_BUILT":
        issues.append("PDF build unavailable or failed")
    for name,h in build.get("artifacts",{}).items():
        p=(root/name).resolve()
        if not p.is_relative_to(root) or not p.is_file() or sha256(p)!=h:
            issues.append("artifact missing or changed: "+name)
    if not build.get("artifacts") or not (root/"paper.tex").is_file():
        issues.append("source manifest incomplete")
    return {"status":"ARTIFACT_CHECK_PASS" if not issues else "BLOCKED","issues":issues,"scope":"artifact and reported review checks; no submission readiness certification"}
