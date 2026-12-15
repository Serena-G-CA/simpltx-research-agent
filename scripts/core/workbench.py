"""Read-only local research run dashboard. No network or execution."""
import argparse
import html
import json
from pathlib import Path

MAX_STATE_BYTES = 1_000_000
STYLE = """
:root{color-scheme:light dark;--bg:#f6f7f9;--surface:#fff;--ink:#18252b;--muted:#526169;--line:#d9e0e3;--accent:#176b60}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 system-ui,sans-serif}
main{max-width:1120px;margin:auto;padding:clamp(20px,5vw,64px)}
header{border-bottom:1px solid var(--line);padding-bottom:24px;margin-bottom:24px}
.brand{font-size:.8rem;font-weight:700;letter-spacing:.16em;color:var(--accent)}
h1{font-size:clamp(26px,4vw,40px);letter-spacing:-.04em;margin:8px 0;font-weight:650;line-height:1.2}
p{margin:0;color:var(--muted)}
.summary{margin:0 0 24px;display:flex;align-items:baseline;gap:12px;padding:18px 22px;background:var(--surface);border:1px solid var(--line);border-radius:12px;width:fit-content;min-width:220px}
.summary strong{font-size:32px;line-height:1;font-variant-numeric:tabular-nums}
.panel{background:var(--surface);border:1px solid var(--line);border-radius:12px;overflow-x:auto}
table{width:100%;border-collapse:collapse;text-align:left}thead{background:var(--bg)}tbody tr:hover{background:var(--bg)}
th,td{padding:14px 16px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}
th{color:var(--muted);font-size:.78rem;text-transform:uppercase;letter-spacing:.06em}
tr:last-child td,tr:last-child th[scope=row]{border-bottom:0}
th[scope=row]{color:var(--ink);font-size:inherit;letter-spacing:normal;text-transform:none;font-weight:600}
 .status{display:inline-block;border:1px solid var(--line);border-radius:6px;padding:2px 8px;font-size:.85rem;font-weight:600;overflow-wrap:anywhere}
td:nth-child(3){font-variant-numeric:tabular-nums}
footer{border-top:1px solid var(--line);padding-top:16px;margin-top:24px;color:var(--muted);font-size:.85rem}
.empty{padding:28px 16px}
@media(max-width:600px){th,td{padding:10px;min-width:85px}}
@media(prefers-color-scheme:dark){:root{--bg:#11191d;--surface:#182328;--ink:#e5edef;--muted:#a7b8bd;--line:#36464c;--accent:#81cbb9}}
"""

def collect(root):
    rows = []
    for path in sorted(root.glob("*/state.json")):
        try:
            if path.is_symlink() or path.parent.is_symlink() or not path.resolve().is_relative_to(root) or not path.is_file():
                continue
            with path.open("rb") as stream:
                raw = stream.read(MAX_STATE_BYTES + 1)
            if len(raw) > MAX_STATE_BYTES:
                continue
            state = json.loads(raw.decode("utf-8"))
            stages = state.get("stages", {})
            detail = ", ".join(f"{key}: {value.get('status', 'unknown')}" for key, value in stages.items())
            rows.append((path.parent.name, state.get("status", "unknown"), state.get("calls", 0), detail))
        except (ValueError, AttributeError, OSError, RecursionError):
            continue
    return rows

def render(root):
    rows = collect(Path(root).resolve())
    body = []
    for name, status, calls, detail in rows:
        status_text = html.escape(str(status))
        cells = (f'<td><span class="status">{status_text}</span></td>'
                 f'<td>{html.escape(str(calls))}</td><td>{html.escape(str(detail))}</td>')
        body.append(f'<tr><th scope="row">{html.escape(name)}</th>{cells}</tr>')
    body = "".join(body)
    content = (f'<table aria-label="Research checkpoints"><thead><tr><th scope="col">Run</th>'
               '<th scope="col">Status</th><th scope="col">Calls</th><th scope="col">Stages</th>'
               f'</tr></thead><tbody>{body}</tbody></table>' if rows else
               '<p class="empty">No readable research checkpoints found.</p>')
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>SIMPLTX | Research runs</title><style>{STYLE}</style></head>
<body><main><header><div class="brand">SIMPLTX / WORKBENCH</div>
<h1>Research runs</h1><p>Read-only local checkpoint overview.</p></header>
<div class="summary"><strong>{len(rows)}</strong><p>Readable checkpoints</p></div>
<section class="panel" aria-label="Run status">{content}</section>
<footer>Completion does not certify scientific validity. Unreadable, oversized or symlinked checkpoints are omitted.</footer>
</main></body></html>"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(render(args.runs))

if __name__ == "__main__":
    main()
