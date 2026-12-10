"""Load the repository's single editorial policy for manuscript-stage model calls."""
from pathlib import Path


def writing_policy():
    path = Path(__file__).resolve().parents[1] / "references" / "writing-style.md"
    return path.read_text(encoding="utf-8")


def editorial_system(system, policy=None):
    return system + "\n\nApply these editorial standards to the requested task, not as a rigid output template:\n" + (writing_policy() if policy is None else policy)
