# Mathematical reasoning and optimization

Proof protocol: restate quantifiers, domains, assumptions, objects and conclusion; construct the dependency graph; prove each lemma or mark OPEN. Start with n=1, zero noise, equality, degenerate distributions, boundary of feasible set and adversarial examples. Distinguish necessity, sufficiency and equivalence.

Common failure patterns:
- Pointwise convergence does not imply uniform convergence: f_n(x)=x^n on [0,1] is a counterexample. Uniform convergence may follow from appropriate compactness and equicontinuity conditions, not compactness alone.
- Exchanging limit, sum, expectation, supremum or derivative requires justification (e.g. dominated convergence with integrable domination).
- A stationary point is not a global optimum without suitable structure. KKT necessity requires constraint qualification; sufficiency requires appropriate convexity.
- A high-probability event for a fixed candidate may not survive adaptive selection. Establish simultaneous or conditional validity.
- A simulation, symbolic check or grid search is not a proof over a continuous domain.

Proof output: precise statement, lemmas, proof, constants, boundary cases, counterexample to a stronger claim, open steps. Numerical tests can falsify a universal claim but cannot certify all instances.
