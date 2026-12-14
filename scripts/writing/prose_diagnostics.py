"""Conservative prose-pattern diagnostics; not an AI detector or quality score."""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

WORD_RE = re.compile(r"\b[\w]+(?:[’'-][\w]+)*\b", re.UNICODE)
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[\"'“‘(\[]*[A-Z0-9])")
ABBREVIATIONS = re.compile(
    r"\b(?:e\.g|i\.e|et al|vs|Dr|Prof|Fig|Eq|Sec|No)\.", re.IGNORECASE
)
TRANSITIONS = {
    "moreover", "furthermore", "additionally", "in addition",
    "consequently", "importantly", "notably", "overall",
}
CONTRAST = re.compile(
    r"\bnot\s+(?:only\s+)?[^.!?;]{1,100}\s+but(?:\s+also)?\b"
    r"|\brather than\b|\bin contrast\b|\bby contrast\b|\bwhereas\b|\bunlike\b",
    re.IGNORECASE,
)
STOCK_PHRASES = (
    "it is worth noting that",
    "in today's rapidly evolving",
    "plays a crucial role",
    "delve into",
    "paves the way",
    "comprehensive overview",
    "at the end of the day",
    "needless to say",
)


def _paragraphs(source):
    """Return (starting line, paragraph) pairs; ignore code, headings and tables."""
    paragraphs = []
    current = []
    start_line = 1
    fence = None

    def flush():
        nonlocal current
        if current:
            paragraphs.append((start_line, " ".join(current)))
            current = []

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = raw_line.strip()
        if line.startswith((chr(96) * 3, "~~~")):
            flush()
            marker = line[:3]
            if fence is None:
                fence = marker
            elif marker == fence:
                fence = None
            continue
        if fence is not None:
            continue
        if not line:
            flush()
            continue
        if line.startswith(("#", "|", ">")):
            flush()
            continue
        if re.match(r"^(?:[-*+]\s+|\d+[.)]\s+)", line):
            flush()
            item = re.sub(r"^(?:[-*+]\s+|\d+[.)]\s+)", "", line)
            if item:
                paragraphs.append((line_number, item))
            continue
        if not current:
            start_line = line_number
        current.append(line)
    flush()
    return paragraphs


def _sentences(paragraph):
    protected = ABBREVIATIONS.sub(
        lambda match: match.group(0).replace(".", "<DOT>"), paragraph
    )
    parts = SENTENCE_SPLIT.split(protected)
    return [part.replace("<DOT>", ".").strip() for part in parts if part.strip()]


def _words(text):
    return WORD_RE.findall(text)


def _finding(line, rule, message, excerpt):
    return {
        "line": line,
        "rule": rule,
        "message": message,
        "excerpt": excerpt[:220],
    }


def diagnose(source):
    """Return conservative editorial review prompts for plain text or Markdown."""
    if not isinstance(source, str):
        raise TypeError("source must be text")

    findings = []
    for line, paragraph in _paragraphs(source):
        sentences = _sentences(paragraph)
        if not sentences:
            continue

        openings = []
        transition_hits = []
        short_run = []

        def record_short_run():
            if len(short_run) >= 3:
                excerpt = " ".join(short_run)
                findings.append(_finding(
                    line, "short-sentence-run",
                    f"{len(short_run)} consecutive sentences contain at most 9 words each; check whether the clipped rhythm is deliberate.",
                    excerpt,
                ))

        for sentence in sentences:
            words = _words(sentence)
            if len(words) >= 2:
                openings.append(" ".join(word.casefold() for word in words[:2]))
            first = " ".join(word.casefold() for word in words[:2])
            if first in TRANSITIONS or (words and words[0].casefold() in TRANSITIONS):
                transition_hits.append(first)
            if words and len(words) <= 9:
                short_run.append(sentence)
            else:
                record_short_run()
                short_run = []
        record_short_run()

        repeated_openings = {
            opening: count
            for opening, count in Counter(openings).items()
            if count >= 3
        }
        for opening, count in sorted(repeated_openings.items()):
            findings.append(_finding(
                line, "repeated-opening",
                f'The opening "{opening}" begins {count} sentences in this paragraph; check for an unintended repeated frame.',
                paragraph,
            ))

        if len(transition_hits) >= 3:
            findings.append(_finding(
                line, "transition-cluster",
                f"{len(transition_hits)} sentences begin with the same small set of signposting transitions; verify that each transition states a real relation.",
                paragraph,
            ))

        contrast_count = len(CONTRAST.findall(paragraph))
        if contrast_count >= 3:
            findings.append(_finding(
                line, "contrast-cluster",
                f"{contrast_count} contrast constructions occur in one paragraph; check for repeated rhetorical templates while preserving meaningful distinctions.",
                paragraph,
            ))

        folded = paragraph.casefold()
        for phrase in STOCK_PHRASES:
            position = folded.find(phrase)
            if position >= 0:
                phrase_line = line + paragraph[:position].count("\n")
                findings.append(_finding(
                    phrase_line, "stock-phrase",
                    f'Review the stock phrase "{phrase}" and replace it only if a more specific statement improves the passage.',
                    paragraph[max(0, position - 60):position + len(phrase) + 100],
                ))

    return sorted(findings, key=lambda item: (item["line"], item["rule"], item["message"]))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Flag possible prose-pattern issues for human review; does not detect AI authorship."
    )
    parser.add_argument("path", type=Path, help="UTF-8 plain-text or Markdown file")
    parser.add_argument("--json", action="store_true", dest="as_json", help="print findings as JSON")
    args = parser.parse_args(argv)

    try:
        source = args.path.read_text(encoding="utf-8")
    except OSError as error:
        print(f"cannot read {args.path}: {error}", file=sys.stderr)
        return 2

    findings = diagnose(source)
    if args.as_json:
        print(json.dumps({
            "findings": findings,
            "interpretation": "Review prompts only; not an AI-authorship detector or scientific-quality score.",
        }, ensure_ascii=False, indent=2))
    elif findings:
        for item in findings:
            print(f'line {item["line"]}: [{item["rule"]}] {item["message"]}')
            print(f'  {item["excerpt"]}')
        print("Review prompts only: not an AI-authorship detector or scientific-quality score.")
    else:
        print("No candidate patterns flagged. Manual editorial review is still required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
