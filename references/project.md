# Persistent research projects

For substantial work, keep a private project directory separate from the public skill repository. Save a plan based on templates/project-plan.json, then initialize a task ledger:

    python -m scripts.core.project init /path/to/project/state.json /path/to/project/plan.json

Use stable task IDs, explicit dependencies, objective and testable acceptance criteria. Keep the plan small and split high-risk claims into independent tasks. Before resuming, run status and verify; inspect the original evidence, not just the status label. Record RUNNING before executing, BLOCKED or FAILED with the reason, and DONE only when the acceptance criterion has been checked and supporting files are supplied. DONE is immutable; revise with a new version of the project rather than rewriting past evidence. Preserve old artifacts. The ledger is single-writer and local, not an autonomous scheduler.

    python -m scripts.core.project advance /path/to/project/state.json inspect RUNNING --note "Inspect inputs"
    python -m scripts.core.project advance /path/to/project/state.json inspect DONE --note "Inventory inspected" --evidence inventory.md
    python -m scripts.core.project verify /path/to/project/state.json

Evidence paths are relative to the state directory. Hash validation detects changed recorded artifacts, not fabricated evidence or incorrect conclusions. Keep credentials and unpublished data out of shared repositories.

For an explicitly authorized local command, record observed exit status and logs:

    python -m scripts.core.record_run /path/to/project smoke-001 --timeout 60 -- python -c "print('smoke test')"

Review commands before execution. This tool is not a sandbox and does not sanitize arbitrary programs; it executes only the command explicitly supplied by the caller. The generated manifest records process logs, not dataset provenance or substantive results; add those separately using the research run manifest. Do not confuse exit code zero with scientific validity.
