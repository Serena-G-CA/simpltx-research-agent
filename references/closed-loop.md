# Closed-loop research draft

Inspired by the fixed-budget retain/discard experiment pattern in [autoresearch](https://github.com/karpathy/autoresearch) and the staged experiment/writing/review workflow publicly described by [Modex](https://github.com/N-allpass/modex-mh-agent). This is an independent implementation, not a copy of their code.

Copy templates/closed-loop-config.json outside the repository and configure trusted commands. The validation evaluator receives JSON with parameters, inputs, split and seed; writes metrics.json containing split=validation and the configured numeric metric. Use a frozen validation protocol; never expose the held-out test set to the optimizer. The second experimental command in the paper workflow receives the frozen package including the validation ledger; configure it to perform the intended confirmatory experiment without tuning on test data.

```sh
python scripts/closed_loop.py private-config.json /private/inputs /private/run --allow-execution --compile-pdf
```

The search uses bounded seeded parameter mutation, fixed evaluator fingerprint, fresh trial folders and KEEP/DISCARD/CRASH records. It is not unrestricted model-generated code execution. The review loop invokes two or three configured reviewer models separately, then an author revision, with at most four review rounds; distinct model labels do not prove independence. Review reports cannot authorize new experiments automatically. The deterministic paper builder escapes model text rather than executing model-generated TeX, produces SVG and CSV from observed validation metrics, and optionally compiles a generic article with pgfplots using local pdflatex and shell escape disabled. Non-ASCII text is replaced by question marks in this basic renderer; use a trusted Unicode-aware template for multilingual papers. The SVG is independent of the embedded pgfplots chart. Neither venue compliance nor rendering quality is certified. No automatic submission. The top-level wrapper is not resumable; underlying draft runner supports resume. Do not run untrusted commands; local execution is not sandboxed. External calls may disclose selected private research data and incur charges. Keep outputs outside public repositories.

The offline tests use simulated evaluators and reviewers. Live model execution and a real PDF build have not been established by those tests.
