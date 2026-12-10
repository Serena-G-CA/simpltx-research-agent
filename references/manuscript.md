# Manuscript and revision

Inspect the actual latest source/PDF and target venue rules. Verify deadline, page budget, anonymization and references against official sources when available. Preserve source and version changes.

- Build a claim-to-evidence map for abstract, introduction, methods, theory, results and conclusion. Every number needs a source, denominator and compatible definition.
- State problem, gap, key insight, contribution and scope. Avoid selling a small engineering improvement as a theorem or a descriptive association as causation. Separate method from evaluation and limitations.
- Keep notation, citations, algorithms, figures, labels and units consistent. Figures should encode mechanism or evidence rather than decorative boxes; use accessible colors, readable final-size type and vector graphics when possible.
- Align claims and experiments: each major claim requires decisive evidence, matched baselines, uncertainty and relevant controls. Explain counterintuitive/negative results.
- Rebuild if tools permit; run the [LaTeX quality gate](full-paper.md#latex-quality-gate), inspect rendered pages and record compile/test status honestly.
- Deliver versioned source and PDF when requested and feasible, concise change log, unresolved evidence, and exact reproduction instructions. Never invent an artifact link.

For full revisions follow references/paper-workflow.md and the section-by-section editorial and regression standards in references/writing-style.md. Revise argument and evidence before wording; calibrate against real papers without copying their language. For explicit numerical mappings to keyed CSV evidence use scripts/writing/paper_audit.py; passing checks do not establish coverage of unmapped claims.
