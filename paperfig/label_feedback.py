"""Rendered label-to-label diagnostics for Graphviz SVGs; not all-mark clearance."""
import math
from pathlib import Path
import subprocess
import tempfile
from xml.etree import ElementTree as ET

from .typography import SVG, length_pt
from .renderproof import query_bounds


def pair_findings(bounds, scale, clearance=1.5):
    """Bounds in rendered pixels; report overlap and near-contact in insertion points."""
    labels = sorted(bounds)
    findings = []
    for i, a in enumerate(labels):
        x,y,w,h = bounds[a]
        for b in labels[i+1:]:
            u,v,s,t = bounds[b]
            dx = max(u-x-w, x-u-s)
            dy = max(v-y-h, y-v-t)
            overlap = dx < 0 and dy < 0
            gap = math.hypot(max(dx,0),max(dy,0))*scale
            if overlap or gap < clearance:
                findings.append({"labels":[a,b], "kind":"overlap" if overlap else "near",
                                 "gap_pt":round(gap,3)})
    return findings


def measure(svg, width_pt, inkscape, clearance=1.5):
    """Tag a private temporary copy; never alter the publication source."""
    report = {"status":"unavailable","labels":0,"checked":0,"findings":[],
              "manual_review_required":True,
              "scope":"Inkscape rendered bounding rectangles of Graphviz text; no glyph, edge, box, or aesthetic certification."}
    if not inkscape:
        report["reason"]="Inkscape unavailable"
        return report
    try:
        if not all(math.isfinite(x) and x>0 for x in (width_pt,clearance)):
            raise ValueError("positive finite width and clearance required")
        root=ET.parse(svg).getroot()
        scale=.75*width_pt/length_pt(root.get("width"))
        if not math.isfinite(scale) or scale<=0:
            raise ValueError("invalid source width")
        used={e.get("id") for e in root.iter()}
        labels={}
        for group in root.iter(SVG+"g"):
            if group.get("class") not in ("node","edge","cluster","graph"):
                continue
            # Graphviz label ownership: direct text children, not nested graph groups.
            owner=group.get("id")
            if not owner:
                raise ValueError("Graphviz group ID missing")
            for i,el in enumerate(group.findall(SVG+"text")):
                key=f"{owner}:{i}"
                ident=f"pf_render_label_{len(labels)}"
                if ident in used or key in labels:
                    raise ValueError("duplicate label identity")
                labels[key]=ident
                el.set("id",ident)
        report["labels"]=len(labels)
        if not labels or len(labels)>600:
            raise ValueError("no labels or rendered label budget exceeded")
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/"labels.svg"
            ET.register_namespace("",SVG[1:-1])
            ET.ElementTree(root).write(source,encoding="utf-8",xml_declaration=True)
            measured = query_bounds(source, inkscape, labels.values())
        bounds={key:measured[ident] for key,ident in labels.items() if ident in measured}
        report.update(status="measured" if len(bounds)==len(labels) else "partial",
                      checked=len(bounds),missing=sorted(set(labels)-set(bounds)),
                      findings=pair_findings(bounds,scale,clearance))
    except (ValueError,OSError,ET.ParseError,subprocess.SubprocessError) as exc:
        report["reason"]=str(exc)
    return report


def no_new_overlaps(baseline, candidate):
    if not baseline or any(r.get("status")!="measured" for r in (baseline,candidate)):
        return False
    pairs=lambda r: {tuple(x["labels"]) for x in r["findings"] if x["kind"]=="overlap"}
    return (baseline["labels"]==candidate["labels"]
            and pairs(candidate)<=pairs(baseline))
