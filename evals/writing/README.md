# Scientific Writing Benchmark

This is a development corpus and a matched evaluation protocol, not a reported performance result. The 100-paper target is 60 development / 40 private holdout, stratified into theory/statistics (15/10), ML methods (15/10), empirical/benchmarks (12/8), agents (9/6) and robotics/systems (9/6). Ten official-proceedings records are registered. Six have public exploratory comparison records; four remain metadata-only. None is a completed controlled benchmark task. The seed cohort intentionally emphasizes robotics, so it is not yet balanced. Keep paper families and overlapping datasets in view when selecting holdouts; avoid papers previously used to develop the policy.

## Construct a reconstruction task

For each paper, choose one section and a fixed word budget. A curator who has read the paper creates a neutral fact sheet from exact source passages, equations, tables and observed findings. Preserve essential assumptions, uncertainty, negative results, denominators and units. Remove the original title, authors, identifiers, distinctive prose and target section from the writer's inputs; replace identifiers with neutral aliases where this does not change the science. Do not manufacture supporting facts. Keep the source mapping and original section privately in a separate reference directory. Public examples are development cases; even blinded public-paper reconstruction can suffer training-data contamination.

The writer package must contain exactly task.md and facts.md, both UTF-8 text. The reference package, stored outside the writer package, must contain reference.md (lawfully retained target prose), rubric.md (case-specific fact checklist and fatal errors), and provenance.md (verified source locators, fact mapping, curator and leakage review). Use anonymous IDs rather than public catalog IDs for provider calls. Keep private data out of Git. Exact file allowlists prevent accidental inclusion of reference files, not semantic leakage in the fact sheet.

## Run and grade

Run the existing paper_eval_runner with config field "mode": "writing" and the usual three conditions (base, skill, alternative). Base and skill use the identical configured provider command. The skill condition includes the actual shared writing policy and editorial architecture. Freeze configuration, writer packages, reference packages and policy texts before running; providers must be explicitly authorized. The runner limits calls to 60 per batch. Set matched model output budgets and disable retrieval in the trusted provider configuration; equal commands alone cannot prove equal compute. Only pass reference artifacts to independent graders, never to the writer. Do not show graders condition labels or the private schedule. Compare outputs with the original for argument quality and fidelity, not lexical similarity or imitation.

Use at least two predeclared graders. Each grades every blind ID with seven integer scores 0–2 (0 absent or wrong, 1 partial, 2 strong and supported): fidelity, argument, section_function, precision, economy, evidence, readability. Evidence locators and rationale are mandatory, and fatal status must be explicit. A fabricated result, invalid central theorem scope, or a material invented citation is fatal. A failed model attempt stays in the denominator with zero scores. A fatal flag by either grader conservatively vetoes the output; disagreements are reported, not hidden. The original paper is an editorial reference, not an infallible gold answer. Grade it separately if desired, never pretend that it is a model output.

```sh
python -m scripts.evaluation.writing_benchmark freeze /private/writer /private/reference
python -m scripts.evaluation.paper_eval_runner config.json /private/writer /private/run --allow-provider-calls
python -m scripts.evaluation.writing_benchmark score /private/run/private-schedule.json /private/run/execution.json /private/grades.json /private/run/blind
```

Freeze output JSON before unblinding; record exact provider versions, call budgets and actual usage separately. The scoring command requires grades as {"graders":["g1","g2"],"grades":[{"blind_id":"case-0001","grader":"g1","fatal":false,"dimensions":{"fidelity":2,"argument":2,"section_function":2,"precision":2,"economy":1,"evidence":2,"readability":2},"rationale":"specific reason","locator":"specific paragraph and supporting fact"}]}. Failed executions require no grades. Each successful output needs all configured graders, and its bytes must match the runner digest. Results are paper-level descriptive comparisons, not inferential superiority. The `paired` report gives skill-minus-base and skill-minus-alternative mean and median differences, wins/ties/losses and range, retaining failed attempts and fatal-veto scores. The paper is the comparison unit; these summaries do not certify independence, confidence intervals or statistical significance. Record new policy changes from development failures only; then test on a fresh private holdout. No live run or independent grades are bundled.

## Public development record 001

[Case A](development/A-analysis.md) studies a statistical introduction and records the original fact packet, pre-reveal draft, comparison and revised draft. [Case B](development/B-analysis.md) applies the resulting rule to a different forecasting benchmark, with both drafts committed before inspecting the full target introduction. Public abstract/search exposure, same-model authorship and assessment, and incomplete fact packets prevent blind or independent claims. These examples are excluded from the 40-paper private holdout. No numerical superiority score is reported.

## Public development record 002

[Case C](development/C-analysis.md) compares a latent safety-filter introduction and extracts a mechanism/assurance distinction. [Case D](development/D-analysis.md) tests transfer to tactile manipulation with paired drafts frozen before full introduction inspection. Both are exposed-abstract, same-model exercises on preprint versions of accepted papers. Neither counts as a private holdout or controlled comparison. Keep these records and previous failures when changing policy.

## Public development record 003

[Case E](development/E-analysis.md) compares an agent benchmark abstract with a retrospective rewrite and learns a metric/aggregation/boundary diagnostic. [Case F](development/F-analysis.md) applies the same rule to crowd navigation and checks relative versus absolute changes against the preprint table. Both target abstracts were exposed before generation; neither is a pre-reveal reconstruction or a holdout. Current counts: six public exploratory records, four metadata-only, zero controlled independent comparisons.
