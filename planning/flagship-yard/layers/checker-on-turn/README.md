# Checker on the turn - Yard A (FROBI)

## The story

The truck drives in on the right-side enter lane, gate
open, daytime. Wide right turn, drives near the parked
trailers, hard right back into the yard, and stops in
the open area in front of B7. That is the whole job
here: enter and turn, START (10, 35) to STOP (63, 35).
The back-up into B7 is NOT in this layer.

The preset follows the drawing now - STOP facing
north, a straight south line-up and back-up, no east
leg. The old 238-step preset is history.

Three planners and the driver's own preset all claim
the turn works. The checker is the one that says
whether any of them is telling the truth.

## What the checker is, in plain words

A checker is a second pair of eyes. It does NOT trust
the planner, the preset, or the report. It re-adds
everything itself, step by step, and says PASS or
FAIL with the reason named.

For the turn it checks five things:

1. The route starts at the gate and ends at STOP.
2. Every step is one legal move on pavement.
3. The total re-adds: 168 steps, cost 1668 at 10
   per metre (length 166.82 m).
4. The articulation never goes over the working 50 -
   and it reports the measured peak: 34.9 degrees
   at step 101. The old 45 is kept visible: the
   peak passes both the old 45 and the working 50 -
   first over either limit: none.
5. The trailer never touches grass (0 corners) and
   never rides the curb (0 contacts).

The 50 limit is a line to judge against, not a wall:
the checker reports the measured angle as it is,
even past 50 - it does not clamp the angle. Grass
is the HARD line: a trailer corner on grass fails,
no matter the angle. The curb is the concrete edge
around the grass, 0.15 m wide: a corner within one
curb width of the edge rides the curb - a fail too.
His rule: no grass AND no curb riding.

The seed of this layer is the draft's check_route
(Days 4-7) and the comparison's combo check - the
same ideas, now in one place, for the turn only.

## The turn check

The driver's preset, through every check at once:

- Turn check PASS - 168 steps, length 166.82 m,
  cost 1668, worst articulation 34.9 degrees at
  step 101, grass 0, curb 0.
- First over the old 45: none.
- First over the working 50: none.
- Tractor grass 0, tractor curb 0.

## The planners' lane runs

A* and Hybrid A* run on the same yard, same start,
same goal - and the checker checks them the same
way as the preset.

- A* lane run: 53 steps, cost 530. Route check
  PASS. Combo PASS - worst 0.0 degrees, grass 0,
  curb 0. Footprint PASS - grass 0, curb 0.
- Hybrid lane run: 53 steps, cost 530, final
  heading E. Route check PASS. Combo PASS - worst
  0.0 degrees, grass 0, curb 0. Footprint PASS -
  grass 0, curb 0. Same cells as A*.

The lane run never turns at all - worst 0.0
degrees. What it misses is the job: it never goes
to the bays. The preset is a maneuver, not a trip
to a goal cell - the goal cell does not say what
the job is.

## Verified run results

Run by the builder, exit 0. Notebook outputs match
the .py outputs exactly. One figure (the turn drawn).

- GetDistance checks: 3 across, 1 up = 34; 2 across,
  2 up = 28.
- Preset: 168 steps, length 166.82 m, cost 1668.
- Turn check PASS - 168 steps, 166.82 m, cost 1668,
  worst articulation 34.9 degrees at step 101,
  grass 0, curb 0.
- A* lane run: 53 steps, cost 530, route check
  PASS, combo PASS (0.0 degrees), footprint PASS.
- Hybrid lane run: 53 steps, cost 530, route check
  PASS, combo PASS (0.0 degrees), footprint PASS.
- Fake 1 - doctored total: turn check FAIL -
  cost 1678, measured 1668.
- Fake 2 - doctored peak: articulation check FAIL -
  claimed peak 30.0 degrees, measured 34.9 degrees
  at step 101.
- Fake 3 - grass-cutting route (old one-arc bend,
  R 6): trailer check FAIL - trailer grass at step
  91, corner (87.82, 42.00), cell (87, 42). Grass
  corners 4, curb 0.
- Fake 4 - jumping route: route check FAIL - step 1
  jumps from (10, 35) to (12, 35), not one cell.
- Fake 5 - curb-riding route (wide arc, R 12): curb
  check FAIL - first curb at step 82, corner
  (75.27, 37.92), 0.08 m over the edge. Grass
  corners 3 - the curb contact sits on pavement,
  so the grass check did not count it.

## Limits - say them plainly

- Enter + turn only, NO back-up yet. The route is
  START to STOP only. The back-up into B7 comes
  later, on top of this layer.
- Grass is NO-DRIVE in this model, not just pricey.
  The checker and the planner both stay on pavement.
- The grid is a rough model, not a survey. B7 is
  approximate, not to scale. STOP is the open area
  in front of B7, not a measured line on the ground.
- The checker checks the MODEL, not the real yard.
  The north turn (R 10 m), the bottom arc (R 10 m),
  and the parking lot north of the gate road at
  STOP (x 60-67, y 38-39) are model guesses, not
  the driver's path. PC's spot (22 m long, 1 m
  clear of the lane edge) and the fence line are
  model guesses - his to confirm.
- The 50-degree limit is a line to judge against,
  not a wall - and not a measured coupling limit.
  Fifth wheels allow about 45-60 degrees; the
  working 50 is his call. The curb width, 0.15 m,
  is a modelling choice, not a measured curb.
- The trailer model centres the trailer on the
  route behind the tractor. It does NOT swing the
  trailer around the corner separately - on a
  corner the real trailer's rear swings wider, so
  this model is kinder than the real truck at a
  sharp corner. That is why the turn is built as
  arcs, not hops.

## Study-first explain-back questions

Questions only. Answers are WITHHELD. Study first,
like a Lague episode. Predict before you run. Explain
after, in your own words.

1. The checker does not trust the planner, the
   preset, or the report. What does it re-add
   itself - and what would happen if it trusted
   the reported total instead?
2. The turn's peak is 34.9 degrees at step 101.
   It passes both the old 45 and the working
   50. Why is 50 a line to judge against and not
   a wall - and what does the checker do if the
   angle goes past 50?
3. Fake 3 cuts the grass at the bend, Fake 5
   rides the curb. What does the curb check add
   that the grass check alone would miss?
4. A* and Hybrid both find the 53-step lane run,
   and the checker passes both - worst 0.0
   degrees, no grass, no curb. What does the
   lane run miss that the preset does - and what
   does that say about what planners minimise?
5. The checker checks the model, not the real
   yard. What is still a guess in this file -
   and what would you ask him to confirm before
   this file claims the numbers?

One-change exercise (answer WITHHELD): doctor ONE
number in the report yourself - the preset cost,
the peak, or the grass count - and predict what
the checker says before you run it.

## Files

- checker-on-turn.ipynb - the notebook, Colab
  route: download WITHOUT opening, Colab File >
  Upload notebook, pick the file, Run all.
- checker-on-turn.py - the twin. Notebook ==
  .py apart from the `# --- CELL ---` separators.
- README.md - this file.
