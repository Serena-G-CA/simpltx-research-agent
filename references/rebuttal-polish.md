# Evidence-aware rebuttal and final abstract editing

Adapted in original wording from the abstract-writing, academic-voice and rebuttal-writing skills of [Writing Skills](https://github.com/msimchowitz/writing-skills). See the repository third-party notices for attribution. This guide extends writing-polish.md, not the scientific evidence gate.

## Rebuttal mode

Read the decision, reviews, manuscript, available evidence and venue response rules. Assign stable IDs to each concern, including distinct subquestions. Do not silently drop an objection or quote confidential reviews outside the authorized workspace.

For each concern record: reviewer ID, exact concern, position (agree, correct, narrow, unresolved), evidence locator, evidence status (existing, newly verified, planned, unavailable), manuscript edit locator or explicit no-edit rationale, and remaining limitation. Do not describe planned work as completed. If a result is unavailable, state that limitation and propose a bounded revision rather than inventing support.

Draft the answer first, then the technical reason, then the decisive evidence and scope or concrete edit. Use only the moves needed. Keep a courteous tone without repetitive gratitude or speculation about the reviewer's motives. Preserve meaningful disagreement. Group overlapping concerns only if each reviewer ID remains traceable. Follow venue anonymity and length rules.

Before delivery, check the response matrix against all review subquestions; verify each evidence locator against the actual artifact; distinguish edits already made from promised edits; resolve contradictions across replies and manuscript. Unresolved issues remain visible.

## Abstract closure and voice pass

Read the final title, central result, conditions and limitations. Build a single argument from the concrete tension to the answer and decisive evidence. Avoid equal space for every section. Check the final two sentences together: if the last only restates the previous result, remove it; if it adds an implication, trace that implication to evidence. A meaningful boundary may be the best ending. Never force a triumphant conclusion.

In academic exposition, remove managerial metaphors and promotional language only when they obscure a specific relation. Keep technical terms, author stance and justified hedges. Distinguish a manual's instructions from a paper's explanation. Do not use a phrase blacklist as a quality metric.

## Examples (synthetic, not measured results)

- Reviewer asks about real-world generalization; only simulation evidence exists. Answer: "We have evaluated the method in simulation only. We will restrict the generalization claim to the tested scenarios." Do not claim a hardware run.
- Reviewer asks whether a confidence interval excludes zero. Answer only after inspecting the exact interval and estimand; an interval spanning zero does not establish equivalence.
- An abstract ends by repeating its headline comparison as a claim of universal superiority. Delete that unsupported escalation and retain the tested setting.

Run the optional response ledger validator before delivery: python -m scripts.writing.rebuttal_check ledger.json . It checks coverage and declared evidence status, not the truth of evidence or semantic quality.

### Ledger example (illustrative only)

```json
{
  "concern_ids": [
    "R1.1"
  ],
  "responses": [
    {
      "id": "R1.1",
      "concern": "External validity",
      "answer": "We evaluated simulation only.",
      "limitation": "No hardware validation",
      "position": "narrow",
      "evidence_status": "existing",
      "evidence_locator": "Table 2",
      "claims_completed_evidence": true,
      "edit_status": "planned",
      "edit_locator": "Discussion"
    }
  ]
}
```

Use `edit_status: none` with a nonblank `no_edit_rationale` when no change is needed. Set `claims_completed_evidence` to false for planned or unavailable evidence. The validator checks declarations only; it cannot establish whether a locator exists or a response is scientifically justified.
