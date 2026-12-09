# Scientific reasoning and publication (0.19)

## Falsification

```json
{"domains":{"x":["0","1/3","1"]},"assumptions":[{"coefficients":{"x":1},"op":">","rhs":0}],"claim":{"coefficients":{"x":1},"op":">=","rhs":"1/2"}}
```

Save as hypothesis.json and run:
```sh
python -m scripts.scientific_loop hypothesis.json --max-points 10000
```

The exact witness x=1/3 falsifies this scoped claim. A finite grid without a witness is not a general proof. Theory-stage context now includes method-specific reasoning obligations. Hypotheses still require author review.

## Experiment decisions

Set optional decision_policy to {"min_gain":0.01} in unified workflow config. The decision uses only observed validation outcomes, configured direction and trial limit; it is an advisory downstream artifact, not automatic execution or permission to change a protocol. Confirmation must use independent evidence.

## Private research memory

```sh
python -m scripts.research_memory /private/research.sqlite add project-a "risk bound under exchangeability" observed /private/evidence.txt
python -m scripts.research_memory /private/research.sqlite search "risk bound" --project project-a
```

Explicitly add another --project to retrieve across projects. Files are fingerprinted and stale records flagged. Stored status is operator asserted, not proof. Keep the database and its journals outside the public repository; lexical retrieval is not semantic entailment.

## Publication pipeline

```sh
python -m scripts.publication_pipeline official-template body.tex spec.json output --venue ICML --paperfig /absolute/paperfig --allow-trusted-build
```

Requires reviewed official template with a SIMPLTX_BODY marker, trusted body source, reviewed figure spec, PaperFig and pdflatex. Body must explicitly include simpltx-figure.pdf if desired. The pipeline renders, assembles, compiles twice with shell escape disabled and records hashes. Local TeX is not a security sandbox; run on an isolated disposable environment. No visual or venue certification. No automatic bibliography build.

## Real evaluation

Use execution-v018.md and evals/real-paper-protocol.md to run the three configured conditions on consented private papers. Model adapters, credentials and independent grades must be supplied by the operator. Regression tests include mocked external tools; no live provider result or superiority claim is made.
