# Release notes

## 1.2.0

Added a research-native prose-polishing workflow adapted from the focused writing methods in msimchowitz/writing-skills. The new guide separates argument repair, semantic precision, voice and cadence, global paragraph transitions, and evidence-preserving final checks. Added a dependency-free prose diagnostics command and regression tests. Diagnostics are review prompts only; they do not classify authorship, score quality or rewrite claims. No runtime dependencies added. Third-party attribution and applicable MIT notices are recorded separately.


## 1.1.0

Current research framework: literature-first idea discovery, exact rational proof/counterexample checks, bounded experiments with independent confirmation, checkpointed research, evidence-first writing and claim audit, real-paper benchmark protocols, and evidence-bound publication with PaperFig.

Current execution paths:

| Retired interface | Current interface |
| --- | --- |
| closed_loop.py | python -m scripts.core.unified_research (same config; new run directory) |
| evaluation_engine.py | python scripts/research_cli.py paper-run (commands mapping, task.md; see references/execution.md) |
| publication_pipeline.py | python -m scripts.publication.full_publication (reviewed assets JSON; see references/full-paper.md) |

The old path-based evaluation adapters require migration to system/user JSON. The old single-figure publication spec must be replaced by evidence-linked assets with screened references and actual CSV sources where applicable. Prior runs and Git history are not rewritten. No live provider superiority, real publication quality or venue compliance is certified. Redistribution license remains undesignated.

Quadratic certificates are now internal to proof_search; gap proposals use `python scripts/research_cli.py reason QUESTION --gaps`. The CLI uses one module dispatcher for all commands. Knowledge-graph retrieval ranks a single validated method catalog snapshot per query.

Source layout: six domain packages plus shared core. Stable CLI command names are retained; direct module imports and adapter paths migrate to the corresponding engine directory. See README. No old flat-module aliases are retained.

The shared budget module now owns both attempt reservations and reported provider usage; the editorial policy loader is part of the review engine. No duplicate modules remain for those responsibilities.

Consolidated literal evidence location into `core.audit locate`, orientation and registry retrieval into `research.research_knowledge` (`--orientation`, `--registry`), and artifact gate into `publication.paper_build`; supplement request selection now belongs to `experiments.supplements`. Old direct imports and commands migrate to these interfaces. Research CLI commands are unchanged.

Semantic embedding index operations now live in `research.hybrid_rag` (`--model` and `--index`); paired family reporting now uses `evaluation.compare_models --paired-report RESULTS`. BM25 precomputes document lengths once. Unified benchmark command remains unchanged.

Consolidated recent DBLP screening into `research.literature_engine --recent`. BM25 builds query-term postings only, preserving score formula and tie order. Validation search samples unique unseen one-coordinate neighbors instead of retrying up to 1000 random proposals. The seeded proposal sequence changes; local exhaustion is not a global optimum. No new runtime dependency.

Added optional `adaptive --portfolio` mode for bounded model-proposed hypothesis batches over operator-approved numeric candidates, matched validation, diagnostic feedback, early stopping and one independent confirmation request. Shared configuration and streaming evaluator fingerprint; old adaptive invocation remains valid.

Extended adaptive portfolio with preapproved research trees, declared-cost frontier planning, matched exploratory ablations, hash-matched scoped memory and optional unified research delivery. Existing flat portfolio remains supported. No new runtime module or dependency.

Shared observation integrity, command adapters, budget validation and reviewer evidence assembly; flat adaptive studies now reject mismatched validation baseline observations as portfolio studies already did. No CLI command removed.

Merged transcript verification into `writing.debate --verify DIRECTORY`; recording and verification share one role visibility contract. The former direct `writing.verify_debate` module is retired; transcript format and local-only verification remain supported.
