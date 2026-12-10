# B — ICML 2025, Context is Key

Source: Williams et al., [official proceedings](https://proceedings.mlr.press/v267/williams25a.html); [arXiv v2, §1](https://arxiv.org/html/2410.18959v2). Both drafts and the A-derived rule were frozen in commit 26e5bdf543e76f1625e29040c65cc06d2e811d11 before reading the full target introduction. The abstract and a search snippet from page 2 were already exposed. Same model authored and assessed both drafts; this is public transfer, not a private holdout.

| Function | Before | After A-derived rule | Published section (functional comparison) |
|---|---|---|---|
| Motivation | General importance and progress of language models | Opens with the confound: a model may ignore text while forecasting from history | Distinguishes automatic model choice from encoding prior information, then contrasts numerical models and language interfaces. |
| Gap | Unclear use of context | Identifies why merely supplying text is insufficient to assess whether it is used | Prior benchmarks need not contain useful context; the illustrated solar example makes the insufficiency of history concrete. |
| Design | Pairs modalities and requires context | Connects task construction to the confound; states what history-only performance cannot establish | Task collection, context-sensitive scoring rule, prompting baseline and comparative evaluation make the capability test operational. |
| Specificity | No task counts, metric or results | Still no counts, metric or results | Paper supplies these details, which were not in frozen facts. This is a packet limitation, not a writing failure. |

Judgment (qualitative, same-model): the after draft foregrounds the measurement problem and explains why the design addresses it. The original remains more technically grounded because its factual material is richer. The after draft repeats the shortcut argument in its last sentence and could be compressed; no claim of general superiority. In a stronger benchmark, collect metric, baseline and task design details before drafting and use independent raters. Do not modify the rule based on B until a new development round is declared. No reference prose was copied, no provider execution or independent grading occurred.
