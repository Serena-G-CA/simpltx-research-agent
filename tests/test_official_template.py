import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.publication.official_template import acquire, select, unpack, verify_styles

GUIDE = "https://iclr.cc/Conferences/2027/AuthorGuidelines"
ASSET = "https://media.iclr.cc/Conferences/ICLR2027/iclr-2027-style-files.zip"
PAGE = ('<a href="' + ASSET + '">LaTeX style files</a>').encode()

def zipped(entries):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as z:
        for name, data in entries.items():
            z.writestr(name, data)
    return stream.getvalue()

class OfficialTemplateTests(unittest.TestCase):
    def test_selection(self):
        self.assertEqual(select(PAGE, GUIDE, "iclr", 2027), [ASSET])
        with self.assertRaises(ValueError):
            select(PAGE, GUIDE, "iclr", 2026)
        with self.assertRaises(ValueError):
            select(PAGE, GUIDE, "iclr", 2027, ["https://elsewhere.org/2027.zip"])

    def test_archive(self):
        self.assertEqual(unpack(zipped({"kit/example.tex": b"x", "kit/file.sty": b"y"})),
                         {"example.tex": b"x", "file.sty": b"y"})
        for path in ("../bad.tex", "/bad.tex", "dir/../../bad.tex", "a\\b.tex"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                unpack(zipped({path: b"x"}))

    def test_fetch_and_protect(self):
        raw = zipped({"kit/example.tex": b"\\documentclass{article}", "kit/venue.sty": b"style"})
        def fetch(url, hosts):
            self.assertIn(url.split("/")[2], hosts)
            return (PAGE if url == GUIDE else raw), url
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)/"official"
            with self.assertRaises(ValueError):
                acquire("iclr", out, year=2027, downloader=fetch)
            m = acquire("iclr", out, year=2027, allow=True, downloader=fetch)
            self.assertEqual(m["examples"], ["example.tex"])
            self.assertEqual(json.loads((out/"template.json").read_text()), m)
            verify_styles(out/"kit", m)
            (out/"kit"/"venue.sty").write_text("changed")
            with self.assertRaisesRegex(ValueError, "modified"):
                verify_styles(out/"kit", m)

    def test_journal_linked_repository(self):
        guide = "https://www.jmlr.org/format/authors-guide.html"
        repo = "https://github.com/JmlrOrg/jmlr-style-file"
        page = ('<a href="' + repo + '">Style Files</a>').encode()
        commit = "a"*40
        def fetch(url, hosts):
            if url == guide:
                return page, url
            if url.startswith("https://api.github.com/"):
                return json.dumps({"sha":commit}).encode(), url
            self.assertTrue(url.endswith(commit))
            return zipped({"repo/sample.tex": b"\\documentclass{article}"}), url
        with tempfile.TemporaryDirectory() as d:
            m = acquire("jmlr", Path(d)/"kit", allow=True, downloader=fetch)
            self.assertEqual(m["downloads"][0]["commit"], commit)

    def test_no_unapproved_redirect(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                acquire("iclr", Path(d)/"kit", year=2027, allow=True,
                        downloader=lambda url, hosts: (PAGE, "https://evil.org/2027"))
