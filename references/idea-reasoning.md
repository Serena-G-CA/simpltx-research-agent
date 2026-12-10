# Idea reasoning: mechanism before architecture

Use these as search directions, not mandatory contributions or a score to maximize.

1. Reconstruct the precise decision or estimand, the information available at decision time, and the success condition. Ask whether the conventional formulation is itself the obstacle.
2. Identify the limiting assumption or invariant. For each candidate mechanism, ask what must remain true for the desired guarantee. Seek a minimal counterexample to the obvious extension; identify a weaker sufficient condition, a new representation, or a separation of roles that removes the obstacle. Do not assert a theorem before proving it.
3. Explore distinct research levels: problem formulation, information/representation, theoretical mechanism, algorithm, and evaluation. Compare against a simple matched baseline; do not default to adding an architecture module or combining two named methods.
4. If the scientific question cannot be answered by the existing data or benchmark, redesign the observation or evaluation protocol before optimizing the model. Examine temporal leakage, selection, confounding, coverage, data diversity and generalization. Separate measurement validity from model performance.
5. Derive a minimal implementable mechanism, then a stronger variant only if needed. Specify what a simple alternative misses, what the new mechanism enables, and the decisive counterexample or low-cost test. Preserve alternative proposals that solve the problem differently.
6. Treat resource limits as a possible decision variable, not automatically as fixed input. Ask whether the number, order, timing, allocation or stopping of costly observations or actions can be optimized. Define the full cost (upfront and downstream), compare to a fixed-budget baseline or oracle, and check whether adaptivity invalidates the original guarantee. A stopping rule is only one possible mechanism; do not use it without a relevant sequential decision problem.
7. Challenge the strongest candidate against actual competing research. Record novelty risk, mathematical obligations, falsification condition, data and resource budget. Do not turn an unresolved question into a claimed breakthrough.

Do not imitate a reference paper's specific algorithm merely because it was published. A different valid solution may be stronger. Use empirical reconstruction failures to refine these directions on development cases; keep evaluation cases and references separate.
