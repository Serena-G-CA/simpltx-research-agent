# Experimental design and execution

For a proposed new evaluation protocol, first use [benchmark-innovation.md](benchmark-innovation.md) to justify the measurement gap and distinguish design, pilot and independent confirmation.

## Before running
Specify hypothesis, estimand, unit of analysis, datasets and versions, splits, seeds, metric direction, uncertainty method, minimum effect of interest, baselines, compute budget and stopping/selection rule. Separate exploratory from confirmatory results. Use time-respecting splits and fit preprocessing only on training data when applicable. Never tune on held-out tests.

Choose matched budgets and fair baselines, including simple and strong controls. Define ablations that isolate the mechanism. For correlated runs use appropriate clustered, paired or block inference; do not count repeated rows as independent replicates. Correct multiplicity or disclose exploratory status.

## Run
Record exact command, code commit or hash, dataset source/hash, dependencies, hardware, configuration, seeds, start/end, exit code, stdout/stderr and output hashes. Run a smoke test first, then scale. Never silently discard failed runs, cherry-pick seeds or synthesize missing observations. Separate measured, simulated, replayed and projected costs. Do not launch paid or sensitive jobs without authorization.

## Analyze
Check integrity and missingness before computing results. Recompute tables from raw data, report denominators, effect sizes, uncertainty, negative results, and practical significance. Show per-dataset/seed results as appropriate and test sensitivity to plausible alternatives. Use held-out evaluation for generalization claims. Distinguish statistical significance from effect size and absence of evidence from equivalence.

## Deliver
Runnable command, config, environment, raw logs, machine-readable results, figures, manifest and limitations. If execution is unavailable, mark NOT_RUN, provide scripts and describe exactly what evidence remains absent. A synthetic smoke test never substitutes for real data.
