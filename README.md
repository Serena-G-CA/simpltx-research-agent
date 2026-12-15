<div align="center">

# SIMPLTX · Research Agent

**From a research question to an evidence-backed paper.**

A scientific collaboration toolkit for machine learning, statistics, robotics and AI.

[![CI](https://github.com/Serena-G-CA/simpltx-research-agent/actions/workflows/validate.yml/badge.svg)](https://github.com/Serena-G-CA/simpltx-research-agent/actions/workflows/validate.yml)

[Start here](#quick-start) · [Capabilities](#capabilities) · [Workflow](#research-workflow) · [Evaluation](#evaluation) · [Skill](SKILL.md)

</div>

---

## Research workflow

![Evidence-linked research workflow: manuscript and evidence, investigation, revision and verification](docs/figures/architecture.svg)

The agent works from verified sources and observed artifacts, challenges assumptions, and preserves unresolved objections. It separates scientific discovery from prose generation, validation from confirmation, and structural checks from scientific judgment.

## Quick start

Use an Agent Skills-compatible host or ask a tool-enabled assistant to read [SKILL.md](SKILL.md). A repository link alone does not activate the skill.

```sh
git clone https://github.com/Serena-G-CA/simpltx-research-agent.git
cd simpltx-research-agent
python scripts/research_cli.py --help
python -m unittest discover -s tests -v
```

**Requirements:** Python 3.10+. Local checks use the standard library; external providers, isolated evaluators, LaTeX and optional integrations require separate setup. For paper revision, provide the manuscript/source, evidence, target venue and authorized experiment budget.

## Manuscript editing and figures

```bash
python -m scripts.research_cli polish body.md revision
python -m scripts.research_cli figure validate examples/figure.json
python -m scripts.research_cli figure render examples/figure.json --out diagram --layout auto
```

Use your own English manuscript and a fresh revision directory. Compare the proposed draft with the original using the line edits, claim flags and before/after diagnostics in `review.json`. See the [editing guide](references/writing-polish.md).

PaperFig is bundled. The synthetic training example demonstrates a method diagram. Rendering needs Graphviz and PDF font inspection needs Poppler. Install Times New Roman for the default profile. Inspect `audit.json` and the editable SVG and PDF before publication. The [paper builder](references/full-paper.md) checks evidence and blocks unresolved figure issues.

## Capabilities

| Research stage | What it does | Guide |
| :--- | :--- | :--- |
| **01 · Discover** | Primary-source retrieval, falsifiable ideas, novelty countersearch | [Idea discovery](references/idea-discovery.md) |
| **02 · Reason** | Formal assumptions, exact proofs and counterexamples, bounded discovery | [Scientific execution](references/execution.md) |
| **03 · Experiment** | Isolated candidate revision, adaptive studies, frozen paired confirmation | [Experiment loop](references/experiment-loop.md) · [Confirmation](references/confirmation.md) |
| **04 · Write** | Evidence-first argument, editorial policy, claim audit, adversarial review | [Editorial architecture](references/editorial-architecture.md) · [Writing style](references/writing-style.md) · [Rebuttal polish](references/rebuttal-polish.md) |
| **05 · Publish** | Screened references, frozen CSV tables, PaperFig integration, official LaTeX kits | [Full paper workflow](references/full-paper.md) |
| **06 · Evaluate** | Matched provider calls, paper tasks, independent grading | [Evaluation protocol](evals/real-paper-protocol.md) |

### Common commands

```sh
python scripts/research_cli.py ideas --help
python scripts/research_cli.py proof examples/polynomial-proof.json
python scripts/research_cli.py discover examples/discovery.json
python examples/adaptive-demo.py
python scripts/research_cli.py editorial-audit --help
python scripts/research_cli.py build --help
```

For current primary-paper screening use `python -m scripts.research.literature_engine --recent "public research terms" --allow-network`. Live source verification, explicit provider authorization and independent scientific review remain required.

### Local research workbench

```sh
python scripts/research_cli.py workbench /path/to/runs dashboard.html
```

Open the generated HTML file in a browser. It is a responsive, read-only checkpoint overview, with no server, JavaScript, external fonts or network requests. It never executes research or sends data elsewhere. Keep the generated report private if it contains unpublished run names.

### Writing and revision

Use the [writing polish guide](references/writing-polish.md) for author voice, precision and cadence. For reviewer responses, use the [evidence-aware guide](references/rebuttal-polish.md) and `python -m scripts.writing.rebuttal_check ledger.json` to check declared coverage and evidence status.

## Evaluation

| Benchmark | Purpose |
| :--- | :--- |
| [Scientific Writing](evals/writing/README.md) | Fact-only writer inputs, private reference packages and independent grading |
| [Scientific Idea Reconstruction](evals/idea-reconstruction/README.md) | Problem-only predictions before reveal, structured comparisons and a 100-paper plan |
| [Numerical and source tasks](benchmark/README.md) | Reference checks and reproducible local exercises; [paper revision tasks](evals/paper_tasks/README.md) |

```sh
python scripts/research_cli.py idea-benchmark
python scripts/research_cli.py writing-benchmark --help
python -m scripts.evaluation.paper_tasks verify
```

Registered papers, synthetic tests and structural checks are not evidence of independent discovery or superiority. Report actual outputs, blinded grades, costs and unresolved limitations separately. Private holdout identities remain outside the repository.

## Architecture

A single CLI routes to six domain packages with a shared core.

```text
scripts/
  research_cli.py    Stable entry point
  research/          Literature, knowledge, ideas
  mathematics/       Proofs, inference, confirmation
  experiments/       Search and isolated execution
  writing/           Claims, reviews, revision
  publication/       Figures, tables, LaTeX, bundles
  evaluation/        Benchmarks and scoring
  core/              State, orchestration, budgets
```

Run modules from the repository root using `python -m scripts.<engine>.<module>`. Trusted adapter configurations can use the absolute path to `scripts/core/provider_http.py`. See the [tool index](references/tools.md) and [release notes](CHANGELOG.md) for commands and migrations.

## Scientific boundaries

The skill must not invent results or references, expose private research to providers without authorization, tune against confirmation data, or submit papers automatically. Evidence hashes, unit tests and compiler success do not establish scientific validity or venue compliance. Use the applicable official venue/year/track instructions and verify the final artifacts.

---

<div align="center">

[SKILL.md](SKILL.md) · [Tool index](references/tools.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md)

Version 1.2.0 · No redistribution license has been designated.

</div>
