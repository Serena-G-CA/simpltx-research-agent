"""Deterministic publication tables, approved bibliography and PaperFig bundles."""
import csv
import datetime as dt
import hashlib
import io
import json
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlparse
from scripts.publication.publication_bridge import render
from scripts.publication.paper_build import tex

KEY = re.compile(r"[A-Za-z][A-Za-z0-9:._-]*\Z")

def metric_cells(values, direction, digits=3):
    """Compare exact supplied values, not rounded display strings; bold all exact ties."""
    if direction not in ("min","max") or type(digits) is not int or not 0<=digits<=8:
        raise ValueError("explicit metric direction and precision required")
    parsed=[]
    for v in values:
        if v is None:
            parsed.append(None)
            continue
        try:
            n=Decimal(str(v))
        except InvalidOperation as exc:
            raise ValueError("invalid metric") from exc
        if not n.is_finite():
            raise ValueError("nonfinite metric")
        parsed.append(n)
    valid=[n for n in parsed if n is not None]
    best=(min if direction=="min" else max)(valid) if valid else None
    return ["--" if n is None else
            (r"\textbf{"+format(n,f".{digits}f")+"}" if n==best else format(n,f".{digits}f"))
            for n in parsed]

def table(rows, metrics):
    """Rows are a single comparable dataset/split/protocol; no mixed groups."""
    if not rows or not metrics or len({m["name"] for m in metrics})!=len(metrics):
        raise ValueError("rows and unique metric columns required")
    columns=[metric_cells([r["values"][m["name"]] for r in rows],m["direction"],m.get("digits",3)) for m in metrics]
    end=r" \\"
    lines=[r"\begin{tabular}{l"+"r"*len(metrics)+"}",r"\toprule",
           "Method & "+" & ".join(tex(m["name"])+(" "+r"$\uparrow$" if m["direction"]=="max" else " "+r"$\downarrow$") for m in metrics)+end,r"\midrule"]
    lines.extend(tex(r["method"])+" & "+" & ".join(c[i] for c in columns)+end for i,r in enumerate(rows))
    return "\n".join(lines+[r"\bottomrule",r"\end{tabular}"])+"\n"

def observed_table(spec, root):
    """Render a table from a frozen CSV, never from caller-supplied metric values.

    The expected digest must come from an independently recorded experiment artifact.
    This checks byte identity and table construction, not the experiment's validity.
    """
    root = Path(root).resolve()
    if "rows" in spec:
        raise ValueError("inline result rows are not permitted")
    source = spec["source"]
    rel = Path(source["path"])
    expected = source["sha256"]
    if rel.is_absolute() or not rel.parts or ".." in rel.parts:
        raise ValueError("relative evidence path required")
    path = root / rel
    if any((root / Path(*rel.parts[:i])).is_symlink() for i in range(1, len(rel.parts)+1)):
        raise ValueError("symlink evidence is not permitted")
    if not path.is_file() or not path.resolve().is_relative_to(root):
        raise ValueError("evidence file missing or outside root")
    if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise ValueError("expected SHA-256 required")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("experiment evidence digest mismatch")
    metrics = spec["metrics"]
    names = [m["name"] for m in metrics]
    if not names or len(set(names)) != len(names) or "method" in names:
        raise ValueError("unique metric names required")
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    if reader.fieldnames != ["method", *names]:
        raise ValueError("CSV header must contain method and declared metric columns in order")
    rows, methods = [], set()
    for record in reader:
        if None in record or any(v is None for v in record.values()):
            raise ValueError("malformed CSV row")
        method = record["method"].strip()
        if not method or method in methods:
            raise ValueError("empty or duplicate method")
        methods.add(method)
        rows.append({"method": method, "values": {
            name: record[name].strip() or None for name in names}})
    rendered = table(rows, metrics)
    return rendered, raw, {"path": rel.as_posix(), "sha256": expected,
                           "rows": len(rows), "metrics": names}

def bib_field(s):
    if not isinstance(s,str) or not s.strip() or any(c in s for c in "\\{}") or any(ord(c)<32 for c in s):
        raise ValueError("invalid plain bibliographic field")
    # Preserve Unicode and acronyms; escape TeX special characters.
    return "".join({"&":r"\&","%":r"\%","#":r"\#","_":r"\_","$":r"\$","~":r"\textasciitilde{}","^":r"\textasciicircum{}"}.get(c,c) for c in s)

def bibliography(records, used, today=None, recent_years=3, min_recent=1):
    """Only author/agent-screened primary records; this does not independently verify them."""
    today=today or dt.date.today()
    if not 1<=recent_years<=5 or type(min_recent) is not int or min_recent<1:
        raise ValueError("invalid recency policy")
    bykey={}; identities=set()
    for row in records:
        key=row["key"]
        if not KEY.fullmatch(key) or key in bykey: raise ValueError("duplicate or invalid citation key")
        bykey[key]=row
    used=set(used)
    if not used or not used<=bykey.keys(): raise ValueError("missing approved citation keys")
    entries=[]; recent=0
    for key in sorted(used):
        r=bykey[key]
        if r["kind"] not in ("article","inproceedings","preprint"):
            raise ValueError("unsupported source type")
        checked=dt.date.fromisoformat(r["checked_on"])
        if not 0<=(today-checked).days<=30:
            raise ValueError("stale or future primary-source check")
        url=r["url"]; parsed=urlparse(url)
        if parsed.scheme!="https" or not parsed.hostname or not r.get("evidence","").strip():
            raise ValueError("primary source URL and supporting passage locator required")
        year=r["year"]
        if type(year) is not int or not 1900<=year<=today.year: raise ValueError("invalid publication year")
        identity=(r.get("doi") or url).casefold()
        if identity in identities: raise ValueError("duplicate publication")
        identities.add(identity)
        if r["kind"]!="preprint" and r.get("top_venue") is True and year>=today.year-recent_years+1:
            recent+=1
        if year<today.year-recent_years+1 and not r.get("foundational_reason","").strip():
            raise ValueError("older source requires relevance justification")
        authors=r["authors"]
        if not isinstance(authors,list) or not authors: raise ValueError("ordered full authors required")
        fields={"author":" and ".join(bib_field(a) for a in authors),
                "title":"{"+bib_field(r["title"])+"}","year":str(year)}
        if r["kind"]=="preprint":
            fields["howpublished"]="Preprint"
        else:
            fields["journal" if r["kind"]=="article" else "booktitle"]=bib_field(r["venue"])
        for field in ("volume","number","pages","doi","url","eprint","archivePrefix"):
            if r.get(field): fields[field]=bib_field(r[field])
        typ="misc" if r["kind"]=="preprint" else r["kind"]
        entries.append("@"+typ+"{"+key+",\n"+",\n".join("  "+k+" = {"+v+"}" for k,v in fields.items())+"\n}")
    if recent<min_recent: raise ValueError("insufficient recent screened top-venue citations")
    return "\n\n".join(entries)+"\n"

def evidence_matches(spec, source):
    lines=source.splitlines()
    for item in spec["nodes"]+spec["edges"]:
        m=re.fullmatch(r"L([1-9]\d*)(?:-L([1-9]\d*))?:\s*(.+)",item["evidence"])
        if not m: return False
        a,b=int(m[1]),int(m[2] or m[1])
        if not 1<=a<=b<=len(lines) or " ".join(m[3].split()) not in " ".join(" ".join(lines[a-1:b]).split()):
            return False
    return bool(spec["nodes"])

def figures(specs, source, out, paperfig=None):
    """Use the real local PaperFig executable; retain editable vector bundles."""
    out=Path(out); out.mkdir(parents=True,exist_ok=False)
    if not specs: raise ValueError("at least one source-grounded figure required")
    results=[]
    for i,spec in enumerate(specs,1):
        if not evidence_matches(spec,source): raise ValueError("figure evidence mismatch")
        path=out/f"figure-{i}.json"
        path.write_text(json.dumps(spec,ensure_ascii=False),encoding="utf-8")
        bundle=out/f"figure-{i}"
        result=render(path,bundle,paperfig,True)
        audit=json.loads((bundle/"figure/audit.json").read_text())
        if audit.get("quality_gate",{}).get("status")!="checks_clear":
            raise ValueError("PaperFig quality checks require resolution")
        results.append(result)
    return results
