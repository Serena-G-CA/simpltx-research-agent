"""Generate restrained, evidence-preserving graph compositions for visual review."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from collections import Counter

from .core import compile_dot, read_spec, validate, glyph_overrides
from .critic import preview
from .label_feedback import measure, no_new_overlaps
from .layout import graphviz_json, quality_vector as concerns, render_dot
from .publication import options
from .quality import graphviz_geometry
from .typography import check_svg
from ._svg import write_json
from .reference_geometry import geometry, graph_landmarks, rank, compare
from .art_direction import composition_feedback


PRESET_POINTS = {"editorial-normal": (30,44), "editorial-compact": (20,30),
                 "editorial-spacious": (45,65)}


def adaptive_proposals(anchor, tried, step):
    """Deterministic axial neighbors; clamp to the compiler's safe domain."""
    a,b = anchor
    points = [(a-step,b),(a+step,b),(a,b-step),(a,b+step)]
    return list(dict.fromkeys((x,y) for x,y in points
                              if 10 <= x <= 90 and 10 <= y <= 90 and (x,y) not in tried))


def best_spacing(observations):
    """Only quality-eligible, measured candidates may guide the next round."""
    return min(observations, key=lambda p:(observations[p],p)) if observations else None


def spacing_grid():
    """Bounded independent node/rank spacing grid, excluding existing presets."""
    presets = set(PRESET_POINTS.values())
    return [(a,b) for a in (20,30,45) for b in (30,44,65) if (a,b) not in presets]


def search_candidates(variants, observations, budget, trace, feedback):
    """Yield presets, then bounded axial proposals using live render feedback."""
    yield from variants
    tried = set(PRESET_POINTS.values())
    anchor, step = None, 12
    while len(trace) < budget:
        best = best_spacing(observations)
        if best is None:
            return
        if best == anchor:
            step //= 2
        anchor = best
        if step < 2:
            return
        proposals = adaptive_proposals(anchor, tried, step)
        # Coverage is only a heuristic for proposal ordering, never a gate.
        delta = feedback.get(anchor, 0)
        proposals.sort(key=lambda p: -delta*sum(v-u for v,u in zip(p,anchor)))
        for a,b in proposals[:budget-len(trace)]:
            tried.add((a,b))
            name = f"adaptive-{a}-{b}"
            trace.append({"id":name,"anchor":list(anchor),"step":step})
            yield name, (a,b)


def fingerprint(graph):
    """Compare graph identities, cluster memberships, labels and edge semantics, not positions."""
    objects = graph.get("objects", [])
    names = {obj["_gvid"]: obj["name"] for obj in objects}
    nodes = sorted((obj["name"], obj.get("label", "")) for obj in objects
                   if "pos" in obj and "width" in obj and "height" in obj)
    clusters = sorted((obj["name"], obj.get("label", ""),
                       tuple(sorted(names[i] for i in obj["nodes"])))
                      for obj in objects if "nodes" in obj)
    edges = Counter((names[e["tail"]], names[e["head"]], e.get("label", ""),
                     e.get("style", ""), e.get("constraint", ""))
                    for e in graph.get("edges", []))
    return nodes, clusters, edges


def render_candidate(source, folder, width, cfg, dot, inkscape):
    """One render and measurement path for both editorial and vision loops."""
    folder.mkdir()
    src, svg = folder/"figure.dot", folder/"figure.svg"
    src.write_text(source, encoding="utf-8")
    for kind in ("svg", "pdf"):
        render_dot(dot, src, folder/("figure."+kind), kind)
    graph = graphviz_json(dot, src)
    typ = check_svg(svg, width, cfg["minimum_pt"], cfg["font"], cfg["maximum_pt"])
    geom = graphviz_geometry(graph)
    return graph, {"proxy":list(concerns(typ, geom)), "typography":typ,
                   "geometry":geom, "labels":measure(svg, width, inkscape),
                   "preview":preview(svg, width, inkscape),
                   "svg_sha256":hashlib.sha256(svg.read_bytes()).hexdigest()}


def no_proxy_regression(baseline, candidate):
    return len(baseline) == len(candidate) and all(a <= b for a,b in zip(candidate, baseline))


def compose(spec, out, approved=(), profile="default", palette="conference", *, reference=None, optimize=False, adaptive_budget=0, glyphs=None, glyph_ablation=False):
    """Retain all candidates and raster previews; no automatic aesthetic winner."""
    validate(spec)
    if type(adaptive_budget) is not int or not 0 <= adaptive_budget <= 12:
        raise ValueError("adaptive budget must be an integer in [0,12]")
    if type(optimize) is not bool or type(glyph_ablation) is not bool:
        raise ValueError("optimize and glyph_ablation must be boolean")
    if not isinstance(approved, (list, tuple)) or any(not isinstance(n, str) for n in approved):
        raise ValueError("approved process IDs must be a list or tuple of strings")
    if optimize and adaptive_budget:
        raise ValueError("choose grid or adaptive search, not both")
    if (optimize or adaptive_budget) and reference is None:
        raise ValueError("optimization requires reference geometry")
    if reference is not None:
        geometry(**reference)
        if not set(reference["landmarks"]) <= {node["id"] for node in spec["nodes"]}:
            raise ValueError("reference landmarks must match scientific node IDs")
    approved = tuple(approved)
    roles = {node["id"]:node["role"] for node in spec["nodes"]}
    if len(set(approved)) != len(approved) or any(roles.get(n) != "process" for n in approved):
        raise ValueError("approved open-context IDs must be unique process nodes")
    glyphs = glyph_overrides(spec, {} if glyphs is None else glyphs)
    if glyph_ablation and (reference is None or not 1 <= len(glyphs) <= 8):
        raise ValueError("glyph ablation requires reference and 1–8 approved glyphs")
    if set(approved) & glyphs.keys():
        raise ValueError("glyph and open context conflict")
    cfg = options(profile, palette)
    if not approved and not glyphs:
        raise ValueError("explicitly approve at least one nonsemantic process border")
    if len(set(approved)) != len(approved):
        raise ValueError("duplicate approved process ID")
    variants = [("baseline", None), *PRESET_POINTS.items()]
    if optimize:
        variants += [(f"grid-{a}-{b}", (a,b)) for a,b in spacing_grid()]
    dot = shutil.which("dot")
    if not dot:
        raise ValueError("Graphviz dot is required")
    inkscape = shutil.which("inkscape")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    write_json(out/"spec.json", spec)
    rows, original, base_checks, base_labels = [], None, None, None
    matched = []
    observations, feedback, trace = {}, {}, []
    def candidates():
        for name, point in search_candidates(variants, observations, adaptive_budget, trace, feedback):
            yield name, point, glyphs if point else {}
        if glyph_ablation:
            point = best_spacing(observations) or PRESET_POINTS["editorial-normal"]
            for node in sorted(glyphs):
                yield "ablate-"+node, point, {k:v for k,v in glyphs.items() if k != node}
    for name, point, active in candidates():
        row = {"id": name, "spacing_points": point, "glyphs": active}
        try:
            source = compile_dot(spec, profile, palette, open_context=approved if point else (),
                                 spacing_points=point, glyphs=active)
            graph, audit = render_candidate(source, out/name, spec["width_pt"], cfg, dot, inkscape)
            identity = fingerprint(graph)
            checks, labels = audit.pop("proxy"), audit.pop("labels")
            if name == "baseline":
                original, base_checks, base_labels = identity, checks, labels
            same = original is not None and identity == original
            row.update(audit, status="rendered", graph_identity_matches_baseline=same,
                       proxy_vector=checks, rendered_labels=labels,
                       no_proxy_regression=base_checks is not None and no_proxy_regression(base_checks, checks),
                       no_new_rendered_overlaps=no_new_overlaps(base_labels, labels))
            row["eligible_for_review"] = (same and row["no_proxy_regression"]
                                          and row["no_new_rendered_overlaps"]
                                          and audit["preview"]["status"] == "rendered")
        except (OSError, ValueError, KeyError, TypeError, IndexError, subprocess.SubprocessError) as exc:
            row.update(status="failed", reason=str(exc), eligible_for_review=False)
        rows.append(row)
        if reference is not None:
            item = {"id": name, "eligible_for_review": row.get("eligible_for_review", False)}
            if row["status"] == "rendered":
                try:
                    item["geometry"] = graph_landmarks(graph, reference["landmarks"])
                    row["composition_feedback"] = composition_feedback(reference, item["geometry"])
                except (ValueError, KeyError, TypeError) as exc:
                    row["reference_geometry_error"] = str(exc)
            matched.append(item)
            if point and active == glyphs and item["eligible_for_review"] and "composition_feedback" in row:
                observations[point] = compare(reference, item["geometry"])["loss"]
                feedback[point] = row["composition_feedback"]["delta"]["node_box_coverage"]
    report = {"insertion_width_pt": spec["width_pt"], "profile": cfg,
              "approved_open_context": list(approved), "approved_glyphs": glyphs, "glyph_ablation": glyph_ablation, "candidates": rows,
              "spacing_search": "adaptive" if adaptive_budget else "grid" if optimize else "presets",
              "adaptive_search": {"budget": adaptive_budget, "evaluated": len(trace),
                                  "trace": trace, "best_spacing": best_spacing(observations)} if adaptive_budget else None,
              "manual_review_required": True, "selected": None,
              "scope": "Graph identities, labels, phase membership and edge styles are compared to baseline; source, approximate geometry, and actual rendered label-pair checks are not visual quality or manuscript truth. Review equal-width previews and reject if ports, grouping, readability or claim emphasis suffer."}
    if reference is not None:
        write_json(out/"reference.json", reference)
        report["reference_ranking"] = rank(reference, matched)
    write_json(out/"composition.json", report)
    return report


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("spec", type=Path)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--open-context", nargs="+", default=[], metavar="PROCESS_ID")
    p.add_argument("--profile", default="default")
    p.add_argument("--palette", default="conference")
    p.add_argument("--reference", type=Path, help="Matched node geometry in graph-content crop")
    p.add_argument("--optimize", action="store_true", help="Evaluate six additional spacing pairs")
    p.add_argument("--adaptive-budget", type=int, default=0, help="At most 12 additional adaptive renders")
    p.add_argument("--glyphs", type=Path, help="Author-approved node ID to glyph mapping (JSON)")
    p.add_argument("--glyph-ablation", action="store_true", help="Compare leaving out each approved glyph")
    a = p.parse_args(argv)
    try:
        reference = json.loads(a.reference.read_text(encoding="utf-8")) if a.reference else None
        glyphs = json.loads(a.glyphs.read_text(encoding="utf-8")) if a.glyphs else None
        result = compose(read_spec(a.spec), a.out, a.open_context, a.profile, a.palette, reference=reference, optimize=a.optimize, adaptive_budget=a.adaptive_budget, glyphs=glyphs, glyph_ablation=a.glyph_ablation)
        print(json.dumps(result, indent=2))
        return 0 if any(r["eligible_for_review"] for r in result["candidates"][1:]) else 2
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
