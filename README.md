# SIMPLTX Research Agent

**Evidence first. Research that survives scrutiny.**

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

```mermaid
flowchart LR
    A[Task and artifacts] --> B[Route and plan]
    B --> C[Evidence ledger]
    C --> D[Research or execution]
    D --> E[Adversarial audit]
    E -->|Fix or narrow| D
    E -->|Supported| F[Verified deliverables]
```

| Component | Role |
|---|---|
| SKILL.md | Routing, behavioral contract, gates |
| references/ | Six specialized research workflows |
| templates/ | Evidence ledger, run manifest, review report |
| scripts/audit.py | Deterministic structural and evidence-artifact checks |
| evals/ | Fixed synthetic test cases and scoring rubric |
| tests/ | Automated regression tests for audit tooling |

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
