"""Bounded, deterministic selection of alternative Graphviz layouts."""
from pathlib import Path
import json
import subprocess
import math
from xml.etree import ElementTree as ET
from .core import compile_dot, SpecError
from .quality import graphviz_geometry
from .typography import check_svg, length_pt

def candidate_settings(direction, mode):
    if mode == "fixed":
        return [(direction, "normal")]
    if mode not in ("auto", "auto-fixed-direction"):
        raise ValueError("unknown layout mode")
    other = "TB" if direction == "LR" else "LR"
    return [(d,s) for d in ((direction,) if mode == "auto-fixed-direction" else (direction,other)) for s in ("normal","compact","spacious")]

def score_candidate(typography, geometry, height_pt, index):
    """Lexicographic policy: observable defects first, size violations next.
    Height is a final preference, not a scientific or aesthetic guarantee.
    """
    if not math.isfinite(height_pt) or height_pt <= 0:
        raise ValueError("invalid candidate height")
    return quality_vector(typography, geometry) + (round(height_pt,3), index)


def quality_vector(typography, geometry):
    """Shared defect vector; lower is better, unknown measurements are not passes."""
    crossings = geometry.get("edge_crossings", {})
    return (int(geometry.get("status") != "estimated"),
            len(geometry.get("possible_outside", [])),
            len(geometry.get("possible_overlaps", [])),
            len(geometry.get("possible_label_node_overlaps", [])),
            len(typography["errors"]), typography.get("size_violation_pt", 0),
            len(crossings.get("label_hits", [])), len(typography["warnings"]), int(crossings.get("status") != "estimated"),
            len(crossings.get("pairs", [])))


def render_dot(dot, source, target, kind):
    subprocess.run([dot, "-T"+kind, str(source), "-o", str(target)],
                   check=True, capture_output=True, timeout=30)


def graphviz_json(dot, source):
    return json.loads(subprocess.run([dot,"-Tjson",str(source)],check=True,capture_output=True,text=True,timeout=30).stdout)


def select_layout(spec, cfg, dot, work, mode, *, graph_out=None):
    """Render candidates without changing labels, edges, roles or evidence.
    Keep the original scientific spec and report selected geometry separately.
    """
    work = Path(work)
    records, best = [], None
    settings = [(d, s, False, []) for d, s in candidate_settings(spec["direction"],mode)]
    # Append at most one targeted repair per original candidate.
    initial = len(settings)
    for i,(direction,spacing,large,bottom) in enumerate(settings):
        source = work / ("candidate-%d.dot" % i)
        svg = work / ("candidate-%d.svg" % i)
        item = {"direction":direction,"spacing":spacing,"edge_font_pt":12 if large else 11,"bottom_phases":bottom}
        try:
            rendered_spec = dict(spec, direction=direction)
            source.write_text(compile_dot(rendered_spec,cfg["profile"],cfg["palette"],spacing,large_edge_text=large,bottom_phases=bottom),encoding="utf-8")
            render_dot(dot, source, svg, "svg")
            root = ET.parse(svg).getroot()
            height = length_pt(root.attrib["height"]) * spec["width_pt"] / length_pt(root.attrib["width"])
            typ = check_svg(svg,spec["width_pt"],cfg["minimum_pt"],cfg["font"],cfg["maximum_pt"])
            graph = None
            try:
                graph = graphviz_json(dot, source)
                geom = graphviz_geometry(graph)
            except (OSError,ValueError,subprocess.SubprocessError) as exc:
                geom = {"status":"unavailable","reason":str(exc)}
            if mode != "fixed" and i < initial:
                hits = {label for _, label in geom.get("edge_crossings", {}).get("label_hits", [])}
                move = [phase for phase in spec["phases"] if phase.replace("_", " ") in hits]
                minimum = typ["minimum_effective_pt"]
                enlarge = minimum is not None and minimum < cfg["minimum_pt"]
                if move or enlarge:
                    settings.append((direction, spacing, enlarge, move))
            score = score_candidate(typ,geom,height,i)
            item.update(status="evaluated", score=list(score), insertion_height_pt=round(height,2),
                        minimum_effective_pt=typ["minimum_effective_pt"], geometry_status=geom["status"],
                        typography_errors=typ["errors"], size_violation_pt=typ["size_violation_pt"],
                        possible_label_node_overlaps=geom.get("possible_label_node_overlaps", []), composition_review=geom.get("composition_review", {}), edge_crossings=geom.get("edge_crossings", {"status":"unavailable"}))
            if best is None or score < best[0]:
                best = (score,source,svg,typ,geom,i,graph)
        except (OSError,ValueError,KeyError,ET.ParseError,subprocess.SubprocessError) as exc:
            item.update(status="failed",reason=str(exc))
        records.append(item)
    if best is None:
        raise SpecError("no layout candidate rendered successfully: " + json.dumps(records))
    _,source,svg,typ,geom,index,graph = best
    if graph_out is not None:
        graph_out["graph"] = graph
    (work/"figure.dot").write_bytes(source.read_bytes())
    (work/"figure.svg").write_bytes(svg.read_bytes())
    for path in work.glob("candidate-*"):
        path.unlink()
    return {"mode":mode,"selected_index":index,"selected":records[index],"candidates":records,
            "policy":"unknown geometry, possible outside, possible label overlap, label-node overlap, typography errors, total size violation (pt), spline-label overlaps, typography warnings, crossing status, sampled transverse crossings, height, stable order",
            "manual_review_required":True},typ,geom
