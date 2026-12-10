# C — facts-only development task

Write a 130–180-word introduction excerpt for a robotics safety method. Use only the following information; do not invent numerical results or theorem guarantees.

- Visual observations are high-dimensional. A learned generative dynamics model allows reachability-based safety filtering in latent space.
- Training data cannot exhaustively cover safety-critical scenarios. Predictions under unfamiliar conditions may be confidently incorrect; both known and novel hazards may be missed.
- Epistemic uncertainty is a proxy for unfamiliar hazards, not a direct measurement of safety.
- A conformal procedure calibrates an uncertainty cutoff to detect unfamiliar model predictions. Reachability uses a state combining the latent representation and uncertainty.
- Vision-based manipulation experiments in simulation and on a Franka arm report preemptive intervention and safer actions within the model's familiar regime.
- The packet does not specify calibration assumptions, exact failure rates, or a universal guarantee.

Source abstract exposed; target full introduction not yet inspected. Same-model public exploration only.
