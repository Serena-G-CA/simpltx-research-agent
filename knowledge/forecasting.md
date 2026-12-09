# Forecasting and temporal evaluation

Define horizon, forecast origin, information set, target, data availability delay and unit of analysis. Use chronological splits, training-only transforms, and rolling-origin validation. Freeze hyperparameters before the final test. Separate direct multi-step, recursive, and rolling one-step evaluation; compare the same origins and horizons.

Baselines: last value, seasonal naive, appropriate linear/statistical model, and strong current methods under matched data and compute. Report MAE/RMSE with units; MAPE is unstable at zero and can distort comparisons. Define aggregation (macro versus micro) and missingness. For overlapping forecasts, use paired differences at appropriate independent series or time blocks; sensitivity to block length and small-cluster uncertainty matter.

For online switching, record when labels arrive and when choices are made. An oracle using future error is an upper bound, not a deployable policy. Separate predictive performance, latency, costs, availability and selection effects.

Adversarial checks: leakage through scaler, future covariates or rolling window; changing origins; tuned test; selection using unavailable labels; multiple horizons interpreted as independent. Recompute from timestamped predictions.

Source: Hyndman & Athanasopoulos, Forecasting: Principles and Practice, forecaster's toolbox: https://otexts.robjhyndman.com/fpp3/toolbox.html
