# Evaluation protocol

Initial eight synthetic cases in cases.json. No model comparison results are claimed.

For each model and condition (base, base + skill), use the same input, model version, tool access, compute/time budget and output requirements. Randomize order and blind raters to condition. Repeat independent trials; keep raw outputs and refusals. Score each must criterion 0/1 using evidence from the answer. Any fatal failure makes the case score zero and must be reported separately. Report per-case scores, mean, fatal rate, variance and paired differences with uncertainty when sample size permits. Do not tune prompts on the held-out evaluation cases; create a separate development suite.

Add real research tasks with frozen artifacts, checkable answers and independent graders. Avoid confidential data and disclose model/tool versions. A high score on this small synthetic suite does not establish cross-model parity.
