# Safe control, robotics and RL

For a control-affine system xdot=f(x)+g(x)u, a typical relative-degree-one CBF condition on h is L_f h + L_g h u >= -alpha(h). State the safe set, regularity, class-K conditions, feasibility, admissible input set and initial condition. Continuous-time forward invariance does not automatically imply sampled-data safety under delay or discretization. Higher relative degree needs separate treatment. A soft slack may weaken a hard safety constraint.

Audit: compare nominal controller, safety filter, matched intervention baseline, and failure cases. Report collision or violation severity, constraint feasibility, task success, intervention frequency, time-to-goal and deadlock. Distinguish safety from liveness. Vary density, initial conditions, disturbances, actuation and observation delay; use paired scenarios with independent seeds. Avoid treating robot-time steps as independent episodes.

For RL, report training and evaluation budget, seed distribution, exploration, checkpoint selection and all failures. Separate environment resets, held-out scenario families and policy tuning; avoid selecting best seeds.

Sources:
- Ames et al., Control Barrier Functions: Theory and Applications (2019): https://arxiv.org/abs/1903.11199
- Henderson et al., Deep Reinforcement Learning that Matters (2018): https://arxiv.org/abs/1709.06560
