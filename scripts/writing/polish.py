"""Produce reviewable English line edits without overwriting the manuscript."""
import argparse
import json
import re
from pathlib import Path

from .prose_diagnostics import diagnose

# Restrict replacements to complete phrases in plain prose.
EDITS = {
    "in order to": "to",
    "due to the fact that": "because",
    "at the present time": "currently",
    "in the event that": "if",
    "has the ability to": "can",
    "have the ability to": "can",
}
PHRASE = re.compile(r"\b(?:" + "|".join(EDITS) + r")\b", re.I)
CLAIM = re.compile(r"\b(?:significantly|outperforms?|universally|guarantees?|state.of.the.art)\b", re.I)
PROTECTED = re.compile(r'[\\$`{}|<>%\[\]"]|https?://|^\s*(?:#|>|---|    |\t)')


def polish(source):
    lines, changes, review = [], [], []
    fence = None
    block_end = None
    for number, line in enumerate(source.splitlines(keepends=True), 1):
        marker = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence:
            if re.fullmatch(re.escape(fence) + fence[0] + r"*", line.strip()):
                fence = None
        elif marker:
            fence = marker[1]
        elif block_end:
            if block_end in line:
                block_end = None
        elif (env := re.search(r"\\begin\{(equation\*?|align\*?|gather\*?|verbatim|lstlisting|tikzpicture|tabular|figure\*?|table\*?)\}", line)):
            end = r"\end{" + env[1] + "}"
            block_end = None if end in line else end
        elif line.count("$$") % 2:
            block_end = "$$"
        elif r"\[" in line and r"\]" not in line:
            block_end = r"\]"
        elif not PROTECTED.search(line):
            if CLAIM.search(line):
                review.append({"line": number, "check": "Verify comparator, scope and statistical support."})

            def replace(match):
                old = match[0]
                new = EDITS[old.lower()]
                if old[0].isupper():
                    new = new.capitalize()
                if old not in (old.lower(), old.capitalize()):
                    return old
                changes.append({"line": number, "column": match.start()+1, "before": old, "after": new})
                return new

            line = PHRASE.sub(replace, line)
        lines.append(line)
    draft = "".join(lines)
    return draft, {"edits": changes, "claim_review": review,
                   "before": diagnose(source), "after": diagnose(draft)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args(argv)
    draft, report = polish(args.source.read_bytes().decode("utf-8"))
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / ("draft" + args.source.suffix)).write_bytes(draft.encode("utf-8"))
    (args.out / "review.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{len(report['edits'])} edits proposed, {len(report['claim_review'])} claims flagged")


if __name__ == "__main__":
    main()
