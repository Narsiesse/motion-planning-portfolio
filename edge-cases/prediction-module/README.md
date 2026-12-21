# Toy prediction module — forecast a moving obstacle, plan under it

Degraded-condition / planning-under-uncertainty study, Dec 20, 2026.
Generic wording; simulation only.

## The idea in plain words

A planner that only sees where a moving obstacle *is* reacts late: it keeps
nearly the minimum distance and finds out about the crossing when it is already
in it. A prediction module forecasts where the obstacle *will be* over the next
few steps, with an uncertainty that grows with horizon, and the planner keeps
out of that forecast tube. The trade is measured both ways: margin bought,
steps paid, forecast error, and whether the stated uncertainty actually covers
the truth — including when the obstacle maneuvers and constant velocity breaks.

## What runs

`run_prediction.py` (pure stdlib, deterministic, seeded):

- Ego gate (10,35) → B7 (63,1), A* replan every step, same yard core as the
  other edge-case builds (`yard_core.py`, unchanged copy).
- Actor observations are noisy (σ = 0.15 cell). Alpha-beta tracker
  (α=0.6, β=0.3) estimates position/velocity; constant-velocity forecast,
  horizon 4 steps; σ_h = sqrt(0.15² + (0.15h)²) cells.
- Four arms: straight/turn actor × reactive/prediction planner. One variable
  per comparison.
- Independent checker recomputes collisions (incl. swap-crossing), static
  hits, min distance, steps from traces, and forecast error / 2σ coverage
  from recorded forecasts vs the true actor path. True pose is checker-only.

Bars are registered in `PREDICTION.md` before the seat run. Results land in
`prediction-results.json` next to the runner.

## Fence

Grid simulation, one actor, chosen noise/uncertainty values, constant-velocity
forecast only. Process evidence, not hardware/field/equivalence evidence.
