# Exact mathematical checks

Use scripts/mathematics/verify_math.py with templates/math-checks.json for supported exact rational calculations. No expression evaluation or arbitrary code is accepted. Numbers must be integers or rational/decimal strings; polynomial coefficients are in ascending power order, rejected p-value indices are zero-based.

    python -m scripts.mathematics.verify_math templates/math-checks.json

Supports products of univariate polynomials, BH and Holm step procedures, and split-conformal finite-sample quantile rank. A failed check falsifies the supplied expected arithmetic. A passed check validates only that arithmetic, not the paper's proof, p-value validity, dependence conditions, exchangeability, or general theorem. A mathematical claim outside these supported forms requires actual proof or a suitable independent verifier. Never describe this tool as Lean or SymPy integration.
