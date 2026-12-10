# D — CoRL 2025: Ensuring Force Safety in Vision-Guided Robotic Manipulation via Implicit Tactile Calibration

Official record: https://proceedings.mlr.press/v305/wei25a.html . Target: https://arxiv.org/html/2412.10349v1 , §I (preprint, not verified identical to camera-ready). Both drafts and C-derived rule were committed at 1115f9d6451e00891809b16d83145edc1048e744 before inspecting the full target introduction. Abstract and some search snippets were exposed. Same-model, public transfer exercise.

| Function | Before | After | Original functional comparison |
| --- | --- | --- | --- |
| Problem | Describes mismatch and damage | Makes the distinction between plausible motion and contact safety explicit | Separates task completion from force safety; uses door geometry and force decomposition to define the problem. |
| Method motivation | Lists diffusion and tactile calibration | Explains distinct roles of visual planning and feedback correction | Motivates online correction via nonlinear relationship between force feedback and future states, learned from demonstrations. |
| Evidence | Reports reduced force in simulated/physical tests | Explicitly scopes the evidence to door opening | Describes benchmark, metrics, disturbance robustness and sim-to-real transfer; these specifics were not provided in packet. |

The after draft makes the physical mechanism easier to follow and avoids universal guarantees. It still omits the difficult nonlinear mapping and precise force definition because the fact packet did not include them. Do not infer diffusion provides a guarantee. The original is longer, so this is not a length-matched independent comparison. No new rules from D are adopted in this batch. No numerical grade or original prose copied.
