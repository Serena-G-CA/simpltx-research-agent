# Local research tools

The CLI `python scripts/research_cli.py --help` lists primary commands. Use the current commands; retired interfaces and migration notes are listed in CHANGELOG.md. Read the task guide in SKILL.md before using advanced tools; do not equate tool output with scientific validation.

| Capability | Tool and important boundary |
| --- | --- |
| Revision continuity | scripts/writing/revision_check.py and scripts/writing/context_pack.py: verify issue closure and exact excerpts; save task state via scripts/core/project.py and scripts/core/record_run.py. |
| Evidence and numbers | scripts/writing/paper_audit.py, scripts/writing/editorial_audit.py, scripts/writing/claim_review.py: numerical mapping, frozen claims and literal evidence binding; review entailment independently. |
| LaTeX | scripts/publication/latex_check.py on the actual entry point; then compile and inspect rendered pages. Static checking is not compilation. |
| Knowledge | scripts/research/research_knowledge.py for orientation, focused method cards and theorem/benchmark registries, scripts/research/knowledge_graph.py for one-hop checks. Graph edges are not implications; confirm original theorem/protocol and applicability. |
| Literature | scripts/research/literature_store.py for private passage indexing and authorized versioned arXiv PDF acquisition; scripts/research/literature_pipeline.py for lawfully obtained local papers; scripts/research/hybrid_rag.py for explicitly installed local embeddings. |
| Mathematical verification | scripts/mathematics/formal_math.py for supported symbolic identities or authorized trusted Lean source; scripts/mathematics/proof_search.py for polynomial nonnegativity, quadratic SOS and exact counterexamples; scripts/mathematics/discovery.py for bounded coefficient families. Report tested family and unresolved cases; certification does not prove novelty. |
| Adaptive experiments | scripts/experiments/adaptive_study.py for bounded trusted evaluation and --portfolio batched hypothesis competition; scripts/mathematics/paired_inference.py for independent paired sign tests; scripts/mathematics/confirmation.py to freeze family, candidate and independent units before opening confirmation outcomes. Verify against an independently recorded fingerprint; report independent unit and test limits. |
| Model-driven research | scripts/core/research_orchestrator.py for frozen inputs, bounded calls and observed outputs; scripts/core/unified_research.py for authorized iteration; scripts/experiments/algorithm_loop.py for isolated evaluator-driven revision; scripts/mathematics/hypothesis_loop.py for polynomial conjecture revision. |
| Review | scripts/writing/arbitration.py for evidence-linked disagreement; preserve unresolved decisions. Follow adversarial.md for separate blind model calls with explicit permission; otherwise label a skeptical second pass single-model review. |
| Evaluation | scripts/evaluation/real_paper_eval.py, scripts/evaluation/paper_eval_runner.py, scripts/evaluation/writing_benchmark.py: frozen private packages and matched conditions. Record actual outputs, grades and reported costs via provider_http usage ledger options. |
| Scientific execution | scripts/mathematics/scientific_loop.py for finite rational counterexample search and validation-only decisions; scripts/research/research_memory.py for private evidence-fingerprinted cross-project memory. |
| Publication | scripts/publication/publication_bridge.py for PaperFig rendering and operator-provided venue templates; scripts/publication/full_publication.py for complete evidence-bound build; scripts/publication/submission_bundle.py for an already compiled, manually reviewed package. Never submit automatically. |

Live provider comparisons, Docker experiments and real publication toolchain validation require separately configured resources. Keep validation distinct from confirmation. Stop at the authorized budget, decisive result or documented blocker.
