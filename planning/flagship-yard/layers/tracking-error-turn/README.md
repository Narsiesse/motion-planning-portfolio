# Tracking error on the turn — Yard A (FROBI)

Not run or explained
by him yet. The sprint's tracking work (Days
17–18) applied to the real yard: the follower
drives the driver's turn itself, and we measure
how far it drifts off the plan.

## The story

The planner hands over a route. The follower
drives it. The gap between where the plan says
the truck should be and where the follower
actually is — that gap is the tracking error.
Days 17–18 measured it on a small L-route in
cells. This layer measures it on the real turn,
in metres, on the whole yard.

The turn is the driver's preset from the planner
comparison: 168 steps, 166.82 m. East along the
gate road, the bend (his square — a 45-degree
arc, a 5-m straight, a 45-degree arc), south
down the east road, the bottom arc (R 10 m, his
fix, Nov 13), west along the apron, the
north turn (R 10 m, Nov 13), north to STOP.
Enter + turn only. No back-up — that is a
separate layer, not this one.

## What tracking error is

Plain words: how far the truck is from the
planned route, in metres. Zero is the ideal —
the follower exactly on the plan. In reality
there is always some error to adjust for. The
error is a signal, not the problem: it shows
the truck is off the path. The job is finding
WHY.

The follower is the sprint's follower: aim at
the plan point a few points ahead, turn toward
it (capped at 0.3 radians a step, about 17
degrees), drive 1 m, then take the push. The
push is 0.2 m north every step — a steady shove,
like a slope pushing the truck sideways. A
SIMULATION number, not a measured slope.
Without a push the error would be 0.00
everywhere, and there would be nothing to
measure. Speed is 1 m per step, constant.

## What changed from Days 17–18

Stated plainly, not hidden:

- The units are METRES now, not cells. The
  sprint yard was 20 x 12 cells; this yard is
  226 x 83 m on a 1-m grid. Speed 1 m/step,
  push 0.2 m/step, steer 0.3 rad/step — the
  same numbers, in metres.
- The plan is a SMOOTH route (straights and
  arcs), not a cell-centre polyline. The error
  is still measured the same way: distance to
  the nearest piece of the plan.
- The step cap is 400, not 25. The turn is
  167 m long; 25 steps would stop the truck
  on the gate road before the first turn.
- Look-ahead is a SETTING of the run now, not
  a fixed number in the code, so the same
  follower can run at 2 and at 4.
- The follower now says whether it REACHED
  STOP. The sprint follower stopped at the
  last waypoint or the cap; here reaching
  STOP is part of the result.
- The target point only moves FORWARD along
  the plan. The sprint follower aimed at the
  nearest plan point, but this route passes
  over its own road: the enter lane and the
  gate road are the same road (y = 35.5), so
  a plain nearest point would send the truck
  around the turn a second time. The follower
  still aims at the nearest point — but only
  from where it already is, onward. Without
  this, look-ahead 4 drove 400 steps and
  never reached STOP. That was the follower,
  not the plan.

## The turn, by part

Plan steps, from the build:

- east leg: plan steps 1 to 86
- bend arc 1: plan steps 87 to 91
- bend straight: plan steps 92 to 96
- bend arc 2: plan steps 97 to 101
- south leg: plan steps 102 to 102
- bottom arc: plan steps 103 to 118
- west leg: plan steps 119 to 141
- north turn: plan steps 142 to 157
- north leg: plan steps 158 to 168

## The follower fix — Nov 13 (the senior MPE fix list)

The senior MPE flag was: the follower cuts the
corner at the sharpest turn, and the biggest
errors sat there (0.57 m at look-ahead 2, 1.15 m
at look-ahead 4, both at the bottom arc on the
new plan). Two knobs were tried, one at a time,
on the new plan (bottom arc R 10 m):

- **Slow down through the arc — tried, WORSE,
  not baked in.** Half speed in a turn, push
  per step unchanged: look-ahead 2 went 0.57
  to 0.92 m, look-ahead 4 went 1.15 to 1.95 m.
  The push is per STEP, not per metre — slower
  means more steps through the turn, so more
  push per metre. Scaling the push by the speed
  (same push per metre) did not fix it either
  (0.56 m and 1.30 m). Slowing down is the
  wrong knob here.
- **Aim closer in a turn — the fix, baked in.**
  When the plan turns more than about 8 degrees
  between where the follower is and where it is
  aiming, the look-ahead is HALVED (2 becomes
  1, 4 becomes 2) and the follower aims at the
  nearer point instead. A turn needs a nearer
  aim point, or the follower cuts the corner.
  Result: look-ahead 2 went 0.57 to **0.50 m**,
  look-ahead 4 went 1.15 to **0.90 m** — and
  the biggest error moved OFF the turns
  entirely, onto the east leg (a straight).
  The bottom arc fell to 0.37 m (look-ahead 2)
  and 0.86 m (look-ahead 4); the north turn
  fell to 0.18 m and 0.62 m. The follower still
  reaches STOP, both runs.

## Verified run results

### Look-ahead 2

- Steps taken: 171
- Reached STOP: YES
- Biggest error: **0.50 m, at step 29**,
  at (38.99, 36.00), nearest plan point 28
  — the **east leg**
- Final error: 0.00 m
- Pavement: grass 0, curb 0

### Look-ahead 4

- Steps taken: 170
- Reached STOP: YES
- Biggest error: **0.90 m, at step 32**,
  at (41.99, 36.40), nearest plan point 31
  — the **east leg**
- Final error: 0.01 m
- Pavement: grass 0, curb 0

### Checker

- Look-ahead 2: tracking check PASS — every
  reported error matches the measure.
- Look-ahead 4: tracking check PASS — same
  measure, longer look.
- Doctored biggest error: FAIL — step 29:
  reported error 0.00, measured 0.50. The
  truck was off the plan at that step, and the
  checker measured it.
- Doctored summary: FAIL — claimed biggest
  0.10, measured biggest 0.50. The claim does
  not match the run.
- Jumping route: FAIL — step 0-1 jumps 86.00 m,
  from (10.50, 35.50) to (96.50, 35.50). 86 m
  in one step is not driving, it is teleporting.

## What the numbers say

- The biggest errors sit on the **east leg**
  now — a straight, not a turn. That is the
  fix working: the turn errors fell below the
  straight-leg error. The bottom arc is 0.37 m
  (look-ahead 2) and 0.86 m (look-ahead 4);
  the north turn is 0.18 m and 0.62 m. Before
  the fix the bottom arc was the worst place on
  the route (0.57 m and 1.06 m).
- The error on a straight is the PUSH, not the
  turning: the push shoves north 0.2 m every
  step, and on a long straight the steering
  lags it, so a steady error builds — about
  0.50 m at look-ahead 2 (east, west and gate
  legs all sit near it) and about 0.90 m at
  look-ahead 4. Zero tracking error is the
  ideal; in reality there is always some error
  to adjust for.
- Look-ahead 4's biggest error is still about
  twice look-ahead 2's: **0.90 m against
  0.50 m**. The same pattern as Days 17–18,
  where it grew from 0.64 to 1.47 on the
  L-route. Longer look-ahead cuts corners, so
  the error grows — on the turn, like on the
  L-route. The fix shrank both, it did not
  erase the gap.
- Look-ahead 4 still reached STOP, in one step
  fewer than look-ahead 2 (170 against 171).
  On the longer route the corner-cutting
  shortcut barely shows in the step count.
  That is the trade, measured, not guessed.
  Look-ahead 4's final error is 0.01 m now —
  it ends on the plan, not half a metre off.
- 0 grass, 0 curb, both runs. The follower
  stays on the pavement, like the plan.

## Limits

- The grid is a rough model, not a survey.
  B7 is approximate, not to scale.
- The follower is a simple steering rule, not
  a real controller. No PID, no MPC, no
  Stanley. This layer shows the ERROR, not a
  finished controller.
- The push is one fixed number, always north.
  Real slopes, wind and surfaces vary. On the
  south leg the push fights the truck head-on;
  on the east and west legs it shoves it
  sideways. That is a model of one push, not
  the yard.
- Speed is constant. A real truck slows for
  turns; this follower does not. Slowing down
  was tried (Nov 13) and made the error worse
  — the push is per step, so slower means more
  push per metre through the turn. The fix was
  aiming closer in a turn instead.
- The error is measured to the nearest point
  of the plan. That is a simple measure, and
  it is stated as such.
- THE TURN ONLY. Enter + turn. No back-up, no
  other yard, no new scenario.

## Study first — explain-back questions

Say it in your own words, after running:

1. Before the fix the error was biggest at the
   bottom arc (0.57 m). After the fix it sits
   on the east leg (0.50 m) — a STRAIGHT, not
   a turn. Why does a straight carry an error
   at all, and why did the turn errors fall
   below it?
2. Look-ahead 4 against look-ahead 2: did the
   biggest error grow or shrink — and did the
   follower still reach STOP? What does that
   say about looking further ahead on a turn?
3. The push is 0.2 m north every step. On which
   leg of the turn does that push help the
   follower, and on which leg does it fight it?
4. The checker re-measures every error. Why is
   that worth doing — what would a doctored
   report hide?
5. The fix was aiming CLOSER in a turn (halve
   the look-ahead), NOT slowing down. Slowing
   down was tried and made the error WORSE
   (look-ahead 2: 0.57 to 0.92 m). Why would
   going slower make the error bigger?

Then change one thing yourself and predict
before you run it: **look-ahead 3** — between
the two runs you already have. Does the biggest
error sit between the two you measured, or
somewhere else — and does the follower still
reach STOP? Answers are WITHHELD. Study first,
like a Lague episode. Predict before you run.
Explain after.

## Files

- `tracking-error-turn.ipynb` — the notebook
  (12 cells: leading markdown + 10 code +
  trailing markdown)
- `tracking-error-turn.py` — the twin, same
  code, same output
- `README.md` — this file
