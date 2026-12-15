# Benchmark innovation learning track

Sixteen public development papers, reviewed against primary abstracts or author-maintained methodology pages. These are solution-aware mechanism analyses, not blinded reconstructions, full-text audits, or measured skill gains. See [mechanism-notes.json](mechanism-notes.json) for source locators, limitations, transferable policies, proposed new tasks and falsifiers.

## How to use the track

Select by measurement gap, not fame. Read the source and code before applying a mechanism to a real study. Compare reuse, extension and replacement; prefer the simplest decisive test. For each design, document applicable mechanism, reason, non-applicable alternatives and a falsifier. A new test is a proposal until run with recorded artifacts.

For future controlled reconstruction, reuse the [idea reconstruction protocol](../../references/idea-reconstruction.md). An independent curator prepares problem-only packets and privately freezes disjoint benchmark families; do not expose these source-aware cards or paper names for held-out tasks. Match model, information, tools and token budget across base/skill; freeze outputs and independent grading before reveal. Grade gap validity, measurement validity, feasible execution, leakage resistance and alternative explanations separately. Accept scientifically sound alternatives; do not reward lexical resemblance. Keep negative and inconclusive cases.

This track is a specialization of the existing 100-paper idea benchmark, not sixteen extra controlled results or a new claim that holdout quotas are satisfied. Check family overlap with the existing private index; keep private identities out of this repository. Do not promote source_reviewed to controlled_comparison. All card-specific fresh tests remain NOT_RUN; the separate synthetic diagnostic fixtures below exercise selected mechanisms, not real agents.

## Development progression

- SWE-bench / AgentBench: real acceptance criteria, regression protection and closed-loop behavior.
- HELM / BIG-bench: coverage, matched multidimensional evaluation and sensitivity to measurement.
- GIFT-Eval / LiveBench: source/time isolation, versioning and comparable regimes.
- GPQA / MMLU-Pro: label validity, difficulty, shortcut resistance and prompt stability.

Next controlled round requires independently prepared packets and actual matched model calls with authorization. No external calls or hidden cases are bundled.

### Second batch: reliability and scientific verification

FIRE-Bench and ScienceAgentBench target evidence-grounded scientific rediscovery and executable tasks; tau-bench and tau2-bench add repeated reliability and shared-state coordination; HELMET and NoLiMa challenge weak proxies and shortcuts; WILDS and CheckList add distribution and behavioral diagnostics. All sixteen cards remain public, solution-aware development examples. Target: 20 public development papers and 10 private curator-selected cases, within the parent benchmark plan; no claim of completed independent evaluation.

### Executable synthetic diagnostics

Run `python -m scripts.evaluation.benchmark_diagnostics` for deterministic, explicitly synthetic fixtures exercising four mechanisms: repeated-run consistency, worst-group masking, nuisance invariance and proxy rank reversal. The implementation checks matched input and reports descriptive quantities only. These are demonstrations of the diagnostic logic, not the fresh card tasks or evidence of agent improvement. Run the regression suite to verify expected behavior.
