# Local research tools

The CLI `python scripts/research_cli.py --help` lists primary commands. Existing module and script entry points remain supported. Read the task guide in SKILL.md before using advanced tools; do not equate tool output with scientific validation.

| Capability | Tool and important boundary |
| --- | --- |
| Revision continuity | scripts/revision_check.py and scripts/context_pack.py: verify issue closure and exact excerpts; save task state via scripts/project.py and scripts/record_run.py. |
| Evidence and numbers | scripts/paper_audit.py, scripts/editorial_audit.py, scripts/claim_review.py: numerical mapping, frozen claims and literal evidence binding; review entailment independently. |
| LaTeX | scripts/latex_check.py on the actual entry point; then compile and inspect rendered pages. Static checking is not compilation. |
| Knowledge | scripts/knowledge.py for orientation, scripts/research_knowledge.py for focused method cards, scripts/knowledge_graph.py for one-hop checks. Graph edges are not implications; confirm original theorem/protocol and applicability. |
| Literature | scripts/literature_store.py for private passage indexing and authorized versioned arXiv PDF acquisition; scripts/literature_pipeline.py for lawfully obtained local papers; scripts/semantic_index.py for explicitly installed local embeddings. |
| Mathematical verification | scripts/formal_math.py for supported symbolic identities or authorized trusted Lean source; scripts/proof_search.py for polynomial nonnegativity, quadratic SOS and exact counterexamples; scripts/discovery.py for bounded coefficient families. Report tested family and unresolved cases; certification does not prove novelty. |
| Adaptive experiments | scripts/adaptive_study.py for bounded trusted evaluation; scripts/paired_inference.py for independent paired sign tests; scripts/confirmation.py to freeze family, candidate and independent units before opening confirmation outcomes. Verify against an independently recorded fingerprint; report independent unit and test limits. |
| Model-driven research | scripts/research_orchestrator.py for frozen inputs, bounded calls and observed outputs; scripts/closed_loop.py and scripts/unified_research.py for authorized iteration; scripts/algorithm_loop.py for isolated evaluator-driven revision; scripts/hypothesis_loop.py for polynomial conjecture revision. |
| Review | scripts/arbitration.py for evidence-linked disagreement; preserve unresolved decisions. Follow adversarial.md for separate blind model calls with explicit permission; otherwise label a skeptical second pass single-model review. |
| Evaluation | scripts/real_paper_eval.py, scripts/paper_eval_runner.py, scripts/writing_benchmark.py, scripts/evaluation_engine.py: frozen private packages and matched conditions. Record actual outputs, grades and reported costs via provider_http usage ledger options. |
| Scientific execution | scripts/scientific_loop.py for finite rational counterexample search and validation-only decisions; scripts/research_memory.py for private evidence-fingerprinted cross-project memory. |
| Publication | scripts/publication_bridge.py for PaperFig rendering and operator-provided venue templates; scripts/full_publication.py for complete evidence-bound build; scripts/submission_bundle.py for an already compiled, manually reviewed package. Never submit automatically. |

Live provider comparisons, Docker experiments and real publication toolchain validation require separately configured resources. Keep validation distinct from confirmation. Stop at the authorized budget, decisive result or documented blocker.
