import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from scripts.research_cli import ROOT, TOOLS

class CLITests(unittest.TestCase):
    def test_commands_from_external_directory(self):
        with tempfile.TemporaryDirectory() as d:
            for name in TOOLS:
                with self.subTest(command=name):
                    p=subprocess.run([sys.executable,str(ROOT/"scripts/research_cli.py"),name,"--help"],cwd=d,capture_output=True,text=True,timeout=20)
                    self.assertEqual(p.returncode,0,p.stderr)
                    self.assertIn("usage:",p.stdout)

    def test_relative_input_from_external_directory(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/"problem.json").write_text('{"variables":["x"],"goal":[{"powers":[2],"coefficient":1}]}')
            p=subprocess.run([sys.executable,str(ROOT/"scripts/research_cli.py"),"proof","problem.json"],cwd=d,capture_output=True,text=True,timeout=20)
            self.assertEqual(p.returncode,0,p.stderr)
            self.assertIn("PROVED",p.stdout)

    def test_consolidated_knowledge_commands(self):
        commands = [
            ["--orientation", "risk control"],
            ["--registry", "theorems", "conformal"],
            ["--registry", "benchmarks", "forecasting"],
            ["risk control"],
        ]
        for args in commands:
            with self.subTest(args=args):
                result=subprocess.run([sys.executable,"-m","scripts.research.research_knowledge",*args],cwd=ROOT,capture_output=True,text=True,timeout=20)
                self.assertEqual(result.returncode,0,result.stderr)
                self.assertTrue(result.stdout.strip())
