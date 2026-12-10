# A — ICML 2025, Multivariate Conformal Selection

Source: Bai et al., [official proceedings](https://proceedings.mlr.press/v267/bai25d.html); [arXiv v1, §1, §2](https://arxiv.org/html/2505.00917v1). Target: introduction, not abstract. Full introduction inspected after the initial draft was committed at f079474df87bb933b07593128d548cb695b15c96. Abstract already exposed in search; same-model reconstruction is not blind. No original prose copied.

| Function | Initial draft | Published introduction (functional summary) | Diagnosis |
|---|---|---|---|
| Motivation | Generic joint acceptance and cost of false selections | Grounds the decision in application settings and explicitly notes the unavailable test responses and reliance on predictions | The packet omitted the latter information; curator gap, not a writer omission. The generic opening still has weaker stakes. |
| Technical gap | Scalar formulation versus vector criterion | Identifies the threshold form y > c and the need to address joint criteria; links conformal inference to multiple testing | Exact threshold and testing lineage were missing in packet. Ask curator for decision rule and nearest method's formal restriction. |
| Mechanism | Regional monotonicity, scores, p-values and FDR | Explains generalization of the monotonicity property; distinguishes regimes for distance-based and learned scoring | Regime distinction not supplied; don't hallucinate it. Draft lists variants rather than explaining design purpose. |
| Evidence and scope | Reported higher power and FDR; first paragraph says limiting the proportion | Formal finite-sample claim separate from experiments; §2 defines FDR as expectation of realized false-discovery proportion | Actual precision problem: distinguish expectation from sample realization. Empirical corroboration is not proof. |

Transfer rule: decision/observability -> concrete restriction -> property that removes restriction -> variant rationale -> separate formal and empirical evidence. Not a mandatory rhetorical sequence. The original has a longer citation-supported introduction than the artificial 170–230-word task, so no length ranking. A revised draft uses only the same facts; no added application details or invented theorem assumptions. No independent score.
