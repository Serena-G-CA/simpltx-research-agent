# Iterative experiments

For a bounded series of experiments, keep a versioned working copy and a log of the question, change, fixed budget, observed result and decision. The goal is to distinguish competing explanations, not to make every metric improve.

Before running: choose the independent evaluation unit, metric, comparison, budget and stopping rule. Freeze a validation protocol and leave the final test set untouched until the confirmatory evaluation. Specify which change is being tested, why it might help, and what result would count against it.

Run a smoke test, then the smallest useful comparison at matched settings. Preserve all output, including crashes and regressions. Keep a change if its benefit is supported by the predetermined validation criteria and it does not violate other essential constraints. Revert or revise unsuccessful changes without deleting their evidence. Do not claim significance based on a best seed, a best checkpoint or repeated selection on the same test set.

For long work, use scripts/core/project.py and scripts/core/record_run.py as appropriate. An experiment record may be a small table: version, hypothesis, command, budget, metric, uncertainty, run status, decision and artifact locator. Stop when the authorized budget is reached, the scientific question has a decisive answer, or a blocker prevents progress. Do not start an unbounded loop or imply background execution.

The fixed-budget iteration idea is informed by https://github.com/karpathy/autoresearch; unlike single-metric model training, paper research needs multiple scientific validity checks and independent confirmatory evidence.
