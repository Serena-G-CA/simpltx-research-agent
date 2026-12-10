# File-level revision exercises

Two public, synthetic paper tasks with actual manuscript source, bibliography and CSV files. They test whether a revision changes the source correctly and preserves frozen evidence; they are development exercises, not real research results.

For each task, copy its input directory to a private candidate directory, give only the task instructions and input files to the evaluated assistant, and ask for a revised directory. Do not provide the grader or reference answer to it. Grade the result:

    python -m scripts.evaluation.paper_tasks grade numbers /path/to/candidate
    python -m scripts.evaluation.paper_tasks grade references /path/to/candidate

The grader checks the specific expected numerical statement at designated source markers, frozen CSV or bibliography bytes, and the literal LaTeX preflight. Manual review is still needed for scientific interpretation, prose quality and other claims. The public reference directories are examples, not blind results.

For a future matched model evaluation, freeze the same inputs, tools, time and token budgets; preserve all candidate files and failures. Have an independent blinded reader judge the revision beyond the automatic checks. Report each task, no claims of model parity from two tasks.
