"""Single local entry point for research tools; no implicit external execution."""
import argparse
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TOOLS={"idea-benchmark":"idea_benchmark.py","reconstruct":"idea_reconstruction.py","ideas":"idea_engine.py","confirmation":"confirmation.py","proof":"proof_search.py","adaptive":"adaptive_study.py","algorithm":"algorithm_loop.py","hypothesis":"hypothesis_loop.py","submission":"submission_bundle.py","discover":"discovery.py","reason":"reasoning_engine.py","experiment":"sandbox_candidate.py","research":"research_orchestrator.py","benchmark":"compare_models.py","paper-eval":"real_paper_eval.py","paper-run":"paper_eval_runner.py","workbench":"workbench.py","audit":"paper_audit.py","build":"paper_build.py"}

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("tool",choices=sorted(TOOLS))
    p.add_argument("args",nargs=argparse.REMAINDER)
    a=p.parse_args(argv)
    return subprocess.call([sys.executable,str(ROOT/"scripts"/TOOLS[a.tool]),*a.args])
if __name__=="__main__": raise SystemExit(main())
