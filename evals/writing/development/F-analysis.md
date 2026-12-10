# Case F — Towards Generalizable Safety in Crowd Navigation via Conformal Uncertainty Handling (CoRL 2025)

Primary source: [PMLR](https://proceedings.mlr.press/v305/yao25a.html), published abstract. [arXiv v1](https://arxiv.org/html/2508.05634v1), §3.2, Table 1, §4.4, §4.6 and §6 for supporting context. The final proceedings PDF could not be fetched; table checks use the preprint, so version identity is unverified. Target was exposed before both drafts; this is same-model public transfer, not a holdout.

## Fact packet

Task: write an abstract of roughly 100–150 words. Same facts for both drafts:
- Crowd-navigation policies trained by reinforcement learning degrade when pedestrian dynamics shift.
- Online conformal uncertainty estimation informs observations and constrained RL, whose costs use uncertainty regions.
- Preprint Table 1: GST variant success 96.93%, collision 2.93%; SafeCrowdNav success 89.09%, collision 10.91%. Differences: 7.84 percentage points success; relative success increase about 8.80%. Collision comparison is to the same baseline.
- Three OOD regimes: altered velocity, behavior policy and grouping. Tests report improvements but do not eliminate distribution-shift degradation.
- Physical robot trials in sparse and dense crowds; no universal collision-free guarantee. Perception and arbitrary obstacle geometry remain limitations.

## Before

Crowd navigation based on reinforcement learning can degrade when human behavior differs from its training distribution. We propose a framework that integrates adaptive conformal inference with constrained reinforcement learning. By accounting for uncertainty in pedestrian predictions, the approach improves navigation robustness and safety. In the in-distribution experiments, the method achieves a success rate of 96.93%, compared with 89.09% for an existing baseline, while substantially reducing collisions. Experiments across three distribution shifts show improved robustness, and tests on a physical robot demonstrate its practical applicability. These results suggest that uncertainty-aware learning can improve crowd navigation under changing pedestrian dynamics.

## After (transfer of Case E rule, no new rule fitted)

Crowd-navigation policies that rely on predicted pedestrian motion can degrade as pedestrian dynamics change. We augment policy observations with adaptive conformal uncertainty estimates and use uncertainty-region costs in constrained reinforcement learning. In the reported in-distribution simulation, the GST-based variant increases success from 89.09% to 96.93% and reduces collisions from 10.91% to 2.93% relative to SafeCrowdNav. Experiments varying pedestrian speed, behavior policy and grouping show improved robustness, although distribution-shift degradation persists. Trials with a physical robot demonstrate navigation in the tested sparse and dense crowds. The results support uncertainty-aware decision-making under these evaluated conditions, not a universal safety guarantee.

## Comparison with published abstract

The original moves from the shift failure to uncertainty estimation and constrained decisions, then quantitative in-distribution evidence, three shift types, and hardware. Its success-rate improvement is relative, not a percentage-point change, as the preprint table confirms. Pairing absolute rates with one named baseline is less ambiguous than presenting separate fold improvements possibly based on different comparisons. The new draft identifies the specific policy variant and regime and names the shift types; it sacrifices the intrusion metric, which was not supplied in the packet. Hardware trials and conformal coverage do not alone prove system safety. The second draft is qualitatively more traceable to the packet, but the last sentence is arguably redundant and no independent improvement is established.

Do not learn a second policy rule from F during this round. A genuinely independent transfer test remains outstanding.
