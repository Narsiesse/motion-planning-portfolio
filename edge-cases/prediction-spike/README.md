# Prediction residual-spike iteration — widen the tube when the tracker is surprised

Degraded-condition / planning-under-uncertainty study, Dec 21, 2026.
Generic wording; simulation only.

## The idea in plain words

The Dec 20 prediction module forecast where a moving obstacle will be
and kept the planner out of that forecast tube. Straight actor: margin
bought, uncertainty honest. Turning actor: constant velocity broke and
the stated uncertainty under-covered the truth (2σ coverage at h=4 was
0.657). The tracker knows it is being surprised — its residual, the
gap between observed and predicted position, spikes at the maneuver.
This iteration spends that signal: when the residual spikes, forecast
σ inflates with horizon and the tube widens; when the actor holds
course, residual stays under threshold and σ stays near the Dec 20
baseline (the actor stopping also spikes the residual — a stop is a
maneuver too). The trade is measured both
ways: turn coverage bought, straight margin/steps paid, waits paid.

## What runs

`run_prediction_spike.py` (pure stdlib, deterministic, seeded):

- Ego gate (10,35) → B7 (63,1), A* replan every step, same yard core
  as the other edge-case builds (`yard_core.py`, code unchanged;
  one source-name comment line scrubbed for generic wording).
- Four arms: straight/turn actor × baseline/spike σ. One variable:
  σ_eff_h = sqrt(σ_h² + (1.2 · spike_state · h)²),
  spike_state = max(0.85 · spike_state, max(0, residual − 0.60)).
- Independent checker recomputes collisions (incl. swap-crossing),
  static hits, min distance, steps from traces; forecast error / 2σ
  coverage from recorded forecasts vs the true actor path; and audits
  every recorded σ against its arm's registered formula. Baseline
  arms must reproduce the Dec 20 anchors (turn coverage h=4 0.657;
  straight 3.61 m / 59 steps) or the comparison is void. True pose
  is checker-only.

Bars are registered in `PREDICTION.md` before the seat run. Results
land in `prediction-spike-results.json` next to the runner.

## Fence

Grid simulation, one actor, one seed, chosen values, constant-velocity
forecast centres. Parameters chosen at desk on this deterministic
scenario; seat run is reproduction, not an independent sample.
Process evidence, not hardware/field/equivalence evidence.
