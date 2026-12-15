"""Aligned scheduling small multiples from explicit interval traces."""
import math
from ._svg import document, finish, rect, text, path, run_cli

COLORS = {"small": ("#DCEAFF", "#5685C2"), "large": ("#EBEEF0", "#586473")}


def render(panels, horizon, lanes):
    if type(horizon) not in (int,float) or not math.isfinite(horizon) or not 0 < horizon <= 100000:
        raise ValueError("invalid horizon")
    if not isinstance(lanes,list) or not 1 <= len(lanes) <= 8 or any(
            not isinstance(s,str) or not 1 <= len(s) <= 12 for s in lanes) or len(set(lanes)) != len(lanes):
        raise ValueError("1–8 unique short lane names required")
    if not isinstance(panels,list) or not 1 <= len(panels) <= 6:
        raise ValueError("1–6 panels required")
    left, span, row = 65, 400, 19
    stride = 38 + row*len(lanes)
    parts = document(48+stride*len(panels))
    for i,(kind,(fill,stroke)) in enumerate(COLORS.items()):
        rect(parts, 155+i*100, 8, 14, 8, fill, stroke)
        text(parts, 174+i*100, 16, kind+" model", anchor="start")
    for j,panel in enumerate(panels):
        name, events = panel["name"], panel["events"]
        if not isinstance(name,str) or not 1 <= len(name) <= 50 or not isinstance(events,list) or len(events)>300:
            raise ValueError("invalid panel")
        top = 29+j*stride
        # Pale guides retain time alignment without boxing the entire lane.
        for tick in range(1,4):
            x = left+span*tick/4
            path(parts,f"M{x} {top+7} V{top+7+len(lanes)*row}",arrow=False,width=.4,color="#D8DDE0")
        text(parts, 8, top, name, anchor="start", weight="bold")
        ends = {lane:0 for lane in lanes}
        by_lane = {lane:[] for lane in lanes}
        for event in events:
            lane, start, end, kind = (event[k] for k in ("lane","start","end","kind"))
            if lane not in by_lane or kind not in COLORS or any(
                    type(v) not in (int,float) or not math.isfinite(v) for v in (start,end)) or not 0 <= start < end <= horizon:
                raise ValueError("invalid interval")
            by_lane[lane].append((start,end,kind))
        for i,lane in enumerate(lanes):
            y = top+7+i*row
            text(parts,left-5,y+11,lane,anchor="end")
            for start,end,kind in sorted(by_lane[lane]):
                if start < ends[lane]:
                    raise ValueError("overlapping lane intervals")
                ends[lane] = end
                x,w = left+span*start/horizon,span*(end-start)/horizon
                rect(parts,x,y,w,14,*COLORS[kind],attrs='data-event="true"',radius=0)
        for barrier in panel.get("barriers", []):
            if type(barrier) not in (int,float) or not math.isfinite(barrier) or not 0 <= barrier <= horizon:
                raise ValueError("invalid barrier time")
            x = left+span*barrier/horizon
            path(parts,f"M{x} {top+5} V{top+7+len(lanes)*row}",arrow=False,dash=True,width=.8,color="#676D70")
        axis = top+7+len(lanes)*row
        path(parts,f"M{left} {axis} H{left+span}",arrow=False)
        for i in range(5):
            x = left+span*i/4
            path(parts,f"M{x} {axis} v3",arrow=False)
            if j==len(panels)-1:
                text(parts,x,axis+13,format(horizon*i/4,".4g"),size=8)
    text(parts,265,40+stride*len(panels),"Time (supplied units)",size=9)
    return finish(parts)


if __name__ == "__main__":
    run_cli(render, __doc__, spec=True)
