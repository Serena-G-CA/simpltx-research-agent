# SIMPLTX Research Agent

A research skill for developing and revising papers in machine learning, statistics and related fields.

![A paper revision links claims to evidence, tests objections, and updates the source.](docs/figures/architecture.svg)

## Getting started

Install the repository directory in an Agent Skills-compatible host, or ask a tool-enabled assistant to read [SKILL.md](SKILL.md) and the relevant references. A link alone does not activate a skill.

For a paper revision, provide the current manuscript, source and experiment outputs:

> Use SIMPLTX to revise this paper for ICML. Find the weakest central claim, investigate it, carry out feasible repairs and return the revised source and remaining issues.

The core workflow requires no additional model API. External model calls are optional.

## Automated paper workflow

The [unified workflow](references/unified-research.md) connects validation, optional Docker candidate execution, drafting, review, preauthorized supplementary experiments, renewed review, paper build and artifact checks with checkpointed resume. Start with the private closed-loop configuration. Offline fixtures are not live-model scientific validation.

The [paper agent](references/paper-agent.md) provides a bounded, resumable ten-stage workflow from research question to revised Markdown draft, with explicitly configured model and experiment commands. It does not certify scientific validity or submission readiness.

For bounded validation search, separate-model review and deterministic LaTeX report generation, see the [closed-loop workflow](references/closed-loop.md).

The [execution kernel](references/execution-kernel.md) adds isolated candidate runs, checkpointed stages and a real synthetic numerical demonstration.

## Working on a paper

Use [paper-workflow.md](references/paper-workflow.md) for substantial revisions, [research-reasoning.md](references/research-reasoning.md) for theory and experimental reasoning, and [writing-style.md](references/writing-style.md) for prose. For long manuscripts or repeated revisions, [revision-memory.md](references/revision-memory.md) explains how to preserve source locations, file hashes and unresolved findings between sessions.

Python 3.10+ is sufficient for the local checks (standard library only).

```sh
git clone https://github.com/Serena-G-CA/simpltx-research-agent.git
cd simpltx-research-agent
python -m unittest discover -s tests -v
python scripts/paper_tasks.py verify
```

| Tool | Use |
| --- | --- |
| [context_pack.py](scripts/context_pack.py) | Collect selected line ranges from a private manuscript and its evidence |
| [revision_check.py](scripts/revision_check.py) | Check issue continuity and resolution evidence across revisions |
| [latex_check.py](scripts/latex_check.py) | Inspect literal LaTeX references and dependencies |
| [paper_audit.py](scripts/paper_audit.py) | Reconcile mapped manuscript values with CSV evidence |
| [project.py](scripts/project.py), [record_run.py](scripts/record_run.py) | Maintain task state and record observed command runs |
| [Research knowledge](knowledge/README.md) | Retrieve source-linked methods and methodological relationships by research question |
| [Research intelligence stack](references/research-intelligence.md) | Literature discovery, hybrid retrieval, theorem and benchmark registries, gap candidates and source checks |
| [Literature pipeline](scripts/literature_pipeline.py) | Optional metadata discovery, local PDF/text extraction and source-linked passage indexing |
| [Paper evaluation](scripts/real_paper_eval.py) | Freeze private paper packages, plan blinded comparisons and aggregate grades |
| [Persistent literature store](scripts/literature_store.py) | Local SQLite passage index and opt-in versioned arXiv PDF acquisition |
| [Semantic index](scripts/semantic_index.py) | Local model embeddings, fingerprinted reusable method index |
| [Claim review](scripts/claim_review.py) | Candidate scientific claims and frozen-source evidence bindings |
| [Formal math](scripts/formal_math.py) | Optional SymPy identities and trusted Lean compiler invocation |
| [Other checks](scripts/) | Exact arithmetic, knowledge retrieval, optional model review |

## Execution and evaluation engine (0.18.0)

Use `python -m scripts.evaluation_engine` for explicitly authorized private three-condition execution, `python -m scripts.publication_bridge` for PaperFig rendering and operator-supplied venue templates, and provider_http usage ledger options for reported token accounting. These are separate executable components; live model/Docker experiments and venue compliance are not established.

See [execution guide](references/execution-v018.md).

## Scientific execution (0.19.0)

Version 0.19.0 adds exact finite rational counterexample search, validation-only decision recommendations, private evidence-fingerprinted cross-project memory, and a PaperFig-to-TeX build pipeline. See [scientific execution guide](references/scientific-v019.md). Live provider comparisons and real publication toolchain validation remain outstanding.

## Evaluation

The repository includes [numerical reference tasks](benchmark/), [file-level revision exercises](evals/paper_tasks/) and a [protocol for comparing paper revisions](evals/real-paper-protocol.md). The existing tests check code and public fixtures; no cross-model paper-quality result has been established.

Keep research artifacts and credentials outside this public repository. The skill does not replace scientific judgment, formal proof, or a TeX build. See [CHANGELOG.md](CHANGELOG.md) for changes. A redistribution license has not been designated.

## Related projects

The instruction structure follows the progressive-loading approach of [Anthropic's Agent Skills](https://github.com/anthropics/skills). The fixed-budget experiment loop draws on [autoresearch](https://github.com/karpathy/autoresearch). These projects are references, not dependencies or endorsements.
