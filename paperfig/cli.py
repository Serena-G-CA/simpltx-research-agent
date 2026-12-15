"""Command-line validation, compilation and publication bundle export."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from xml.etree import ElementTree as ET

from . import __version__
from .core import SpecError, compile_dot, read_spec, validate, parse_json
from .typography import check_svg
from .publication import options, PROFILES, PALETTES, PALETTE_REGISTRY
from .quality import pdf_fonts, quality_gate
from .layout import select_layout, render_dot
from .atlas import search_atlas

from ._svg import write_json

def render(spec, destination, profile="default", palette="classic", minimum_pt=None, layout="fixed"):
    report = validate(spec)
    cfg = options(profile, palette, minimum_pt)
    destination = Path(destination)
    if destination.exists():
        raise SpecError("output directory already exists; choose a new directory")
    dot = shutil.which("dot")
    if dot is None:
        raise SpecError("Graphviz dot is required for rendering")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        work = Path(tmp) / "bundle"
        work.mkdir()
        selection, typography, geometry = select_layout(spec, cfg, dot, work, layout)
        render_dot(dot, work/"figure.dot", work/"figure.pdf", "pdf")
        actual = typography["source_width_pt"]
        scale = spec["width_pt"] / actual
        minimum = typography["minimum_effective_pt"]
        report.update({"rendered_width_pt": actual, "insertion_width_pt": spec["width_pt"],
                       "scale": round(scale, 3),
                       "estimated_minimum_text_pt": round(minimum, 2) if minimum is not None else None,
                       "warnings": ["Estimated effective text size below profile floor; inspect or split the figure."] if minimum is not None and minimum < cfg["minimum_pt"] else [],
                       "manual_review_required": True})
        report["publication_profile"] = cfg
        report["typography"] = typography
        report["geometry"] = geometry
        report["layout_selection"] = selection
        report["pdf_fonts"] = pdf_fonts(work / "figure.pdf", cfg["font"])
        report["quality_gate"] = quality_gate(typography, geometry, report["pdf_fonts"])
        report["limitations"].append("Check final PDF, actual embedded fonts and collisions manually.")
        write_json(work / "spec.json", spec)
        write_json(work / "audit.json", report)
        (work / "caption.txt").write_text(spec["caption"] + "\n", encoding="utf-8")
        work.rename(destination)
    return report

def main(argv=None):
    parser = argparse.ArgumentParser(prog="paperfig", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd in ("validate", "compile", "render"):
        p = sub.add_parser(cmd)
        p.add_argument("spec", type=Path)
        if cmd in ("compile", "render"):
            p.add_argument("--profile", choices=PROFILES, default="default")
            p.add_argument("--palette", default="classic", help="preset or preset:role=family,role=family")
        if cmd == "render":
            p.add_argument("--out", type=Path, required=True)
            p.add_argument("--min-pt", type=float)
            p.add_argument("--layout", choices=("fixed","auto","auto-fixed-direction"), default="fixed")
            p.add_argument("--strict", action="store_true", help="exit 2 on detected issues or review flags; retain bundle")
    sub.add_parser("palettes", help="list built-in color families and presets as JSON")
    atlas = sub.add_parser("atlas", help="search the structured figure case index")
    atlas.add_argument("query", nargs="?", default="")
    atlas.add_argument("--limit", type=int, default=5)
    lint = sub.add_parser("lint", help="check an editable SVG at insertion width")
    lint.add_argument("svg", type=Path)
    lint.add_argument("--profile", choices=PROFILES, default="default")
    lint.add_argument("--width-pt", type=float, required=True)
    lint.add_argument("--min-pt", type=float)
    proof = sub.add_parser("proof", help="measure annotated SVG text and container bounds with Inkscape")
    proof.add_argument("svg", type=Path)
    proof.add_argument("--width-pt", type=float, required=True)
    studio = sub.add_parser("studio", help="launch the local precision editor")
    studio.add_argument("--port", type=int, default=8765)
    studio.add_argument("--no-browser", action="store_true")
    draft = sub.add_parser("draft", help="plan manuscript and export an editable project")
    draft.add_argument("manuscript", type=Path)
    draft.add_argument("--venue", required=True)
    draft.add_argument("--width-pt", type=float, required=True)
    draft.add_argument("--figure", default="method overview")
    draft.add_argument("--palette", choices=PALETTES, default="architecture")
    draft.add_argument("--requirements", default="")
    draft.add_argument("--out", type=Path, required=True)
    source_group=draft.add_mutually_exclusive_group(required=True)
    source_group.add_argument("--spec", type=Path, help="author/agent supplied JSON specification")
    source_group.add_argument("--send-to-model", action="store_true", help="authorize sending source to configured model")
    draft.add_argument("--dpi",type=int,default=600)
    export = sub.add_parser("export", help="export manually edited project to ZIP")
    export.add_argument("project",type=Path)
    export.add_argument("--out",type=Path,required=True)
    export.add_argument("--dpi",type=int,default=600)
    args = parser.parse_args(argv)
    try:
        if args.command == "palettes":
            print(json.dumps(PALETTE_REGISTRY, indent=2))
            return 0
        if args.command == "studio":
            from .studio import serve
            return serve(args.port,not args.no_browser)
        if args.command in ("draft","export"):
            from .editor import export_bundle
            if args.out.exists(): raise SpecError("Output already exists")
            if args.command=="draft":
                from .editor import new_project
                from .manuscript import extract, brief, accept_spec, plan, MAX_BYTES
                if args.manuscript.stat().st_size>MAX_BYTES: raise SpecError("Manuscript too large")
                source=extract(args.manuscript.name,args.manuscript.read_bytes())
                d=brief(args.venue,args.width_pt,args.figure,args.palette,args.requirements)
                if args.spec:
                    spec=accept_spec(read_spec(args.spec),source,d)
                    generation={"method":"external-import","model":None}
                else:
                    spec,generation=plan(source,d,True)
                project=new_project(spec,source,d,generation)
            else:
                if args.project.stat().st_size>2_000_000: raise SpecError("Project too large")
                project=parse_json(args.project.read_text(encoding="utf-8"))
            payload=export_bundle(project,args.dpi)
            args.out.parent.mkdir(parents=True,exist_ok=True)
            with args.out.open("xb") as handle:handle.write(payload)
            print(str(args.out))
            return 0
        if args.command == "atlas":
            print(json.dumps(search_atlas(args.query,args.limit),ensure_ascii=False,indent=2))
            return 0
        if args.command == "proof":
            from .renderproof import check_rendered
            report = check_rendered(args.svg, args.width_pt)
            print(json.dumps(report, indent=2))
            return 0 if report["status"] == "measured" and not report["issues"] else 2
        if args.command == "lint":
            cfg = options(args.profile, minimum_pt=args.min_pt)
            report = check_svg(args.svg, args.width_pt, cfg["minimum_pt"], cfg["font"], cfg["maximum_pt"])
            print(json.dumps(report, indent=2))
            return 2 if report["errors"] else 0
        spec = read_spec(args.spec)
        if args.command == "validate":
            print(json.dumps(validate(spec), indent=2))
        elif args.command == "compile":
            print(compile_dot(spec, args.profile, args.palette), end="")
        else:
            report = render(spec, args.out, args.profile, args.palette, args.min_pt, args.layout)
            print(json.dumps(report, indent=2))
            if args.strict and report["quality_gate"]["status"] != "checks_clear":
                return 2
        return 0
    except (ValueError, OSError, KeyError, TypeError, IndexError, RecursionError, OverflowError, subprocess.SubprocessError, ET.ParseError, UnicodeError) as exc:
        print(f"paperfig: {exc}", file=sys.stderr)
        return 2
