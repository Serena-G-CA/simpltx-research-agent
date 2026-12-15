"""Matched top-down snapshots from explicitly supplied poses; no motion inference."""
import math
from .panels import ID, color, number, point, render, text_glyph as label
from ._svg import run_cli

PANEL_W, PANEL_H = 156, 136
PLOT_W, PLOT_H = 136, 84


def specification(world, objects, tracks, frames, evidence="schematic", source=None,
                  time_unit="step", include_missing_photos=False):
    w, h = map(number, world)
    if min(w, h) <= 0 or not .1 <= w/h <= 10:
        raise ValueError("invalid world extent")
    if evidence not in ("schematic", "supplied"):
        raise ValueError("invalid scene evidence status")
    if evidence == "supplied" and (not isinstance(source, str) or not source.strip()):
        raise ValueError("supplied trajectory requires provenance")
    if time_unit not in ("step", "s", "ms"):
        raise ValueError("unsupported time unit")
    if not isinstance(tracks, list) or not 1 <= len(tracks) <= 4:
        raise ValueError("expected one to four named tracks")
    ids = set()
    for track in tracks:
        ident = track["id"]
        if not isinstance(ident, str) or not ID.fullmatch(ident) or len(ident) > 8 or ident in ids:
            raise ValueError("invalid or duplicate track ID")
        ids.add(ident)
        color(track["role"])
        if not 0 < number(track["radius"]) <= min(w,h)/4:
            raise ValueError("invalid footprint radius")
    if not isinstance(frames, list) or not 2 <= len(frames) <= 6:
        raise ValueError("expected two to six sampled frames")
    times = [number(frame["time"]) for frame in frames]
    if any(t < 0 for t in times) or any(a >= b for a,b in zip(times,times[1:])):
        raise ValueError("timestamps must strictly increase")
    if time_unit == "step" and any(t != int(t) for t in times):
        raise ValueError("step index must be integral")
    scale = min(PLOT_W/w, PLOT_H/h)
    ox, oy = 10+(PLOT_W-w*scale)/2, 19+(PLOT_H-h*scale)/2

    def xy(p):
        x,y = point(p,w,h)
        return [ox+x*scale,oy+(h-y)*scale]

    static = [{"kind":"rect","at":[ox,oy],"size":[w*scale,h*scale],"role":"white"}]
    if not isinstance(objects,list) or len(objects)>12:
        raise ValueError("invalid static object list")
    for obj in objects:
        x,y = point(obj["at"],w,h)
        a,b = map(number,obj["size"])
        if min(a,b)<=0:
            raise ValueError("invalid object size")
        point((x+a,y+b),w,h)
        static.append({"kind":"rect","at":xy((x,y+b)),"size":[a*scale,b*scale],
                       "role":obj["role"]})
    poses = []
    for frame in frames:
        p = frame["poses"]
        if not isinstance(p,dict) or set(p)!=ids:
            raise ValueError("each frame must contain exactly the declared track IDs")
        checked = {}
        for track in tracks:
            ident=track["id"]
            x,y,heading = map(number,p[ident])
            rad=track["radius"]
            point((x-rad,y-rad),w,h)
            point((x+rad,y+rad),w,h)
            if not -360<=heading<=360:
                raise ValueError("heading outside supported range")
            checked[ident]=(x,y,heading)
        poses.append(checked)

    width=6+len(frames)*PANEL_W
    top=68 if include_missing_photos else 4
    panels=[]
    if include_missing_photos:
        for i,title in enumerate(("a  Teleoperation photograph","b  Autonomous task photographs")):
            half=(width-12)/2
            panels.append({"id":f"photo-{i}","title":title,"at":[4+i*(half+4),4],
                           "size":[half,60],"evidence":"missing"})
    for i,(t,frame) in enumerate(zip(times,poses)):
        glyphs=list(static)
        for track in tracks:
            ident=track["id"]
            history=[xy(p[ident][:2]) for p in poses[:i+1]]
            if len(history)>1:
                glyphs.append({"kind":"curve","points":history,"style":"dashed","marks":list(range(len(history)))})
            x,y,heading=frame[ident]
            theta=math.radians(heading)
            radius=track["radius"]
            # A triangular heading marker within a declared circular footprint.
            ring=[xy((x+radius*math.cos(theta+a),y+radius*math.sin(theta+a)))
                  for a in (0,2.45,-2.45)]
            cx,cy=xy((x,y))
            radius_pt=radius*scale
            glyphs.extend([{"kind":"ellipse","at":[cx-radius_pt,cy-radius_pt],
                            "size":[2*radius_pt,2*radius_pt],"role":track["role"]},
                           {"kind":"region","rings":[ring],"role":track["role"]},
                           label(cx-3,cy+3,ident)])
        glyphs.append(label(10,113,"Dashed: sampled history"))
        glyphs.append(label(10,124,"No interpolated motion claim"))
        title=f"{'step' if time_unit=='step' else 't'} = {t:g}" + ("" if time_unit=="step" else f" {time_unit}")
        panel={"id":f"frame-{i}","title":title,"at":[3+i*PANEL_W,top],
               "size":[PANEL_W-2,PANEL_H],"evidence":evidence,"glyphs":glyphs}
        if source:
            panel["source"]=source
        panels.append(panel)
    return {"title":"Matched top-down pose storyboard","width":width,
            "height":top+PANEL_H+4,"panels":panels}


def storyboard(**kwargs):
    return render(**specification(**kwargs))


if __name__=="__main__":
    run_cli(storyboard,"Render explicit sampled pose storyboard",spec=True)
