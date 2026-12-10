# Case E — AgencyBench (ACL 2026)

Primary source: [ACL Anthology](https://aclanthology.org/2026.acl-long.337/), abstract and published PDF p. 7423, Table 1 and introduction. The target abstract was exposed before drafting through the official landing page. This is a retrospective editorial exercise by the same model, not a frozen-before-reveal reconstruction or independent evaluation.

## Fact packet

Task: write an abstract of roughly 100–150 words. Neutral facts, same for both drafts:
- Existing agent evaluations often isolate capabilities or use short tasks; human feedback also limits automated evaluation.
- Test suite: 138 tasks, 32 scenarios, six capabilities. Reported scenario averages: 90 tool calls, about one million tokens, hours of execution.
- Simulated user feedback; sandboxed visual and functional scoring of deliverables against rubrics.
- Tested proprietary and open model groups have mean rubric scores 48.4% and 32.1%, respectively (published introduction, p. 7423). Scores are not task success rates. No inferential test or causal identification supplied in packet.
- Observed behavioral differences include resource use, correction following feedback and choice of tools.

## Draft under existing policy (before)

Evaluating autonomous agents requires benchmarks that capture diverse capabilities and extended interactions. Existing evaluations often focus on individual abilities and require substantial human involvement. We introduce a benchmark comprising 138 tasks across 32 scenarios and six agent capabilities. A typical scenario involves approximately 90 tool calls, one million tokens, and hours of computation. Automated assessment combines simulated user feedback with sandboxed visual and functional evaluation of generated deliverables. Across the evaluated models, proprietary systems obtain higher average scores than open models (48.4% versus 32.1%). We also observe differences in efficiency, correction following feedback, and tool selection. The benchmark provides a means of evaluating long-horizon agent behavior under realistic tasks.

## Comparison with original

The published abstract separates construct coverage and automated-evaluation scalability; the first draft mentions both but obscures the two distinct jobs of the design. Task scale is measured rather than asserted. The original reports a group gap and behavioral variation. It uses language of significance; the supplied facts do not identify a statistical test, so neither draft interprets the difference as statistically established. Published introduction labels the numbers as mean scores, not success rates. The initial draft leaves the scoring measure unnamed and ends in a broad restatement.

## Revised under proposed rule (after)

Agent benchmarks must distinguish sustained task execution from isolated skill performance without requiring a human evaluator to guide every interaction. We construct 138 tasks spanning 32 scenarios and six capabilities; scenarios average approximately 90 tool calls and one million tokens. To automate multi-turn evaluation, a simulated user supplies feedback, while sandboxed evaluation checks deliverables against visual and functional rubrics. Among the models tested, proprietary and open model groups average 48.4% and 32.1% in rubric scores, respectively. The comparison also exposes differences in resource consumption, feedback-driven correction and tool choice. These observations characterize the tested models on demanding tasks rather than establish a causal advantage of model licensing.

## Rule extracted

An abstract's decisive numbers need a metric, aggregation unit, comparison group, and evaluation regime. Distinguish the design features that answer separate bottlenecks. Delete recap sentences that add no finding; use scope language only where the risk of extrapolation is material. The final sentence here is cautious but arguably too defensive; a concise empirical boundary can be integrated into the result itself. No independent grades or performance claim.
