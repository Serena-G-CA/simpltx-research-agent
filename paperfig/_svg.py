"""Shared SVG serialization for the fixed-width scientific schematics."""

import argparse
import json
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH = 480
FONT = "Times New Roman, Liberation Serif, serif"


def arrow_marker(size=6):
    return (f'<defs><marker id="arrow" viewBox="0 0 8 8" refX="7" refY="4" '
            f'markerWidth="{size}" markerHeight="{size}" orient="auto">'
            '<path d="M0 0 L8 4 L0 8Z" fill="#676D70"/></marker></defs>')


def document(height, marker=None, *, marker_first=False, width=WIDTH, font_size=9):
    root = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}pt" '
            f'height="{height}pt" viewBox="0 0 {width} {height}" '
            f'font-family="{FONT}" font-size="{font_size}" fill="#25282B">')
    background = f'<rect width="{width}" height="{height}" fill="white"/>'
    if marker is None:
        return [root, background]
    return [root, marker, background] if marker_first else [root, background, marker]


def finish(parts):
    return "\n".join([*parts, "</svg>", ""])

def text(parts, x, y, value, size=9, anchor="middle", weight="normal"):
    extra = f' font-weight="{weight}"' if weight else ''
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}"{extra}>{escape(value)}</text>')


def rect(parts, x, y, w, h, fill="#F7F7F5", stroke="#676D70", attrs="", *, radius=1.5):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="0.7" {attrs}/>')


def path(parts, d, arrow=True, dash=False, *, width=0.8, marker="arrow", color="#676D70"):
    extra = (f' marker-end="url(#{marker})"' if arrow else '') + (' stroke-dasharray="3 2"' if dash else '')
    parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{extra}/>')


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_cli(render, description, *, spec=False, tokens=False, **integer_options):
    """Keep independent schematic command-line contracts in one place."""
    parser = argparse.ArgumentParser(description=description)
    if spec:
        parser.add_argument("spec", type=Path)
    parser.add_argument("output", type=Path)
    legacy_tokens = tokens is True
    if tokens is not False:
        integer_options = {"tokens": 5 if legacy_tokens else tokens, **integer_options}
    for name, default in integer_options.items():
        parser.add_argument("--" + name, type=int, default=default)
    args = parser.parse_args()
    kwargs = json.loads(args.spec.read_text(encoding="utf-8")) if spec else {
        ("n" if legacy_tokens and name == "tokens" else name): getattr(args, name)
        for name in integer_options
    }
    args.output.write_text(render(**kwargs), encoding="utf-8")


def audit_cli(audit, description):
    """Read an SVG and print its declared-semantic audit as JSON."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("svg", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.svg.read_text(encoding="utf-8")), indent=2))
