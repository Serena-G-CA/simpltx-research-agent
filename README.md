# SIMPLTX Research Agent

A skill for developing and revising research papers in machine learning, statistics and related fields. It works with a language model that can read files and use research tools.

## Use

Install this repository in an Agent Skills-compatible host. In an ordinary chat, ask the assistant to read [SKILL.md](SKILL.md) and the relevant references. A link alone does not activate the skill.

Give it the current paper, source files, experiment outputs and target venue. For example:

> Use SIMPLTX to revise this paper for ICML. Find the central weakness, check the theory and experimental evidence, carry out feasible repairs and revise the actual source. Return the revised files and any unresolved issues.

The core skill requires no separate model API key. Optional external model calls require explicit permission and provider credentials.

## Files

- [SKILL.md](SKILL.md): core instructions.
- [Paper workflow](references/paper-workflow.md), [writing](references/writing-style.md), [research reasoning](references/research-reasoning.md).
- [Local verification tools](scripts/), [domain notes](knowledge/), [project templates](templates/).
- [Artifact revision exercises](evals/paper_tasks/), [numerical benchmark](benchmark/).

## Checks

Python 3.10+; standard library only.

```sh
python -m unittest discover -s tests -v
python scripts/audit.py skill .
python scripts/benchmark.py verify
python scripts/latex_check.py path/to/paper/main.tex
python scripts/paper_audit.py examples/paper-audit/audit.json
python scripts/paper_tasks.py verify
```

The LaTeX checker is a static preflight, not a compiler. The artifact exercises are public synthetic fixtures, not a held-out benchmark or evidence of model superiority.

See [project setup](references/project.md) for persistent task state and [adversarial review](references/adversarial.md) for optional independent provider calls. Keep unpublished papers, data and credentials in a private workspace.

The skill cannot guarantee a proof, novelty, publication or parity with another model. See [CHANGELOG.md](CHANGELOG.md). A redistribution license has not been designated.
