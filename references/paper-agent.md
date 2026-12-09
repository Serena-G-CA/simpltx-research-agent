# Paper agent: bounded end-to-end draft workflow

Run from a private working directory. Install or configure a trusted model bridge and a trusted experiment script. Copy templates/agent-config.json outside the repository and edit the exact model ID, absolute command paths, research question, experiment output names, timeout and call budget. The configured model bridge receives JSON on stdin with system and user fields and returns text on stdout. The experiment command receives JSON on stdin containing absolute inputs, protocol and output paths; it must create the named artifacts in its fresh working directory. It is not sandboxed. Never execute commands proposed by a model without separate review.

```sh
python scripts/research_orchestrator.py private-config.json /private/inputs /private/run --allow-model --allow-experiment
```

Add --allow-network only to search public terms explicitly set in public_search_query. Add --resume to continue a blocked or failed run with unchanged configuration and frozen inputs. Model calls may transmit selected private text to the configured provider. The input directory must not contain secrets. The runner uses bounded text previews, not complete reading of every paper or binary dataset. Experiment outputs are checked for existence, size and hashes, not scientific validity.

Ten stages: question, literature, method, theory, protocol, experiment, analysis, draft, review, revision. A successful run produces a Markdown draft and preserved attempts; it is not a submission-ready paper. Review is the same configured model, not independent blind review. There is no automated LaTeX build, figure rendering, adaptive experiment code generation or submission. The current runner is single-writer. Do not run concurrent resumes. The operator controls the experimental command, data, budget and release decision.

Additional modules: retrieval_benchmark.py measures recall, truncated MRR and nDCG on 12 authored development cases; citation_graph.py accepts local OpenAlex work objects with referenced_works; reasoning_engine.py generates explicit unresolved obligations. formal/Seeds.lean contains three elementary proof seeds, not formalizations of the 100-card catalog. Run the trusted Lean compiler explicitly; inspect axiom reports. No live model comparison or verified novelty claim is made.

For a separate, optional bounded validation-search, multi-model review and LaTeX report wrapper see references/closed-loop.md. Its top-level execution is not resumable.
