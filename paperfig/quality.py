"""Conservative geometry and PDF checks for locally generated figures."""
import math
import re
import shutil
import subprocess
from .routing import graphviz_routes, intersects, overlapping_pairs

def overlap(a, b):
    return intersects(a,b,1,corners=True)


def composition_review(nodes):
    """Observable geometry flags, not aesthetic judgments."""
    areas = [(n[2]-n[0])*(n[3]-n[1]) for n in nodes]
    threshold = min(areas)*1.1 if areas else 0
    return {"node_count": len(areas),
            "similar_node_area_fraction": round(sum(a <= threshold for a in areas)/len(areas),3) if areas else None,
            "scope": "Similar areas may be appropriate for matched comparisons; inspect narrative manually."}


def graphviz_geometry(graph):
    """Approximate label boxes from xdot JSON. Not glyph-level collision detection."""
    boxes, warnings = [], []
    try:
        x0, y0, x1, y1 = map(float, graph["bb"].split(","))
        if not all(math.isfinite(x) for x in (x0,y0,x1,y1)) or x1 < x0 or y1 < y0:
            raise ValueError("invalid bounding box")
        entries = [graph] + graph.get("objects", []) + graph.get("edges", [])
        node_boxes = {}
        for i, entry in enumerate(entries):
            # Graphviz node sizes are inches; positions and label metrics are points.
            if all(key in entry for key in ("pos", "width", "height", "name")):
                x, y = map(float, entry["pos"].split(","))
                w, h = (72 * float(entry[key]) for key in ("width", "height"))
                if not all(math.isfinite(v) for v in (x, y, w, h)) or min(w, h) <= 0:
                    raise ValueError("invalid node geometry")
                node_boxes[i] = (x-w/2, y-h/2, x+w/2, y+h/2, entry["name"])
            for key in ("_ldraw_", "_hldraw_", "_tldraw_"):
                font = None
                for op in entry.get(key, []):
                    if op["op"] == "F":
                        font = float(op["size"])
                    elif op["op"] == "T":
                        if font is None:
                            warnings.append("text without font metrics")
                            continue
                        x, y = map(float, op["pt"])
                        w = float(op["width"])
                        if not all(math.isfinite(v) for v in (x,y,w,font)) or w < 0 or font <= 0:
                            raise ValueError("invalid text geometry")
                        align = op.get("align", "c")
                        left = x if align == "l" else x-w if align == "r" else x-w/2
                        boxes.append((left, y-font*.25, left+w, y+font*.75, op["text"], i))
        if not boxes:
            warnings.append("no label geometry found")
        overlaps = overlapping_pairs([(b[4],b[:4]) for b in boxes],1,corners=True)
        outside = []
        label_node_overlaps = []
        for a in boxes:
            for owner, node in node_boxes.items():
                if a[5] == owner:
                    continue
                if overlap(a,node):
                    label_node_overlaps.append([a[4], node[4]])
            if a[0] < x0-2 or a[1] < y0-2 or a[2] > x1+2 or a[3] > y1+2:
                outside.append(a[4])
        return {"status":"estimated" if boxes and not warnings else "partial",
                "labels":len(boxes),"possible_overlaps":overlaps,"possible_outside":outside,
                "nodes_with_geometry":len(node_boxes),"possible_label_node_overlaps":label_node_overlaps,
                "warnings":warnings,"composition_review":composition_review(list(node_boxes.values())),"edge_crossings":graphviz_routes(graph, boxes),"manual_review_required":True}
    except (KeyError, ValueError, TypeError, IndexError, AttributeError) as exc:
        return {"status":"unavailable","reason":str(exc),"manual_review_required":True}

def font_matches(name, family):
    """Match subsetted PostScript names without accepting lookalike families."""
    name = re.sub(r"^[A-Z]{6}\+", "", name)
    key = re.sub(r"[-, ]", "", name).lower()
    base = family.replace(" ", "").lower()
    return bool(re.fullmatch(re.escape(base) + r"(?:regular|bold|italic|bolditalic)?(?:psmt|mt)?", key)
                or (base == "timesnewroman" and re.fullmatch(r"timesnewromanps(?:bold|italic|bolditalic)mt", key)))


def pdf_fonts(path, expected=None):
    """Inspect embedded font inventory using Poppler; no exact font guarantee."""
    exe = shutil.which("pdffonts")
    if exe is None:
        return {"status":"unavailable","reason":"pdffonts not installed"}
    try:
        proc = subprocess.run([exe,str(path)],check=True,capture_output=True,text=True,timeout=15)
        rows = []
        for line in proc.stdout.splitlines()[2:]:
            cols = line.split()
            if not cols:
                continue
            if len(cols) < 8 or cols[-5] not in ("yes","no"):
                return {"status":"unavailable","reason":"unrecognized pdffonts output"}
            rows.append({"name":cols[0],"type":" ".join(cols[1:-6]),"encoding":cols[-6],"embedded":cols[-5]=="yes","subset":cols[-4]=="yes","unicode":cols[-3]=="yes"})
        check = {}
        if expected:
            check["expected_family"] = expected
            check["unexpected_fonts"] = sorted({r["name"] for r in rows
                                                if not font_matches(r["name"], expected)})
        return {"status":"inspected","fonts":rows, **check,
                "all_embedded":bool(rows) and all(r["embedded"] for r in rows)}
    except (OSError,subprocess.SubprocessError) as exc:
        return {"status":"unavailable","reason":str(exc)}


def quality_gate(typography, geometry, fonts):
    """Summarize automated findings without certifying publication readiness."""
    issues, review = [], []
    if typography["errors"]:
        issues.append("typography_errors")
    if typography["warnings"]:
        review.append("typography_warnings")
    if geometry.get("status") != "estimated":
        review.append("geometry_incomplete")
    for key in ("possible_overlaps", "possible_outside", "possible_label_node_overlaps"):
        if geometry.get(key):
            issues.append(key)
    crossings = geometry.get("edge_crossings", {})
    if crossings.get("status") != "estimated":
        review.append("crossings_incomplete")
    if crossings.get("label_hits"):
        issues.append("possible_edge_label_overlaps")
    if crossings.get("pairs"):
        review.append("possible_edge_crossings")
    if fonts.get("status") != "inspected":
        review.append("pdf_fonts_unavailable")
    elif not fonts.get("all_embedded"):
        issues.append("pdf_fonts_not_embedded")
    if fonts.get("unexpected_fonts"):
        issues.append("pdf_font_mismatch")
    return {"status": "issues" if issues else "review" if review else "checks_clear",
            "issues": issues, "review": review, "manual_review_required": True}
