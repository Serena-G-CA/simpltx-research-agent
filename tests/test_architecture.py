import ast
import importlib.util
import unittest
from pathlib import Path
from scripts.research_cli import ROOT, TOOLS

class ArchitectureTests(unittest.TestCase):
    def test_only_cli_at_top_level(self):
        flat={p.name for p in (ROOT/"scripts").glob("*.py")}
        self.assertEqual(flat,{"research_cli.py","__init__.py"})

    def test_engine_layout_and_cli_targets(self):
        engines={"research","mathematics","experiments","writing","publication","evaluation","core"}
        self.assertEqual({p.name for p in (ROOT/"scripts").iterdir() if p.is_dir() and not p.name.startswith("_")},engines)
        for command,target in TOOLS.items():
            with self.subTest(command=command):
                self.assertIsNotNone(importlib.util.find_spec("scripts."+target))

    def test_internal_imports_resolve(self):
        for path in [*(ROOT/"scripts").rglob("*.py"), *(ROOT/"tests").rglob("*.py"), *(ROOT/"examples").rglob("*.py")]:
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node,ast.ImportFrom) and node.module and node.module.startswith("scripts."):
                    with self.subTest(path=path.name,module=node.module):
                        self.assertIsNotNone(importlib.util.find_spec(node.module))
