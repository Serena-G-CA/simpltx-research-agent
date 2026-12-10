# C — CoRL 2025: Uncertainty-aware Latent Safety Filters for Avoiding Out-of-Distribution Failures

Official record: https://proceedings.mlr.press/v305/seo25a.html . Target inspected: https://arxiv.org/html/2505.00779v1 , §1, after initial draft commit db9679cebb678d12e2134096d9f304546354684e. Abstract and search metadata exposed; same-model comparison; the arXiv version is not verified identical to camera-ready.

- Opening: draft explains learned latent prediction and missing training coverage. Authors make the coverage issue concrete through an example in which dangerous configurations are largely absent from training. That example was absent from the fact packet.
- Gap: draft moves directly from unreliable prediction to uncertainty-aware filtering. The original decomposes the gap: anomaly detection provides warning but not a control strategy; conventional reachability offers proactive control but depends on accurate dynamics. This contrast is central and only partially supplied by the packet.
- Mechanism: both connect uncertainty, calibration and augmented reachability. Draft needs sharper differentiation between a proxy for risk, detection, and actual action intervention. No assumption-free safety claim follows.
- Evidence: both distinguish simulation and physical robot evaluation. The original describes backup actions and the empirical mechanism; task details and exact rates were not in the packet.

Rule: explain complementary failure modes and the interface that connects the two capabilities. Calibrate claims to the measured object, not to the intended physical outcome. Do not penalize missing facts. No independent scores; no original prose reproduced.
