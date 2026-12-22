# Prediction — registered before seat run
Probabilistic prediction vs deterministic constant-velocity (CV) rule baseline.
400 synthetic trials (pedestrian / cyclist / oncoming), 4 s horizon, seed 20261221.
World intent distribution (continue .55 / stop .20 / turn .125+.125) is shared
with the Monte Carlo predictor by design — that is the calibration premise being
tested, not a learned model.

Bars:
1. MC best-of-K minFDE < CV FDE on maneuver trials, and overall.
2. MC 90% region coverage calibrated: 0.80–0.98.
3. Conflict-zone Brier: MC < deterministic rule, and MC < unimodal Gaussian.
4. Yield decision: a probability threshold exists with near-misses <= rule
   AND false yields < rule; threshold sweep shows the tradeoff direction.
5. Independent checker recount from raw trial rows.

Miss stands if any bar fails on the seat. Desk-chosen parameters; seat = reproduction.
