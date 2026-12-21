# Prediction — multi-actor (registered Dec 21, 2026, before seat run)

Seat: 3050. One variable vs the Dec 21 residual-spike build: actor
count. Misses stand; bars do not move after the run.

## What is being tested
Spike build seat PASS: turn coverage h=4 0.657 -> 0.857, 58 steps,
min distance 5.83 m, one actor. This build adds a second actor and
asks: does per-actor tracking + spike-inflated tubes still hold
coverage, margin and zero collisions when the planner must block
the union of two forecast tubes?

- Actor A: identical turn actor, tracker, noise seed as spike build.
- Actor B (new): southbound x=55, y=28 -> 4, 1 cell/step, then
  parked, crossing the ego gate->B7 corridor. Own tracker, own
  residual-spike state, seed = actor A seed + 1.
- Arms: single_spike (anchor), multi_baseline (both actors, Dec 20
  sigma), multi_spike (both actors, spike sigma). Planner blocks
  union of tubes (disc radius ceil(2 sigma)) + both 3x3 rings,
  replans A* every step gate -> B7. True poses checker-only.
  Forecasts scored after 5-step warm-up, only while that actor is
  still moving at t+h.

## Registered bars
1. All three arms reach B7.
2. Zero collisions (any actor, swap-crossing counts) and zero
   static-blocked hits in every arm, checker-recomputed.
3. Sigma-formula audit passes for every actor/arm.
4. Anchor: single_spike reproduces spike seat result — coverage
   h=4 0.857, 58 steps, min 5.83 m — or comparison is void.
5. Multi forecast centres unchanged baseline vs spike: mean error
   per horizon identical for both actors. Only sigma moves.
6. Multi_spike coverage h=4 >= 0.85 for both actors.
7. Multi_spike min distance to nearest actor >= 1.41 m.
8. Steps bounded/reported: multi_spike <= single_spike + 20 and
   <= multi_baseline + 10. Waits/min trade reported either way.

## Fence
Grid simulation, two actors, one seed pair, chosen values,
constant-velocity forecast centres, independent trackers with
actor identities given (no data-association problem). Scenario
chosen at desk; seat run is reproduction, not an independent
sample. Process evidence for planning under uncertainty — not
hardware, field, or equivalence evidence. Next: parameters held
fixed across new seeds/geometries (independence test).
