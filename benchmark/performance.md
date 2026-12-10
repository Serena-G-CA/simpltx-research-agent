# Performance refactor (2026-12-10)

Design references: [BM25S](https://github.com/xhluca/bm25s) (sparse scoring), [scikit-learn feature extraction](https://github.com/scikit-learn/scikit-learn/blob/main/doc/modules/feature_extraction.rst) (sparse term counts), [Optuna GridSampler](https://github.com/optuna/optuna/blob/master/optuna/samplers/_grid.py) (track visited configurations). Independently implemented, no vendored upstream code or new dependency. SIMPLTX is not a full BM25S or Optuna implementation.

Synthetic microbenchmark in a Python 3.13.5 Linux container: seeded vocabulary of 3,000 terms, 80 sampled terms/document, five queries of 20 distinct terms, seed 17; three batches per implementation, median wall time. Compared previous BM25 implementation with proposed query-term postings; full ordered ranking identical for all ten queries.

| Documents | Previous seconds / 5 queries | Sparse seconds / 5 queries | Speed ratio |
| --- | ---: | ---: | ---: |
| 1,000 | 0.11339 | 0.07877 | 1.44 |
| 10,000 | 1.20224 | 0.81880 | 1.47 |

Timing includes tokenization and constructing temporary postings per query, excludes file IO and model calls. Not a persistent index or an end-to-end speedup; actual results depend on corpus, hardware and query length. Unit tests compare ranking against dense reference across randomized fixtures. The one-coordinate search now enumerates unique unseen neighbors, uses the seeded RNG to choose one, and records local exhaustion. It removes bounded blind retries but does not establish a global optimum or equal trajectories across versions; use a fresh experiment for comparison. No timing measurement for model or optimizer performance.

## Upstream design review 002

- [AI Scientist v3](https://github.com/SakanaAI/AI-Scientist-v3): separate investigation, ablations, sealed final evaluation, post-hoc analysis and manuscript audit. Existing validation/confirmation distinction retained; no claim of a sealed evaluator implementation.
- [LangGraph](https://langchain-ai.github.io/langgraph/how-tos/use-functional-api/), [DVC](https://doc.dvc.org/user-guide/pipelines/running-pipelines), [Ray Tune](https://docs.ray.io/en/latest/tune/tutorials/tune-trial-checkpoints.html): replay durable results only for matching inputs/configuration and verify artifacts. Implemented trial-boundary validation recovery; no distributed scheduler or mid-training checkpoint support.
- [DSPy](https://dspy.ai/3.1.3/tutorials/cache/): distinguish replay from independent rollouts. Defer shared model response caching to avoid contaminating review and evaluation.
- [SymPy](https://docs.sympy.org/latest/modules/polys/domainsintro.html): aggregate rational coefficients by exponent tuple before constructing a polynomial; no repeated symbolic expression addition. [Lean](https://lean-lang.org/doc/reference/latest/Axioms/): compiler pass is not an axiom-free proof; existing scope remains.
- [FAISS](https://github.com/facebookresearch/faiss/wiki/Guidelines-to-choose-an-index): index build cost and exact/approximate retrieval tradeoffs. Keep current exact cosine for small catalog; defer optional FAISS until measured large-corpus demand.

Independent implementation; no copied upstream code or new runtime dependency. No measured elapsed speedup or live model savings claimed in this round. Recovery tests use a trusted fixture, not real training.
