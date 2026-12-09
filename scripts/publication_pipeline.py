"""Operator-authorized publication workflow with explicit trusted inputs.

Compilation runs local TeX; use a disposable isolated environment for untrusted source.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path
from .publication_bridge import render, assemble
from .checkpoint_workflow import snapshot

def run(template,body,spec,out,venue,paperfig,allow=False,compiler=None):
    if not allow:
        raise ValueError("explicit rendering and trusted TeX execution authorization required")
    template,body,spec,out=map(lambda p:Path(p).resolve(),(template,body,spec,out))
    if out.exists() or out.is_relative_to(template) or template.is_relative_to(out) or body.is_relative_to(out) or spec.is_relative_to(out):
        raise ValueError("fresh disjoint output required")
    tool=compiler or shutil.which("pdflatex")
    if not tool:
        raise RuntimeError("pdflatex unavailable")
    out.mkdir(parents=True,mode=0o700)
    source_hashes=snapshot(template)
    figure=render(spec,out/"render",paperfig,True)
    assembly=assemble(template,body,out/"paper",venue)
    paper=out/"paper"
    if (paper/"simpltx-figure.pdf").exists():
        raise ValueError("reserved figure filename")
    shutil.copyfile(out/"render/figure/figure.pdf",paper/"simpltx-figure.pdf")
    # The supplied body must explicitly reference simpltx-figure.pdf when appropriate.
    status="COMPILE_FAILED"
    if (paper/"main.pdf").exists():
        raise ValueError("template must not contain stale main.pdf")
    for _ in range(2):
        p=subprocess.run([str(tool),"-no-shell-escape","-interaction=nonstopmode","-halt-on-error","main.tex"],cwd=paper,capture_output=True,timeout=120,check=False)
        with (out/"compile.log").open("ab") as f:
            f.write(p.stdout+p.stderr)
        if p.returncode:
            break
    pdf=paper/"main.pdf"
    if p.returncode==0 and pdf.is_file() and not pdf.is_symlink():
        with pdf.open("rb") as f:
            if f.read(5)==b"%PDF-":
                status="PDF_BUILT"
    if snapshot(template)!=source_hashes:
        raise ValueError("template changed")
    result={"status":status,"venue":venue,"figure":figure,"assembly":assembly,
            "artifacts":snapshot(out),"scope":"build and integrity only; visual, evidence and venue review required"}
    (out/"manifest.json").write_text(json.dumps(result,indent=2))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("template","body","spec","out"):p.add_argument(k)
    p.add_argument("--venue",required=True);p.add_argument("--paperfig",required=True)
    p.add_argument("--allow-trusted-build",action="store_true")
    a=p.parse_args()
    result=run(a.template,a.body,a.spec,a.out,a.venue,a.paperfig,a.allow_trusted_build)
    print(json.dumps(result,indent=2))
    return int(result["status"]!="PDF_BUILT")
if __name__=="__main__":
    raise SystemExit(main())
