# Execution kernel

The unified research workflow composes these execution primitives; they can also be used separately.

- sandbox_candidate.py: explicitly configured model command generates or repairs Python; a pinned, locally available Docker image runs it without networking or writable host mounts. Syntax checks are not security checks. No host fallback. Docker is not a hardened sandbox against hostile code; use a disposable dedicated machine. No scientific claims follow from JSON output.
- checkpoint_workflow.py: Python API accepting named stage functions with an explicit acceptance contract. Successful stage outputs are hashed and checked before resume; failed attempts are preserved. Single writer only.
- paper_build.py (artifact gate): checks declared artifact hashes and review/build status; it cannot certify science. supplements.py executes only operator-preauthorized named commands requested by reviewers; unknown requests are ignored, and results require scientific review. No reviewer text becomes executable code.
- examples/synthetic-study/run.py: actual deterministic numerical computation with independent synthetic validation/test data, selection and evidence-derived report artifacts. This is a pipeline demonstration, not a complete LLM-authored paper or comparative model benchmark.

Run the public example:
```sh
python examples/synthetic-study/run.py /tmp/simpltx-demo
```

Candidate config contains model_command (trusted argv), task, image (locally installed digest-pinned image), attempts and timeout. Execute only with --allow-execution. Model input may be sent to the configured provider. Docker is optional and not exercised by ordinary unit tests.

Use full-paper.md for the current evidence-bound PaperFig and official-template assembly. Do not claim venue compliance from a generic report.
