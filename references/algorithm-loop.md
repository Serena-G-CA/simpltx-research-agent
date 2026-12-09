# Algorithm revision and arbitration

The algorithm command accepts a task, trusted model command and trusted evaluator command. The model receives previous code and validation feedback. The evaluator receives a candidate path and split and must isolate execution, compute the score independently, and never expose confirmation data during validation. The engine itself is not a sandbox. Both external execution permissions are required.

The review arbitration module collects separate reviewer responses and verifies exact evidence quotations in the judge's output. Unsupported decisions remain unresolved. It is an importable API, not an independent scientific truth detector.

Tests use deterministic callbacks; no GPT/Claude comparison or GPU training is claimed.
