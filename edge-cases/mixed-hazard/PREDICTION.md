# Prediction — mixed actor + hazard interaction (registered Dec 20, 2026, before seat run)

Seat: 3050. One variable per comparison. Misses stand; bars do not move after the run.

## What is being tested

Two hazards that were each priced alone now arrive together, and the
question is whether their costs merely add or compound.

- **Ego:** gate (10,35) -> B7 (63,1), A* replan every step.
- **Hazard A — moving actor:** westbound along y=23 from x=71,
  1 cell/step, parks at x=5. Planner blocks the actor's current
  3x3 ring (reactive layer from the dynamic-actor build).
- **Hazard B — unmapped snowbank wall:** x=40, y=8..31, with one
  gap at y=22..24. Truth-only until the ego sensor (range 3.0 m)
  discovers a cell; then that cell plus a 1-cell buffer is blocked
  in the planner (sensor-correction layer from the stale-map build).
- Wall, gap, actor timing, and sensor range are **chosen scenario
  values**, labelled as such, not measured.

Arms: nominal (neither hazard) / actor only / snowbank only /
mixed greedy (both hazards, never waits by choice) / mixed wait
(both hazards, hold while the actor is in the gap corridor
|actor_x-40|<=4 and ego is approaching the gap) / mixed naive
(both hazards, no sensor correction, no actor ring — failing arm
kept to price the layers).

## Registered prediction

1. Each hazard alone is cheap: actor only and snowbank only each
   cost only a few steps over nominal, zero collisions/hits.
2. **Mixed greedy compounds super-additively:** interaction
   (mixed - actor - snowbank + nominal) >= 5 steps. Mechanism
   predicted: the actor's ring closes the snowbank gap at the
   crossing moment, and a greedy replan-every-step policy with no
   wait option reroutes around the wall end instead of holding.
3. **Waiting prices the compound:** the wait-at-gap policy buys
   back >= 5 steps versus mixed greedy, with <= 12 waits, and
   min ego-actor distance greater than greedy's (greedy squeezes
   past the actor; waiting keeps margin).
4. Zero collisions and zero static/snowbank hits in every
   corrected arm; mixed greedy min distance >= 1.4 m (a squeeze
   finding, not zero margin), wait arm min distance > greedy.
5. The naive arm fails (collisions + snowbank hits >= 1): without
   the correction/ring layers the compound hazard bites.

## Bars (checker-recomputed from traces)

- All corrected arms reach B7.
- Zero collisions, zero static + snowbank hits, corrected arms.
- Interaction >= 5 steps (super-additive).
- Mixed greedy min distance >= 1.4 m; wait min distance
  > greedy and >= 2.0 m.
- Wait policy buys back >= 5 steps vs greedy; waits <= 12.
- Discovery audit: every discovered cell was inside 3.0 m sensor
  range at discovery.
- Naive arm collisions + snowbank hits >= 1.

## Fence

Grid simulation, one actor, one chosen snowbank wall, reactive ring
only (no forecast tube in this build). Process evidence that
hazards compound and a wait policy prices the compound — not
hardware, field, or equivalence evidence. Next iteration named:
wait-vs-detour by predicted actor clear time (forecast tube),
then two actors.
