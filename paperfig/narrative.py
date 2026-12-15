"""Claim-first grid composition with explicit reading order and evidence roles."""
import json
import argparse
from pathlib import Path
from .panels import ID, number, render
from ._svg import write_json

ROLES = {"mechanism", "measurement", "structure", "comparison", "limitation", "context"}


def plan(title, width, height, grid, panels, gap=8):
    width, height, gap = map(number, (width, height, gap))
    cols, rows = grid
    if (not 144 <= width <= 1200 or not 96 <= height <= 1200
            or any(type(n) is not int or not 1 <= n <= 8 for n in (cols, rows))
            or not 4 <= gap <= 24 or not 2 <= len(panels) <= 24):
        raise ValueError("invalid narrative canvas or grid")
    cw, ch = (width-(cols+1)*gap)/cols, (height-(rows+1)*gap)/rows
    occupied, ids, groups, output, audit = set(), set(), {}, [], []
    focus_areas, support_areas, warnings = [], [], []
    previous = (-1, -1)
    for i,p in enumerate(panels):
        pid = p["id"]
        if not isinstance(pid,str) or not ID.fullmatch(pid) or pid in ids:
            raise ValueError("invalid or duplicate panel ID")
        c,r,cs,rs = p["cell"]
        if (any(type(n) is not int for n in (c,r,cs,rs)) or min(c,r)<0
                or min(cs,rs)<1 or c+cs>cols or r+rs>rows):
            raise ValueError("invalid panel grid span")
        if (r,c) <= previous:
            raise ValueError("panels must follow declared row-major reading order")
        previous = (r,c)
        cells = {(x,y) for x in range(c,c+cs) for y in range(r,r+rs)}
        if occupied & cells:
            raise ValueError("overlapping panel grid spans")
        occupied |= cells
        w,h = cs*cw+(cs-1)*gap, rs*ch+(rs-1)*gap
        if w<68 or h<45:
            raise ValueError("panel below minimum physical size; change grid or insertion width")
        role, priority, evidence = p["role"],p["priority"],p["evidence"]
        if role not in ROLES or priority not in ("focus","support"):
            raise ValueError("invalid narrative role or priority")
        claim = p["claim"]
        if not isinstance(claim,str) or not claim.strip():
            raise ValueError("declare the panel claim or question")
        deps = p.get("after",[])
        if not isinstance(deps,list) or len(deps)!=len(set(deps)) or not set(deps)<=ids:
            raise ValueError("reading dependencies must reference distinct earlier panels")
        ids.add(pid)
        (focus_areas if priority=="focus" else support_areas).append(w*h)
        if evidence not in ("schematic","supplied","missing"):
            raise ValueError("invalid evidence status")
        glyphs=p.get("glyphs",[])
        if not isinstance(glyphs,list) or (evidence=="missing" and glyphs):
            raise ValueError("missing panel cannot contain evidence glyphs")
        if evidence=="supplied" and (not isinstance(p.get("source"),str) or not p["source"].strip()):
            raise ValueError("supplied panel requires provenance")
        if role=="measurement" and evidence=="schematic":
            warnings.append(f"{pid}: schematic measurement panel; not empirical evidence")
        pair=p.get("comparison_group")
        if pair is not None:
            frame=p.get("frame")
            if (not isinstance(pair,str) or not ID.fullmatch(pair)
                    or not isinstance(frame,str) or not frame.strip()):
                raise ValueError("comparison requires group and declared frame")
            groups.setdefault(pair,[]).append((pid,w,h,frame))
        out={"id":pid,"title":f"{chr(97+i)}  {p['title']}",
             "at":[gap+c*(cw+gap),gap+r*(ch+gap)],"size":[w,h],
             "evidence":evidence,"glyphs":glyphs}
        if p.get("source"):
            out["source"]=p["source"]
        output.append(out)
        audit.append({"id":pid,"letter":chr(97+i),"role":role,"priority":priority,
                      "claim":claim,"after":deps,"evidence":evidence,
                      "comparison_group":pair,"source":p.get("source")})
    if len(focus_areas)!=1:
        raise ValueError("declare exactly one focal panel")
    if support_areas and focus_areas[0]<max(support_areas)-1e-8:
        raise ValueError("focal panel must be at least as large as each support panel")
    for group,members in groups.items():
        if len(members)<2:
            raise ValueError("comparison group needs at least two panels")
        _,w,h,frame=members[0]
        if any(abs(x-w)>1e-8 or abs(y-h)>1e-8 or key!=frame for _,x,y,key in members[1:]):
            raise ValueError("comparison panel dimensions or declared frames differ")
    if any(p["priority"]=="focus" and p["evidence"]=="missing" for p in panels):
        warnings.append("focal evidence missing; do not claim publication-ready output")
    return {"figure":{"title":title,"width":width,"height":height,"panels":output},
            "audit":{"panels":audit,"warnings":warnings,
                     "scope":"Declared narrative, grid, source and frame consistency only; no visual, entailment or data verification."}}


def narrative(**kwargs):
    return render(**plan(**kwargs)["figure"])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--audit",type=Path)
    args=parser.parse_args()
    result=plan(**json.loads(args.spec.read_text(encoding="utf-8")))
    args.output.write_text(render(**result["figure"]),encoding="utf-8")
    if args.audit:
        write_json(args.audit, result["audit"])


if __name__=="__main__":
    main()
