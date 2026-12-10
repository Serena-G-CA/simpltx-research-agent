# Unified research workflow

Run from the repository root with a private copy of templates/closed-loop-config.json:

```sh
python -m scripts.core.unified_research private-config.json /private/inputs /private/run --allow-execution
```

Optional flags: --resume, --allow-network, --compile-pdf. Eight checkpointed stages cover validation search, optional Docker candidate execution, draft, separate-model review, named supplements, renewed review, report generation and artifact gate. Failed attempts are preserved; successful stages are hash-verified before reuse. Use a new run for changed inputs, configuration or explicit absolute command files. Single writer only.

Set supplement_registry to a mapping of operator-approved experiment names to objects with argv and timeout. Reviewers can request names, not commands. Only final unresolved review requests are considered; at most max_supplements (default 3) run once. Observed results go into revision and renewed review; unsuccessful or unknown requests do not establish evidence. The workflow status COMPLETE means orchestration finished, not scientific success. Inspect artifact_gate separately; the CLI exits nonzero when blocked.

Trusted commands are not sandboxed. Optional candidate execution requires a separate --allow-candidate flag and a locally available digest-pinned Docker image. Configure candidate with task, image, metric_names (exact finite numeric output keys), attempts (1–5), timeout (1–300 seconds), and required (default true). The model receives only the configured task and repair feedback. No private dataset mounts or host fallback. A failed required candidate blocks the run; resume retries the stage. Candidate output is explicitly exploratory and untrusted, not confirmatory evidence. Attempt limits apply per stage attempt, not globally across resumes. Start a new run when the stage order or frozen identity changes. Absolute command file hashes do not pin all dependencies or PATH executables. Review independence, real model execution, PDF quality and scientific validity are not established by the offline fixture. No automatic submission.


## Persistent attempt budget

Optional global_budget configuration counts model, trusted experiment and Docker candidate attempts across retries and resume. Set positive integer limits, e.g. {"model":30,"experiment":20,"candidate":3}. Keep the sibling <output>.budget.json with the checkpoint. Single workflow owner only; not a token, dollar, wall-time or concurrent execution limit. Live integration remains unverified.

## Validation and draft contract

The validation evaluator receives JSON with parameters, inputs, split and seed; writes metrics.json with split=validation and the configured finite metric. The bounded seeded parameter search records KEEP/DISCARD/CRASH and fixes the evaluator fingerprint. Configure the second experimental command to perform intended independent confirmation using the frozen package and validation ledger; never tune on test data. The escaped exploratory article uses CSV, SVG and local pgfplots; its basic renderer replaces non-ASCII text with question marks. Use the full-paper workflow for trusted official templates and publication-ready typography. The validation pattern draws on [autoresearch](https://github.com/karpathy/autoresearch); the staged writing/review workflow was informed by [Modex](https://github.com/N-allpass/modex-mh-agent). These are independent implementations. No external tool results are certified by offline fixtures.

The draft stage preserves a bounded, hash-checked observed-evidence packet for both independent review rounds and supplementary revision. Prefix-only or unavailable excerpts are explicitly marked. Changes to either editorial reference invalidate resumed research identity; start a new run when policy changes.

The standalone `experiment_search.run(config, inputs, out, runner=None, resume=True)` API resumes a frozen validation search. It replays the seeded proposal sequence and verifies recorded requests and metric hashes; completed trials are not rerun, an interrupted reserved trial counts as a crash, and the original wall-clock deadline includes downtime. Older ledgers without identity cannot resume. Single writer only; this is trial-boundary recovery, not mid-training checkpointing or automatic reuse across outer workflow attempts. No confirmation or reviewer response is cached. A crash before the request ledger is committed may require a new run; do not delete orphan artifacts silently.
