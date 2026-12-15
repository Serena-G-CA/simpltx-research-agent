"""Single local entry point; external calls require explicit authorization."""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    "figure": "publication.figure", "polish": "writing.polish",
    "ideas": "research.idea_engine", "reconstruct": "research.idea_reconstruction", "idea-benchmark": "evaluation.idea_benchmark",
    "reason": "research.reasoning_engine", "proof": "mathematics.proof_search", "discover": "mathematics.discovery",
    "adaptive": "experiments.adaptive_study", "algorithm": "experiments.algorithm_loop", "hypothesis": "mathematics.hypothesis_loop",
    "confirmation": "mathematics.confirmation", "experiment": "experiments.sandbox_candidate", "research": "core.research_orchestrator",
    "run": "core.unified_research", "build": "publication.full_publication", "submission": "publication.submission_bundle", "latex": "publication.latex_check", "template": "publication.official_template",
    "benchmark": "evaluation.compare_models", "benchmark-design": "evaluation.benchmark_design", "paper-eval": "evaluation.real_paper_eval", "paper-run": "evaluation.paper_eval_runner",
    "writing-benchmark": "evaluation.writing_benchmark", "editorial-audit": "writing.editorial_audit", "prose-audit": "writing.prose_diagnostics",
    "audit": "writing.paper_audit", "workbench": "core.workbench",
}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, epilog='Engines: research, mathematics, experiments, writing, publication, evaluation; shared core manages execution.')
    parser.add_argument("tool", choices=sorted(TOOLS))
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(filter(None, (str(ROOT), env.get("PYTHONPATH"))))
    return subprocess.call([sys.executable, "-m", "scripts." + TOOLS[args.tool], *args.args], env=env)

if __name__ == "__main__":
    raise SystemExit(main())
