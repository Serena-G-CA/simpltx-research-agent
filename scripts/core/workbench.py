"""Read-only local research run dashboard. No network or execution."""
import argparse
import html
import json
from pathlib import Path

def render(root):
    root=Path(root).resolve()
    rows=[]
    for p in sorted(root.glob("*/state.json")):
        if p.is_symlink() or not p.resolve().is_relative_to(root) or p.stat().st_size>1000000: continue
        try:
            s=json.loads(p.read_text())
            stages=s.get("stages",{})
            detail=", ".join(str(k)+": "+str(v.get("status","unknown")) for k,v in stages.items())
            rows.append([p.parent.name,s.get("status","unknown"),str(s.get("calls",0)),detail])
        except (ValueError,AttributeError,OSError): continue
    body="".join("<tr>"+"".join("<td>"+html.escape(str(v))+"</td>" for v in row)+"</tr>" for row in rows)
    return """<!doctype html><html lang="en"><meta charset="utf-8"><title>SIMPLTX | Research runs</title><style>body{font:15px system-ui;max-width:1100px;margin:60px auto;padding:20px;color:#243444}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px;border-bottom:1px solid #ddd}h1{font-weight:500}</style><h1>Research runs</h1><p>Local checkpoint status. Completion does not certify scientific validity.</p><table><thead><tr><th>Run</th><th>Status</th><th>Calls</th><th>Stages</th></tr></thead><tbody>"""+body+"</tbody></table></html>"

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("runs",type=Path);p.add_argument("output",type=Path)
    a=p.parse_args()
    with a.output.open("x",encoding="utf-8") as f: f.write(render(a.runs))
if __name__=="__main__": main()
