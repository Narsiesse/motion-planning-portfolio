# Safety-buffer dynamic actor — prediction (3050 seat)
Registered Dec 20, 2026, BEFORE the seat run.

Base run (Dec 20, 2026, dynamic-results.json): reached B7, 57 steps,
54 replans, 3 waits, 0 collisions, min ego-actor distance **1.0 m** —
exactly adjacent, zero margin beyond the 1-cell ring. That zero
margin is the finding this iteration answers.

One variable: safety buffer **1 cell -> 2 cells** around the actor.
Same yard, same gate->B7 route, same actor (x=35, y2->33, then
parked), same replan-every-step A*, same checker. Ego never waits
inside the buffer (waiting inside a 2-cell buffer lets the actor
drive into ego — desk-checked collision); if the buffer reaches
ego, the planner moves ego out instead of holding.

Prediction: **min ego-actor distance > 1.0 m**, B7 reached,
0 collisions, 0 static-blocked hits. Waits and steps graded as the
cost side of the trade (more margin may cost steps/waits).
Fail bar: min distance <= 1.0 m, any collision, or no reach in
400 steps = prediction missed, reported as missed, bar not moved.

Fence: 1 m grid, 1-cell actor, perfect knowledge, replan every
step — margin in grid cells, not vehicle dynamics or perception.

HONEST LABEL: deterministic (no randomness). Desk smoke already
determines the seat numbers; the seat run is a reproduction
receipt on the 3050, not a falsification test. Desk smoke is NOT
the seat claim.
