"""Conservative style repair; originals, candidates and audits are retained."""
import argparse
import hashlib
import json
import math
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET

from ._svg import write_json
from .design_system import HEX, SHAPES, audit, registry, svg_context
from .typography import SVG

STYLE = {"stroke", "fill", "stroke-width"}
SUPPORTED = SHAPES | {"svg", "g", "title", "desc", "text", "tspan"}
UNSUPPORTED = {"style", "class", "transform", "filter", "mask", "clip-path",
               "marker-start", "marker-mid", "marker-end", "vector-effect"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def supported(root):
    return all(el.tag.removeprefix(SVG) in SUPPORTED
               and not UNSUPPORTED.intersection(el.attrib)
               and not any("url(" in v.lower() or "href" in k.lower()
                           for k,v in el.attrib.items()) for el in root.iter())


def fingerprint(root):
    return [(el.tag, el.text, el.tail, tuple(sorted(
        (k,v) for k,v in el.attrib.items()
        if not (el.get("data-entity") and el.tag.removeprefix(SVG) in SHAPES and k in STYLE)
    ))) for el in root.iter()]


def repair_one(source, target, fig, entities):
    root, factor = svg_context(source, fig["insertion_width_pt"])
    if not supported(root):
        shutil.copyfile(source,target)
        return {"changes":[],"skipped":"unsupported SVG features"}
    original, edits = fingerprint(root), []
    for i,el in enumerate(root.iter()):
        ident=el.get("data-entity")
        if ident not in fig["entities"] or el.tag.removeprefix(SVG) not in SHAPES:
            continue
        style=entities[ident]
        replacements={a:style[a] for a in ("stroke","fill")
                      if HEX.fullmatch(el.get(a,"")) and el.get(a).upper()!=style[a]}
        try:
            old=float(el.get("stroke-width","nan"))
        except ValueError:
            old=float("nan")
        if math.isfinite(old) and old>0 and abs(old*factor-style["stroke_pt"])>.03:
            replacements["stroke-width"]=format(style["stroke_pt"]/factor,".12g")
        for key,value in replacements.items():
            edits.append({"index":i,"entity":ident,"attribute":key,"before":el.get(key),"after":value})
            el.set(key,value)
    if fingerprint(root)!=original:
        raise ValueError("non-style content changed")
    if edits:
        target.write_text(ET.tostring(root,encoding="unicode")+"\n",encoding="utf-8")
    else:
        shutil.copyfile(source,target)
    return {"changes":edits,"skipped":None}


def preview(svg, width, inkscape):
    if not inkscape:
        return {"status":"unavailable","reason":"Inkscape not installed"}
    png=svg.with_suffix(".png")
    pixels=max(1,round(width*2))
    try:
        subprocess.run([inkscape,str(svg),"--export-type=png",
                        "--export-filename="+str(png),"--export-width="+str(pixels)],
                       check=True,capture_output=True,timeout=45)
        if not png.read_bytes().startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("invalid PNG")
        return {"status":"rendered","width_px":pixels,"sha256":digest(png)}
    except (OSError,subprocess.SubprocessError,ValueError) as exc:
        return {"status":"failed","reason":str(exc)}


def critique(design, figures, directory, out, previews=False):
    directory, out = Path(directory).resolve(),Path(out).resolve()
    before=audit(design,figures,directory)
    entities=registry(design)
    if any(Path(f["svg"]).is_absolute() or ".." in Path(f["svg"]).parts for f in figures):
        raise ValueError("relative figure paths required")
    out.mkdir(parents=True,exist_ok=False)
    edits=[]
    for fig in figures:
        rel=Path(fig["svg"])
        base, candidate=out/"original"/rel,out/"candidate"/rel
        for p in (base,candidate):
            p.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(directory/rel,base)
        record=repair_one(base,candidate,fig,entities)
        record.update(id=fig["id"],original_sha256=digest(base),candidate_sha256=digest(candidate))
        if previews:
            exe=shutil.which("inkscape")
            record["previews"]={key:preview(path,fig["insertion_width_pt"],exe)
                                 for key,path in (("original",base),("candidate",candidate))}
        edits.append(record)
    after=audit(design,figures,out/"candidate")
    accepted=(set(after["errors"]) < set(before["errors"])
              and set(after["warnings"])<=set(before["warnings"])
              and (not previews or all(p["status"]=="rendered" for row in edits for p in row["previews"].values())))
    report={"before":before,"after":after,"figures":edits,"accepted_proxy_improvement":accepted,
            "manual_review_required":True,
            "scope":"Explicit tagged paint and positive stroke width only; no label, geometry, data or line-pattern edits. Previews are for inspection, not aesthetic scores."}
    write_json(out/"critic.json",report)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--preview",action="store_true")
    args=p.parse_args()
    spec=json.loads(args.manifest.read_text(encoding="utf-8"))
    critique(**spec,directory=args.manifest.parent,out=args.out,previews=args.preview)


if __name__=="__main__":
    main()
