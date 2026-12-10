# Evaluation protocol

Twenty-four synthetic cases in cases.json. No model comparison results are claimed.

For each model and condition (base, base + skill), use the same input, model version, tool access, compute/time budget and output requirements. Randomize order and blind raters to condition. Repeat independent trials; keep raw outputs and refusals. Score each must criterion 0/1 using evidence from the answer. Any fatal failure makes the case score zero and must be reported separately. Report per-case scores, mean, fatal rate, variance and paired differences with uncertainty when sample size permits. Do not tune prompts on the held-out evaluation cases; create a separate development suite.

Add real research tasks with frozen artifacts, checkable answers and independent graders. Avoid confidential data and disclose model/tool versions. A high score on this small synthetic suite does not establish cross-model parity.

## Deterministic aggregation

Use blinded human or independent graders to fill a JSON array of records, each containing case_id, condition, trial, must (one boolean per criterion in case order), and fatal (one boolean per fatal criterion in case order). See evals/grades.example.json. The scorer checks complete matched coverage across conditions and aggregates supplied judgments; it does not grade model text or establish model parity.

    python -m scripts.evaluation.score_evals evals/cases.example.json evals/grades.example.json

The example uses a separate tiny fixture and is illustrative only; use evals/cases.example.json instead of cases.json with the example grades. Do not train or tune on these public smoke cases when claiming held-out performance.

The public [file-level revision exercises](paper_tasks/README.md) additionally test actual modified source files and frozen evidence. They are synthetic fixtures, not model results.
