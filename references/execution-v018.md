# Execution and evaluation engine

## Private paired evaluation

Create a private directory with one subdirectory per paper. Configure exact model identifiers and trusted absolute command paths:

```json
{"papers":["paper-a"],"task":"Diagnose and revise the central claim","timeout":600,
 "conditions":{"base":{"model":"YOUR_GPT_ID","argv":["/absolute/base-adapter"]},
 "skill":{"model":"YOUR_GPT_ID","argv":["/absolute/skill-adapter"]},
 "alternative":{"model":"YOUR_CLAUDE_ID","argv":["/absolute/alternative-adapter"]}}}
```

Adapters read JSON from stdin (package path, manifest and task) and return the actual revision on stdout. Configure equal resources and prevent adapter access to other results. The runner does not itself load skills or call vendors. Keep private output away from graders; redact identifying text before grading. Use real_paper_eval score with the private schedule and independent grades; retain failed cases. See real-paper-protocol in evals.

```sh
python -m scripts.evaluation_engine private-config.json private-papers private-eval --allow-provider-calls
```

## Provider accounting

The existing OpenAI-compatible bridge accepts --usage-ledger with an absolute private path, plus --input-usd-per-million and --output-usd-per-million. Rates are operator supplied. Unknown usage is not zero. Successful response usage is recorded; transport failures may still incur charges. Single writer only. No hard dollar/token cap or invoice reconciliation.

## Figures and venue source

Install draw-paper-figures separately from a reviewed revision. Supply an author-reviewed JSON specification and the absolute path of its paperfig executable.

```sh
python -m scripts.publication_bridge figure spec.json figure-output --paperfig /absolute/paperfig --allow-render
python -m scripts.publication_bridge paper official-template body.tex paper-output --venue ICML
```

The template directory must include main.tex with one % SIMPLTX_BODY marker inside the document. The operator supplies the appropriate official version and trusted TeX body. Inspect all dependencies and compile with shell escape disabled in isolation; assembly does not establish submission compliance. Figure bundle integrity is checked, not scientific semantics or print quality.

## Candidate repair

The existing isolated candidate loop now classifies errors and feeds a bounded stderr excerpt to repair calls as untrusted data. Use a disposable Docker host, digest-pinned local image, and explicit permission. See unified-research.md and execution-kernel.md.

## Validation status

Regression fixtures are not live provider or Docker experiments. Do not claim model superiority until actual independent grading is complete.
