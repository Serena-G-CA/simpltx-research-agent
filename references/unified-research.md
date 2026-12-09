# Unified research workflow (v0.17)

Run from the repository root with a private copy of the closed-loop configuration:

```sh
python -m scripts.unified_research private-config.json /private/inputs /private/run --allow-execution
```

Optional flags: --resume, --allow-network, --compile-pdf. Eight checkpointed stages cover validation search, optional Docker candidate execution, draft, separate-model review, named supplements, renewed review, report generation and artifact gate. Failed attempts are preserved; successful stages are hash-verified before reuse. Use a new run for changed inputs, configuration or explicit absolute command files. Single writer only.

Set supplement_registry to a mapping of operator-approved experiment names to objects with argv and timeout. Reviewers can request names, not commands. Only final unresolved review requests are considered; at most max_supplements (default 3) run once. Observed results go into revision and renewed review; unsuccessful or unknown requests do not establish evidence. The workflow status COMPLETE means orchestration finished, not scientific success. Inspect artifact_gate separately; the CLI exits nonzero when blocked.

Trusted commands are not sandboxed. Optional candidate execution requires a separate --allow-candidate flag and a locally available digest-pinned Docker image. Configure candidate with task, image, metric_names (exact finite numeric output keys), attempts (1–5), timeout (1–300 seconds), and required (default true). The model receives only the configured task and repair feedback. No private dataset mounts or host fallback. A failed required candidate blocks the run; resume retries the stage. Candidate output is explicitly exploratory and untrusted, not confirmatory evidence. Attempt limits apply per stage attempt, not globally across resumes. Existing v0.17.0 checkpoints require a new run because the stage order changed. Absolute command file hashes do not pin all dependencies or PATH executables. Review independence, real model execution, PDF quality and scientific validity are not established by the offline fixture. No automatic submission.


## Persistent attempt budget

Optional global_budget configuration counts model, trusted experiment and Docker candidate attempts across retries and resume. Set positive integer limits, e.g. {"model":30,"experiment":20,"candidate":3}. Keep the sibling <output>.budget.json with the checkpoint. Single workflow owner only; not a token, dollar, wall-time or concurrent execution limit. Live integration remains unverified.
