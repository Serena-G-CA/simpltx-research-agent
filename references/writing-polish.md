# Research Writing Polish

This guide adds a controlled prose-editing layer to the evidence-first writing workflow. It is adapted from focused methods in the Writing Skills project; see THIRD_PARTY_NOTICES.md for attribution and license notices.

The purpose is to make a research argument easier to understand, verify and remember while preserving the author's meaning, technical vocabulary, uncertainty and recognizable voice. It is not an AI-authorship detector, a fixed style template, or a method for evading disclosure requirements.

## Choose the right pass

| Request | Editing scope |
| --- | --- |
| Diagnose or critique only | Identify concrete issues and locations. Do not rewrite or score authorship. |
| Proofread | Correct clear grammar, punctuation and typographical errors. Preserve sentence structure unless it blocks comprehension. |
| Line edit or polish | Make the smallest effective changes to clarity, precision, flow and cadence. Return the complete edited passage. |
| Major revision | Freeze claims and evidence, repair the argument and paragraph structure, then edit sentences and perform a global pass. |
| Abstract-only revision | Read the title, introduction, decisive results and limitations before editing. Make the abstract a compact account of the paper's actual argument. |
| Non-academic writing | Preserve the intended genre and audience. Do not impose journal prose on emails, public writing, teaching scripts or personal essays. |

If the user provides a writing sample, use it to calibrate sentence rhythm, vocabulary, directness, first-person stance and preferred level of formality. The priority order is: explicit user instruction, supplied author sample, current manuscript, venue conventions, then this guide's defaults. Do not infer a personal voice from one sentence.

## Editing order

### 1. Freeze the editorial contract

Before changing prose, identify:

- the intended reader and what they should understand, verify or decide;
- the artifact type, target venue, word or page limit and required format;
- the requested scope: diagnosis, proofreading, line edit or structural revision;
- the author's preferred terminology, notation, spelling conventions and voice;
- any passages that must remain unchanged, including quotations, definitions, theorem statements, legal text and approved wording.

Keep the original source. For file edits, work on a copy or use version control so the revision remains reversible.

### 2. Establish the evidence boundary

For research writing, use the claim/evidence ledger and the actual manuscript, appendices, code, tables and experiment outputs. Classify material as observed, derived, reported, hypothesized or not verified. Check each quantitative statement against its metric, denominator, aggregation unit, comparator, dataset, split and uncertainty.

Do not polish an unsupported claim into a more confident sentence. Narrow it, qualify it or mark the evidence gap. Preserve negative findings and failed experiments when they affect the interpretation. Do not invent citations, author intent, mechanisms, comparisons, sample sizes, confidence intervals or completed work.

### 3. Repair the argument before the sentence

Read the whole section before editing individual lines. Identify the paragraph's role and its inferential destination. Check that:

- each paragraph advances one main point;
- the opening gives enough context to understand the claim;
- evidence appears close to the statement it supports;
- the interpretation is distinguishable from the observation;
- the final sentence completes the reasoning or prepares a real relation to the next paragraph;
- headings describe the material that follows rather than announce a generic topic.

For a full paper, retain the section-level requirements in references/writing-style.md and the evidence-first structure in references/editorial-architecture.md. Do not use sentence polishing to hide a missing experiment, weak baseline, unsupported novelty claim or unresolved theoretical gap.

### 4. Repair semantic precision

Read each sentence for the relation it actually asserts.

1. Identify the subject, main verb and object or complement.
2. Ask whether the subject can perform the action and whether the object fits the verb in this technical context.
3. Identify the actual actor when an abstract noun hides who performed an action.
4. Name a missing intermediate when a direct verb swap still leaves the relation unclear.
5. Replace vague nominalizations with an action only when doing so improves precision.
6. Recheck epistemic force: support is not proof; association is not causation; a finite test is not a theorem; a benchmark score is not task success.
7. Compare the revision with the source and confirm that it adds no fact, mechanism, condition or conclusion.

Retain conventional scholarly shorthand when it is technically clear. A theorem can establish a result, evidence can support a claim, a figure can show a measurement and an algorithm can select an action. Do not flatten every sentence into casual language or replace established terminology with approximate synonyms.

### 5. Edit for clarity and a credible academic voice

Prefer exact nouns and verbs, direct agency and explanations that expose the relevant relation. Remove words only when they are redundant or obscure the point.

Review for:

- empty lead-ins and throat-clearing that delay the claim;
- generic importance claims without a concrete consequence;
- vague subjects such as "this", "it" or "the approach" when the referent is unclear;
- stacks of abstract nouns joined by weak verbs;
- inflated claims such as "novel", "robust", "comprehensive" or "state of the art" when the paper does not define or establish them;
- repeated transition words that do not express a logical relation;
- lists that combine items with different roles without explaining their connection;
- headings, captions or paragraph openings that could describe almost any paper.

These are review prompts, not banned words. A term may be exactly right in a particular paper. Keep a specific detail, qualification, unusual but accurate phrase, deliberate aside or first-person judgment when it carries the author's meaning or voice.

### 6. Shape cadence at paragraph scale

Read the paragraph aloud or silently as a unit. Look for clusters rather than isolated features:

- several consecutive short sentences that create artificial drama;
- neighboring sentences with the same length and grammatical frame;
- repeated openings or repeated subject–verb patterns;
- repeated "not X but Y", "rather than" or "in contrast" constructions;
- long sentences carrying multiple independent inferences;
- endings that append a slogan or summary after the reasoning has already finished.

Vary sentence structure only when the emphasis or logical relation improves. Join short sentences when one supplies the other's cause, condition or consequence. Split long sentences when they contain separate claims. Keep repetition when it is needed for a proof, taxonomy, protocol, fixed terminology or deliberate emphasis. Do not alternate short and long sentences mechanically.

A single em dash, transition word, formal phrase or three-item list is not evidence of poor writing or AI authorship. Do not apply a blacklist or rewrite distinctive prose merely to satisfy a pattern counter.

### 7. Run the global pass after the draft is stable

Read the complete revised artifact again. Extract the title, abstract opening, headings, paragraph openings and paragraph endings. Check this sequence separately from the body.

Then inspect each paragraph boundary: place the final sentence of one paragraph beside the first one or two sentences of the next. Name the actual relation—continuation, cause, consequence, contrast, qualification, example, change of scale or change of question. Repair a boundary only when the relation is missing, duplicated, overstated or hard to follow.

Finally, compare the abstract and conclusion with the finished body. Remove stale framing and ensure that the abstract reports the final central result and its actual scope.

## Final integrity audit

Before delivery:

- Compare the edited text with the original and inspect every substantive change.
- Recheck all numbers, units, signs, denominators, dataset names, splits and uncertainty statements.
- Recheck equations, symbols, theorem assumptions, proof dependencies and algorithm steps.
- Verify that citations still support the statements they accompany and that no source was invented.
- Confirm that negative results, limitations and uncertainty were not silently removed.
- Check that captions, headings, abstract and conclusion describe the final manuscript.
- Check venue-specific word limits, page limits, formatting and disclosure requirements.
- Run the existing claim/evidence audit for substantive revisions when its frozen inventory is available.

The optional prose-audit command flags a small set of potentially repetitive patterns. Review each finding in context; a clean report is not a quality certificate, and a flagged phrase is not automatically wrong.

## Delivery modes

For diagnosis-only requests, return the locations, the specific reader problem and a concise repair direction without rewriting. For ordinary polishing, return the complete revised text and a short account of the important edits. For major revisions, summarize structural changes, evidence-sensitive changes and unresolved issues. When editing a file, report the exact verified path and preserve the original unless the user explicitly requests an in-place replacement.

Never claim that a rewrite is human-written, undetectable, scientifically validated or venue-compliant merely because it reads more naturally or passes a local check.

## Review a proposed edit alongside the figures

Run `python -m scripts.research_cli polish body.md revision` on English prose. Review the draft and line-level edits against the original. The rules shorten common phrases and flag selected claims for review. They cannot assess truth or parse every Markdown or LaTeX construct. Check changes in modality, attribution and technical terminology manually. For example, “can” may describe permission or ability. Keep the intended reading.

For each results paragraph, compare the direction, units, sample size, baseline and uncertainty with the corresponding panel and frozen results. Explain error bars in the caption. Keep selection and held-out results separate. For method diagrams, trace each edge to a manuscript statement. After approving edits, refresh evidence pointers against the revised source before building. Recheck the compiled PDF at column width.
