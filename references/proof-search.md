# Exact polynomial verification

Run `python scripts/research_cli.py proof examples/polynomial-proof.json`.

The input describes a real polynomial goal >= 0, with optional polynomial assumptions >= 0. Terms contain exact rational coefficients and nonnegative integer powers. The checker supports nonnegative even monomials, nonnegative multiples of a single assumption, and explicit sums of squares multiplied by zero or one assumption. It checks polynomial equality exactly. A supplied certificate is a proposal until verified.

When no proof is available, a bounded rational grid can produce an exact counterexample. UNRESOLVED does not mean true or false. This does not cover arbitrary quantifiers, transcendental functions, probability theory or Lean theorem discovery.
