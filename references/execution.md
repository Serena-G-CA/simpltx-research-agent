# Scientific execution and evaluation

## Matched paper evaluation

Use evals/real-paper-protocol.md for revision or evals/writing/README.md for reconstruction. The current runner reads bounded UTF-8 task files, freezes inputs, loads the actual Skill in the skill condition, and records blind outputs with SHA-256. Base and skill must use identical trusted provider argv; match output budgets, tools and exact model identity. A private configuration is:

```json
{"papers":["paper-a"],"mode":"revision","timeout":120,"commands":{"base":["/absolute/provider"],"skill":["/absolute/provider"],"alternative":["/absolute/alternative"]}}
```

Each paper package requires task.md. In writing mode only task.md and facts.md are allowed. Adapters read JSON system/user from stdin and return the response on stdout. Do not use an adapter that expects only a package path. Keep the private schedule and policy away from graders; redact condition-identifying text before grading while retaining raw outputs and hashes. No private transmission without explicit permission.

```sh
python scripts/research_cli.py paper-run config.json private-papers private-eval --allow-provider-calls
```

Use real_paper_eval score for revision or writing_benchmark score for reconstruction with independent grades. Keep failed cases in denominators. Live comparison remains unmeasured.

## Provider accounting

The OpenAI-compatible provider bridge accepts --usage-ledger, --input-usd-per-million and --output-usd-per-million with operator-supplied rates. Use a private absolute ledger path. Unknown usage is not zero; failed requests can still incur charges. Single writer; not an invoice reconciliation or hard dollar/token cap.

## Falsification and experiment decisions

```json
{"domains":{"x":["0","1/3","1"]},"assumptions":[{"coefficients":{"x":1},"op":">","rhs":0}],"claim":{"coefficients":{"x":1},"op":">=","rhs":"1/2"}}
```

Save as hypothesis.json and run python -m scripts.mathematics.scientific_loop hypothesis.json --max-points 10000. The exact witness x=1/3 falsifies the scoped claim. A finite grid without a witness is not a general proof. Set optional decision_policy to {"min_gain":0.01} in the unified workflow config; it uses observed validation outcomes, configured direction and trial limit, and is advisory only. Confirmation requires independent evidence.

## Private research memory

```sh
python -m scripts.research.research_memory /private/research.sqlite add project-a "risk bound under exchangeability" observed /private/evidence.txt
python -m scripts.research.research_memory /private/research.sqlite search "risk bound" --project project-a
```

Add another --project explicitly for cross-project retrieval. Stored status is operator asserted, stale files are flagged, and lexical retrieval is not entailment. Keep database and journals private.

## Figures and publication

Install draw-paper-figures separately from a reviewed pinned revision. For full manuscripts use full-paper.md and scripts.publication.full_publication; it verifies screened citation records, renders evidence-linked figures, builds tables from frozen CSV and assembles a trusted official template. Use isolated local TeX with shell escape disabled. The separate publication_bridge primitives remain for rendering and source assembly, not an alternative complete publication pipeline:

```sh
python -m scripts.publication.publication_bridge figure spec.json figure-output --paperfig /absolute/paperfig --allow-render
python -m scripts.publication.publication_bridge paper official-template body.tex paper-output --venue ICML
```

Template main.tex needs one % SIMPLTX_BODY marker. Inspect rendered pages and official venue/year requirements; build success is not scientific or visual certification.

## Candidate repair

Use unified-research.md and execution-kernel.md for digest-pinned local Docker, explicit permission and bounded stderr repair feedback. No host fallback. Offline fixtures do not establish live provider, Docker or TeX performance.
