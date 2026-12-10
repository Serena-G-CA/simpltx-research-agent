# Paired confirmation

Use one observation per independent experimental unit. Freeze the candidate, baseline, metric direction, practical margin and comparison family before accessing independent confirmation data.

Run `python -m scripts.mathematics.paired_inference confirmation.json`.

```json
{"split":"confirmation","comparisons":{"primary":{"direction":"max","margin":0,"rows":[{"unit":"dataset-a","baseline":0.7,"candidate":0.8},{"unit":"dataset-b","baseline":0.6,"candidate":0.65}]}}}
```

The tool reports the median signed gain, counts above and below the margin, exact one-sided conditional sign-test p-values (ties excluded), and Holm-adjusted p-values across the supplied family. The example is illustrative, not a real experiment.

The null is that, conditional on non-ties, the probability of exceeding the margin is at most one half. Independent units are required. Correlated seeds, windows or repeated observations must not be treated as independent units without justification. The split label is operator asserted; the tool cannot establish data independence, prevent prior test access or certify a scientific claim. Missing or failed experiments must be handled by a prespecified policy rather than silently removed.
