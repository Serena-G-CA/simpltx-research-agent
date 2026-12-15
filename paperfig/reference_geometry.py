"""Compare explicitly matched landmarks; rank only independently eligible layouts."""
import argparse
import json
import math
from pathlib import Path
from ._svg import write_json


def geometry(width, height, landmarks):
    """Normalize pixel or point boxes to page width, preserving aspect ratio."""
    if any(type(v) not in (int, float) or not math.isfinite(v) or v <= 0
           for v in (width, height)):
        raise ValueError("positive finite page dimensions required")
    if not isinstance(landmarks, dict) or not 1 <= len(landmarks) <= 600:
        raise ValueError("1–600 named landmarks required")
    result = {}
    for name, box in landmarks.items():
        if not isinstance(name, str) or not name or not isinstance(box, (list, tuple)) or len(box) != 4:
            raise ValueError("named [x,y,width,height] boxes required")
        if any(type(v) not in (int, float) or not math.isfinite(v) for v in box):
            raise ValueError("finite box coordinates required")
        x, y, w, h = box
        if min(x,y) < 0 or min(w,h) <= 0 or x+w > width or y+h > height:
            raise ValueError("landmark outside page")
        result[name] = ((x+w/2)/width, (y+h/2)/width, w/width, h/width)
    return height/width, result


def graph_landmarks(graph, names):
    """Extract matched Graphviz node boxes in graph-relative top-left points.

    Graphviz coordinates exclude SVG outer padding; reference must use the
    same graph-content crop, not the full rendered page.
    """
    x0, y0, x1, y1 = map(float, graph["bb"].split(","))
    boxes = {}
    wanted = set(names)
    for obj in graph.get("objects", []):
        name = obj.get("name")
        if name not in wanted or not all(k in obj for k in ("pos", "width", "height")):
            continue
        if name in boxes:
            raise ValueError("duplicate graph landmark")
        x, y = map(float, obj["pos"].split(","))
        w, h = 72*float(obj["width"]), 72*float(obj["height"])
        left, top = x-x0-w/2, y1-y-h/2
        # Graphviz rounds sizes independently of bounding boxes. Allow only
        # tiny numerical edge excursions, not genuine out-of-bounds nodes.
        right, bottom = left+w, top+h
        width, height = x1-x0, y1-y0
        if min(left, top) < -.05 or right > width+.05 or bottom > height+.05:
            raise ValueError("graph landmark outside bounds")
        left, top = max(0., left), max(0., top)
        boxes[name] = [left, top, min(width,right)-left, min(height,bottom)-top]
    if set(boxes) != wanted:
        raise ValueError("missing graph landmarks")
    result = {"width":x1-x0, "height":y1-y0, "landmarks":boxes}
    geometry(**result)
    return result


def compare(reference, candidate):
    """Per-landmark center and size errors, in fractions of insertion width."""
    rh, ref = geometry(**reference)
    ch, cand = geometry(**candidate)
    if ref.keys() != cand.keys():
        raise ValueError("explicit one-to-one landmark correspondence required")
    rows = {}
    for name in sorted(ref):
        x,y,w,h = ref[name]
        a,b,c,d = cand[name]
        rows[name] = {"center": math.hypot(x-a,y-b),
                      "size": math.hypot(w-c,h-d)}
    count = len(rows)
    metrics = {"center": sum(v["center"] for v in rows.values())/count,
               "size": sum(v["size"] for v in rows.values())/count,
               "aspect": abs(rh-ch)}
    return {"landmarks": rows, "metrics": metrics,
            "loss": sum(metrics.values()), "manual_review_required": True}


def rank(reference, candidates):
    """Retain all rows; never promote failed quality gates or claim aesthetics."""
    geometry(**reference)
    seen, rows = set(), []
    for item in candidates:
        name = item["id"]
        if not isinstance(name,str) or not name or name in seen:
            raise ValueError("unique candidate IDs required")
        seen.add(name)
        row = {"id": name, "eligible": item.get("eligible_for_review") is True}
        try:
            row.update(compare(reference, item["geometry"]))
        except (ValueError, TypeError, KeyError) as exc:
            row.update(eligible=False, reason=str(exc))
        rows.append(row)
    valid = sorted((r for r in rows if r["eligible"]), key=lambda r:(r["loss"],r["id"]))
    return {"candidates": rows, "geometry_preference": valid[0]["id"] if valid else None,
            "selected": None, "manual_review_required": True,
            "scope": "Matched landmark geometry only; eligibility supplied by caller, not independently certified."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("output", type=Path)
    a = p.parse_args()
    data = json.loads(a.input.read_text(encoding="utf-8"))
    write_json(a.output, rank(**data))


if __name__ == "__main__":
    main()
