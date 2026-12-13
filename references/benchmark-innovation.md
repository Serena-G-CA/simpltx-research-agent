# Scientific benchmark discovery and design

Use when the research question is about an unmeasured capability, misleading metric, missing failure regime, or whether a new benchmark is warranted. A benchmark is not a compulsory contribution. Reuse or extend a strong existing protocol if it measures the construct adequately.

## Discovery: evidence before novelty

1. Search recent primary papers, official task specifications, datasets and evaluation code, plus foundational benchmarks. Record version, exact passages or code locators, evaluated population, measured construct, metrics, budgets, coverage and known failure modes. Countersearch for the proposed gap and alternative names; distinguish missing evidence from evidence of absence.
2. Propose competing hypotheses for why the existing measurements fail. State a falsifiable prediction (e.g., equal scores under the old protocol but different behavior on a controlled intervention). Prefer a matched minimal counterexample over a larger but redundant dataset. Compare reuse, extension and replacement on cost and scientific utility.
3. Formulate target construct, estimand, intended population, independent unit, inclusion/exclusion and sampling rules; define what the benchmark cannot measure. Explicitly separate synthetic stress cases from representative real tasks. Obtain lawful data and permissions; preserve provenance and annotator uncertainty.

## Design and challenge

- Make a task taxonomy and controlled difficulty/failure slices. Include negative controls, trivial heuristics, a strong existing method, a shortcut/gaming baseline and candidate methods when relevant. Lock information, model version, tool access, retries, compute/time budget and scoring rules; justify exceptions rather than silently match incomparable systems.
- Define a primary endpoint, metric direction, bounds, scoring implementation and expected behavior on counterexamples. Test metric gaming, ceilings/floors, invariance to irrelevant changes, disagreement with human/domain outcomes, ambiguity and sensitivity to scoring choices. Do not collapse distinct dimensions into an unvalidated weighted leaderboard.
- Freeze family-level splits (including source, entity, environment or template dependencies), deduplicate exact inputs, review semantic overlap and training contamination, and keep independent confirmation identities and labels private. Development and pilot can inform revision; never tune on confirmation. Predeclare uncertainty, multiplicity, missingness, failure handling and minimum meaningful effects.
- Use external reviewers or independent model calls only when authorized; record rubric, agreement and adjudication. Require real execution and inspect actual artifacts. Hash strings are declarations unless checked against source bytes; a local design hash is not a timestamp or proof of preregistration.

## Executable design check and pilot

Copy [benchmark-spec.json](../templates/benchmark-spec.json) and replace all synthetic content with a real study specification; the template is a smoke-test fixture, not evidence of a scientific gap.

```sh
python scripts/research_cli.py benchmark-design /path/to/spec.json
# Independently record the printed SHA-256 before pilot results are opened.
python scripts/research_cli.py benchmark-design /path/to/spec.json --observations /path/to/pilot.json --expected-sha256 <recorded-sha256>
```

Observations are a JSON array with exactly one row per pilot case/model: case, model, status (ok/failed), artifact_sha256, values (all metrics for ok; empty object plus reason for failed). Recompute values from original artifacts and verify hashes outside this tool. Aggregate repeated runs into a case-level endpoint only under the frozen scoring rule; keep all raw runs. The tool checks structure, explicit family and digest overlap, coverage and bounds. It emits descriptive success-only means, failure denominators, floor/ceiling counts and matched complete-pair differences by slice. Complete-pair results can be biased by failures. No inferential or scientific validity claim follows.

## Confirmation and release gate

Use [confirmation.md](confirmation.md) and [experiments.md](experiments.md) for one-shot independent confirmation, appropriate clustered/paired inference, and authorized execution. Do not release hidden cases to the design model. Require evidence for each of the following before claiming a validated benchmark: important gap, construct validity (including human/domain anchors where relevant), representative coverage, leakage review, fair baselines, discrimination without artificial difficulty, reliability/uncertainty, resistance to shortcut gaming, lawful reproducibility. A severe failure is a blocker, not a low score to average away.

Record the status separately: PROPOSED, DESIGN_CHECKED, EXPLORATORY_PILOT, independently CONFIRMED (only with audited evidence), or BLOCKED with reasons. Deliver a data/task card, provenance/license, split manifest without hidden answers, scoring harness and tests, raw outputs and failure logs, frozen protocol, baseline configurations, uncertainty and limitations. No automatically assigned novelty score or claim of superiority. Compare the new evaluation to existing ones and report negative results. A novel metric or benchmark can be the main contribution only when the evidence warrants it.

## Learning loop

For benchmark-paper reconstruction, use the existing idea benchmark development/holdout split. Freeze a problem-only proposed task, metric, shortcut control and validation protocol before revealing the paper. Compare with the published design and valid alternatives; record one transferable lesson and an independent fresh test. Do not copy published test items or expose private holdouts.

### Mechanism transfer from real benchmarks

Use the [sixteen-paper development track](../evals/benchmark-innovation/README.md) and its source-linked mechanism cards. For applicable gaps, explicitly check: executable acceptance plus preserved invariants; same-scenario metric tradeoffs and uncovered cells; interactive trajectories under matched interfaces; capability and metric sensitivity; source/time isolation and regime labels; expert label validity; paired benchmark revision and prompt stability; and dated task/scorer versions with comparable anchors. These are conditional design patterns, not universal requirements. Record the selected pattern, limits and independent falsifier. Never claim a source-aware exercise is blind or that a planned test ran.

### Reliability and falsification diagnostics

When applicable, add repeated-run consistency at fixed k (do not conflate all-success pass^k with at-least-one success), prespecified group/slice floors, label-preserving nuisance perturbations, and paired proxy/downstream rank checks. Use [benchmark_diagnostics.py](../scripts/evaluation/benchmark_diagnostics.py) for bounded descriptive checks; report sample counts, trial counts and exclusions, and conduct separate uncertainty analysis at the independent task or family level. Do not turn a synthetic diagnostic into an agent result. For science-specific evaluation, distinguish reproducible execution and evidence-backed rediscovery from novel discovery.
