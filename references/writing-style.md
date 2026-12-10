# Academic writing: section-level editorial standards

Write for a technically skeptical reader. Preserve the author's voice, notation and scientific contribution. Improve the argument before the prose. These standards are not for concealing authorship or bypassing disclosure requirements. Follow the actual venue's length, structure and disclosure rules; the guidance below is not a fixed sentence template.

## Before writing
Identify the paper type (theory, method, empirical finding, benchmark or system), the precise research question, the closest competing result, the central insight and strongest supported conclusion. Maintain a claim-to-evidence ledger. Record uncertainty, assumptions, independent units, denominators and comparison conditions. Develop the method and results before polishing the introduction; write the final abstract and conclusion last. If evidence is missing, narrow the claim or mark the draft incomplete.

## Title
Name the scientific object and distinguishing idea or finding. Use a question only when the paper answers it. Avoid vague branding, stacked buzzwords and unsupported claims of universality. The title must remain true after reading the limitations.

## Abstract
Enable a reader to recover the question, why the existing approach is inadequate, the actual contribution, the decisive evidence and the scope without consulting the paper. Lead with the specific tension rather than the popularity of AI. For theory, state the type of guarantee and its essential assumptions; for empirical work, report the main comparison, metric, dataset or setting and relevant uncertainty if available; for a benchmark, describe what is measured and the principal finding. Use a representative result, not the most flattering isolated number. Quantitative results are valuable only when verified. Avoid citations or undefined acronyms unless the venue or argument requires them. No mandatory number of sentences or contributions. A proposal with unrun experiments must not sound like a completed study.

## Introduction
Build a causal argument rather than a chronological literature dump. Establish a concrete task and consequence; identify exactly what a strong existing approach assumes, measures or cannot resolve; explain why that limitation matters; state the research question and central insight; show how the mechanism or study answers the question; preview the strongest evidence and scope. Cite close alternatives where they become relevant. Define unfamiliar concepts before relying on them. Give each paragraph a distinct role and let its final sentence motivate the next. Contributions should describe new results, not project activities: a theorem with a specific guarantee, an algorithm with a distinguishing mechanism, or an empirical finding with a controlled comparison. Use bullets only if they clarify the paper. Do not use claims of priority without a sufficiently broad literature search.

## Related work
Organize around scientific distinctions (assumptions, objectives, information access, guarantees or evaluation), not a list of authors or years. Begin with the closest competing approach; explain common ground and the exact difference, supported by primary sources. Separate differences from superiority. Distinguish peer-reviewed work and preprints; use recent relevant work alongside necessary foundational results. Avoid dismissing an entire field with vague assertions or replacing analysis with citation clusters. Do not repeat the introduction.

## Problem formulation and preliminaries
Define objects, domains, notation, target estimand or objective, constraints and information available at each stage. Separate assumptions from definitions and desiderata. Specify which quantities are observed versus latent, training versus test, and deterministic versus random. Use consistent symbol conventions, dimensions and indices. Introduce only background used later; identify assumptions needed for each result.

## Method
Explain the mechanism before its implementation details. Provide inputs, outputs, decision rule, objective, algorithmic steps and how the key innovation addresses the gap. Connect equations to operations; define every new symbol. Compare to the closest baseline under equivalent assumptions. Make the roles of modules and their interfaces unambiguous; use figures for mechanism, not decoration. Include computational complexity, dependencies and relevant hyperparameters where needed. Distinguish novelty from standard components. Do not claim that a heuristic optimizes an objective without justification.

## Theory and proofs
State precise quantifiers, assumptions, conclusion and scope. Separate theorem, proof sketch, proof, conjecture and empirical observation. Explain the intuition and key technical obstacle before lengthy algebra, but never use intuition as proof. Check boundary cases, dependencies and counterexamples. State whether a guarantee is finite-sample or asymptotic, marginal or conditional, deterministic or probabilistic. Move long derivations to the appendix only when the main statement and essential assumptions remain visible. Do not imply a stronger result in the prose than the theorem establishes.

## Experiments and results
Organize by questions the evidence can answer. Explain data provenance, split design, independent unit, metric direction, baseline fairness, model selection, compute budget, seeds and uncertainty before comparing results. For each main claim identify a decisive test, relevant baseline, effect size, uncertainty and failure conditions. Distinguish relative percentage changes from percentage-point changes. Specify the comparison set for best values; bold exact ties without implying statistical significance. Use ablation to isolate a mechanism, sensitivity tests to examine dependence and held-out evaluation for generalization. Keep exploratory and confirmatory claims distinct. Explain meaningful null and negative results. Do not narrate every cell of a table or infer causality from association. Do not invent data.

## Figures and tables
Each caption explains the question, panel/row meaning, units, conditions and uncertainty conventions as needed. A reader should know what a visual encodes without reverse-engineering the legend. Put the central mechanism or comparison in the main paper. Use consistent symbols, metric directions, readable type at final size and restrained accessible colors. Generate quantitative figures and tables from actual evidence. Preserve editable source and verify final rendering.

## Discussion, limitations and conclusion
Interpret what the results establish, plausible alternative explanations, where the method fails, costs, practical boundaries and external validity. Distinguish observed limitations from prospective risks. Do not hide a decisive limitation in an appendix. The conclusion should state the answer to the question and its implications at the demonstrated scope, not repeat the abstract verbatim or introduce new results. Future work should follow from concrete unresolved questions.

## Appendix and reproducibility
Include full proofs, data processing, training/evaluation settings, resources, supplementary analyses and failure cases necessary for verification. Link the main claims to exact appendix locators. Do not use supplementary material to rescue an undefined main contribution. Follow venue-specific anonymization, citation, artifact and disclosure rules.

## Editorial and regression pass
Each paragraph has one main job; place known information before new information when useful. Prefer specific subjects, concrete verbs and exact terminology. Remove generic openings, inflated adjectives, empty transitions, needless repetition and decorative rhetorical contrasts. Do not ban words mechanically; preserve meaningful hedges and the author's voice. Do not add artificial variation, errors or concealment tactics. Check title/abstract/introduction/conclusion against the same supported claims; compare all numbers, units and denominators with actual tables; check theorem language, citations, notation and figure references. Review findings should identify section, objection, evidence locator, consequence and smallest sufficient repair. A reported lack of objections is not proof of correctness.

## Public calibration examples (abstracts only)
These are examples of argumentative choices, not templates or text to copy. Refresh references and examine full papers independently before drawing conclusions about other sections.

- Qiao et al., [It's TIME](https://proceedings.mlr.press/v306/qiao26g.html), ICML 2026: explicitly decomposes limitations in current benchmarks, connects the proposed construction and evaluation design to those limitations, then reports the evaluation scope. Lesson: structure the abstract around specific problems and corresponding contributions rather than adjectives.
- Williams et al., [Context is Key](https://proceedings.mlr.press/v267/williams25a.html), ICML 2025: explains why numerical history alone is inadequate, introduces a benchmark requiring contextual information and discusses both observed strengths and shortcomings. Lesson: make the benchmark design necessary for answering the question and bound claims to evaluated methods.
- [NeurIPS Paper Checklist](https://neurips.cc/public/guides/PaperChecklist): use the applicable venue edition as an external reference for alignment of claims, assumptions, limitations, uncertainty and reproducibility.

For evaluation, compare blinded rewrites against independently selected real papers using the same factual evidence, authorial voice and word budget. Grade claim fidelity, argument, technical precision, clarity and section function separately. Never judge quality by resemblance to a single paper or by a prose detector.
