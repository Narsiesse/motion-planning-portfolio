# Behaviour layer - Yard A (FROBI)

## The story

The truck drives in on the right-side enter lane, gate
open, daytime. Wide right turn, drives near the parked
trailers, hard right back into the yard, and stops in
the open area in front of B7. That is the whole job
here: enter and turn, START (2, 10) to STOP (14, 6).
The back-up into B7 is NOT in this layer.

The planner already finds the route. But the planner
plans on a map, and the map does not change. The yard
does. PC moves, a person walks by, a combo comes out.
So the truck also needs to decide, step by step: GO
or WAIT. That is the behaviour layer.

## What the behaviour layer is, in plain words

A behaviour tree is a set of yes/no questions that
decides what to do next. The tree asks the questions
in order, every step, and the first answer that fits
wins.

- FALLBACK: try each branch in order until one works.
  "Try this; if it fails, try the next." The root of
  our tree is a fallback.
- SEQUENCE: do each step in order, and stop if one
  fails. "Do this AND this AND this - if any one
  fails, stop."

Our tree asks three yes/no questions, every step:

1. way_clear - is PC off the road south?
2. person_clear - is no person on the cell I am
   about to drive into?
3. oncoming_clear - is no oncoming combo on the
   cell I am about to drive into?

If any answer is no, the truck WAITS. If all three
are yes, the truck GOES. One exception: if the
oncoming combo is coming up the bend, the truck
steps aside into HOLD (16, 8), beside PC, and waits
there - because waiting on the bend road would block
the oncoming combo's way out.

Waiting is a decision, not doing nothing.

The seed of this layer is his own wait rules, from
Layers 1, 8 and 10: PC on the road means wait until
PC parks; one in, one out means wait beside PC; a
person or a truck going by means wait, then go. Here
they stop being hand-written presets and become one
tree that asks the same questions every step.

## The four scenarios

All four use the same planner route, PC parked: 20
steps, cost 208, from START (2, 10) to STOP (14, 6).
What changes is the behaviour on top of it.

- A - all clear. PC parked, no person, no oncoming
  combo. The tree says GO at every step.
- B - PC on the road at first. PC is on the bend for
  the first 5 steps, then parks. The truck waits at
  the gate until the way is clear.
- C - a person crosses the enter lane. The person
  stands on the grass beside the road, then crosses
  slowly at (10, 10) - on the road at times 6, 7
  and 8, then walks on south. The truck waits at
  (9, 10) until the crossing is clear.
- D - an oncoming combo comes out. The combo waits
  at STOP until time 14, then drives out the way it
  came in - up the bend road and west along the top
  road to the gate. Our truck drives in at the same
  time, steps aside into HOLD (16, 8) beside PC,
  waits there, then returns to the bend and goes on
  to STOP.

## Verified run results

Run by the builder, exit 0. Notebook outputs match
the .py outputs exactly.

- GetDistance checks: 3 across, 1 up = 34; 2 across,
  2 up = 28.
- Scenario A: 20 drive steps, 0 waits, total time 20,
  cost 208. Behaviour check PASS.
- Scenario B: 20 drive steps, 5 waits, total time 25,
  cost 208. Behaviour check PASS. The drive does not
  change - only the wait does.
- Scenario C: 20 drive steps, 2 waits, total time 22,
  cost 208. Behaviour check PASS. Waits at (9, 10),
  times 7 and 8.
- Scenario D: 22 drive steps, 2 waits, total time 24,
  driven cost 228 (planner route 20 steps, cost 208;
  the hold adds 2 drive steps, cost 20). Behaviour
  check PASS. HOLD at time 16, waits at HOLD times
  17 and 18, RETURN at time 19.
- Doctored total: behaviour check FAIL - reported
  total 218, measured total 208.
- No wait, straight through (Scenario C with the
  waits taken out): behaviour check FAIL - time 8,
  truck at (10, 10) where the person is.
- Jumping route: behaviour check FAIL - time 0-1,
  jumps from (2, 10) to (4, 10), not one cell.
- Planner routes, all four scenarios: route check
  PASS - 20 steps, total 208.

## Limits - say them plainly

- Enter + turn only, NO back-up yet. The route is
  START to STOP only. The back-up into B7 comes
  later, on top of this layer.
- Grass is NO-DRIVE in this model, not just pricey.
  The planner and the tree both stay on pavement.
- The grid is a rough model, not a survey. B7 is
  approximate, not to scale. STOP is the open area
  in front of B7, not a measured line on the ground.
- HOLD (16, 8) is a model guess, from Layer 8. No
  photo shows exactly where a truck pulls in beside
  PC; the RULE is his words, the CELL is the model's
  guess. If his showing moves the hold point, the
  map moves - not the rule.
- The person in Scenario C and the oncoming combo in
  Scenario D are imagined from his words, not
  photographed. After hours the yard was quiet, only
  the fuel driver and his truck on site. Their exact
  times and cells are assumed, not photographed.
- The tree checks the next cell, now and next step.
  It does not see further ahead than that, and it
  does not replan - the route is the planner's, and
  the tree only decides GO or WAIT on it.
- The hold is the only pull-aside spot in this layer.
  The truck can only reach HOLD from (17, 8). If the
  oncoming combo blocked an earlier cell, the tree
  would wait on the road - and that is a gap, not a
  feature.

## Study-first explain-back questions

Questions only. Answers are WITHHELD. Study first,
like a Lague episode. Predict before you run. Explain
after, in your own words.

1. What is a behaviour tree, in plain words - and
   what are fallback and sequence? Which one is the
   root of our tree?
2. Scenario B: the plan is the same as Scenario A,
   but the truck waits 5 steps. What does the
   behaviour layer add that the planner alone does
   not know?
3. Scenario C: the truck waits 2 steps for a person.
   Why does it wait at (9, 10) instead of driving
   up to the person?
4. Scenario D: the truck steps aside into HOLD
   instead of just waiting on the road. Why does
   waiting on the road not work here - and what does
   the oncoming combo need that the truck is
   blocking?

One-change exercise (answer WITHHELD): in Scenario B,
PC parks after 8 steps instead of 5. How many waits
does the truck make - and what is the total time to
STOP?

## Files

- behaviour-layer-frobi.ipynb - the notebook, Colab
  route: download WITHOUT opening, Colab File >
  Upload notebook, pick the file, Run all.
- behaviour-layer-frobi.py - the twin. Notebook ==
  .py apart from the `# --- CELL ---` separators.
- README.md - this file.
