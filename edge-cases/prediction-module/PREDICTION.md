# Prediction — toy prediction module (registered Dec 20, 2026, before seat run)

Seat: 3050. One variable per comparison. Misses stand; bars do not move after the run.

## What is being tested

A moving obstacle crosses the ego route gate → B7. The planner replans A* every step.

- **Reactive arm:** planner blocks only the actor's current cell + 3×3 ring.
- **Prediction arm:** an alpha-beta tracker (α=0.6, β=0.3) filters noisy actor
  observations (σ_obs = 0.15 cell, seeded); the module forecasts the next H=4
  actor states at constant velocity, each with uncertainty
  σ_h = sqrt(σ_obs² + (h·σ_v)²), σ_v = 0.15 cell/step. The planner blocks the
  forecast tube (disc radius ceil(2σ_h) per forecast cell) plus the current ring.
  Ego may start inside the tube and plan out of it; it waits only if no path exists.
- **Straight scenario:** actor northbound x=35, y2→33, 1 cell/step, then parked.
- **Turn scenario:** actor northbound y2→24, turns east to x=47, north to y=33, parked.
  Same module, same planner — only the actor's maneuver changes.

True actor pose is checker-only. Forecasts are scored after a 5-step tracker
warm-up and only while the actor is still moving at t+h.

## Registered bars

1. All four arms (straight/turn × reactive/prediction) reach B7.
2. Zero collisions in every arm (same-cell, step-into, and swap-crossing all count,
   checker-recomputed from trace).
3. Zero static-blocked hits in every arm.
4. Straight + prediction: min ego–actor distance ≥ 2.0 m, and greater than the
   reactive arm's min distance. Prediction buys margin.
5. Straight + prediction: steps ≤ reactive steps + 10. Margin is not bought with
   an unbounded detour.
6. Straight forecast quality: mean error h=1 ≤ 0.35 cells; mean error h=4 ≤ 0.70
   cells; max error h=4 ≤ 1.25 cells.
7. Straight uncertainty honesty: 2σ coverage ≥ 0.85 at every horizon.
8. Turn degradation is measured, not hidden: mean error h=4 at least 2× the
   straight h=4 mean error, and 2σ coverage at h=4 ≤ 0.80. Constant velocity is
   predicted to break at the maneuver and under-cover; if it does not, that is
   also a result and the bar fails as registered.

## Fence

Grid simulation, one actor, chosen noise/uncertainty values, constant-velocity
forecast only. Process evidence for planning under uncertainty — not hardware,
field, or equivalence evidence. Next iteration if the turn bar fires as
predicted: maneuver-aware σ inflation on tracker-residual spikes, then multi-actor.
