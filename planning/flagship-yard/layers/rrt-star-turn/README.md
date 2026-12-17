# RRT* on the turn

## What this is

RRT* on the turn: the rewiring variant of RRT, on the
same yard, same start, same goal as the planner
comparison. Same sampler, same step (0.8 m), same
goal bias (0.1), same reach (0.7 m), same five fixed
seeds (11, 22, 33, 44, 55). Same seeds, same samples,
same node positions — only the wiring differs. Any
change in the result is the wiring.

Yard A, a food distribution yard known to the driver.
Whole yard 226 x 83 m, 1-m cells. START at the gate
road, STOP at (63, 35) facing north (the truck
reverses south from there). B7 is at (63, 1).
Line-up: STOP straight south to (63, 18), 17 steps,
cost 170. Back-up: straight south into B7, 17 steps,
cost 170. Lane (gate road) y 34–37. Grass is a HARD
no-drive, curb too. Parking-lot patch (MODEL GUESS,
his to confirm): paved cells x 60–67, y 38–39.

No real company, site, street or town names anywhere
in this build. Simulation only, Colab only.

## The benchmark

- **Driver preset** (the manoeuvre — east, south,
  west, north): 158 steps, 156.82 m, cost 1568,
  worst articulation 34.9° at step 96 (the bend's
  square), bottom arc 29.7° at step 99, north turn
  29.2° at step 144, grass 0, curb 0.
- **Lane run** (A* / Hybrid, bare goal cell):
  53 steps, cost 530, combo worst 0.0°, grass 0.
  Cost gap to the preset: 1038 at every price.
- **Articulation**: working limit 50° (old 45 shown
  as the fail at 47.5° — show both, never hide the
  old fail). Coupling range 45–60°.
- **Plain RRT, already measured** (comparison file,
  re-measured live here): lengths 58.32–63.94 m,
  all failed the turn check, the fold check, and
  the combo check on the angle.
- NOTE on the brief: the brief for this build quoted
  plain RRT as 58.32–63.56 m. That is the TRACTOR
  file's range. The COMBO file's range is 58.32–
  63.94 m (seed 33 is 63.94 there — the parking-lot
  patch opened one cell it samples). This file uses
  the combo numbers, re-measured in the run below.
- NOTE on the preset: measured against the CURRENT
  preset (158 / 156.82 / 1568) as it stands. A
  separate build may update the preset later;
  reconciliation happens afterwards.

## What RRT* adds

Two moves per new node, both inside a 2.0 m radius:

1. **Cheapest parent**: join the neighbour that gives
   the cheapest cost from the start — not just the
   nearest one.
2. **Rewiring**: after joining, re-parent any
   neighbour that is cheaper through the new node —
   and carry the saving down its whole subtree, so
   every node's cost stays true. A rewire never
   breaks the tree: the new edge is checked clear
   first, like any other.

Two numbers per run. Plain RRT stops the first time
a branch reaches STOP. RRT* records that **FIRST
REACH** (same rule, comparable), then KEEPS SAMPLING
to the 3000-iteration cap and reports the **FINAL
BEST** — the cheapest goal link in the finished tree,
found by rescanning every node within reach of STOP
with its final cost. If rewiring is worth anything,
the final should beat the first.

## Results — RRT*, per seed

Lengths in metres, costs at 10 per metre (the
preset's pricing). Turns = turn check (no heading
jump over 45° in one step). Fold = fold check
(90° inside 5 steps). Foot = tractor footprint,
strict (every corner on pavement). Combo = worst
articulation, against the working 50 (old 45).

### First reach (same stopping rule as plain RRT)

| Seed | Length | Cost | Segs | Nodes | Iter | Rewires | Turns | Fold | Foot | Combo worst |
|------|--------|------|------|-------|------|---------|-------|------|------|-------------|
| 11 | 56.95 | 570 | 44 | 97 | 210 | 0 | PASS | PASS | PASS | 49.99° at step 36, over 45 at step 36, none over 50 — PASS |
| 22 | 57.92 | 579 | 46 | 120 | 244 | 0 | FAIL 46.2° step 38 | FAIL 90.8° step 12 | PASS | 67.6° at step 40, over 45/50 step 40 — FAIL |
| 33 | 59.46 | 595 | 47 | 121 | 241 | 0 | FAIL 52.0° step 40 | FAIL 94.1° step 2 | PASS | 74.9° at step 41, over 45/50 step 40 (51.3°) — FAIL |
| 44 | 55.61 | 556 | 45 | 89 | 161 | 0 | FAIL 53.7° step 3 | FAIL 99.0° step 1 | PASS | 41.7° at step 44, none over 45, none over 50 — angle PASS |
| 55 | 57.18 | 572 | 45 | 95 | 201 | 0 | FAIL 61.6° step 41 | FAIL 104.4° step 36 | FAIL step 40, corner (66.47, 32.29), cell (66, 32) | 82.9° at step 41, over 45/50 step 41 — FAIL |

### Final best (after the full 3000-iteration cap)

| Seed | Length | Cost | Segs | Nodes | Rewires | Gain over first | Turns | Fold | Foot | Combo worst |
|------|--------|------|------|-------|---------|-----------------|-------|------|------|-------------|
| 11 | 56.95 | 570 | 44 | 1202 | 69 | 0.00 m | PASS | PASS | PASS | 49.99° at step 36 — PASS |
| 22 | 56.72 | 567 | 44 | 1232 | 72 | 1.20 m | FAIL 48.4° step 41 | FAIL 90.8° step 12 | PASS | 53.4° at step 41, over 45 step 38 (45.6°), over 50 step 41 — FAIL |
| 33 | 59.26 | 593 | 46 | 1293 | 59 | 0.20 m | FAIL 52.0° step 39 | FAIL 94.1° step 2 | PASS | 74.9° at step 40, over 45/50 step 39 (51.4°) — FAIL |
| 44 | 55.49 | 555 | 44 | 1229 | 80 | 0.13 m | FAIL 53.7° step 3 | FAIL 99.0° step 1 | PASS | 41.7° at step 43, none over 45, none over 50 — angle PASS |
| 55 | 57.07 | 571 | 44 | 1004 | 64 | 0.10 m | FAIL 61.6° step 40 | FAIL 104.4° step 35 | FAIL step 39, corner (66.47, 32.29), cell (66, 32) | 82.9° at step 40, over 45/50 step 40 — FAIL |

### Ranges

- Plain RRT: 58.32–63.94 m (costs 583–639).
- RRT* first reach: 55.61–59.46 m (costs 556–595).
- RRT* final best: 55.49–59.26 m (costs 555–593).
- Lane run: 53 m, cost 530. Preset: 156.82 m, cost 1568.

### Deviation from the preset

Worst / average distance off the preset's points:
first reach 6.09/3.60, 5.93/3.09, 6.37/3.74,
4.48/3.00, 4.68/2.37 m; final best 6.09/3.60,
5.93/3.22, 6.37/3.70, 4.36/2.95, 4.68/2.33 m.
(The preset goes to the bays; these routes go
straight down the lane. Off the preset is expected
— it is not, on its own, a fail.)

### Grass and curb, every RRT* run

Trailer grass corners 0 and trailer curb 0 on all
ten RRT* routes (first and final, all seeds).
Tractor grass corners 0 and tractor curb 0 on all
ten too. The only footprint fail is seed 55: the
tractor's corner clips PC's cell (66, 32) — not
grass, PC. Against the flow: 0 steps on all ten.

## Plain RRT, re-measured here (same seeds, combo map)

| Seed | Length | Cost | Segs | Turns | Fold | Foot | Combo worst |
|------|--------|------|------|-------|------|------|-------------|
| 11 | 59.61 | 596 | 75 | FAIL −75.3° step 4 | FAIL 205.9° step 1 | PASS | 54.2° at step 71, over 45/50 step 31 (53.3°) |
| 22 | 60.71 | 607 | 77 | FAIL −72.9° step 15 | FAIL 92.5° step 11 | PASS | 89.9° at step 65, over 45/50 step 15 (73.2°) |
| 33 | 63.94 | 639 | 81 | FAIL 87.1° step 6 | FAIL 118.4° step 1 | PASS | 86.0° at step 73, over 45/50 step 20 (75.0°) |
| 44 | 58.32 | 583 | 74 | FAIL −73.2° step 2 | FAIL 195.3° step 1 | PASS | 77.2° at step 72, over 45/50 step 13 (50.0°) |
| 55 | 59.28 | 593 | 75 | FAIL −73.6° step 16 | FAIL 102.0° step 12 | FAIL step 69, corner (66.09, 32.84), cell (66, 32) | 88.4° at step 70, over 45/50 step 16 (68.9°) |

Trailer grass 0 and trailer curb 0 on all five.
Tractor grass 0 and curb 0 on all five — the
footprint fail on seed 55 is PC, not grass.
These match the comparison file's table exactly
(lengths, turn fails, worst articulations).

## What the rewiring buys, and what it does not buy

**What the cheapest parent buys.** RRT* is shorter
than plain RRT on every seed: first reach
55.61–59.46 m against 58.32–63.94 m, a saving of
2.10–4.48 m per seed. Its failures are narrower
too: turn jumps of 46–62° instead of 73–87°,
fold totals of 91–104° instead of 93–206°.
A cheaper parent cuts a corner, so the heading
changes less at each step.

**What the rewiring buys: almost nothing, on this
yard, at this size.** Zero rewires before first
reach on ALL five seeds. First reach comes at
iteration 161–244, with only 89–121 nodes in the
tree — a sparse chain, and every neighbour is
already cheaper through its own parent, so there
is nothing to rewire. The 59–80 rewires per run
all happen in the remaining ~2800 iterations, and
they buy 0.00–1.20 m on the goal path (seed 11:
0.00 m; seed 22: 1.20 m; the rest 0.10–0.20 m).
The tree after first reach mostly grows branches
in the open blocks, not along the lane chain, so
the goal path barely moves. The final best never
gets near the 53 m straight lane: 55.49–59.26 m.

**What it does not buy.** RRT* still FAILS the
turn check on 4 of 5 seeds, the fold check on
4 of 5, and the combo check on 3 of 5 finals.
Nothing in RRT* limits the heading change itself
— the turn check is a constraint the planner
never sees, so a cheaper parent narrows the
failures without clearing them. It still has no
facing and no job in the goal: like the lane run,
it finds a short trip to a cell, not the driver's
manoeuvre to the bays. It converges toward the
lane run (55–59 m), not toward the preset
(156.82 m).

**Seed 11 is luck, not a drivable planner.** It
PASSES turns, fold, footprint and combo — worst
articulation 49.99° at step 36, 0.01° inside the
working 50. One seed in five, by 0.01°, while the
other four fail the turn and fold checks and three
of them fail the combo angle by 3–33° over the
working 50. A sixth seed could go either way.

**Seed 55 is the footprint lesson.** Both planners
clip the same PC cell (66, 32): plain RRT at step
69, corner (66.09, 32.84); RRT* at step 39–40,
corner (66.47, 32.29). The trailer never touches
grass on any seed, on either planner. The risk
sits in the tractor's corners, not the trailer's
— the planner moves the tractor, and the trailer
follows 9.575 m behind and cuts the corner the
tractor just took.

## Checker

All 16 real routes PASS the checker: A*, all five
plain RRT, all five RRT* first reaches, all five
RRT* finals (segments clear, lengths add up).
All nine fakes behave as expected:

- Doctored A* total (540 vs 530): FAIL.
- Jumping route (10, 35) to (12, 35): FAIL.
- 90-degree hop: turn check FAIL (90.0°).
- Jackknife: articulation 90.0°, over 45 yes,
  over 50 yes.
- RRT* seed 44 FINAL doctored length (56.49 vs
  55.49): FAIL.
- RRT* seed 44 FIRST doctored length (56.61 vs
  55.61): FAIL.
- Preset route, continuous check: PASS.
- Preset route, fold check: PASS.
- Preset doctored length (157.82 vs 156.82): FAIL.

## After STOP — line-up and back-up

- Line-up STOP to (63, 18): 17 steps, cost 170,
  route check PASS, footprint PASS, grass 0,
  curb 0, trailer worst 0.0°, fail None.
- Back-up (63, 18) to B7: 17 steps, cost 170,
  route check PASS.

## The draw

Two plots: the driver preset in red, and the best
RRT* final route in green (seed 44, 55.49 m, combo
worst 41.7°). Tan = pavement, green = grass
(no-drive), blue = PC.

## Explain-back

Five questions at the end of the `.py` (what the
cheapest parent buys, what the rewiring buys, why
one seed passes by 0.01°, where the footprint risk
sits, what RRT* minimises). Answers withheld —
predict before running, explain after. One change
to try: set the rewiring radius to 5.0 and predict
whether the final lengths fall, rise, or stay.

## Build log

| Date | Builder | What ran | Result | What it means | What changed | How it was checked |
|------|---------|----------|--------|---------------|--------------|--------------------|
| 2026-11-13 | builder | `.py`, exit 0 — **RRT* on the turn, first build** | RRT* first 55.61–59.46 m, final 55.49–59.26 m, all 5 seeds found. Turns/fold PASS on 1 of 5 (seed 11); combo PASS on 2 of 5 finals (seeds 11, 44). Rewires 0 before first reach on all 5 seeds, 59–80 after; gain 0.00–1.20 m. Plain RRT re-measured 58.32–63.94 m, matching the comparison file exactly. Preset 158/156.82/1568, lane 53/530, line-up 17/170, back-up 17/170. All 16 real routes checker PASS; all 9 fakes behave as expected. | The cheapest parent does the work; the rewiring does almost none of it, on this yard, at this size. RRT* narrows plain RRT's failures without clearing them, and still has no facing or job in the goal. | Map, preset, footprint/combo checks, checker and plain RRT reused unchanged from the comparison file; RRT* added (cheapest parent within 2.0 m, rewiring with cost carried down the subtree, first reach recorded, then sampling to the 3000-iteration cap with a final rescan for the cheapest goal link). | Re-ran `.py` and rebuilt the notebook, exit 0, same numbers. Notebook == `.py` verified mechanically. Code lines ≤ 64. Plain RRT numbers cross-checked against the comparison README table (lengths, turn fails, worst articulations — all match). Zero site names by grep. |
