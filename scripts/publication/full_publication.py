"""Assemble a screened bibliography, observed tables and real PaperFig figures.

Use an operator-reviewed TeX body and official venue/year template, in an isolated
environment. This is an artifact build, never a scientific or acceptance certificate.
"""
import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
from scripts.publication.publication_assets import bibliography, figures, observed_table
from scripts.publication.publication_bridge import assemble
from scripts.publication.latex_check import check, strip_comments, COMMAND, format_policy, inspect_pdf
from scripts.core.checkpoint_workflow import snapshot
from scripts.publication.official_template import verify_styles

def run(template, body, assets, out, venue, paperfig=None, allow=False, compile_pdf=False):
    if not allow:
        raise ValueError("explicit trusted local rendering/build authorization required")
    template,body,assets,out=map(lambda p:Path(p).resolve(),(template,body,assets,out))
    if out.exists() or any(out.is_relative_to(p) or p.is_relative_to(out) for p in (template,body,assets)):
        raise ValueError("fresh disjoint output required")
    cfg=json.loads(assets.read_text(encoding="utf-8"))
    policy=format_policy(cfg.get("latex_policy"))
    source=body.read_text(encoding="utf-8")
    used=set()
    for m in COMMAND.finditer(strip_comments(source)):
        if m[1].startswith("cite"):
            used.update(k.strip() for k in m[2].split(","))
    bib=bibliography(cfg["references"],used,min_recent=cfg.get("min_recent",1))
    provenance_path=template/"template.json"
    provenance=json.loads(provenance_path.read_text()) if provenance_path.is_file() else None
    if provenance is not None:
        verify_styles(template,provenance)
    before=snapshot(template)
    out.mkdir(parents=True,mode=0o700)
    paper=out/"paper"
    assembly=assemble(template,body,paper,venue)
    def put(name,text):
        with (paper/name).open("x",encoding="utf-8") as f:f.write(text)
    put("simpltx-refs.bib",bib)
    rendered=figures(cfg["figures"],source,out/"figures",paperfig)
    for i in range(1,len(rendered)+1):
        name=f"simpltx-figure-{i}.pdf"
        if not re.search(r"\\includegraphics(?:\[[^\]]*\])?\{"+re.escape(name)+r"\}",source):
            raise ValueError("body must include "+name)
        with (paper/name).open("xb") as f:
            f.write((out/"figures"/f"figure-{i}"/"figure/figure.pdf").read_bytes())
    table_sources = []
    for i,t in enumerate(cfg.get("tables",[]),1):
        rendered_table, raw, provenance = observed_table(t, assets.parent)
        name=f"simpltx-table-{i}.tex"
        if not re.search(r"\\input\{"+re.escape(name)+r"\}",source):
            raise ValueError("body must include "+name)
        put(name,rendered_table)
        evidence_name = f"table-{i}-evidence.csv"
        (out/evidence_name).write_bytes(raw)
        table_sources.append({**provenance, "copy": evidence_name, "tex": name})
    # Require the official template to select its bibliography style; don't impose one.
    preflight=check(paper/"main.tex")
    if preflight["errors"] or not preflight["bibkeys"]:
        raise ValueError("LaTeX preflight failed: "+json.dumps(preflight["errors"]))
    if (paper/"main.pdf").exists():
        raise ValueError("template contains stale PDF")
    status="SOURCE_READY"
    quality=None
    if compile_pdf:
        tool=shutil.which("latexmk")
        if not tool:
            status="NOT_RUN"
        else:
            engine=policy["engine"]
            mode={"pdflatex":"-pdf","xelatex":"-xelatex","lualatex":"-lualatex"}[engine]
            try:
                p=subprocess.run([tool,"-norc",mode,f"-{engine}={engine} -no-shell-escape %O %S",
                                  "-interaction=nonstopmode","-halt-on-error","main.tex"],
                                 cwd=paper,capture_output=True,timeout=240,check=False)
                (out/"compile.log").write_bytes(p.stdout+p.stderr)
                status="COMPILE_FAILED"
                if p.returncode==0:
                    quality=inspect_pdf(paper/"main.pdf",policy)
                    status={"PASS":"PDF_BUILT","BLOCKED":"FORMAT_CHECK_FAILED",
                            "NOT_RUN":"FORMAT_CHECK_NOT_RUN"}[quality["status"]]
            except (OSError,subprocess.TimeoutExpired) as exc:
                (out/"compile.log").write_text(str(exc))
                status="COMPILE_FAILED"
    if provenance is not None:
        verify_styles(paper,provenance)
    if snapshot(template)!=before:
        raise ValueError("template changed during build")
    result={"status":status,"venue":venue,"official_template":provenance,"citations":sorted(used),"figures":rendered,
            "tables":len(table_sources),"table_sources":table_sources,"preflight":preflight,"format":quality,"assembly":assembly,
            "artifacts":snapshot(out),"scope":"artifact build only; verify metadata, evidence, visual quality and official venue rules"}
    (out/"manifest.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("template","body","assets","out"):p.add_argument(k)
    p.add_argument("--venue",required=True);p.add_argument("--paperfig",help="override bundled PaperFig")
    p.add_argument("--allow-trusted-build",action="store_true");p.add_argument("--compile-pdf",action="store_true")
    a=p.parse_args()
    result=run(a.template,a.body,a.assets,a.out,a.venue,a.paperfig,a.allow_trusted_build,a.compile_pdf)
    print(json.dumps(result,indent=2))
    return int(result["status"]!=("PDF_BUILT" if a.compile_pdf else "SOURCE_READY"))
if __name__=="__main__":
    raise SystemExit(main())
