# SIMPLTX Research Agent

Research software for developing, testing and revising papers in machine learning, statistics and related fields.

![Research workflow](docs/figures/architecture.svg)

## Architecture

The unified CLI remains `python scripts/research_cli.py <command>`. Six domain engines and a shared core replace the former flat script directory.

```text
scripts/
  research_cli.py    # stable command dispatcher
  research/          # literature, ideas, knowledge, scientific reasoning
  mathematics/       # proofs, statistical inference, confirmation
  experiments/       # search, candidate execution, supplements
  writing/           # editorial policy, reviews, claims and revision
  publication/       # figures, evidence tables, LaTeX, PDF and bundles
  evaluation/        # benchmarks, blind comparisons and scoring
  core/              # orchestration, state, integrity, budgets and provider
```

Run individual modules as `python -m scripts.<engine>.<module>` from the repository root, rather than running moved files directly. The provider bridge also supports its absolute file path in trusted adapter configurations. Update existing adapter paths to `scripts/core/provider_http.py`; do not reuse old import paths. No parallel legacy implementations or alias files are kept. The grouping is a package organization refactor, not a claim that all internal dependencies are acyclic.

## Getting started

Install this directory in an Agent Skills-compatible host, or ask a tool-enabled assistant to read [SKILL.md](SKILL.md). A repository link alone does not activate the skill.

```sh
git clone https://github.com/Serena-G-CA/simpltx-research-agent.git
cd simpltx-research-agent
python -m unittest discover -s tests -v
python -m scripts.evaluation.paper_tasks verify
```

Python 3.10 or later is sufficient for the local checks. External models and execution tools are optional.

For manuscript revision, supply the manuscript, source and experimental evidence. Specify the target venue and the permitted experiment budget.

## Idea to paper

The [full paper workflow](references/full-paper.md) defines fresh top-venue literature screening, primary-source citation verification, real experiments, PaperFig integration, best-value tables and official-template delivery. `python -m scripts.research.literature_engine --recent "public research terms" --allow-network` searches current and recent publication years. The publication asset helpers generate screened BibTeX, deterministic booktabs tables and evidence-grounded PaperFig bundles. The integrated publication entry point is `python -m scripts.publication.full_publication --help`; it assembles the verified references, multiple PaperFig figures, observed tables and official template in one build. Publication tables are generated directly from hash-checked CSV evidence, with source copies and provenance retained; inline numerical rows are rejected. Official source verification, venue templates and live tool execution remain required.

## Writing standards

The [section-level editorial guide](references/writing-style.md) covers titles, abstracts, introductions, related work, formulation, methods, proofs, experiments, captions, discussion, conclusions and appendices. The executable draft, review and revision stages load the same policy; resumed workflows reject a changed policy. It is a review standard, not a fixed paper template or proof of writing quality. Analysis, drafting and both review layers receive bounded, hash-checked excerpts of actual experiment artifacts, not just model summaries. The [editorial architecture protocol](references/editorial-architecture.md) adds evidence-first outlining, paper-type-specific argument design, compression, a frozen claim inventory and a blinded evaluation protocol. Run `python -m scripts.writing.editorial_audit --help` to audit literal claim/evidence lineage across revisions; it does not verify semantic entailment.

## Scientific Writing Benchmark

The [writing benchmark](evals/writing/README.md) registers real proceedings papers and separates fact-only writer packages from private reference packages. Use `python -m scripts.evaluation.writing_benchmark --help` for snapshot and two-grader scoring checks, and `paper_eval_runner.py` in writing mode for matched authorized calls. Metadata registration is not a completed blind comparison.

## Literature-first idea discovery

The [idea-discovery workflow](references/idea-discovery.md) starts from recent primary papers and frozen passages, proposes falsifiable breakthroughs and challenges candidates in a separate model call. Run `python scripts/research_cli.py ideas --help`. Live primary-source screening and targeted countersearch remain host/operator tasks; the engine checks evidence linkage, not novelty.

## Idea reconstruction

Use the [reconstruction protocol](references/idea-reconstruction.md) and `python scripts/research_cli.py reconstruct --help` to freeze problem-only predictions, reveal published solutions separately and retain structured comparisons. The [initial development notes](evals/idea-reconstruction/dev-notes.md) distinguish exploratory abstract comparisons from controlled holdout evaluation. The transferable reasoning policy is loaded by the idea engine.

## Scientific Idea Benchmark

The [100-paper benchmark plan and development catalog](evals/idea-reconstruction/README.md) track paper registration separately from actual comparisons. Run `python scripts/research_cli.py idea-benchmark` for progress; private holdout identities remain outside the repository.

## Local tools

See the [compact tool index](references/tools.md) for commands grouped by capability.

```sh
python scripts/research_cli.py proof examples/polynomial-proof.json
python scripts/research_cli.py workbench /path/to/runs dashboard.html
python scripts/research_cli.py paper-run --help
```

The paper runner collects actual provider outputs only after explicit authorization; independent grading is still required. The dashboard is a read-only local HTML report.

## Mathematical discovery

Run `python scripts/research_cli.py discover examples/discovery.json` to enumerate a rational coefficient family and produce exact proofs or counterexamples. Discovery is restricted to the supplied family and does not certify novelty.

## Adaptive studies

Run `python examples/adaptive-demo.py` for a deterministic synthetic example of validation selection and one-shot paired confirmation. `python scripts/research_cli.py adaptive --help` exposes the trusted evaluator interface. Quadratic nonnegativity supports automatic exact completion of squares. Neither feature establishes general scientific discovery.

## Algorithm revision

`python scripts/research_cli.py algorithm --help` exposes a bounded source-revision loop with independent evaluator scores and one-shot confirmation. See [execution contract](references/algorithm-loop.md). The evaluator must provide isolation; no real GPU or provider results are bundled.

## Hypothesis verification and submission packages

Use `python scripts/research_cli.py hypothesis --help` to propose polynomial conjectures with verified feedback. Use `python scripts/research_cli.py submission --help` to assemble an existing compiled paper into a hashed ZIP. The optional pypdf dependency supplies page counts. Neither command certifies venue compliance or scientific novelty.

## Components

| Component | Reference |
| --- | --- |
| Paper revision and evidence auditing | [Workflow](references/paper-workflow.md) |
| Literature retrieval and knowledge registry | [Research intelligence](references/research-intelligence.md) |
| Mathematical verification and counterexamples | [Scientific execution](references/execution.md) |
| Isolated experiments and checkpointing | [Execution kernel](references/execution-kernel.md) |
| Drafting, review and supplementary experiments | [Unified workflow](references/unified-research.md) |
| Paired experimental inference | [Statistical checks](references/paired-inference.md) |

## Frozen confirmation designs

Use `python scripts/research_cli.py confirmation --help` to freeze comparison families and independent units before evaluating outcomes. See [confirmation protocol](references/confirmation.md).

## Validation

The repository contains numerical reference tasks, source-level revision exercises, synthetic experiments and regression tests. See the [evaluation protocol](evals/real-paper-protocol.md) for blinded comparisons on private papers.

The tests do not establish superiority over other models, scientific novelty, or venue compliance. Live model and publication-toolchain validation require separately configured resources.

Keep unpublished research and credentials outside the repository. A redistribution license has not been designated.

## Version

1.1.0. See [release notes](CHANGELOG.md).
