"""Small declarative SVG compositor: explicit point coordinates, no inferred data."""
import math
import re
from xml.etree import ElementTree as ET
from ._svg import run_cli

COLORS = {"neutral": "#E9EEF2", "input": "#D8E7F2", "contribution": "#C8DED1",
          "warning": "#F2D3CC", "ink": "#354653", "white": "#FFFFFF"}
ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}\Z")


def number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError("expected finite number")
    return x


def point(p, w, h):
    x, y = map(number, p)
    if not (0 <= x <= w and 0 <= y <= h):
        raise ValueError("point outside panel")
    return x, y


def element(parent, tag, **attrs):
    return ET.SubElement(parent, tag, {k.replace("_", "-"): str(v) for k, v in attrs.items()})


def label(parent, x, y, value, **attrs):
    if not isinstance(value, str) or len(value) > 200:
        raise ValueError("invalid label")
    element(parent, "text", x=x, y=y, **attrs).text = value


def text_glyph(x, y, value):
    return {"kind": "text", "at": [x, y], "text": value}


def color(role):
    if role not in COLORS:
        raise ValueError("unknown semantic color")
    return COLORS[role]


def transform_xyz(coords, joint):
    """Apply an explicitly supplied revolute or prismatic joint transform."""
    p = tuple(map(number, coords))
    if joint is None:
        return p
    if not isinstance(joint, dict):
        raise ValueError("joint must be a mapping")
    kind = joint.get("type")
    pivot, axis = joint.get("pivot"), joint.get("axis")
    if not isinstance(pivot, (list, tuple)) or len(pivot) != 3:
        raise ValueError("joint pivot must be a 3D point")
    if not isinstance(axis, (list, tuple)) or len(axis) != 3:
        raise ValueError("joint axis must be a 3D vector")
    pivot, axis = tuple(map(number, pivot)), tuple(map(number, axis))
    norm = math.sqrt(sum(v*v for v in axis))
    if norm <= 1e-12:
        raise ValueError("joint axis must be nonzero")
    u = tuple(v/norm for v in axis)
    v = tuple(a-b for a,b in zip(p,pivot))
    if kind == "prismatic":
        distance = number(joint.get("distance"))
        return tuple(pivot[i]+v[i]+u[i]*distance for i in range(3))
    if kind != "revolute":
        raise ValueError("joint type must be revolute or prismatic")
    angle = number(joint.get("angle"))
    c, s = math.cos(angle), math.sin(angle)
    cross = (u[1]*v[2]-u[2]*v[1], u[2]*v[0]-u[0]*v[2],
             u[0]*v[1]-u[1]*v[0])
    dot = sum(a*b for a,b in zip(u,v))
    return tuple(pivot[i]+v[i]*c+cross[i]*s+u[i]*dot*(1-c)
                 for i in range(3))


def spatial(group, item, w, h):
    """Orthographic projection of explicit camera-frame points, not structure inference."""
    ox, oy = point(item["at"], w, h)
    scale = number(item["scale"])
    if scale <= 0:
        raise ValueError("positive spatial scale required")
    entities = item["entities"]
    if not isinstance(entities, list) or not 1 <= len(entities) <= 24:
        raise ValueError("invalid spatial entities")
    ids, marks = set(), []
    for entity in entities:
        eid = entity["id"]
        if not isinstance(eid, str) or not ID.fullmatch(eid) or eid in ids:
            raise ValueError("invalid or duplicate spatial identity")
        ids.add(eid)
        role = color(entity["role"])
        xyz = entity["points"]
        if not isinstance(xyz, list) or not 1 <= len(xyz) <= 400:
            raise ValueError("invalid spatial points")
        joint = entity.get("joint")
        joint_type = None if joint is None else joint.get("type") if isinstance(joint, dict) else "invalid"
        pts = []
        for coords in xyz:
            x, y, z = transform_xyz(coords, joint)
            px, py = point((ox+x*scale, oy-y*scale), w, h)
            point((px-2, py-2), w, h)
            point((px+2, py+2), w, h)
            pts.append((px, py, z))
        mark_start = len(marks)
        faces = entity.get("faces", [])
        if not isinstance(faces, list) or len(faces) > 400:
            raise ValueError("invalid spatial faces")
        for face in faces:
            if (not isinstance(face, list) or not 3 <= len(face) <= 12
                    or any(type(i) is not int or not 0 <= i < len(pts) for i in face)
                    or len(set(face)) != len(face)):
                raise ValueError("invalid spatial face indices")
            vertices = [pts[i] for i in face]
            area = sum(x*v-u*y for (x,y,_),(u,v,_) in zip(vertices, vertices[1:]+vertices[:1]))
            if abs(area) < 1e-8:
                continue  # Edge-on face has zero projected area.
            marks.append((sum(p[2] for p in vertices)/len(vertices), -1, eid, "polygon",
                          dict(points=" ".join(f"{x},{y}" for x,y,_ in vertices),
                               fill=role, stroke=COLORS["ink"], stroke_width=.5,
                               data_face=",".join(map(str,face)))))
        edges = entity.get("edges", [])
        if not isinstance(edges, list) or len(edges) > 1000:
            raise ValueError("invalid spatial edges")
        seen = set()
        for i, j in edges:
            if any(type(k) is not int or not 0 <= k < len(pts) for k in (i, j)) or i == j:
                raise ValueError("invalid spatial edge endpoint")
            edge = tuple(sorted((i, j)))
            if edge in seen:
                raise ValueError("duplicate spatial edge")
            seen.add(edge)
            a, c = pts[i], pts[j]
            marks.append(((a[2]+c[2])/2, 0, eid, "line",
                          dict(x1=a[0], y1=a[1], x2=c[0], y2=c[1], stroke=role,
                               stroke_width=3, stroke_linecap="round", data_edge=f"{i}-{j}")))
        for i, (x, y, z) in enumerate(pts if not faces else []):
            marks.append((z, 1, eid, "circle", dict(cx=x, cy=y, r=2,
                         fill=role, stroke=COLORS["ink"], stroke_width=.45, data_point=i)))
        for mark in marks[mark_start:]:
            mark[-1]["data_motion"] = joint_type or "static"
    scene = element(group, "g", data_projection="orthographic-xy", data_scale=scale,
                    data_motion_model="explicit-rigid-joints")
    # Smaller camera z is behind. Midpoint depth is an approximate painter order.
    for z, priority, eid, tag, attrs in sorted(marks, key=lambda m: (m[0], m[1])):
        element(scene, tag, data_entity=eid, **attrs)


def glyph(group, item, w, h):
    kind = item["kind"]
    fill = color(item.get("role", "neutral"))
    ink = COLORS["ink"]
    if kind == "spatial":
        spatial(group, item, w, h)
    elif kind == "text":
        x, y = point(item["at"], w, h)
        label(group, x, y, item["text"], text_anchor="start")
    elif kind in ("rect", "ellipse", "matrix"):
        x, y = point(item["at"], w, h)
        a, b = map(number, item["size"])
        if min(a, b) <= 0:
            raise ValueError("invalid size")
        point((x+a, y+b), w, h)
        if kind == "rect":
            element(group, "rect", x=x, y=y, width=a, height=b, fill=fill, stroke=ink)
        elif kind == "ellipse":
            element(group, "ellipse", cx=x+a/2, cy=y+b/2, rx=a/2, ry=b/2,
                    fill=fill, fill_opacity=.5, stroke=ink)
        else:
            rows = item["cells"]
            if not isinstance(rows, list) or not 1 <= len(rows) <= 30 or not isinstance(rows[0], list) or not 1 <= len(rows[0]) <= 30:
                raise ValueError("invalid matrix")
            n = len(rows[0])
            if any(not isinstance(row, list) or len(row) != n for row in rows):
                raise ValueError("ragged matrix")
            for i, row in enumerate(rows):
                for j, role in enumerate(row):
                    element(group, "rect", x=x+j*a/n, y=y+i*b/len(rows), width=a/n,
                            height=b/len(rows), fill=color(role), stroke=ink, stroke_width=.4)
    elif kind == "region":
        rings = item["rings"]
        if not isinstance(rings, list) or not 1 <= len(rings) <= 16:
            raise ValueError("invalid region rings")
        segments = []
        for ring in rings:
            if not isinstance(ring, list) or not 3 <= len(ring) <= 400:
                raise ValueError("invalid boundary")
            pts = [point(p, w, h) for p in ring]
            if len(set(pts)) < 3:
                raise ValueError("degenerate boundary")
            area = sum(x*v-u*y for (x,y),(u,v) in zip(pts, pts[1:]+pts[:1]))
            if abs(area) < 1e-8:
                raise ValueError("zero-area boundary")
            segments.append("M " + " L ".join(f"{x},{y}" for x,y in pts) + " Z")
        element(group, "path", d=" ".join(segments), fill=fill, fill_rule="evenodd",
                fill_opacity=.65, stroke=ink, stroke_width=.8)
    elif kind == "curve":
        points = item["points"]
        if not isinstance(points, list) or not 2 <= len(points) <= 400:
            raise ValueError("invalid curve points")
        pts = [point(p, w, h) for p in points]
        marks = item.get("marks", [])
        if (not isinstance(marks, list) or any(type(i) is not int or not 0 <= i < len(pts) for i in marks)
                or len(set(marks)) != len(marks)):
            raise ValueError("invalid evaluation indices")
        style = item.get("style", "solid")
        if style not in ("solid", "dashed"):
            raise ValueError("invalid curve style")
        attrs = {"stroke_dasharray": "3 2"} if style == "dashed" else {}
        element(group, "polyline", points=" ".join(f"{x},{y}" for x,y in pts),
                fill="none", stroke=ink, stroke_width=1.1, **attrs)
        for i in marks:
            x, y = pts[i]
            element(group, "circle", cx=x, cy=y, r=1.9, fill=ink, data_mark=i)
    elif kind == "vector":
        x, y = point(item["at"], w, h)
        u, v = point(item["to"], w, h)
        length = math.hypot(u-x, v-y)
        if length == 0:
            raise ValueError("zero vector")
        dx, dy = (u-x)/length, (v-y)/length
        head = min(3, length*.35)
        left = point((u-head*dx-head*.45*dy, v-head*dy+head*.45*dx), w, h)
        right = point((u-head*dx+head*.45*dy, v-head*dy-head*.45*dx), w, h)
        element(group, "line", x1=x, y1=y, x2=u, y2=v, stroke=ink, stroke_width=.65, opacity=.55)
        element(group, "polyline", points=" ".join(f"{a},{b}" for a,b in (left,(u,v),right)),
                fill="none", stroke=ink, stroke_width=.65, opacity=.55)
    elif kind in ("trajectory", "graph"):
        points = item["points"]
        if not isinstance(points, list) or not 2 <= len(points) <= 200:
            raise ValueError("invalid points")
        pts = [point(p, w, h) for p in points]
        edges = item["edges"] if kind == "graph" else [[i, i+1] for i in range(len(pts)-1)]
        if not isinstance(edges, list) or len(edges) > 1000:
            raise ValueError("invalid edges")
        for i, j in edges:
            if any(type(k) is not int or not 0 <= k < len(pts) for k in (i, j)):
                raise ValueError("invalid edge endpoint")
            element(group, "line", x1=pts[i][0], y1=pts[i][1], x2=pts[j][0], y2=pts[j][1], stroke=ink)
        for x, y in pts:
            element(group, "circle", cx=x, cy=y, r=2, fill=fill, stroke=ink)
    else:
        raise ValueError("unknown glyph: "+str(kind))


def render(title, width, height, panels):
    width, height = number(width), number(height)
    if not (72 <= width <= 1200 and 48 <= height <= 1200 and 1 <= len(panels) <= 24):
        raise ValueError("invalid canvas or panel count")
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=f"{width}pt",
                     height=f"{height}pt", viewBox=f"0 0 {width} {height}",
                     attrib={"font-family": "Times New Roman, Liberation Serif, serif",
                             "font-size": "9", "fill": COLORS["ink"]})
    element(svg, "title").text = title
    element(svg, "rect", width=width, height=height, fill="white")
    ids = set()
    for panel in panels:
        pid = panel["id"]
        if not isinstance(pid, str) or not ID.fullmatch(pid) or pid in ids:
            raise ValueError("invalid or duplicate panel ID")
        ids.add(pid)
        x, y = point(panel["at"], width, height)
        w, h = map(number, panel["size"])
        point((x+w, y+h), width, height)
        if min(w, h) <= 12:
            raise ValueError("panel too small")
        status = panel["evidence"]
        if status not in ("schematic", "supplied", "missing"):
            raise ValueError("declare panel evidence status")
        items = panel.get("glyphs", [])
        if not isinstance(items, list) or len(items) > 200 or (status == "missing" and items):
            raise ValueError("missing panel cannot contain evidence glyphs")
        g = element(svg, "g", id=pid, transform=f"translate({x} {y})", data_evidence=status)
        label(g, 2, 10, panel["title"], font_weight="bold")
        if status == "missing":
            element(g, "rect", x=2, y=16, width=w-4, height=h-18, fill="none",
                    stroke=COLORS["ink"], stroke_dasharray="3 2")
            label(g, 6, 28, "Data not supplied")
        else:
            if status == "supplied" and not panel.get("source"):
                raise ValueError("supplied evidence requires source")
            if status == "schematic":
                label(g, 2, h-2, "Illustrative schematic", font_size=8)
            for item in items:
                glyph(g, item, w, h)
    return ET.tostring(svg, encoding="unicode") + "\n"


if __name__ == "__main__":
    run_cli(render, "Compose evidence-labelled scientific panels", spec=True)
