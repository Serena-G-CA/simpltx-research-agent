# Scientific Idea Benchmark

Target: 100 research papers, 60 public development cases and 40 curator-controlled holdout cases. The catalog contains 35 public development papers (25 initial and 10 added in the second batch). Catalog registration does not mean a full paper was read, a masked problem prepared or a model evaluated.

| Domain | Development | Holdout |
| --- | ---: | ---: |
| Mathematical and statistical theory | 15 | 10 |
| Machine learning algorithms | 15 | 10 |
| Empirical findings and benchmarks | 12 | 8 |
| Agents and language models | 9 | 6 |
| Robotics and safe control | 9 | 6 |

Run `python scripts/research_cli.py idea-benchmark` for aggregate progress. Metadata links in catalog.json were checked against PMLR, JMLR or NeurIPS proceedings on 2026-12-09. Categories and family tags are curator choices; the initial selection is convenience-sampled, heavily ICML-focused and not representative. Broaden future batches to additional venues and methods rather than extrapolate from the first sample.

Statuses: metadata_verified (official record only), problem_prepared (masked packet checked), exploratory_comparison (solution-aware qualitative comparison), retrospective_analysis (illustrative comparator formulated after reading the reference, not a prediction), controlled_comparison (externally recorded prediction, matched conditions, independent review). Status is an operator attestation; retain the actual artifacts before promoting a row. Initial comparisons in dev-notes.md are exploratory. Three additional retrospective analyses appear in [mechanism-notes.json](mechanism-notes.json). They motivate policy changes but do not measure independent idea generation. No controlled comparison is reported.

The private holdout is intentionally not selected or stored here. An independent curator selects distinct paper families, screens near-duplicates manually, records exact source and cutoff, and retains the same case metadata schema with split=holdout in a private JSON array outside the repository. Run `python scripts/research_cli.py idea-benchmark --private-holdout /private/index.json` to check overlap and quotas locally. Only aggregate counts are emitted. Family tags cannot detect all semantic overlaps. Do not provide the private index, reference papers or answers to the model under test. Public-paper pretraining leakage remains possible. Freeze task packets, receipts, versions, budgets and grading before release; see the reconstruction protocol.

For each new development comparison, record the original proposed mechanism, the paper's actual contribution and scope, a concrete missed insight, alternative validity, the general policy change and a fresh test. Do not rewrite the prediction after reveal. Do not turn a reference mechanism into a universal rule. For controlled evaluation use matched information and model budgets, independent graders, and report failed cases as well as valid alternatives.
