"""Editable point-coordinate figure projects and deterministic vector export."""
import copy
import io
import json
import math
import re
import shutil
import subprocess
import tempfile
import textwrap
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from .core import validate
from .publication import contrast, node_colors
from .layout import select_layout, graphviz_json
from .renderproof import query_bounds
from .routing import intersects, overlapping_pairs
from .manuscript import brief, evidence_report, normalize_source
from .quality import pdf_fonts
from .routing import (detour, route_hits, crossing_pairs, choose_label,
                      label_box, label_node_conflicts, cubic_points)
from .typography import check_svg

NS="http://www.w3.org/2000/svg"
ET.register_namespace("",NS)
COLOR=re.compile(r"^#[0-9a-fA-F]{6}$")
def tag(parent,name,attrs=None,text=None):
    e=ET.SubElement(parent,"{"+NS+"}"+name,{k:str(v) for k,v in (attrs or {}).items()})
    if text is not None: e.text=text
    return e

def num(v,lo,hi,name):
    if type(v) not in (int,float) or not lo<=v<=hi:
        raise ValueError(name+" out of range")
    return v

def color(v):
    if not isinstance(v,str) or not COLOR.fullmatch(v): raise ValueError("Colors must be six-digit hex")
    return v

def point(p):
    if not isinstance(p,list) or len(p)!=2: raise ValueError("Point must have x and y")
    return [num(v,-2000,4000,"point") for v in p]

def check_project(project):
    if not isinstance(project,dict) or type(project.get("version")) is not int or project.get("version")!=1: raise ValueError("Unknown project format")
    spec=project["spec"]
    validate(spec)
    d=project["design"]
    cfg=brief(d["venue"],d["width_pt"],d["figure_type"],d["palette"],d.get("requirements",""))
    if spec["width_pt"]!=cfg["width_pt"]: raise ValueError("Spec and design width differ")
    source=project.get("source","")
    if source: normalize_source(source)
    if not isinstance(source,str): raise ValueError("Source must be text")
    layout=project["layout"]
    width=num(layout["width"],72,1200,"canvas width")
    height=num(layout["height"],24,2000,"canvas height")
    if width!=spec["width_pt"]: raise ValueError("Canvas width must match insertion width")
    if set(layout["nodes"])!={n["id"] for n in spec["nodes"]}: raise ValueError("Layout node IDs must match specification")
    for n in layout["nodes"].values():
        for k,lo,hi in (("x",-2000,4000),("y",-2000,4000),("w",8,1200),("h",8,1200),("font",3,32),("stroke_width",.2,5)):
            num(n[k],lo,hi,k)
        for k in ("fill","stroke","text"): color(n[k])
    if len(layout["edges"])!=len(spec["edges"]): raise ValueError("Layout edge count must match specification")
    for e in layout["edges"]:
        if e.get("source_port","auto") not in ("auto","left","right","top","bottom") or e.get("target_port","auto") not in ("auto","left","right","top","bottom"): raise ValueError("Invalid port")
        if not isinstance(e["bends"],list) or len(e["bends"])>16: raise ValueError("At most 16 bend points per edge")
        for p in e["bends"]: point(p)
        if e.get("label_at") is not None: point(e["label_at"])
        num(e["font"],3,32,"edge font");num(e["stroke_width"],.2,5,"edge stroke")
        color(e["stroke"]);color(e["text"])
    num(layout["phase_font"],3,32,"phase font")
    return cfg

def new_project(spec, source, design, generation=None, mode="auto"):
    validate(spec)
    cfg=design["publication"]
    dot=shutil.which("dot")
    if not dot: raise ValueError("Install Graphviz (dot) for automatic layout")
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        result={}
        selection,_,_=select_layout(spec,cfg,dot,work,mode,graph_out=result)
        g=result["graph"] if result["graph"] is not None else graphviz_json(dot,work/"figure.dot")
    x0,y0,x1,y1=map(float,g["bb"].split(","))
    width=float(spec["width_pt"]);margin=18
    scale=(width-2*margin)/max(x1-x0,1)
    height=max(60,(y1-y0)*scale+2*margin)
    if height>2000: raise ValueError("Graph too tall at insertion width; simplify or split the figure")
    font=6 if cfg["profile"]=="nature" else max(8,cfg["minimum_pt"])
    def xy(x,y): return [round(margin+(x-x0)*scale,3),round(margin+(y1-y)*scale,3)]
    raw_nodes={o["name"]:o for o in g.get("objects",[]) if "pos" in o and "width" in o}
    nodes={}
    for n in spec["nodes"]:
        o=raw_nodes[n["id"]]
        x,y=map(float,o["pos"].split(","))
        cx,cy=xy(x,y)
        w=max(18,float(o["width"])*72*scale);h=max(16,float(o["height"])*72*scale)
        cols=node_colors(n["role"],design["palette"])
        nodes[n["id"]]={"x":round(cx-w/2,3),"y":round(cy-h/2,3),"w":round(w,3),"h":round(h,3),
                        "font":font,"fill":cols["fill"],"stroke":cols["stroke"],"text":cols["text"] if cfg["profile"]!="nature" else "#25282B",
                        "stroke_width":1 if n["role"]=="contribution" else .7}
    edges=[]
    by_index={o.get("_gvid"):o.get("name") for o in g.get("objects",[]) if "pos" in o}
    candidates={}
    for e in g.get("edges",[]):
        key=(by_index.get(e.get("tail")),by_index.get(e.get("head")),e.get("label",""))
        candidates.setdefault(key,[]).append(e)
    for e in spec["edges"]:
        key=(e["source"],e["target"],e["label"])
        raw_edge=(candidates.get(key) or [{}]).pop(0)
        label_at=None
        if raw_edge.get("lp"):
            label_at=xy(*map(float,raw_edge["lp"].split(",")))
            label_at[1]+=font*.32
        bends=[]
        for op in raw_edge.get("_draw_",[]):
            if op.get("op") not in ("b","B"): continue
            bends.extend(xy(*p) for p in cubic_points(op.get("points",[]), (.25,.5,.75,1.)))
        if len(bends)>16:
            bends=[bends[round(i*(len(bends)-1)/15)] for i in range(16)]
        edges.append({"bends":bends,"label_at":label_at,"source_port":"auto","target_port":"auto",
                      "font":font,"stroke_width":.7,"stroke":"#676D70","text":"#25282B"})
    project={"version":1,"spec":copy.deepcopy(spec),"source":source,"design":design,
             "generation":generation or {"method":"author-imported","model":None},
             "initial_layout_selection":selection,
             "layout":{"width":width,"height":round(height,3),"nodes":nodes,"edges":edges,"phase_font":font}}
    check_project(project)
    return project

def center(n): return (n["x"]+n["w"]/2,n["y"]+n["h"]/2)

def side(n, toward, preferred="auto"):
    cx,cy=center(n)
    dx,dy=toward[0]-cx,toward[1]-cy
    if preferred=="auto":
        preferred=("right" if dx>=0 else "left") if abs(dx)/n["w"]>=abs(dy)/n["h"] else ("bottom" if dy>=0 else "top")
    return {"left":(n["x"],cy),"right":(n["x"]+n["w"],cy),"top":(cx,n["y"]),"bottom":(cx,n["y"]+n["h"])}[preferred]

def route(a,b,style,same=False):
    bends=[tuple(p) for p in style["bends"]]
    if same and not bends:
        x,y=center(a);right=a["x"]+a["w"];top=a["y"]
        bends=[(right+12,y),(right+12,top-12),(x,top-12)]
    start=side(a,bends[0] if bends else center(b),style.get("source_port","auto"))
    end=side(b,bends[-1] if bends else center(a),style.get("target_port","auto"))
    if not bends and start[0]!=end[0] and start[1]!=end[1]:
        if abs(end[0]-start[0])>=abs(end[1]-start[1]):
            m=(start[0]+end[0])/2;bends=[(m,start[1]),(m,end[1])]
        else:
            m=(start[1]+end[1])/2;bends=[(start[0],m),(end[0],m)]
    return [start]+bends+[end]

def wrap_label(label,w,font):
    # Conservative approximate character estimate. Actual glyph boxes audited separately.
    return textwrap.wrap(label,width=max(1,int((w-6)/(font*.55))),break_long_words=True,break_on_hyphens=False) or [label]

def svg_and_geometry(project):
    cfg=check_project(project)
    spec=project["spec"];layout=project["layout"];nodes=layout["nodes"];W,H=layout["width"],layout["height"]
    font=cfg["publication"]["font"]
    root=ET.Element("{"+NS+"}svg",{"width":str(W)+"pt","height":str(H)+"pt","viewBox":"0 0 %s %s"%(W,H),"font-family":font,"role":"img"})
    tag(root,"title",text=spec["title"])
    tag(root,"rect",{"width":W,"height":H,"fill":"#FFFFFF"})
    defs=tag(root,"defs")
    phases=tag(root,"g",{"id":"phases"})
    problems=[];label_ids=[];routes=[];phase_boxes=[];label_boxes={};occupied=[]
    def label(parent,id,x,y,text,size,fill,anchor="middle"):
        label_ids.append(id)
        label_boxes[id]=label_box(text,x,y,size)
        if id.startswith(("phase_label_","edge_label_")): occupied.append(label_boxes[id])
        return tag(parent,"text",{"id":id,"x":round(x,4),"y":round(y,4),"font-size":size,"fill":fill,"text-anchor":anchor},text)
    for i,phase in enumerate(spec["phases"]):
        group=[nodes[n["id"]] for n in spec["nodes"] if n["phase"]==phase]
        if not group: continue
        x=min(n["x"] for n in group)-4;y=min(n["y"] for n in group)-layout["phase_font"]-7
        w=max(n["x"]+n["w"] for n in group)-x+4;h=max(n["y"]+n["h"] for n in group)-y+4
        tag(phases,"rect",{"x":x,"y":y,"width":w,"height":h,"rx":3,"fill":"none","stroke":"#C3C8CA","stroke-width":.6,"stroke-dasharray":"4 2"})
        label(phases,"phase_label_%d"%i,x+w/2,y+layout["phase_font"]+2,phase.replace("_"," "),layout["phase_font"],"#25282B")
        phase_boxes.append((phase,x,y,w,h))
        if x<0 or y<0 or x+w>W or y+h>H: problems.append("Phase boundary outside canvas: "+phase)
    eg=tag(root,"g",{"id":"edges"})
    for i,(e,s) in enumerate(zip(spec["edges"],layout["edges"])):
        ps=route(nodes[e["source"]],nodes[e["target"]],s,e["source"]==e["target"])
        if not s["bends"] and e["source"]!=e["target"]:
            obstacles=[n for nid,n in nodes.items() if nid not in (e["source"],e["target"])]
            ps=detour(ps,nodes[e["source"]],nodes[e["target"]],obstacles,W,H)
        routes.append(ps)
        group=tag(eg,"g",{"id":"edge_%d"%i,"data-edge":i})
        m=tag(defs,"marker",{"id":"arrow_%d"%i,"viewBox":"0 0 10 10","refX":10,"refY":5,"markerWidth":6,"markerHeight":6,"orient":"auto-start-reverse","markerUnits":"strokeWidth"})
        tag(m,"path",{"d":"M0 0 L10 5 L0 10 z","fill":s["stroke"]})
        attrs={"points":" ".join("%.4f,%.4f"%p for p in ps),"fill":"none","stroke":s["stroke"],"stroke-width":s["stroke_width"],"stroke-linejoin":"round","marker-end":"url(#arrow_%d)"%i}
        if e["kind"] in ("feedback","control"): attrs["stroke-dasharray"]="4 3"
        elif e["kind"]=="parameter": attrs["stroke-dasharray"]="1 2"
        tag(group,"polyline",attrs)
        x,y=s["label_at"] or choose_label(e["label"],s["font"],ps,list(nodes.values()),occupied,W,H)
        t=label(group,"edge_label_%d"%i,x,y,e["label"],s["font"],s["text"])
        t.set("paint-order","stroke");t.set("stroke","#FFFFFF");t.set("stroke-width","1.5");t.set("stroke-linejoin","round")
        if any(not (0<=x<=W and 0<=y<=H) for x,y in ps): problems.append("Edge outside canvas: "+str(i))
        if contrast(s["text"],"#FFFFFF")<4.5: problems.append("Low edge label contrast: "+str(i))
    ng=tag(root,"g",{"id":"nodes"})
    for i,n in enumerate(spec["nodes"]):
        p=nodes[n["id"]];x,y,w,h=(p[k] for k in ("x","y","w","h"))
        g=tag(ng,"g",{"id":"node_"+n["id"],"data-node":n["id"]})
        shape={"fill":p["fill"],"stroke":p["stroke"],"stroke-width":p["stroke_width"]}
        if n["role"]=="decision":
            tag(g,"polygon",dict(shape,points=" ".join("%.4f,%.4f"%v for v in [(x+w/2,y),(x+w,y+h/2),(x+w/2,y+h),(x,y+h/2)])))
        elif n["role"]=="store":
            cap=min(5,h/5)
            tag(g,"path",dict(shape,d="M %s %s A %s %s 0 0 1 %s %s L %s %s A %s %s 0 0 1 %s %s Z"%(x,y+cap,w/2,cap,x+w,y+cap,x+w,y+h-cap,w/2,cap,x,y+h-cap)))
            tag(g,"ellipse",dict(shape,cx=x+w/2,cy=y+cap,rx=w/2,ry=cap))
        else:
            tag(g,"rect",dict(shape,x=x,y=y,width=w,height=h,rx=3))
            if n["role"]=="output" and min(w,h)>8: tag(g,"rect",{"x":x+2,"y":y+2,"width":w-4,"height":h-4,"rx":2,"fill":"none","stroke":p["stroke"],"stroke-width":.5})
        lines=wrap_label(n["label"],w*(.66 if n["role"]=="decision" else 1),p["font"])
        for j,line in enumerate(lines):
            label(g,"node_label_%d_%d"%(i,j),x+w/2,y+h/2+(j-(len(lines)-1)/2)*p["font"]*1.15+p["font"]*.32,line,p["font"],p["text"])
        if len(lines)*p["font"]*1.15+4>h: problems.append("Estimated label overflow: "+n["id"])
        if x<0 or y<0 or x+w>W or y+h>H: problems.append("Node outside canvas: "+n["id"])
        if contrast(p["text"],p["fill"])<4.5 or contrast(p["stroke"],p["fill"])<3: problems.append("Low node contrast: "+n["id"])
    for items,message in (([(nid,tuple(n[k] for k in ("x","y","w","h"))) for nid,n in nodes.items()],"Node overlap"),
                          ([(p[0],p[1:]) for p in phase_boxes],"Phase boundaries overlap")):
        problems.extend(message+": "+a+" / "+b for a,b in overlapping_pairs(items))
    for i,(e,ps) in enumerate(zip(spec["edges"],routes)):
        for nid,n in nodes.items():
            if nid not in (e["source"],e["target"]) and route_hits(ps,n):
                problems.append("Edge %d crosses node %s"%(i,nid))
    for lid,nid in label_node_conflicts(label_boxes,nodes,{}):
        problems.append("Possible label / node collision: "+lid+" / "+nid)
    crossings=crossing_pairs(routes)
    for i,j in crossings["pairs"]:
        problems.append("Possible transverse edge crossing: %d / %d"%(i,j))
    if crossings["status"]!="estimated":
        problems.append("Edge crossing audit partial; inspect remaining pairs manually")
    return ET.tostring(root,encoding="unicode"),{"warnings":problems,"labels":label_ids,"routes":routes,"edge_crossings":crossings,"manual_review_required":True}

def measured_labels(path, label_ids, width, height):
    exe=shutil.which("inkscape")
    if not exe: return {"status":"unavailable","reason":"Inkscape missing"}
    try:
        boxes = {k:[v*.75 for v in box] for k,box in query_bounds(path, exe, label_ids).items()}
        outside=[k for k,(x,y,w,h) in boxes.items() if x<-.5 or y<-.5 or x+w>width+.5 or y+h>height+.5]
        overlaps=overlapping_pairs(boxes.items())
        return {"status":"measured" if len(boxes)==len(label_ids) else "partial","measured":len(boxes),"expected":len(label_ids),"possible_overlaps":overlaps,"outside":outside}
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        return {"status":"unavailable","reason":str(exc)}

def inspect(project, path, geometry):
    d=check_project(project);p=d["publication"]
    result={"semantic":validate(project["spec"]),"evidence":evidence_report(project["spec"],project.get("source","")),
            "venue":d,"generation":project.get("generation",{"method":"unknown"}),
            "geometry":{"warnings":geometry["warnings"],"edge_crossings":geometry.get("edge_crossings",{"status":"unavailable"}),"manual_review_required":True},
            "typography":check_svg(path,project["layout"]["width"],p["minimum_pt"],p["font"],p["maximum_pt"]),
            "measured_labels":measured_labels(path,geometry["labels"],project["layout"]["width"],project["layout"]["height"]),
            "limitations":["A quote match does not establish scientific entailment.","Verify arrow meaning, visual reading order, equations and publication/AI policy manually."]}
    if d["profile"]=="nature" and project["layout"]["height"]>170*72/25.4:
        result["geometry"]["warnings"].append("Nature primary figure exceeds 170 mm height")
    original=project.get("generation",{}).get("source_sha256")
    if original and original!=result["evidence"]["source_sha256"]:
        result["geometry"]["warnings"].append("Source differs from the manuscript used for model planning; recheck evidence and semantics")
    if d["profile"]=="nature" and project.get("generation",{}).get("method")!="author-imported":
        result["geometry"]["warnings"].append("Nature AI policy: author-origin not established; not submission-certified")
    return result

def export_bundle(project, png_dpi=600):
    num(png_dpi,150,1200,"PNG DPI")
    if project.get("layout",{}).get("width",0)*project.get("layout",{}).get("height",0)*(png_dpi/72)**2>80_000_000:
        raise ValueError("Requested PNG exceeds 80 million pixels; choose lower DPI or split figure")
    svg,geom=svg_and_geometry(project)
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp);path=work/"figure.svg";path.write_text(svg,encoding="utf-8")
        audit=inspect(project,path,geom);exe=shutil.which("inkscape")
        audit["exports"]={"svg":"complete","pdf":"unavailable","png":"unavailable"}
        if exe:
            for fmt in ("pdf","png"):
                out=work/("figure."+fmt)
                args=[exe,str(path),"--export-type="+fmt,"--export-filename="+str(out)]
                if fmt=="png": args.append("--export-dpi="+str(png_dpi))
                try:
                    subprocess.run(args,check=True,capture_output=True,timeout=60)
                    if not out.exists() or not out.stat().st_size: raise ValueError("empty export")
                    audit["exports"][fmt]="complete"
                    if fmt=="pdf": audit["pdf_fonts"]=pdf_fonts(out, audit["venue"]["publication"]["font"])
                except (ValueError,OSError,subprocess.SubprocessError) as exc:
                    audit["exports"][fmt]="failed: "+str(exc)
                    if out.exists(): out.unlink()
        else: audit["exports"]["reason"]="Install Inkscape for PDF and PNG"
        audit["png_dpi"]=png_dpi
        payload=io.BytesIO()
        with zipfile.ZipFile(payload,"w",zipfile.ZIP_DEFLATED) as z:
            for p in work.glob("figure.*"): z.write(p,p.name)
            for name,value in (("project.json",project),("spec.json",project["spec"]),("design_brief.json",project["design"]),("audit.json",audit),("evidence_map.json",audit["evidence"])):
                z.writestr(name,json.dumps(value,ensure_ascii=False,indent=2))
            z.writestr("caption.txt",project["spec"]["caption"]+"\n")
        return payload.getvalue()
