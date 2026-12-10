# Real-data research benchmark (public development track)

Two observed NIST StRD datasets, 136 total observations, four tasks, 11 numeric fields. CSV files are transcriptions of the original numerical observations, preserving order and column names. Certified values are transcribed separately; local independent formulas recompute and compare to them.

- Norris: ozone monitor calibration, 36 paired observations. Source: https://itl.nist.gov/div898/strd/lls/data/LINKS/DATA/Norris.dat ; certified reference: https://www.itl.nist.gov/div898/strd/lls/data/LINKS/v-Norris.shtml
- Michelso: 100 historical speed-of-light measurements. Source: https://www.itl.nist.gov/div898/strd/univ/data/Michelso.dat ; certified reference: https://www.itl.nist.gov/div898/strd/univ/certvalues/michelso.html

Run:
    python -m scripts.evaluation.benchmark verify
    python -m scripts.evaluation.benchmark prompts > /tmp/research-prompts.json
    python -m scripts.evaluation.benchmark grade --answers /path/to/answers.json

Submit an object mapping task IDs to numeric answer objects, one per task. The grader requires exact field sets and uses relative tolerance 1e-5, absolute tolerance 1e-8; a task passes only if every field passes. The two dataset families, not individual fields, are the independent units for any comparison. Public certified answers may appear in training data. This is a development track, not a hidden test or proof of general research ability. Do not send answer keys or reference implementation to evaluated agents. Store raw outputs, model version, budget and failures; never replace invalid model output with computed answers. Report both task-level and dataset-level outcomes. No model runs claimed by this release.

## Matched provider comparison

Copy templates/compare-config.json to a private config. Set exact provider model identifiers and commands, using environment variables for secrets. Then explicitly authorize calls:

    python -m scripts.evaluation.compare_models private-compare.json private-comparison --trials 1 --allow-provider-calls

Each provider gets the same four data tasks under two single-call conditions (base vs curated evidence-first prompt plus relevant knowledge card), randomized order, identical provider configuration and trial count. Eight calls per provider per trial. All failures remain in denominators; raw responses and input/output hashes are retained. This measures a limited single-call skill treatment, not the entire multi-agent pipeline or full installed skill. Match provider token limits and tool permissions; record external provider token usage and costs separately. No hidden holdout or confidence interval is claimed. Multi-agent compute-matched comparisons are future work.

For a completed comparison, run `python -m scripts.evaluation.compare_models --paired-report private-comparison/results.json` to report skill wins/losses, both-pass and both-fail outcomes by dataset family. The family macro delta is descriptive only; two datasets cannot support a robust cross-domain superiority claim.
