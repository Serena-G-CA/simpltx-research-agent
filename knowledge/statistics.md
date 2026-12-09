# Statistical inference and risk control

## Decision rules
- Define estimand, independent sampling unit, target population and selection rule first. For paired methods, compute within-unit differences and infer across independent units. Overlapping windows are not independent replicates. For few clusters, report fragility; do not assume asymptotic cluster inference is reliable.
- Benjamini–Hochberg: order m p-values; find largest k with p_(k) <= k q/m; reject the first k. Standard FDR guarantee requires independence or suitable positive dependence and valid p-values. For arbitrary dependence consider Benjamini–Yekutieli or a suitable valid alternative. FDR is expected false discovery proportion, not probability of any false discovery. Holm controls familywise error under arbitrary dependence with valid p-values.
- Split conformal: with n exchangeable calibration scores and future score, use order statistic ceil((n+1)(1-alpha)), with infinity if rank exceeds n. Marginal coverage is not conditional coverage, and selection or distribution shift can invalidate the standard argument. Fix training/calibration separation and distinguish calibration from test.
- If choosing among many models after looking at evaluation data, use fresh confirmatory data or justified selective inference. A non-significant result is not evidence of equivalence; specify a margin and valid equivalence procedure.
- Distinguish estimates, confidence intervals, prediction intervals, and certificates. Report effect size and uncertainty; never infer from rounded aggregates alone.

## Adversarial checks
What is random? What is conditioned on? Is the analysis unit independent? Were thresholds, models, or stopping selected on the same data? Does a finite-sample claim survive ties and small n? Does the guarantee apply to the deployed distribution?

## Sources and scope
- Benjamini & Hochberg (1995), original FDR procedure: https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
- Angelopoulos & Bates, conformal introduction: https://arxiv.org/abs/2107.07511
- Angelopoulos, Barber & Bates, foundations: https://arxiv.org/abs/2411.11824
These are orientation notes, not substitutes for reading theorem assumptions and exact source versions.
