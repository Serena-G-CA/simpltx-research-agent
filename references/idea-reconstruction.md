# Scientific idea reconstruction

The goal is to learn transferable research reasoning, not reproduce a famous paper. Public papers can be memorized by pretrained models; even masked prompts are not proof of independent discovery.

See the [100-paper catalog and holdout design](../evals/idea-reconstruction/README.md). Publicly exposed cases are development-only. Retrospective mechanism analysis can generate useful policy hypotheses, but an illustrative alternative written after reading the reference must never be presented as a frozen prediction or included in comparison scores.

## Protocol

- Select a paper family, publication date and prior-work cutoff in advance. Split development and held-out families; exclude near duplicates and do not tune on held-out reviews.
- Have a curator prepare a problem-only JSON packet containing case_id, problem, known_constraints, information_cutoff. Remove title, author, method names, contribution/result sentences, figures, distinctive quotations and identifying metadata. Retain only constraints justified by the pre-solution context. A full abstract is a *solution-aware* condition, not a blind condition.
- In an isolated fresh model context without retrieval of the target paper, give only the packet and a specified policy version. Generate 1..5 genuinely different mechanisms; select one before reveal. Prediction JSON: case_id, obstacle, candidates (each id, mechanism, assumptions, falsifier, decisive_test, resources), selected (candidate ID), selection_reason. Freeze using the CLI below; record receipt independently before releasing the reference. A local hash is not a trusted timestamp or proof of non-access.
- Reveal a separate reference JSON: case_id, title, source_url, actual_contribution, evidence_locator, scope. Inspect the actual paper, distinguish abstract-only evidence from full-method evidence. Compare the scientific artifact, not invented accounts of the authors' internal thought.
- Independent reviewers fill a review JSON: case_id, dimensions (problem_abstraction, decisive_obstacle, mechanism, validity_conditions, evaluation_design, alternative_value; each has verdict = matched/partial/missed/different_valid/not_assessed, reason, evidence), strongest_missed_insight, transferable_lesson, alternative_assessment, policy_change, new_holdout_test, leakage_note. A valid alternative is not a failure just because it differs; verify its mathematical and empirical support before using different_valid.
- Update the general reasoning policy only from development findings. Run the same-model base and skill conditions with matched information, tools, call and token budgets on fresh held-out cases. Keep all failures, and report paired case-level dimension results and novelty risks; no arbitrary composite score or acceptance claim.

```sh
python scripts/research_cli.py reconstruct freeze problem.json prediction.json receipt.json
# release reference only after recording the receipt independently
python scripts/research_cli.py reconstruct compare problem.json prediction.json receipt.json reference.json review.json comparison.json
```

The tool binds artifacts and validates structured reviews; it does not itself run model calls, isolate processes, inspect scientific correctness, or certify novelty. Keep held-out references outside any agent-readable development repository. See [development notes](../evals/idea-reconstruction/dev-notes.md) for initial solution-aware exploratory comparisons.
