"""Cross-figure semantic style contract for a bounded, explicitly tagged SVG subset."""
import argparse
import json
import math
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from .panels import ID, number
from .publication import FAMILIES
from .typography import check_svg, SVG
from ._svg import write_json

HEX = re.compile(r"#[0-9a-fA-F]{6}\Z")
SHAPES = {"path", "line", "polyline", "polygon", "rect", "circle", "ellipse"}
PATTERNS = {"solid", "dashed", "dotted"}


def token(value):
    if not isinstance(value, str) or not ID.fullmatch(value):
        raise ValueError("invalid semantic ID")
    return value


def paint(value):
    if not isinstance(value,str) or not HEX.fullmatch(value):
        raise ValueError("expected explicit six-digit hex")
    return value.upper()


def registry(design):
    font = design["font"]
    if font not in ("Arial", "Times New Roman"):
        raise ValueError("unsupported design font")
    minimum = number(design["minimum_pt"])
    if not 4 <= minimum <= 16:
        raise ValueError("invalid minimum label size")
    entities = design["entities"]
    if not isinstance(entities, dict) or not entities:
        raise ValueError("declare semantic entities")
    result = {}
    for ident, item in entities.items():
        token(ident)
        label = item["label"]
        if not isinstance(label,str) or not label.strip():
            raise ValueError("missing canonical label")
        family = item["family"]
        if family not in FAMILIES:
            raise ValueError("unknown palette family")
        pattern = item["pattern"]
        weight = number(item["stroke_pt"])
        if pattern not in PATTERNS or not .25 <= weight <= 3:
            raise ValueError("invalid entity line style")
        result[ident] = {"label":label, "stroke":paint(FAMILIES[family]["stroke"]),
                         "fill":paint(FAMILIES[family]["fill"]),
                         "pattern":pattern,"stroke_pt":weight}
    scales = design.get("scales",{})
    if not isinstance(scales,dict):
        raise ValueError("invalid scale registry")
    for ident,item in scales.items():
        token(ident)
        if ident in result:
            raise ValueError("entity and scale namespaces must be distinct")
        if not isinstance(item["unit"],str) or not item["unit"].strip():
            raise ValueError("declare scale unit")
        lo,hi=map(number,item["domain"])
        if lo>=hi or not isinstance(item["palette"],str) or not item["palette"].strip():
            raise ValueError("invalid scale definition")
    return result


def pattern_of(value):
    if value in (None,"none",""):
        return "solid"
    try:
        vals=[float(x) for x in re.split(r"[ ,]+",value.strip())]
    except ValueError:
        return "unsupported"
    if len(vals)!=2 or not all(math.isfinite(x) and x>0 for x in vals):
        return "unsupported"
    return "dotted" if vals[0] <= vals[1]*.5 else "dashed"


def svg_context(path, insertion):
    root = ET.parse(path).getroot()
    if root.tag != SVG+"svg":
        raise ValueError("not an SVG document")
    view = list(map(float, root.get("viewBox","").replace(","," ").split()))
    if len(view)!=4 or not all(math.isfinite(v) for v in view) or min(view[2:])<=0:
        raise ValueError("explicit valid viewBox required")
    if not math.isfinite(insertion) or insertion<=0:
        raise ValueError("positive insertion width required")
    return root, insertion/view[2]


def audit(design, figures, directory):
    entities=registry(design)
    if not isinstance(figures,list) or len(figures)<2:
        raise ValueError("declare at least two figures")
    directory=Path(directory).resolve()
    errors,warnings,rows=[],[],[]
    ids,paths,seen=set(),set(),set()
    for fig in figures:
        fid=token(fig["id"])
        path=(directory/fig["svg"]).resolve()
        if fid in ids or path in paths or directory not in path.parents or path.suffix.lower()!=".svg":
            raise ValueError("duplicate figure or unsafe relative SVG path")
        ids.add(fid)
        paths.add(path)
        insertion=number(fig["insertion_width_pt"])
        expected=fig["entities"]
        if not isinstance(expected,list) or len(expected)!=len(set(expected)) or not set(expected)<=entities.keys():
            raise ValueError("invalid figure entity inventory")
        root, factor = svg_context(path, insertion)
        type_report=check_svg(path,insertion,design["minimum_pt"],design["font"])
        errors.extend(f"{fid}: {e}" for e in type_report["errors"])
        warnings.extend(f"{fid}: {e}" for e in type_report["warnings"])
        observed,labels,counts=set(),set(),{}
        for el in root.iter():
            tag=el.tag.removeprefix(SVG)
            ident=el.get("data-entity")
            if tag in ("style","use","foreignObject","image") or el.get("class") or el.get("style"):
                warnings.append(f"{fid}: CSS, indirect or raster content requires manual review")
            transform=el.get("transform","")
            if re.sub(r"(?:translate|rotate)\([^)]*\)","",transform).strip():
                warnings.append(f"{fid}: nontrivial transform requires manual review")
            if ident is None:
                continue
            if ident not in entities or ident not in expected:
                errors.append(f"{fid}: undeclared entity {ident}")
                continue
            contract=entities[ident]
            if tag=="text":
                if "".join(el.itertext()).strip()!=contract["label"]:
                    errors.append(f"{fid}/{ident}: canonical label mismatch")
                else:
                    labels.add(ident)
                continue
            if tag not in SHAPES:
                errors.append(f"{fid}/{ident}: tag individual marks, not groups")
                continue
            observed.add(ident)
            counts[ident]=counts.get(ident,0)+1
            if (el.get("stroke") or "").upper()!=contract["stroke"]:
                errors.append(f"{fid}/{ident}: stroke color mismatch")
            if el.get("fill") not in ("none",contract["fill"],contract["fill"].lower()):
                errors.append(f"{fid}/{ident}: fill color mismatch")
            try:
                width=float(el.get("stroke-width","nan"))*factor
            except ValueError:
                width=float("nan")
            if not math.isfinite(width) or abs(width-contract["stroke_pt"])>.03:
                errors.append(f"{fid}/{ident}: insertion-size stroke mismatch")
            if pattern_of(el.get("stroke-dasharray"))!=contract["pattern"]:
                errors.append(f"{fid}/{ident}: line pattern mismatch")
        for ident in expected:
            if ident not in observed or ident not in labels:
                errors.append(f"{fid}/{ident}: tagged mark and canonical label required")
        seen.update(observed)
        for ident in fig.get("scales",[]):
            if ident not in design.get("scales",{}):
                errors.append(f"{fid}: undeclared quantitative scale {ident}")
        if fig.get("scales"):
            warnings.append(f"{fid}: quantitative scale declarations not verified against pixels or values")
        rows.append({"id":fid,"entities":sorted(observed),"mark_counts":counts,
                     "insertion_width_pt":insertion,"typography":type_report})
    if set(entities)-seen:
        warnings.append("unused registered entities: "+", ".join(sorted(set(entities)-seen)))
    return {"status":"fail" if errors else "review" if warnings else "clear",
            "errors":sorted(set(errors)),"warnings":sorted(set(warnings)),"figures":rows,
            "scope":"Explicitly tagged SVG marks and source typography only; no completeness, data, font embedding or aesthetic guarantee. Manual review required."}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--strict",action="store_true")
    args=p.parse_args()
    spec=json.loads(args.manifest.read_text(encoding="utf-8"))
    result=audit(spec["design"],spec["figures"],args.manifest.parent)
    write_json(args.out, result)
    if args.strict and result["status"]!="clear":
        raise SystemExit(1)


if __name__=="__main__":
    main()
