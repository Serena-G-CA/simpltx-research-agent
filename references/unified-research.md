# Unified research workflow (v0.17)

Run from the repository root with a private copy of the closed-loop configuration:

```sh
python -m scripts.unified_research private-config.json /private/inputs /private/run --allow-execution
```

Optional flags: --resume, --allow-network, --compile-pdf. Seven checkpointed stages cover validation search, draft, separate-model review, named supplements, renewed review, report generation and artifact gate. Failed attempts are preserved; successful stages are hash-verified before reuse. Use a new run for changed inputs, configuration or explicit absolute command files. Single writer only.

Set supplement_registry to a mapping of operator-approved experiment names to objects with argv and timeout. Reviewers can request names, not commands. Only final unresolved review requests are considered; at most max_supplements (default 3) run once. Observed results go into revision and renewed review; unsuccessful or unknown requests do not establish evidence. The workflow status COMPLETE means orchestration finished, not scientific success. Inspect artifact_gate separately; the CLI exits nonzero when blocked.

Trusted commands are not sandboxed. The optional Docker candidate primitive is still separate. Absolute command file hashes do not pin all dependencies or PATH executables. Review independence, real model execution, PDF quality and scientific validity are not established by the offline fixture. No automatic submission.
