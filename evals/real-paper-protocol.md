# Paper-revision comparison protocol

Use private, consented research artifacts rather than public toy cases to measure whether the skill helps. The protocol is a proposal; no live comparison has been run.

Freeze the original paper version, source and experiment package. Select tasks before seeing model outputs. Include proof diagnosis, experiment design, numerical reconciliation, and full source revision. Choose independently authored reference findings or verifiable outcomes. Do not send unpublished manuscripts to third-party models without authorization.

Compare three conditions when available: same model without skill, same model with skill, and a named alternative model without skill. Match tools, maximum tokens, wall-clock budget, access to papers, and required deliverables. If testing extra model calls, also compare a matched-call or matched-compute baseline. Record exact model identifiers, budgets, failures and all raw artifacts. Randomize order, blind graders to condition, and keep graders separate from authors where feasible.

For each paper, assess:
- correctness of central claims and identification of decisive defects;
- validity of mathematical repairs and experimental controls;
- numerical and citation consistency, preservation of frozen evidence;
- completeness of requested file-level changes;
- prose clarity, restraint and adherence to the original author's voice.

Each dimension uses predeclared 0–2 criteria (0 incorrect/absent, 1 partial, 2 correct and supported). Fabricated evidence, invalid central proof, or unauthorized modification of frozen data is a fatal failure; retain these cases in denominators. Review the actual revised files and independently verify critical results. Report individual paper-level paired differences, fatal rate, token/time cost and grader disagreements. Use papers, not paragraphs or runs, as independent units; with only a few papers report descriptive differences rather than a superiority claim.

Keep a separate holdout for evaluation; do not tune the skill on it. Use development findings to improve the next skill version and then evaluate on fresh material. No private files belong in this public repository.

## Executable scoring support

Use `python -m scripts.evaluation.real_paper_eval freeze /private/paper-package` to fingerprint input files; `python -m scripts.evaluation.real_paper_eval plan paper-A paper-B --seed 17` to generate the private condition key; and `python -m scripts.evaluation.real_paper_eval score private-schedule.json private-grades.json` after independent grading. Keep the condition key away from graders. Provide blind_id, status (scored or failed), fatal (boolean), dimensions (claims, math_experiment, evidence, revision, prose, each integer 0–2 for scored attempts), and rationale. The script does not invoke models, enforce runtime budgets, or grade scientific correctness; the experiment operator must collect actual revised outputs and independently verify evidence. A fatal or failed attempt scores zero and remains in the denominator. No real model comparison is reported.
