# Cost on the turn — Yard A (FROBI)

The sprint's cost work (Days 19–23)
applied to the real yard: change the price of the
grass, predict, run, measure — and find the flip
point.

## The story

Days 19–23 taught one thing: cost is a choice,
not a fact. The planner finds the cheapest route
BY THE COST YOU SET. Change the price of the
ground and the cheapest route can change. On the
small yard the flip took a range — grass 10 to
30 — because the shortcut and the road differed
in distance as well as in grass.

This layer asks the same question on the real
yard, on the turn itself: does the grass price
move the route — and where is the flip point?
The turn runs on pavement. The grass is the
north band and the south strip, 9,230 cells.
The answer turns out to be three answers, not
one — and the turn itself is not a cost answer
at any price.

## What cost is

Plain words: a step costs its distance PLUS
what the ground charges. Straight is 10,
diagonal is 14. Pavement charges 0 extra.
Grass charges the grass price — whatever you
set it to. The planner adds it all up and picks
the cheapest total. The guess (h) is distance
only, no ground price, so it never counts MORE
than the real cost left — A* still finds the
cheapest route, not just a cheap one.

**Price experiment only.** In the real yard
grass is a hard line — no-drive, the driver's
rule. Here grass is PRICED, so the planner CAN
step on it, at a cost, to find the flip. That
is NOT the FROBI rule. Do not read it as
permission to drive on grass.

## What changed from Days 19–23

Stated plainly, not hidden:

- The units are METRES now, not cells. The
  sprint yard was 20 x 12 cells; this yard is
  226 x 83 m on a 1-m grid.
- The map is the turn's map, from the planner
  comparison: the enter lane, the bend shoulder,
  the swing block, the apron, the west block.
  Grass is the north band (y 42–81) and the
  south strip (y 0–1, x 1–31).
- Walls, trailers and PC stay BLOCKED at any
  price. They are hard obstacles, not grass,
  and the planner never enters them.
- The goal in the grass, (63, 50), is a TEST
  point, put there to find the flip — not a
  real stop. No truck drives to the grass.
- The preset is priced BY THE METRE (10 per
  metre, 1668), not cell by cell. It is a
  smooth route — straights and arcs — and
  cell-by-cell pricing over-counts the arcs.

## The turn, by part

Plan steps, from the comparison build:

- east leg: plan steps 1 to 86
- bend arc 1: plan steps 87 to 91
- bend straight: plan steps 92 to 96
- bend arc 2: plan steps 97 to 101
- south leg: plan step 102
- bottom arc: plan steps 103 to 118
- west leg: plan steps 119 to 141
- north corner: plan steps 142 to 157
- north leg: plan steps 158 to 168

The preset follows the drawing now - STOP facing
north, a straight south line-up and back-up, no
east leg. The old 238-step preset is history.

## Verified run results

### Experiment 1 — START to STOP, the lane run

- Grass 0: 53 steps, cost 530, grass 0
- Grass 5: 53 steps, cost 530, grass 0
- Grass 10: 53 steps, cost 530, grass 0
- Grass 30: 53 steps, cost 530, grass 0
- Grass 100: 53 steps, cost 530, grass 0
- **No flip.** The lane run is the same at
  every price.

### Experiment 2 — the preset, re-priced

- Grass 0: preset cost 1668, 0 grass
- Grass 10: preset cost 1668, 0 grass
- Grass 30: preset cost 1668, 0 grass
- The lane run is 530. The gap is **1138** —
  at every price.
- **No flip.** No grass price makes the preset
  the cheapest route.

### Experiment 3 — goal in the grass, (63, 50)

- Grass 0: 53 steps, cost 590, grass 47 —
  the diagonal, straight through the grass
- Grass 1: 53 steps, cost 603, grass 13 —
  hugs the pavement, cuts in late
- Grass 5: 53 steps, cost 655, grass 13
- Grass 10: 53 steps, cost 720, grass 13
- Grass 30: 62 steps, cost 974, grass 11
- **The flip is at grass 1.** At grass 0 the
  planner cuts straight through, 47 grass
  cells. At grass 1 it hugs the pavement, 13
  grass cells.
- **A second change at grass 28.** At grass 30
  the planner stays on the lane longer and
  steps through the parking lot patch north
  of the gate road (x 60-67, y 38-39) - 62
  steps, cost 974, 11 grass cells. Nine extra
  steps of distance (644 against 590) to save
  2 grass cells: worth it only once grass
  costs 28 a cell.

### Experiment 4 — close grass goal, (20, 50)

- Grass 0: 15 steps, cost 190, grass 9
- Grass 10: 15 steps, cost 280, grass 9
- Grass 100: 15 steps, cost 1090, grass 9
- **No flip.** The grass is unavoidable — the
  goal sits 9 cells into it.

### Checker

- Lane run, grass 10: cost check PASS — 53
  steps, total 530, grass 0.
- Diagonal, grass 0: cost check PASS — 53
  steps, total 590, grass 47.
- Hugging route, grass 10: cost check PASS —
  53 steps, total 720, grass 13.
- Cheaper route, grass 10: PASS — the hugging
  route (720) is cheaper than the diagonal
  (1060) by 340.
- Flip at grass 1: PASS — grass 47 cells below,
  13 above.
- Doctored total: FAIL — reported total 590,
  measured total 530. The 590 belongs to the
  grass goal's diagonal.
- Claimed flip at grass 10: FAIL — grass 13
  cells below, 13 above. The route already
  flipped at grass 1.
- Jumping route: FAIL — step 1 jumps from
  (10, 35) to (12, 35), not one cell.

## What the numbers say

- The lane run never flips, for two reasons
  together: it is 53 steps, cost 530, which is
  the GetDistance floor — the cheapest ANY
  route can be — and it touches no grass. No
  price can beat it, and no price can move it.
  The grass price is powerless here because
  the grass is never in the way.
- The preset never flips either, for the
  opposite reason: it costs 1668 against the
  lane run's 530, a gap of 1138, at every
  price. The turn is not a cost answer. The
  goal cell does not say what the job is —
  face north at STOP, reverse south, line up
  for B7 — and cost alone cannot find the turn.
  That is the same finding as the comparison:
  no planner finds his manoeuvre from a bare
  goal cell. Now it is shown through cost.
- The flip IS at grass 1 — the first unit of
  price. That is the sharp part. The two routes
  to (63, 50) have the SAME distance cost,
  590: 15 diagonal steps and 38 straight
  steps, in a different order. The ONLY thing
  that differs is the grass count, 47 against
  13. So the first unit of grass price decides.
  In Days 19–23 the flip took a range, 10 to
  30, because the routes differed in distance
  too. Here it takes 1. And a second change at
  grass 28 - the planner uses the parking lot
  patch to cut 2 grass cells, paying 9 extra
  steps of distance. Without the patch the
  route would stay 53 steps, 13 grass at
  grass 30.
- The close goal never flips, for a third
  reason: the grass is unavoidable. The goal
  sits 9 cells into the grass, and every route
  pays those 9. The price only raises the
  total — 190, 280, 1090 — it cannot change
  the route.
- Three cases, three answers: the lane run
  never flips (the grass is never in the way),
  the grass goal flips at 1 (the grass is the
  only difference), the close goal never flips
  (the grass is unavoidable). Knowing which
  case you are in is the lesson.

## Limits

- The grid is a rough model, not a survey.
  B7 is approximate, not to scale.
- Grass is PRICED here, not blocked. That is
  the experiment, not the FROBI rule. In the
  real yard grass is a hard line, no-drive.
- The grass goal (63, 50) and the close goal
  (20, 50) are TEST points, not real stops.
  Nothing in the real yard sits in the grass.
- The preset is priced by the metre (10 per
  metre, from the comparison), not cell by
  cell. Cell-by-cell pricing over-counts the
  arcs.
- THE TURN ONLY. Enter + turn. No back-up, no
  other yard, no new scenario beyond the turn
  and its grass edge.

## Study first — explain-back questions

Say it in your own words, after running:

1. The lane run never flips. Why — what two
   facts about it make any grass price
   powerless?
2. The preset costs 1668 and the lane run costs
   530. No grass price closes that gap. What
   does that say about the turn — is it a cost
   answer?
3. The flip is at grass 1. Why so early — what
   is the SAME about the two routes to (63, 50),
   and what is the ONLY thing that differs?
4. The close goal (20, 50) never flips either.
   Why is that a different reason from the lane
   run's?

Then change one thing yourself and predict
before you run it: move the grass goal to
(100, 60) and set the grass price to 10. Does
the planner hug the pavement or cut straight
through — and how many grass cells does it step
on? Answers are WITHHELD. Study first, like a
Lague episode. Predict before you run. Explain
after.

## Files

- `cost-on-turn.ipynb` — the notebook
  (13 cells: leading markdown + 11 code +
  trailing markdown)
- `cost-on-turn.py` — the twin, same code,
  same output
- `README.md` — this file
