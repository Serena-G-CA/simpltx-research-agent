"""Strict specification validation and deterministic DOT compilation."""
import json
import re
from collections import Counter, deque
from .publication import options, node_colors

ID = re.compile(r"^[A-Za-z][A-Za-z0-9_]{0,63}$")
ROLES = {"input", "process", "contribution", "decision", "output", "store"}
KINDS = {"data", "control", "parameter", "feedback"}
ROOT = {"version", "title", "caption", "width_pt", "direction", "phases", "nodes", "edges", "forbidden_paths", "notes"}

class SpecError(ValueError):
    """A specification violates the input contract."""

def need(ok, message):
    if not ok:
        raise SpecError(message)

def obj(value, required, optional, where):
    need(isinstance(value, dict), f"{where}: expected object")
    need(required <= value.keys(), f"{where}: missing {sorted(required - value.keys())}")
    need(value.keys() <= required | optional, f"{where}: unknown keys {sorted(value.keys() - required - optional)}")

def string(value, where, limit=1000):
    need(isinstance(value, str) and 0 < len(value.strip()) <= limit and len(value) <= limit, f"{where}: expected nonempty string (max {limit})")
    need(not any(ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF or ord(c) in (0xFFFE, 0xFFFF) for c in value), f"{where}: control characters or invalid XML characters prohibited")

def ident(value, where):
    need(isinstance(value, str) and ID.fullmatch(value) is not None, f"{where}: invalid identifier")

def array(value, where, maximum, minimum=0):
    need(isinstance(value, list) and minimum <= len(value) <= maximum, f"{where}: expected array of {minimum}..{maximum} items")

def enum(value, values, where):
    need(isinstance(value, str) and value in values, f"{where}: unexpected value")

def parse_json(text):
    """Parse strict JSON without duplicate keys or nonstandard constants."""
    def unique(pairs):
        result = {}
        for k, v in pairs:
            need(k not in result, f"duplicate JSON key: {k}")
            result[k] = v
        return result
    def reject_constant(value):
        raise SpecError(f"invalid JSON constant: {value}")
    try:
        return json.loads(text, object_pairs_hook=unique, parse_constant=reject_constant)
    except (ValueError, RecursionError) as exc:
        if isinstance(exc, SpecError):
            raise
        raise SpecError(f"invalid JSON: {exc}") from exc

def read_spec(path):
    with open(path, "rb") as handle:
        raw = handle.read(1_000_001)
    need(len(raw) <= 1_000_000, "specification exceeds 1 MB")
    return parse_json(raw.decode("utf-8"))

def find_path(adjacency, source, target):
    queue = deque([(source, [source])])
    seen = {source}
    while queue:
        node, path = queue.popleft()
        for other in adjacency[node]:
            if other == target:
                return path + [other]
            if other not in seen:
                seen.add(other)
                queue.append((other, path + [other]))
    return None

def narrative_review(spec):
    """Advisory review of declared graph roles, never automatic deletion."""
    nodes = spec["nodes"]
    degrees = Counter(end for e in spec["edges"] for end in (e["source"], e["target"]))
    keys = {n["id"]: (n["phase"], " ".join(n["label"].casefold().split())) for n in nodes}
    counts = Counter(keys.values())
    protected = {c[k] for c in spec["forbidden_paths"] for k in ("source", "target")}
    incoming = Counter(e["target"] for e in spec["edges"] if e["kind"] == "data")
    outgoing = Counter(e["source"] for e in spec["edges"] if e["kind"] == "data")
    phases = {n["id"]: n["phase"] for n in nodes}
    boundaries = {end for e in spec["edges"] if e["kind"] != "data" or phases[e["source"]] != phases[e["target"]] for end in (e["source"], e["target"])}
    return {
        "foreground_candidates": [n["id"] for n in nodes if n["role"] == "contribution"],
        "context_candidates": [n["id"] for n in nodes if n["role"] == "process"],
        "isolated_nodes": [n["id"] for n in nodes if not degrees[n["id"]]],
        "repeated_labels": [i for i, k in keys.items() if counts[k] > 1],
        "protected_endpoints": sorted(protected),
        "compression_review_candidates": [n["id"] for n in nodes if n["role"] == "process"
            and n["id"] not in protected | boundaries and incoming[n["id"]] == outgoing[n["id"]] == 1
            and degrees[n["id"]] == 2],
        "scope": "Declared roles only; review manually. No salience inference or automatic deletion.",
    }


def validate(spec):
    obj(spec, ROOT - {"notes"}, {"notes"}, "spec")
    need(type(spec["version"]) is int and spec["version"] == 1, "version must be 1")
    string(spec["title"], "title", 160)
    string(spec["caption"], "caption", 2000)
    width = spec["width_pt"]
    need(type(width) in (int, float) and 72 <= width <= 1200, "width_pt must be 72..1200")
    enum(spec["direction"], {"LR", "TB"}, "direction")
    array(spec["phases"], "phases", 12, 1)
    for p in spec["phases"]:
        ident(p, "phase")
    need(len(set(spec["phases"])) == len(spec["phases"]), "duplicate phase")
    phases = {p: i for i, p in enumerate(spec["phases"])}
    array(spec["nodes"], "nodes", 100, 1)
    array(spec["edges"], "edges", 300)
    array(spec["forbidden_paths"], "forbidden_paths", 300)
    array(spec.get("notes", []), "notes", 100)
    for note in spec.get("notes", []):
        string(note, "note")
    nodes = {}
    for n in spec["nodes"]:
        obj(n, {"id", "label", "role", "phase", "evidence"}, set(), "node")
        ident(n["id"], "node id")
        need(n["id"] not in nodes, f"duplicate node: {n['id']}")
        string(n["label"], "node label", 120)
        enum(n["role"], ROLES, "node role")
        enum(n["phase"], phases, "node phase")
        string(n["evidence"], "node evidence")
        nodes[n["id"]] = n
    adjacency = {n: [] for n in nodes}
    seen = set()
    for e in spec["edges"]:
        obj(e, {"source", "target", "label", "kind", "evidence"}, set(), "edge")
        for end in ("source", "target"):
            ident(e[end], f"edge {end}")
            need(e[end] in nodes, f"unknown endpoint: {e[end]}")
        string(e["label"], "edge label", 120)
        string(e["evidence"], "edge evidence")
        enum(e["kind"], KINDS, "edge kind")
        a, b = e["source"], e["target"]
        need(a != b or e["kind"] == "feedback", "self-loop must be feedback")
        key = (a, b, e["kind"], e["label"])
        need(key not in seen, f"duplicate edge: {a} -> {b}")
        seen.add(key)
        need(phases[nodes[a]["phase"]] <= phases[nodes[b]["phase"]] or e["kind"] == "feedback", f"backward phase edge: {a} -> {b}; use feedback only for a documented recurrence")
        adjacency[a].append(b)
    for constraint in spec["forbidden_paths"]:
        obj(constraint, {"source", "target", "reason"}, set(), "forbidden path")
        a, b = constraint["source"], constraint["target"]
        ident(a, "forbidden source")
        ident(b, "forbidden target")
        need(a in nodes and b in nodes, "unknown forbidden path endpoint")
        string(constraint["reason"], "forbidden path reason")
        path = find_path(adjacency, a, b)
        need(path is None, f"forbidden path {' -> '.join(path or [])}: {constraint['reason']}")
    evidence = {
        "nodes": [{"id": n["id"], "pointer": n["evidence"]} for n in spec["nodes"]],
        "edges": [{"source": e["source"], "target": e["target"], "label": e["label"], "pointer": e["evidence"]} for e in spec["edges"]],
    }
    return {"status": "valid", "nodes": len(nodes), "edges": len(spec["edges"]), "forbidden_paths": len(spec["forbidden_paths"]), "evidence_index": evidence, "narrative_review": narrative_review(spec), "checked_forbidden_paths": spec["forbidden_paths"], "limitations": ["Evidence pointers are author-supplied, not verified against manuscript text.", "Reachability is conservative and includes feedback and control edges.", "Validation does not establish scientific truth or visual quality."]}

def quote(text):
    # Force literal strings; prevent Graphviz escape expansion.
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'

# Explicitly approved semantic alternatives; default visual grammar is unchanged.
GLYPH_ATTRS = {
    "document": ("input", "output", "note"),
    "dataset": ("input", "store", "cylinder"),
    "operation": ("process", "contribution", "ellipse"),
    "interface": ("input", "output", "parallelogram"),
}


def glyph_overrides(spec, glyphs):
    need(isinstance(glyphs, dict), "glyph overrides must be a mapping")
    roles = {n["id"]: n["role"] for n in spec["nodes"]}
    for ident, kind in glyphs.items():
        need(isinstance(kind, str) and kind in GLYPH_ATTRS,
             "unknown semantic glyph")
        need(ident in roles and roles[ident] in GLYPH_ATTRS[kind][:-1],
             "glyph incompatible with node role")
    return glyphs


def compile_dot(spec, profile="default", palette="classic", spacing="normal", *, open_context=(), spacing_points=None, glyphs=None, large_edge_text=False, bottom_phases=()):
    validate(spec)
    allowed = {n["id"] for n in spec["nodes"] if n["role"] == "process"}
    open_context = set(open_context)
    need(open_context <= allowed, "open context must name explicitly approved process nodes")
    glyphs = glyph_overrides(spec, {} if glyphs is None else glyphs)
    need(not (open_context & glyphs.keys()), "glyph and open context conflict")
    cfg = options(profile, palette)
    q = quote
    spacings = {"normal": (0.30, 0.44), "compact": (0.20, 0.30), "spacious": (0.45, 0.65)}
    need(spacing in spacings, "unknown layout spacing")
    nodesep, ranksep = spacings[spacing]
    if spacing_points is not None:
        need(isinstance(spacing_points, (tuple, list)) and len(spacing_points) == 2
             and all(type(v) is int and 10 <= v <= 90 for v in spacing_points),
             "spacing override requires two integers in [10,90] hundredths of an inch")
        nodesep, ranksep = (v / 100 for v in spacing_points)
    out = ["digraph paperfig {",
           f"  graph [rankdir={spec['direction']}, bgcolor=\"white\", pad=0.08, nodesep={nodesep:.2f}, ranksep={ranksep:.2f}, fontname=\"Times New Roman\", fontsize=12];",
           '  node [shape=box, style="rounded,filled", color="#676D70", fillcolor="#F7F7F5", fontcolor="#25282B", fontname="Times New Roman", fontsize=12, penwidth=0.85, margin="0.10,0.06"];',
           f'  edge [color="#676D70", fontcolor="#25282B", fontname="Times New Roman", fontsize={12 if large_edge_text else 11}, penwidth=0.85, arrowsize=0.68];']
    out = [line.replace('fontname="Times New Roman"', 'fontname=' + q(cfg["font"])) for line in out]
    for i, phase in enumerate(spec["phases"]):
        location = "b" if phase in bottom_phases else "t"
        out.extend([f"  subgraph cluster_{i} {{", f"    label={q(phase.replace('_', ' '))};", f'    color="#C3C8CA"; penwidth=0.7; margin=8; labelloc="{location}"; labeljust="l"; style="rounded";'])
        for n in spec["nodes"]:
            if n["phase"] != phase:
                continue
            attrs = [f"label={q(n['label'])}"]
            colors = node_colors(n["role"], palette)
            attrs += [f"fillcolor={q(colors['fill'])}", f"color={q(colors['stroke'])}", f"fontcolor={q(colors['text'])}"]
            if n["id"] in open_context:
                # Explicit opt-in: a process label is still a graph node with its original ports.
                attrs += ['shape=plaintext', 'style="solid"', 'margin="0.06,0.04"']
            elif n["role"] == "contribution":
                attrs += ['penwidth=1.15']
            elif n["role"] == "decision":
                attrs += ["shape=diamond", 'style="filled"']
            elif n["role"] == "store":
                attrs += ["shape=cylinder", 'style="filled"']
            elif n["role"] == "output":
                attrs += ['penwidth=1.0']
            if n["id"] in glyphs:
                # The override is a presentation choice, not a new scientific role.
                attrs = [a for a in attrs if not a.startswith(("shape=", "style="))]
                attrs += ["shape=" + GLYPH_ATTRS[glyphs[n["id"]]][-1], 'style="filled"']
            out.append(f"    {q(n['id'])} [{', '.join(attrs)}];")
        out.append("  }")
    for e in spec["edges"]:
        attrs = [f"label={q(e['label'])}"]
        if e["kind"] == "control":
            attrs.append("style=dashed")
        elif e["kind"] == "parameter":
            attrs.append("style=dotted")
        elif e["kind"] == "feedback":
            attrs += ["style=dashed", "constraint=false"]
        out.append(f"  {q(e['source'])} -> {q(e['target'])} [{', '.join(attrs)}];")
    return "\n".join(out + ["}", ""])
