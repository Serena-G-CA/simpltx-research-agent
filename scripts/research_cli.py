"""Single local entry point; external calls require explicit authorization."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    "ideas": "idea_engine", "reconstruct": "idea_reconstruction", "idea-benchmark": "idea_benchmark",
    "reason": "reasoning_engine", "proof": "proof_search", "discover": "discovery",
    "adaptive": "adaptive_study", "algorithm": "algorithm_loop", "hypothesis": "hypothesis_loop",
    "confirmation": "confirmation", "experiment": "sandbox_candidate", "research": "research_orchestrator",
    "run": "unified_research", "build": "full_publication", "submission": "submission_bundle",
    "benchmark": "compare_models", "paper-eval": "real_paper_eval", "paper-run": "paper_eval_runner",
    "writing-benchmark": "writing_benchmark", "editorial-audit": "editorial_audit",
    "audit": "paper_audit", "workbench": "workbench",
}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=sorted(TOOLS))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(filter(None, (str(ROOT), env.get("PYTHONPATH"))))
    return subprocess.call([sys.executable, "-m", "scripts." + TOOLS[args.tool], *args.args], env=env)

if __name__ == "__main__":
    raise SystemExit(main())
