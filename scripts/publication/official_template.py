"""Resolve an official author-kit link and safely stage immutable template sources."""
import argparse
import datetime as dt
import hashlib
import io
import ipaddress
import json
import re
import socket
import stat
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, HTTPRedirectHandler, ProxyHandler, build_opener

# Seed author-guide URLs, never hard-code a particular release archive.
GUIDES = {
    "icml": "https://icml.cc/Conferences/{year}/AuthorInstructions",
    "iclr": "https://iclr.cc/Conferences/{year}/AuthorGuidelines",
    "neurips": "https://neurips.cc/Conferences/{year}/CallForPapers",
    "ijcai": "https://ijcai.org/authors_kit/",
    "jmlr": "https://www.jmlr.org/format/authors-guide.html",
    "tmlr": "https://jmlr.org/tmlr/author-guide.html",
}
CONFERENCES = {"icml", "iclr", "neurips", "ijcai"}
CCF_PATH = Path(__file__).resolve().parents[2] / "knowledge/ccf-conferences.json"
ALIASES = {"kdd": "SIGKDD", "nips": "NeurIPS", "the web conference": "WWW",
           "usenix atc": "ACM SIGOPS ATC", "atc": "ACM SIGOPS ATC",
           "casa": "CASAXR", "rta": "FSCD", "interspeech": "INTER-SPEECH",
           "sigmetrics": "SIG-METRICS", "mm": "ACM MM", "vis": "IEEE VIS"}
AREA_NAMES = {"architecture": "computer architecture parallel distributed systems",
              "networking": "computer networking", "security": "computer security cryptography",
              "software": "software engineering programming languages systems",
              "data": "databases data mining information retrieval", "theory": "theoretical computer science",
              "graphics": "computer graphics multimedia", "ai": "artificial intelligence",
              "hci": "human computer interaction", "interdisciplinary": "computer science"}
DISAMBIGUATION = {("security", "FSE"): "Fast Software Encryption",
                  ("software", "FSE"): "Foundations of Software Engineering",
                  ("architecture", "SEC"): "IEEE ACM Symposium on Edge Computing",
                  ("security", "SEC"): "IFIP International Information Security Conference"}

def ccf_matches(venue, area=None):
    """Directory identity only; ranking is not evidence of an official template."""
    data = json.loads(CCF_PATH.read_text(encoding="utf-8"))
    name = ALIASES.get(venue.strip().casefold(), venue.strip()).casefold()
    return [{"name": n, "rank": rank, "area": field, "edition": data["edition"]}
            for field, ranks in data["groups"].items() if area is None or field == area
            for rank, names in ranks.items() for n in names.split(",") if n.casefold() == name]

def discovery(venue, year=None, track="main", stage="submission", area=None):
    matches = ccf_matches(venue, area)
    if len(matches) > 1:
        return {"status": "AMBIGUOUS", "matches": matches,
                "scope": "resolve the conference identity before retrieval"}
    identity = matches[0] if matches else None
    name = identity["name"] if identity else venue
    key = name.casefold()
    if identity or key in CONFERENCES:
        if type(year) is not int or not 2000 <= year <= 2100:
            raise ValueError("conference edition required")
    terms = DISAMBIGUATION.get((identity["area"], name), name + " " + AREA_NAMES[identity["area"]]) if identity else name
    query = " ".join(str(v) for v in (terms, year, track, stage, "official author instructions LaTeX template") if v is not None)
    guide = GUIDES.get(key) if track == "main" else None
    return {"status": "DISCOVER", "venue": name, "ccf": identity, "query": query,
            "guide_hint": guide.format(year=year) if guide else None,
            "scope": "live official source verification by skill host required"}

MAX_BYTES = 40_000_000
MAX_UNPACKED = 120_000_000
SOURCE_SUFFIXES = {".tex", ".sty", ".cls", ".bst", ".bib"}
PROTECTED = {".sty", ".cls", ".bst", ".clo", ".def", ".cfg"}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def host(url):
    p = urlsplit(url)
    if p.scheme != "https" or not p.hostname or p.username or p.password or p.port not in (None, 443):
        raise ValueError("public HTTPS URL required")
    return p.hostname.lower()

def fetch(url, hosts):
    def validate(u):
        h = host(u)
        if h not in hosts or any(not ipaddress.ip_address(a[4][0]).is_global
                                 for a in socket.getaddrinfo(h, 443, type=socket.SOCK_STREAM)):
            raise ValueError("unapproved or nonpublic download host: " + h)
    class Redirect(HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            validate(newurl)
            return super().redirect_request(req, fp, code, msg, headers, newurl)
    validate(url)
    opener = build_opener(ProxyHandler({}), Redirect())
    with opener.open(Request(url, headers={"User-Agent": "SIMPLTX/1.1 (public author kit)"}), timeout=30) as r:
        data = r.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("download exceeds size limit")
        return data, r.geturl()

class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.current = [dict(attrs).get("href"), ""]

    def handle_data(self, data):
        if self.current:
            self.current[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self.current:
            self.links.append(self.current)
            self.current = None

def links(page, url):
    p = Links()
    p.feed(page.decode("utf-8", errors="replace"))
    return [(urljoin(url, href), label) for href, label in p.links if href]

def github_repo(url):
    p = urlsplit(url)
    if p.hostname != "github.com":
        return None
    m = re.fullmatch(r"/([\w.-]+)/([\w.-]+)/?", p.path)
    return "/".join(m.groups()) if m else None

def year_matches(url, year):
    path = urlsplit(url).path.lower()
    years = set(re.findall(r"20\d{2}", path))
    return years == {str(year)} if years else bool(re.search(r"ijcai[-_ ]?" + str(year)[-2:] + r"(?!\d)", path))

def select(page, guide, venue, year=None, assets=()):
    all_links = links(page, guide)
    urls = {u for u, _ in all_links}
    if assets:
        if not set(assets) <= urls:
            raise ValueError("selected assets must be linked by the official guide")
        chosen = list(dict.fromkeys(assets))
    else:
        chosen = list(dict.fromkeys(u for u, label in all_links
            if (urlsplit(u).path.lower().endswith(".zip") or github_repo(u))
            and re.search(r"latex|style|template|formatting|author.?s kit|guidelines", label + " " + u, re.I)
            and (venue not in CONFERENCES or year_matches(u, year))))
        if len(chosen) != 1:
            raise ValueError("no unique official template; inspect guide and select exact linked assets")
    if venue in CONFERENCES and not all(year_matches(u, year) for u in chosen):
        raise ValueError("conference edition not confirmed by asset path")
    return chosen

def unpack(data):
    """Return regular archive files; reject traversal, links, collisions and zip bombs."""
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        entries = z.infolist()
        if len(entries) > 2000 or sum(i.file_size for i in entries) > MAX_UNPACKED:
            raise ValueError("archive expansion limit")
        files = {}
        seen = set()
        for i in entries:
            path = PurePosixPath(i.filename)
            kind = stat.S_IFMT(i.external_attr >> 16)
            if (not path.parts or path.is_absolute() or ".." in path.parts
                    or "\\" in i.filename or ":" in i.filename
                    or kind not in (0, stat.S_IFREG, stat.S_IFDIR)):
                raise ValueError("unsafe archive member: " + i.filename)
            if path.parts[0] == "__MACOSX" or any(part.startswith(".") for part in path.parts):
                continue
            key = str(path).casefold()
            if key in seen:
                raise ValueError("duplicate archive member")
            seen.add(key)
            if not i.is_dir():
                files[str(path)] = z.read(i)
    # Normalize one wrapping directory without flattening its subdirectories.
    if files and all("/" in p for p in files) and len({p.split("/")[0] for p in files}) == 1:
        files = {p.split("/", 1)[1]: b for p, b in files.items()}
    return files

def acquire(venue, out, *, year=None, track="main", stage="submission", guide=None,
            assets=(), extra_hosts=(), allow=False, downloader=fetch, area=None):
    if not allow:
        raise ValueError("explicit public template download authorization required")
    plan = discovery(venue, year, track, stage, area)
    if plan["status"] == "AMBIGUOUS":
        raise ValueError("ambiguous CCF acronym; select area: " + json.dumps(plan["matches"]))
    venue = plan["venue"].strip().lower()
    if not venue or stage not in ("submission", "camera-ready") or not track.strip():
        raise ValueError("venue, track and valid stage required")
    if venue in CONFERENCES and (type(year) is not int or not 2000 <= year <= 2100):
        raise ValueError("conference edition required; do not guess the year")
    if guide is None:
        guide = plan["guide_hint"]
        if not guide:
            raise ValueError("discover exact official author guide: " + plan["query"])
    out = Path(out)
    if out.exists():
        raise ValueError("fresh destination required")
    hosts = {host(guide), *extra_hosts}
    # Known official media/redirect hosts. Generic publisher hosts must be verified by the agent.
    if venue in ("icml", "iclr", "neurips"):
        hosts.update({venue + ".cc", "www." + venue + ".cc", "media." + venue + ".cc"})
    if venue == "ijcai":
        hosts.update({"ijcai.org", "www.ijcai.org"})
    if venue in ("jmlr", "tmlr"):
        hosts.update({"jmlr.org", "www.jmlr.org", "github.com", "codeload.github.com", "api.github.com"})
    page, final_guide = downloader(guide, hosts)
    if host(final_guide) not in hosts:
        raise ValueError("unapproved guide redirect")
    if venue in {"icml", "iclr", "neurips"} and not year_matches(final_guide, year):
        raise ValueError("guide redirected to a different conference edition")
    chosen = select(page, final_guide, venue, year, assets)
    staged, downloads, originals = {}, [], {}
    for i, link in enumerate(chosen):
        repo = github_repo(link)
        if repo:
            # Official guide links the repository; freeze its current default-branch commit.
            if host(link) not in hosts:
                raise ValueError("unapproved repository host")
            meta, _ = downloader("https://api.github.com/repos/" + repo + "/commits/HEAD", hosts)
            commit = json.loads(meta)["sha"]
            if not re.fullmatch(r"[0-9a-f]{40}", commit):
                raise ValueError("invalid official repository commit")
            url = "https://codeload.github.com/" + repo + "/zip/" + commit
        else:
            commit, url = None, link
        if host(url) not in hosts:
            raise ValueError("unapproved asset host: " + host(url))
        raw, final = downloader(url, hosts)
        if host(final) not in hosts:
            raise ValueError("unapproved asset redirect")
        if venue in CONFERENCES and not year_matches(final, year):
            raise ValueError("asset redirected to a different conference edition")
        if repo or urlsplit(url).path.lower().endswith(".zip"):
            files = unpack(raw)
            suffix = ".zip"
        else:
            name = PurePosixPath(urlsplit(url).path).name
            suffix = Path(name).suffix.lower()
            if suffix not in SOURCE_SUFFIXES or not name or not raw or raw.lstrip().startswith(b"<"):
                raise ValueError("unsupported template asset")
            files = {name: raw}
        if {p.casefold() for p in staged} & {p.casefold() for p in files}:
            raise ValueError("overlapping kit sources")
        staged.update(files)
        archive = "asset-" + str(i + 1) + suffix
        originals[archive] = raw
        downloads.append({"linked_url": link, "download_url": final, "commit": commit,
                          "archive": archive, "sha256": sha(raw)})
    samples = sorted(p for p in staged if p.lower().endswith(".tex") and b"\\documentclass" in staged[p])
    if not samples or not any(staged[p].strip() for p in samples):
        raise ValueError("official kit lacks a LaTeX example entry")
    # Do not silently pick a sample: many publishers ship multiple article types.
    manifest = {"status": "KIT_FETCHED", "venue": venue, "year": year, "track": track,
                "stage": stage, "ccf": plan["ccf"], "guide": final_guide, "checked_on": dt.date.today().isoformat(),
                "guide_sha256": sha(page), "downloads": downloads, "examples": samples,
                "protected": {p: sha(b) for p, b in staged.items() if Path(p).suffix.lower() in PROTECTED},
                "files": {p: sha(b) for p, b in staged.items()},
                "scope": "official guide link and downloaded bytes; agent must verify track, stage and template instructions"}
    out.mkdir(parents=True, exist_ok=False)
    for p, b in staged.items():
        target = out / "kit" / p
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(b)
    for p, b in originals.items():
        (out / p).write_bytes(b)
    (out / "guide.html").write_bytes(page)
    (out / "template.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest

def verify_styles(root, manifest):
    root = Path(root).resolve()
    if manifest.get("status") != "KIT_FETCHED" or not manifest.get("downloads"):
        raise ValueError("official template provenance missing")
    for rel, digest in manifest["protected"].items():
        p = (root / rel).resolve()
        if not p.is_relative_to(root) or not p.is_file() or sha(p.read_bytes()) != digest:
            raise ValueError("official style missing or modified: " + rel)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("venue")
    p.add_argument("out", type=Path, nargs="?")
    p.add_argument("--discover", action="store_true", help="resolve CCF identity and generate live official-guide query")
    p.add_argument("--area", choices=AREA_NAMES)
    p.add_argument("--year", type=int)
    p.add_argument("--track", default="main")
    p.add_argument("--stage", choices=["submission", "camera-ready"], default="submission")
    p.add_argument("--guide")
    p.add_argument("--asset", action="append", default=[])
    p.add_argument("--host", action="append", default=[])
    p.add_argument("--allow-network", action="store_true")
    a = p.parse_args()
    try:
        if a.discover:
            plan = discovery(a.venue, a.year, a.track, a.stage, a.area)
            print(json.dumps(plan, indent=2))
            return int(plan["status"] == "AMBIGUOUS")
        if a.out is None:
            p.error("output directory required for retrieval")
        print(json.dumps(acquire(a.venue, a.out, year=a.year, track=a.track, stage=a.stage,
                                 guide=a.guide, assets=a.asset, extra_hosts=a.host,
                                 allow=a.allow_network, area=a.area), indent=2))
        return 0
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print("TEMPLATE_BLOCKED:", exc)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
