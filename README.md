# SIMPLTX Research Agent

A research skill for writing, reviewing and revising papers in machine learning, statistics and related fields. Intended for use with a tool-enabled language model.

## Usage

Install the repository as a skill if your host supports Agent Skills. Otherwise, ask your assistant to read [SKILL.md](SKILL.md) and the relevant references from this repository. A link alone does not activate the skill.

For a paper revision, provide the latest manuscript (preferably LaTeX source), experiment outputs and target venue. For example:

> Use SIMPLTX to revise this paper for ICML. Read the entire draft and experiment package, identify the weakest central claim, check the proof and results, and make supported changes in the source. Return the revised manuscript, change log and unresolved issues. Do not add unrun results.

The core skill needs no separate API key. For substantial revisions, see the [paper workflow](references/paper-workflow.md) and [writing guide](references/writing-style.md).

![Paper revision workflow](docs/figures/architecture.svg)

## Repository

| Path | Purpose |
| --- | --- |
| [SKILL.md](SKILL.md) | Instructions and task routing |
| [references/](references/) | Literature, theory, experiments, writing and review |
| [knowledge/](knowledge/) | Methodological notes with sources |
| [scripts/](scripts/) | Local checks, project state and optional model calls |
| [templates/](templates/) | Task plans, claim ledgers, revision notes |
| [benchmark/](benchmark/) | Public numerical development benchmark |
| [evals/](evals/) | Synthetic development cases and scoring |

## Local checks

Python 3.10 or later; standard library only.

```sh
git clone https://github.com/Serena-G-CA/simpltx-research-agent.git
cd simpltx-research-agent
python -m unittest discover -s tests -v
python scripts/audit.py skill .
python scripts/benchmark.py verify
python scripts/verify_math.py templates/math-checks.json
python scripts/paper_audit.py examples/paper-audit/audit.json
```

The [paper audit example](examples/paper-audit/README.md) shows how to link a quoted manuscript claim to keyed CSV evidence and verify its arithmetic. It checks explicit mappings, not every claim in the paper.

## Optional tools

| Script | Purpose |
| --- | --- |
| scripts/knowledge.py | Retrieve relevant local notes |
| scripts/project.py | Maintain and resume task state |
| scripts/record_run.py | Record command and process logs |
| scripts/audit.py | Check manifests and claim ledgers |
| scripts/verify_math.py | Exact rational calculations |
| scripts/paper_audit.py | Verify manuscript-to-result mappings |
| scripts/debate.py | Separate model calls for critique |
| scripts/verify_debate.py | Check recorded review transcripts |
| scripts/compare_models.py | Matched single-call comparisons |
| scripts/paired_report.py | Describe paired outcomes |

See [project setup](references/project.md), [adversarial review](references/adversarial.md), and [evaluation protocol](benchmark/README.md). External calls require explicit authorization, credentials and a trusted provider. Keep manuscripts and results in private workspaces.

## Scope

The skill provides research procedures and checks, not a new foundation model. It cannot guarantee a correct proof, novelty, acceptance or parity with another model. Public benchmarks, unit tests and mock calls are development evidence, not live cross-model performance results.

See [CHANGELOG.md](CHANGELOG.md). A redistribution license has not yet been designated by the owner.
