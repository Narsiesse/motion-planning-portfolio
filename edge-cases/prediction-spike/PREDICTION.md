# Prediction — residual-spike sigma inflation (registered Dec 21, 2026, before seat run)

Seat: 3050. One variable. Misses stand; bars do not move after the run.

## What is being tested

Dec 20 result this iterates on: constant-velocity forecast covered the
straight actor (2σ coverage h=4: 1.0, min distance 3.61 m) and broke at
the turn (coverage h=4: **0.657**). The tracker residual (innovation:
observed minus predicted position) spikes when the actor maneuvers.
This build asks: does inflating forecast σ when the residual spikes
buy turn coverage back, without costing the straight case materially?

- **Baseline arm:** Dec 20 module unchanged. α=0.6, β=0.3 tracker,
  σ_obs=0.15 cell seeded noise, H=4, σ_h = sqrt(σ_obs² + (h·σ_v)²),
  σ_v=0.15. Planner blocks forecast tube (disc radius ceil(2σ_h))
  plus current 3×3 ring, replans A* every step gate → B7.
- **Spike arm:** one variable — σ_eff_h =
  sqrt(σ_h² + (1.2 · spike_state · h)²), where
  spike_state = max(0.85 · spike_state, max(0, residual − 0.60)).
  Threshold 0.60 cell = 4·σ_obs. Same tracker, same forecast centres,
  same tube rule, same seed, same straight/turn actor paths.
- Ego may start inside the tube and plan out of it; waits only if no
  path exists. True actor pose is checker-only. Forecasts scored
  after 5-step warm-up, only while actor still moving at t+h.

## Registered bars

1. All four arms (straight/turn × baseline/spike) reach B7.
2. Zero collisions and zero static-blocked hits in every arm
   (checker-recomputed from trace, swap-crossing counts).
3. Sigma-formula audit: every recorded σ matches its arm's registered
   formula from its recorded spike_state (checker-recomputed).
4. Baseline reproduces Dec 20 anchors: turn coverage h=4 = 0.657,
   straight min distance 3.61 m in 59 steps. If not, the
   one-variable comparison is void and the bar fails.
5. Forecast centres unchanged: mean error per horizon identical
   baseline vs spike, both scenarios. Only σ moves.
6. Spike actually fires in the turn scenario: max spike_state > 0.5.
7. **Turn spike coverage h=4 ≥ 0.85** (from 0.657 baseline), greater
   than baseline, and ≥ 0.85 at every horizon.
8. Straight spike min distance not worse than baseline − 0.5 m, and
   ≥ 2.0 m. Margin not materially worse.
9. Steps cost bounded and reported: straight spike ≤ baseline + 5,
   turn spike ≤ baseline + 10. Waits and min-distance trade reported
   either way.

## Fence

Grid simulation, one actor, one seed, chosen noise/uncertainty/spike
values, constant-velocity forecast centres. Parameters were chosen at
desk on this deterministic scenario; the seat run is reproduction on
the 3050, not an independent sample. Independence test is a later
build: parameters held fixed across new seeds/turn geometries.
Process evidence for planning under uncertainty — not hardware,
field, or equivalence evidence. Next iteration: multi-actor.
