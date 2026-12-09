# SIMPLTX Research Agent

**Evidence first. Research that survives scrutiny.**

Version 0.4.0 — auditable research lab.

A portable agent skill for rigorous ML, statistics, AI and robotics research. It turns a model with available research tools into a structured collaborator: investigate, derive, implement, test, challenge, revise and deliver. No proprietary model or API key is required by the skill itself.

## Quick start

For an Agent Skills-compatible host, clone or download this repository and install the repository directory as a skill using the host's documented installation procedure. The directory must retain SKILL.md, references/ and templates/. For a normal chat, upload SKILL.md and the relevant references, or provide the repository URL if the host has GitHub access, and ask it to read them before starting. A URL alone does not guarantee the files were read.

```bash
git clone https://github.com/Serena-G-CA/simpltx-research-agent.git
cd simpltx-research-agent
python -m unittest discover -s tests -v
python scripts/audit.py skill .
```

Example prompts:
- "Use SIMPLTX Research Agent. Audit this manuscript for ICML; identify decisive gaps and produce a prioritized experiment plan."
- "Use SIMPLTX. Prove the theorem or find a counterexample, state all assumptions, and check boundary cases."
- "Use SIMPLTX. Run the experiments you can actually execute, preserve raw logs, and write the evidence-backed results section."
- "Use SIMPLTX. Reproduce Table 2 from the run artifacts; report every discrepancy."

## Architecture

![Research architecture: design, execution, verification and persistent state](docs/figures/architecture.svg)

*Figure 1. Research architecture. Editable [SVG source](docs/figures/architecture.svg) and [figure design system](docs/figures/STYLE.md).*

| Component | Role |
|---|---|
| SKILL.md | Routing, behavioral contract, gates |
| references/ | Six specialized research workflows |
| templates/ | Evidence ledger, run manifest, review report |
| scripts/audit.py | Deterministic structural and evidence-artifact checks |
| scripts/project.py | Persistent task DAG, status transitions and evidence verification |
| scripts/record_run.py | Explicit local command execution and process log capture |
| knowledge/ | Curated domain cards and retrieval |
| scripts/debate.py | Five-call review with blind solver |
| scripts/verify_math.py | Exact rational calculations |
| scripts/verify_debate.py | Transcript and role visibility audit |
| benchmark/ | Public real-data tasks and matched provider evaluation |
| evals/ | Fixed synthetic test cases and scoring rubric |
| tests/ | Automated regression tests for audit tooling |

## Persistent research workspace

For longer projects, use the local task ledger and command recorder. Python 3.10+; standard library only. Keep research files outside this public repository.

```bash
mkdir -p research-work
cp templates/project-plan.json research-work/plan.json
python scripts/project.py init research-work/state.json research-work/plan.json
python scripts/project.py status research-work/state.json
python scripts/project.py advance research-work/state.json inspect RUNNING --note "Inspect sources"
python scripts/record_run.py research-work smoke-001 --timeout 60 -- python -c "print('smoke test')"
python scripts/audit.py run research-work/smoke-001/manifest.json
# Once an actual inventory has been produced and inspected:
# python scripts/project.py advance research-work/state.json inspect DONE --note "Reviewed inventory" --evidence inventory.md
python scripts/project.py verify research-work/state.json
```

The ledger enforces dependency ordering, legal state transitions, immutable completed tasks and hashed evidence. Resume by inspecting status and verifying the recorded files. This is a single-writer local ledger, not a multi-agent runtime. The recorder executes an explicitly supplied command without a shell and retains stdout/stderr; it is not a sandbox or a complete experiment tracker. See [project mode](references/project.md).

## Domain knowledge, adversarial review and real-data benchmark

```bash
python scripts/knowledge.py "conformal prediction and FDR"
python scripts/benchmark.py verify
python scripts/benchmark.py prompts
```

The knowledge library contains five curated methodological cards; retrieval is keyword-based, not a live literature search. Sources and limitations are linked in each card.

The optional adversarial workflow makes five separate provider invocations: author, blind solver, critic, revision, judge. Copy templates/debate-config.json to a private file, set explicit model IDs and provider commands, configure credentials through environment variables, review provider privacy and cost, then run:

```bash
python scripts/debate.py task.txt private-config.json private-output --allow-provider-calls
```

See [adversarial review](references/adversarial.md) for provider integration and caveats. A command adapter can target different providers through user-supplied wrappers. The included HTTP bridge supports compatible chat-completions endpoints only; it does not include a native Anthropic adapter. Tests use local fixtures, not live models.

The [real-data benchmark](benchmark/README.md) includes two NIST datasets and certified numerical reference values. Its public development cases and mock agent tests do not establish cross-model superiority. Keep a genuinely held-out benchmark for future claims. The optional scripts/compare_models.py runner performs randomized, matched single-call base versus evidence-first knowledge-augmented comparisons; see the benchmark README for explicit provider authorization and limitations.

![Independent adversarial review: separate candidate and blind solver, critic, revision, judge](docs/figures/adversarial-review.svg)

*Figure 2. Five-call adversarial review. The two initial solvers do not see each other's outputs.*

## Independent verification

```bash
python scripts/verify_math.py templates/math-checks.json
python scripts/verify_debate.py private-output
python scripts/paired_report.py private-comparison/results.json
```

Exact rational checks cover polynomial products, BH/Holm rejection sets and conformal quantile ranks. Transcript validation checks recorded input/output hashes and blind-role visibility for new v0.4 runs. The paired report summarizes wins, losses and ties by dataset family. None of these verifies an arbitrary theorem, authenticates provider identity, or proves superiority over another model.

## Verify a run

Copy templates/run-manifest.json to your project, fill actual metadata and file hashes, and run:

```bash
python scripts/audit.py run /path/to/project/run-manifest.json
python scripts/audit.py claims /path/to/project/claim-ledger.csv
```

Structural checks do not establish truth, scientific novelty, or successful reproduction. Human or independent model review is still necessary. Run manifests use relative paths within their directory. No run marked NOT_RUN is counted as successful.

## Evaluation

See evals/README.md. The benchmark is an unscored initial suite, not proof of parity with Claude or any other model. Compare the same model with/without the skill using identical tools, budgets, inputs, and blinded grading.

## Limitations

The skill cannot override host policies or acquire missing tools, compute, credentials, or context. It does not autonomously run a model or guarantee publication. Do not upload private manuscripts or datasets to this public repository.

## License

License not yet designated by the repository owner. No additional redistribution rights are implied.
