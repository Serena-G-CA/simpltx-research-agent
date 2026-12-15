"""Renderer-measured text/box audit for explicitly annotated local SVGs."""
import csv
import math
import shutil
import subprocess
from xml.etree import ElementTree as ET
from .typography import SVG, length_pt


def query_bounds(path, exe, ids=None):
    """Read finite positive Inkscape drawing bounds in CSS pixels, once per SVG."""
    wanted = None if ids is None else set(ids)
    raw = subprocess.run([exe, str(path), "--query-all"], check=True,
                         capture_output=True, text=True, timeout=30).stdout
    boxes = {}
    for row in csv.reader(raw.splitlines()):
        if len(row) != 5 or (wanted is not None and row[0] not in wanted):
            continue
        box = tuple(map(float, row[1:]))
        if all(math.isfinite(v) for v in box) and min(box[2:]) > 0:
            boxes[row[0]] = box
    return boxes


def check_rendered(path, width_pt, padding_pt=2, center_pt=2):
    """Use Inkscape drawing bounds; only explicit text/rectangle pairs."""
    if not all(math.isfinite(x) and x > 0 for x in (width_pt, padding_pt, center_pt)):
        raise ValueError("width and tolerances must be positive and finite")
    root = ET.parse(path).getroot()
    width = length_pt(root.get("width"))
    if width <= 0:
        raise ValueError("invalid SVG width")
    factor = .75 * width_pt / width
    ids, pairs = {}, []
    for el in root.iter():
        ident = el.get("id")
        if ident:
            if ident in ids:
                raise ValueError("duplicate SVG id: " + ident)
            ids[ident] = el
        if el.get("data-label-for") is not None:
            if el.tag != SVG+"text" or not ident:
                raise ValueError("annotated label must be text with an id")
            pairs.append((ident, el.get("data-label-for")))
    for label, target in pairs:
        if target not in ids or ids[target].tag != SVG+"rect":
            raise ValueError("label target must be an identified rect: " + label)
    result = {"status":"unavailable","pairs":len(pairs),"checked":0,"issues":[],
              "missing":[],"manual_review_required":True,
              "scope":"Inkscape drawing bounds for explicit pairs; no path or aesthetic certification."}
    exe = shutil.which("inkscape")
    if not exe or not pairs:
        result["reason"] = "Inkscape unavailable" if not exe else "no annotated text/container pairs"
        return result
    try:
        boxes = query_bounds(path, exe, {ident for pair in pairs for ident in pair})
    except (OSError,ValueError,subprocess.SubprocessError) as exc:
        result["reason"] = str(exc)
        return result
    for label, target in pairs:
        if label not in boxes or target not in boxes:
            result["missing"].append(label)
            continue
        x,y,w,h = boxes[label]
        a,b,c,d = boxes[target]
        gaps = [factor*v for v in (x-a, y-b, a+c-x-w, b+d-y-h)]
        offset = [factor*(x+w/2-a-c/2), factor*(y+h/2-b-d/2)]
        result["checked"] += 1
        flags = []
        if min(gaps) < 0:
            flags.append("overflow")
        elif min(gaps) < padding_pt:
            flags.append("low_padding")
        if max(map(abs,offset)) > center_pt:
            flags.append("off_center")
        if flags:
            result["issues"].append({"label":label,"container":target,"flags":flags,
                                     "padding_pt":[round(v,2) for v in gaps],
                                     "offset_pt":[round(v,2) for v in offset]})
    result["status"] = "partial" if result["missing"] else "measured"
    return result
