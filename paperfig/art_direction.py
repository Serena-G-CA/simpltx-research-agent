"""Advisory SVG source screening; no rendered or aesthetic judgment."""
import argparse
from collections import Counter
import json
import math
from xml.etree import ElementTree as ET

from .typography import SVG
from .reference_geometry import geometry

SHAPES = {"rect", "circle", "ellipse", "line", "polyline", "polygon", "path"}
SKIP = {"defs", "metadata", "title", "desc", "clipPath", "mask", "marker", "pattern", "symbol"}
INDIRECT = {"style", "use", "image", "foreignObject", "switch"}


def screen(path):
    root = ET.parse(path).getroot()
    if root.tag != SVG + "svg":
        raise ValueError("expected an SVG root")
    marks, sizes, fills = Counter(), Counter(), Counter()
    limitations = set()

    def visit(el):
        tag = el.tag.split("}")[-1]
        if tag in SKIP:
            if tag not in {"metadata", "title", "desc"}:
                limitations.add("definitions and indirect content are not expanded")
            return
        if tag in INDIRECT or any(k in el.attrib for k in (
                "style", "class", "transform", "display", "visibility",
                "opacity", "clip-path", "mask", "filter", "fill-opacity")):
            limitations.add("complex styling, visibility or geometry is not resolved")
        if tag in INDIRECT:
            return
        if el.get("display") == "none" or el.get("visibility") == "hidden":
            return
        if tag in SHAPES:
            marks[tag] += 1
            fill = el.get("fill", "").strip().lower()
            if fill.startswith("#") and len(fill) in (4, 7):
                if len(fill) == 4:
                    fill = "#" + "".join(c * 2 for c in fill[1:])
                fills[fill] += 1
            if tag == "rect":
                try:
                    size = tuple(float(el.get(k, "")) for k in ("width", "height"))
                    if all(math.isfinite(x) and x > 0 for x in size):
                        sizes[size] += 1
                    else:
                        limitations.add("some rectangle dimensions are not positive finite numbers")
                except ValueError:
                    limitations.add("some rectangle dimensions are not plain numbers")
        elif tag == "text":
            marks[tag] += 1
        for child in el:
            visit(child)

    visit(root)
    count = sum(marks[k] for k in SHAPES)
    rects = marks["rect"]
    repeated = max(sizes.values(), default=0)
    prompts = []
    if count >= 6 and rects / count >= .6:
        prompts.append("box_dominance: review whether rectangles encode genuine boundaries or operators")
    if repeated >= 4:
        prompts.append("repeated_rectangles: retain scientifically required regularity; compare a relation-first sketch")
    if len(fills) >= 6:
        prompts.append("many_explicit_fills: review semantic identity, quantitative scales and focal hierarchy")
    return {"primitive_counts": dict(sorted(marks.items())),
            "largest_equal_rectangle_group": repeated,
            "explicit_shape_fills": dict(sorted(fills.items())),
            "review_prompts": prompts,
            "limitations": sorted(limitations),
            "manual_review_required": True,
            "scope": "Source counts only; no actual visibility, rendered geometry, scientific fidelity or aesthetic score."}


def composition_metrics(page):
    """Advisory node-box proxies, not pixel saliency or aesthetic scoring."""
    aspect, boxes = geometry(**page)
    areas = {k:w*h for k,(x,y,w,h) in boxes.items()}
    total = sum(areas.values())
    cx = sum(boxes[k][0]*a for k,a in areas.items())/total
    cy = sum(boxes[k][1]*a for k,a in areas.items())/total/aspect
    # Exact union area of axis-aligned boxes; overlaps are not double counted.
    edges = sorted({x+s*w/2 for x,y,w,h in boxes.values() for s in (-1,1)})
    covered = 0.
    for left,right in zip(edges,edges[1:]):
        intervals = sorted((y-h/2,y+h/2) for x,y,w,h in boxes.values()
                           if x-w/2 < right and x+w/2 > left)
        end = -math.inf
        length = 0.
        for lo,hi in intervals:
            length += max(0.,hi-max(lo,end))
            end = max(end,hi)
        covered += (right-left)*length
    repeat = max(sum(abs(a-b)<=.1*min(a,b) for b in areas.values())
                 for a in areas.values())
    return {"node_count":len(boxes), "node_box_coverage":min(1.,covered/aspect),
            "area_weighted_center":[cx,cy], "similar_area_group":repeat,
            "largest_node_area_share":max(areas.values())/total}


def composition_feedback(reference, candidate):
    """Report differences, not universal ideals of balance or symmetry."""
    ref, cand = composition_metrics(reference), composition_metrics(candidate)
    delta = {k:cand[k]-ref[k] for k in ("node_box_coverage","similar_area_group",
                                        "largest_node_area_share")}
    delta["area_weighted_center"] = [b-a for a,b in zip(ref["area_weighted_center"],
                                                       cand["area_weighted_center"])]
    prompts = []
    if abs(delta["node_box_coverage"]) > .10:
        prompts.append({"issue":"coverage_difference","action":"review_spacing",
                        "detail":"Compare spacing candidates; box coverage is not actual ink or whitespace."})
    if max(map(abs,delta["area_weighted_center"])) > .10:
        prompts.append({"issue":"center_difference","action":"review_focal_placement",
                        "detail":"Inspect relative placement of the scientific focal object."})
    if delta["similar_area_group"] >= 2:
        prompts.append({"issue":"repetition_difference","action":"review_glyph_identity",
                        "detail":"Keep required repeated objects; consider nonsemantic border removal only with approval."})
    if abs(delta["largest_node_area_share"]) > .15:
        prompts.append({"issue":"hierarchy_difference","action":"review_focal_hierarchy",
                        "detail":"Check whether relative node sizes convey the intended scientific claim."})
    return {"reference":ref,"candidate":cand,"delta":delta,"review_prompts":prompts,
            "manual_review_required":True,
            "scope":"Matched node-box proxies; not raster perception, actual ink, or aesthetic judgment."}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("svg")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(screen(args.svg), indent=2))
        return 0
    except (OSError, ValueError, ET.ParseError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
