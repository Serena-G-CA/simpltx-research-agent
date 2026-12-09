# SIMPLTX Research Agent

Research software for developing, testing and revising papers in machine learning, statistics and related fields.

![Research workflow](docs/figures/architecture.svg)

## Getting started

Install this directory in an Agent Skills-compatible host, or ask a tool-enabled assistant to read [SKILL.md](SKILL.md). A repository link alone does not activate the skill.

```sh
git clone https://github.com/Serena-G-CA/simpltx-research-agent.git
cd simpltx-research-agent
python -m unittest discover -s tests -v
python scripts/paper_tasks.py verify
```

Python 3.10 or later is sufficient for the local checks. External models and execution tools are optional.

For manuscript revision, supply the manuscript, source and experimental evidence. Specify the target venue and the permitted experiment budget.

## Components

| Component | Reference |
| --- | --- |
| Paper revision and evidence auditing | [Workflow](references/paper-workflow.md) |
| Literature retrieval and knowledge registry | [Research intelligence](references/research-intelligence.md) |
| Mathematical verification and counterexamples | [Scientific execution](references/scientific-v019.md) |
| Isolated experiments and checkpointing | [Execution kernel](references/execution-kernel.md) |
| Drafting, review and supplementary experiments | [Unified workflow](references/unified-research.md) |
| Evaluation, cost accounting and publication tools | [Execution guide](references/execution-v018.md) |
| Paired experimental inference | [Statistical checks](references/paired-inference.md) |

## Validation

The repository contains numerical reference tasks, source-level revision exercises, synthetic experiments and regression tests. See the [evaluation protocol](evals/real-paper-protocol.md) for blinded comparisons on private papers.

The tests do not establish superiority over other models, scientific novelty, or venue compliance. Live model and publication-toolchain validation require separately configured resources.

Keep unpublished research and credentials outside the repository. A redistribution license has not been designated.

## Version

1.0.0. See [release notes](CHANGELOG.md).
