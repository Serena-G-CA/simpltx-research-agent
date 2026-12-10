# Initial development comparisons — 2026-12-09

Exploratory, not blind: titles and search snippets were visible before the initial predictions. Complete public abstracts were opened after the predictions were stated in the conversation. No controlled separate model invocation or independent reviewer; do not include these in holdout scores. These are comparisons of proposed solutions against published contributions, not evidence about authors' private reasoning.

## Case A — Multivariate Conformal Selection (ICML 2025)
Primary record: https://proceedings.mlr.press/v267/bai25d.html (abstract).

Initial prediction: turn several quality criteria into a joint risk constraint, construct a nonconformity score and use multiple testing to control erroneous selections.
Published contribution: multivariate conformal selection with regional monotonicity, multivariate scores and conformal p-values for finite-sample FDR control; distance-based and differentiably learned scoring variants.
Comparison: broad direction matched. The prediction did not identify the structural score condition or explain how it ensures valid p-values; no mechanism or proof sufficient for the reported guarantee. A joint-risk constraint is not automatically FDR control.
Transfer: derive the invariant needed for the guarantee before choosing the score; ask whether a weaker sufficient condition enlarges the feasible design space. Start with a minimal construction, then explore learnable variants. Next test: a new masked theory paper requiring a structural condition; score proof obligations rather than keyword overlap.

## Case B — Rethinking Multimodal Time-Series Forecasting Evaluation (ICML 2026)
Primary record: https://proceedings.mlr.press/v306/liu26go.html (abstract).

Initial prediction: paired comparison of original, absent, incorrect and irrelevant text to estimate whether textual context independently improves forecasting.
Published contribution: TimesX, a real-world context-enriched benchmark with an automated pipeline addressing small/synthetic data, limited context types and leakage. Reported zero-shot evaluation shows that methods successful on previous benchmarks may fail, while simple context-aware ensembles can be competitive.
Comparison: the predicted intervention is a plausible diagnostic but does not solve benchmark representativeness, coverage or leakage. Its validity as an alternative has not been tested. The actual contribution redesigns the measurement environment and tests simple baselines there.
Transfer: before optimizing a model, ask whether its evidence can answer the research question; audit generalization, information availability, data provenance and temporal leakage. Next test: a fresh masked benchmark paper whose core contribution changes the measurement protocol, with independent checks for alternative solutions.

## Case C — Provably Label-Efficient Conformal Prediction (ICML 2026)
Primary record: https://proceedings.mlr.press/v306/ilyas26a.html (abstract, inspected 2026-12-09). The title and initial search snippet were visible; the following prediction was stated in the conversation before opening the full abstract, not in an isolated model call.

Initial prediction: estimate the score distribution from unlabeled examples, audit proxy-score errors using scarce labels, correct calibration conservatively and allocate labels to reduce uncertainty without invalidating coverage. Test set size and coverage at matched label budgets.
Published contribution: sequentially query labels and choose calibration size with an online stopping rule balancing initial labeling expense and expected prediction-set size while retaining conformal validity. Under regularity conditions the expected total cost matches the best fixed calibration size chosen retrospectively; the abstract reports a 40.6% cost reduction with a reported uncertainty of 2.3% against conventional calibration-size choices.
Comparison: shared concern about labeling cost and validity, but the initial proposal fixes the budget for its main comparison and relies on proxy estimation and selective label allocation. It misses the joint optimization of upfront and downstream cost and the calibration-size stopping decision. Its coverage and efficiency have not been proven, and the abstract alone does not establish full theorem assumptions.
Transfer: consider whether a resource parameter should become an optimized sequential decision. Formulate total lifecycle cost, an oracle comparator and the validity conditions under adaptation. Test on a fresh sequential allocation problem without prescribing a stopping-rule answer.

## Policy update
The shared idea reasoning policy now includes invariant-first derivation, multiple levels of intervention, measurement redesign, minimal mechanisms and decision-variable/resource re-formulation. This is a development hypothesis; it is not evidence of a measured improvement. The next independent evaluation must use unseen paper families and matched budgets.
