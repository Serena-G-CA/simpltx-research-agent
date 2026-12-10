# Performance refactor (2026-12-10)

Design references: [BM25S](https://github.com/xhluca/bm25s) (sparse scoring), [scikit-learn feature extraction](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/feature_extraction.rst) (sparse term counts), [Optuna GridSampler](https://github.com/optuna/optuna/blob/master/optuna/samplers/_grid.py) (track visited configurations). Independently implemented, no vendored upstream code or new dependency. SIMPLTX is not a full BM25S or Optuna implementation.

Synthetic microbenchmark in a Python 3.13.5 Linux container: seeded vocabulary of 3,000 terms, 80 sampled terms/document, five queries of 20 distinct terms, seed 17; three batches per implementation, median wall time. Compared previous BM25 implementation with proposed query-term postings; full ordered ranking identical for all ten queries.

| Documents | Previous seconds / 5 queries | Sparse seconds / 5 queries | Speed ratio |
| --- | ---: | ---: | ---: |
| 1,000 | 0.11339 | 0.07877 | 1.44 |
| 10,000 | 1.20224 | 0.81880 | 1.47 |

Timing includes tokenization and constructing temporary postings per query, excludes file IO and model calls. Not a persistent index or an end-to-end speedup; actual results depend on corpus, hardware and query length. Unit tests compare ranking against dense reference across randomized fixtures. The one-coordinate search now enumerates unique unseen neighbors, uses the seeded RNG to choose one, and records local exhaustion. It removes bounded blind retries but does not establish a global optimum or equal trajectories across versions; use a fresh experiment for comparison. No timing measurement for model or optimizer performance.
