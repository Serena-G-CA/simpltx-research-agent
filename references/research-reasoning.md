# Research reasoning

Use this as a working method, not a checklist to reproduce in the response.

## Establish the question

Read the actual materials. Write down the estimand or mathematical statement, the information available at decision time, and the strongest supported result. Ask what would make the result uninteresting even if it were correct. For a method, identify whether the contribution is a new problem, guarantee, mechanism, empirical finding, or implementation. Do not sell one as another.

## Reason against the proposal

Construct at least one serious competing explanation. Examples: improvement due to budget rather than mechanism; selection after observing outcomes; a guarantee that holds for fixed candidates but fails after adaptive choice; apparent sample size inflated by overlapping windows; a safety filter preserving invariance but sacrificing progress. Examine the actual code or proof before treating any of these as a defect.

For a theorem, work forward from the weakest sufficient assumptions and backward from the desired conclusion. Inspect equality cases, zero-noise cases, n=1 and limiting regimes. If a counterexample exists, stop trying to prove the false statement; provide it, then propose a precise corrected theorem. Keep an explicit record of any unproved lemma. Numerical checks cannot discharge a general proof.

For an experiment, ask which result would contradict the proposed mechanism. Design a matched control that changes that mechanism rather than many unrelated knobs. Freeze selection and evaluation rules before confirmatory runs. Separate practical importance from statistical significance. Report uncertainty using the actual independent unit.

## Change the paper

Choose the smallest substantive repair that addresses the central weakness. If the requested goal needs new evidence, generate or run the authorized experiment rather than writing around the gap. If the available evidence cannot support the original claim, narrow it and explain the remaining limitation.

For a manuscript change, inspect dependent statements in the abstract, introduction, theorem, pseudocode, results, captions and conclusion. Re-read the changed paper with the strongest opposing interpretation in mind. Recheck old findings against source, not the change log.

## Working with a single model

A second pass should use the original sources and evaluate the final candidate, not simply repeat the initial answer. Try to refute it using a different derivation, independently authored calculation or alternative hypothesis. When tools exist, verify with code and real evidence. Do not describe this as an independent model review. External reviews are optional, not a prerequisite for the normal skill.
