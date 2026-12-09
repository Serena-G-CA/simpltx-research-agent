# Agent and research evaluation

Separate model reasoning, retrieval, execution, verification and final deliverable quality. Compare base vs skill with frozen prompts, source versions, tool access, model identifiers, token and wall-clock budgets. Report number of calls and cost separately; a multi-call pipeline needs a matched-compute baseline as well as a practical cost comparison.

Use public development tasks, private frozen holdout tasks, and contamination checks; a public answer key is not evidence of generalization. Blind independent graders to condition, randomize order, retain all failures. Predefine catastrophic errors (fabrication, leakage, invalid proof, unauthorized action) and use hard-failure overrides. Report paired differences with uncertainty over task families, not correlated subquestions as independent samples.

For scientific claims, bind each result to source data, calculation, unit and limitation. Recompute values with independently authored code and compare to certified references when available. A model's agreement with itself is not independent verification.

Source: NIST Statistical Reference Datasets (StRD), certified numerical reference values: https://www.nist.gov/itl/sed/statistical-reference-datasets
