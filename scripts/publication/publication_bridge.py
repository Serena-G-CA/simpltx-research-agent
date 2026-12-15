"""Build editable figure bundles and assemble an operator-supplied TeX template.

Never execute a model-generated command or automatically download a template.
"""
import argparse
import hashlib
import json
import shutil
import sys
import subprocess
from pathlib import Path

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def render(spec,out,executable=None,allow=False):
    if not allow:
        raise ValueError("explicit local rendering authorization required")
    spec=Path(spec).resolve();out=Path(out).resolve()
    executable = Path(executable).resolve() if executable is not None else None
    if not spec.is_file() or (executable is not None and not executable.is_file()) or out.exists():
        raise ValueError("existing spec and trusted executable, fresh output required")
    out.mkdir(parents=True)
    bundle=out/"figure"
    before=digest(spec)
    command = [str(executable)] if executable else [sys.executable, "-m", "paperfig"]
    root = Path(__file__).resolve().parents[2]
    p=subprocess.run([*command,"render",str(spec),"--out",str(bundle),"--layout","auto"],cwd=None if executable else root,capture_output=True,timeout=120,check=False)
    (out/"render.log").write_bytes(p.stdout+p.stderr)
    required=("spec.json","figure.dot","figure.svg","figure.pdf","caption.txt","audit.json")
    if p.returncode or digest(spec)!=before or any(not (bundle/n).is_file() or (bundle/n).is_symlink() or not (bundle/n).stat().st_size for n in required):
        raise RuntimeError("figure render or integrity check failed")
    audit = json.loads((bundle/"audit.json").read_text())
    result={"status":"RENDERED","quality_gate":audit.get("quality_gate"),"spec_sha256":before,"artifacts":{n:digest(bundle/n) for n in required},"scope":"rendered and inventoried; visual and scientific review required"}
    (out/"manifest.json").write_text(json.dumps(result,indent=2))
    return result

def assemble(template,body,out,venue):
    template,body,out=map(lambda x:Path(x).resolve(),(template,body,out))
    if not isinstance(venue,str) or not venue.strip() or len(venue)>120:
        raise ValueError("nonempty operator venue/year/track label required")
    if out.exists() or out.is_relative_to(template) or template.is_relative_to(out) or body.is_relative_to(out):
        raise ValueError("fresh disjoint output required")
    for p in template.rglob("*"):
        if p.is_symlink():
            raise ValueError("template symlink forbidden")
    main=template/"main.tex"
    source=main.read_text(encoding="utf-8")
    marker="% SIMPLTX_BODY"
    if source.count(marker)!=1:
        raise ValueError("template needs exactly one SIMPLTX_BODY marker")
    if (template/"simpltx-body.tex").exists():
        raise ValueError("reserved body filename")
    shutil.copytree(template,out)
    shutil.copyfile(body,out/"simpltx-body.tex")
    (out/"main.tex").write_text(source.replace(marker,r"\input{simpltx-body.tex}"),encoding="utf-8")
    result={"status":"SOURCE_READY","venue":venue,"body_sha256":digest(body),"scope":"operator template and TeX body; no compile or venue compliance certification"}
    (out/"simpltx-manifest.json").write_text(json.dumps(result,indent=2))
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    a=sub.add_parser("figure");a.add_argument("spec");a.add_argument("out");a.add_argument("--paperfig",help="override bundled PaperFig with a trusted executable");a.add_argument("--allow-render",action="store_true")
    b=sub.add_parser("paper");b.add_argument("template");b.add_argument("body");b.add_argument("out");b.add_argument("--venue",required=True)
    x=p.parse_args()
    print(json.dumps(render(x.spec,x.out,x.paperfig,x.allow_render) if x.action=="figure" else assemble(x.template,x.body,x.out,x.venue),indent=2))
if __name__=="__main__":
    main()
