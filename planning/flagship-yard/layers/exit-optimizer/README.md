# Exit optimizer


## What this is

One probe, on the real yard at full 1-m scale: the truck has pulled out of B7 and sits at STOP (63, 35), facing north. What route does the best planner find from STOP out the gate — and how does it compare with the driver's exit, straight west on the far lane?

**Hybrid A* is the optimizer here, and it leads the experiment.** Hybrid moves a truck with a heading, and a turn is an arc, not a hop — so it is the planner a drivable exit is judged by. Plain A* stays **only as the baseline**: what the cheapest-only planner does, moving cells with no heading at all.

**This is a prediction, not the answer.** The driver will show the real path out later, and that showing is the ground truth this gets measured against. Until then, everything here is the optimizer's guess, stated as a guess.

## The result in one paragraph

Hybrid A*, given the goal it needs — EXIT (0, 36) heading **WEST**, out the gate — finds **NO PATH** from STOP under its radius rule. The cell-only goal (any heading) finds no path either, so the facing is **not** the blocker: the yard is. No route appears at any radius rule from 9 down to 2, facing west or cell-only. The rule has to be effectively deleted (set to 1) before any route appears at all — and the route that appears is undrivable. Asking for the west facing does not fix it; it makes it worse: the relaxed facing-west route costs more (654 vs 642) and folds the trailer to **69.1 degrees**, past the fifth-wheel coupling range (45–60). The plain-A* baseline, meanwhile, finds the driver's modelled exit exactly (63 steps, cost 634) — which proves A* can find the cells, and proves nothing about a drivable exit.

## The facing goal — why Hybrid needs one

A drivable exit needs a **facing**, not just a cell. Arriving at the gate sideways is not leaving. So the Hybrid goal is EXIT (0, 36) **heading WEST** (heading index 4). The cell-only goal runs beside it to ask one question: is the facing the blocker, or is the yard? Both find no path, so the facing is not the blocker — the yard is. The checker enforces the facing too: a route to the right cell with the wrong final heading fails the Hybrid check ("ends heading SW, not W — the wrong facing at the gate").

## The target — a model choice, not ground truth

The gate is the gap in the west fence, x = 0, y 34–37 — the only opening the map models. The map does **not** pin which half of the 4-m lane is the exit lane: it models one lane, no divider, no marked exit side. So the target is a **MODEL CHOICE**, his to confirm: **EXIT (0, 36)**.

Why this cell:

- The enter side is the south half — START (10, 35) sits there, eastbound on the right. The exit side, westbound on the right, is the north half, y 36–37.
- (0, 36) is the exit-half cell at the gate whose tractor footprint stays on lane pavement.
- (0, 37) does **not**: its corners reach y 38.8, and y 38 at x 0–3 is grass. A target that puts the truck on grass is not a target.
- If he says the exit lane is the south half, the target moves to (0, 34) and the A* cost is the same, 634 — the map is symmetric across the lane.

## The pull-out — corrected

An earlier note said B7 to STOP is 5 steps. That is the small-grid number, where STOP sat 5 cells north of B7. On **this** map STOP is 34 cells north of B7: line-up 17 steps STOP to (63, 18), plus back-up 17 steps to B7. The pull-out is the same line run backwards: **34 steps, not 5**. This file checks that straight line (34 steps, PASS) and takes the exit from STOP.

## Verified run results (run by the builder, exit 0)

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same results.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Benchmarks, from the comparison file: the driver's preset in, **168 steps, 166.82 m, cost 1668**, worst articulation **34.9 deg at step 101** (the bend's square). The lane run (A* / Hybrid, bare goal cell): **53 steps, cost 530**. This file measures against that preset — the one with the bend baked in 5 m further forward (Nov 13). The exit route numbers do not depend on the preset (the exit starts at STOP), but the benchmark quoted here is the current one.

### Hybrid A*, goal EXIT heading WEST — no path

- **NO PATH under the radius rule.** The 90-degree left turn needs two 45-degree arcs, with 10 straights between them — and the yard does not give 10 straights anywhere out of STOP (see the ray probe).
- The checker proves the shape of the block: the A* route, read with the truck's **true** headings (N, then NW, then W), fails the Hybrid check — "step 2 arcs after only 0 straights — radius rule needs 10". Read from the cells alone (headings starting north-west), the same route passes — the cells forget the truck faced north at STOP. That forgetting is the trap, and it is the gap between A* and Hybrid: A* moves cells, Hybrid moves a truck with a heading, and the heading starts north.

### Hybrid A*, goal EXIT, any heading — no path either

- **NO PATH under the radius rule — either.** So the facing is **NOT** the blocker: the cell alone cannot be reached, at any heading. The yard is the blocker.

### Sweep: the radius rule, 9 down to 2 — no path at any of them

Each line is two full Hybrid runs, facing WEST and cell-only:

- Rule 9: facing W NO PATH, cell-only NO PATH
- Rule 8: facing W NO PATH, cell-only NO PATH
- Rule 7: facing W NO PATH, cell-only NO PATH
- Rule 6: facing W NO PATH, cell-only NO PATH
- Rule 5: facing W NO PATH, cell-only NO PATH
- Rule 4: facing W NO PATH, cell-only NO PATH
- Rule 3: facing W NO PATH, cell-only NO PATH
- Rule 2: facing W NO PATH, cell-only NO PATH

The rule has to be effectively deleted (set to 1) before **any** route appears. That is the finding, stated as a number: the threshold is 1, not 9, not 5, not 2.

### The ray probe — what room has the turn?

Straight runs out of STOP, in cells, on pavement:

- North: **4** cells; north-east: **4**; north-west: **3**; west: **63**; east: **162** (the lane, both ways).
- After the first arc: north-west gives **2 straights**, north-east gives **3 straights**.
- The turn needs **10 straights** between its two arcs. The best diagonal gives **3**. The **shortfall is 7 m** — the lane (4 m wide) plus the lot (2 m deep) cannot hold a 10-m straight diagonal. North gives 4 straights, but both arcs off its end are blocked: (62, 40) and (64, 40) are grass.
- So the turn cannot spread using the parking-lot patch north of the lane either: the lot is 2 m deep, the lane is 4 m wide, and the two together still leave the turn 7 m short of the straight it needs. The lot helps by 2 cells (the north-east run reaches (67, 39) instead of stopping at the lane edge) — and 2 cells is not 7.

### Hybrid A*, radius rule relaxed to 1, cell-only — diagnostic only

- **63 steps, cost 642** (+8 on A*), final heading SW. Route: STOP → (62, 36) → (61, 37) → straight west on y 37 → SW into (0, 36).
- This is the answer to "is the rule the blocker, or the yard?" — with the rule let go, a route appears, so **the rule was the block**. But the route it finds is not one the driver can take:
  - It runs **y 37**, one lane north of the driver — deviation worst **1.00 m**, average **0.95 m**.
  - Footprint: **55 grass corners**, first at step 2 — the tractor's north side hangs over the lane edge the whole way. Curb 0.
  - Fold: FAIL — (1, 90.0).
  - Combo: FAIL — worst articulation **45.4 deg at step 63** (the final SW turn into the gate), first over the old 45 at step 63, none over the working 50. Trailer grass 52 corners, curb 3, first checked step 9.
- So even relaxed, Hybrid's exit is a worse route on a worse lane that fails the footprint. The driver's lane (y 36) is the one that fits.

### Hybrid A*, radius rule relaxed to 1, facing WEST — diagnostic only, and worse

- **63 steps, cost 654** (+12 on the relaxed cell-only route, +20 on A*), final heading **W**. Route: the same y 37 run as the cell-only relaxed route, then in its last 8 steps it dives to get the facing right: (8, 37) → (7, 36) → (6, 35) → (5, 34) → (4, 34) → (3, 34) → (2, 35) → (1, 36) → (0, 36) heading W.
- Asking for the west facing does **not** fix the exit — it breaks it further:
  - It runs **y 37**, then zigzags down to y 34 and back up to y 36 at the gate — deviation worst **2.00 m**, average **0.97 m**.
  - Footprint: **56 grass corners**, first at step 2, worst 2 at step 2. Curb 0.
  - Fold: FAIL — (1, 90.0).
  - Combo: FAIL — worst articulation **69.1 deg at step 61**, first over the old 45 at step 56 (45.4 deg), first over the working 50 at step 61 (69.1 deg). **69.1 degrees is past the fifth-wheel coupling range (45–60)** — past the working 50 and the old 45 too. Trailer grass 52 corners, curb 4, first checked step 9.
- The facing is bought with an S-curve at the gate, and the S-curve folds the trailer past what the coupling allows. A route the judges fail is not a route the driver can take, however the checker reads it: this one passes the route checker (the cells and the cost add up) and fails the driving judges. That split is the point of Fake 9.

### A* — the baseline only — finds the driver's exit, cell for cell

- **63 steps, cost 634.** Route: STOP (63, 35) → (62, 36) → straight west on y 36 → EXIT (0, 36).
- Deviation from the modelled driver exit: worst **0.00 m**, average **0.00 m** — the same cells, not a route that merely costs the same.
- Turns PASS. Footprint: 0 grass, 0 curb — the only off-pavement corners are the nose past the gate at step 61 (x < 0), which is the truck leaving, not a fail. Against the exit flow: 0 steps.
- Combo: PASS — worst articulation **2.9 deg at step 10**, none over the old 45, none over the working 50. First checked step 10, trailer grass 0, curb 0.
- **Fold: FAIL — (1, 90.0).** See below. This is the one place A* and the driver disagree with the rule, not with each other.

### The driver's exit (modelled) — the same numbers

- **63 steps, cost 634** — left at STOP, straight west on the far lane (y 36). Every verdict matches A* exactly: turns PASS, fold FAIL (1, 90.0), footprint 0 grass 0 curb (nose past the gate at step 61), combo PASS, worst **2.9 deg at step 10**.

## The fold finding — read this before the numbers

All four routes fail the fold check at the start: 90 degrees in the first 5 steps (north → north-west → west). The fold rule was written for driving turns — the preset's arcs spread each 90 degrees over about 9 steps, so they pass. The exit turn is a **standing turn**: the truck is at STOP, nearly stopped, turning the wheel to leave. The rule as written does not cover a standing turn, and the grid makes the turn in 2 steps because that is all the grid can show.

That is an open question, not a pass: **how does the real turn spread?** Does he swing wider, using the lot north of the lane? Does he turn over more distance than the grid shows? His showing settles it. Until then, the fold FAIL on the A* and driver routes is reported as measured, not smoothed over.

The experiment adds one thing to that question: even with the rule let go, the turn does **not** spread — it zigzags. The relaxed facing-west route buys its west arrival with an S-curve in the last 8 steps (down to y 34, back up to y 36), and the trailer folds to 69.1 degrees doing it. So "spread the turn" is not something this planner finds on this map, even relaxed. If his showing spreads the turn, it spreads it in a way the planner does not reach from STOP — which is itself a finding about the model, not the driver.

## What the optimizer does differently — the short version

- Hybrid, facing WEST: nothing to judge — **no path**. The drivable planner cannot leave at all, because its radius rule needs 10 m of straight between the two halves of a 90-degree turn, and the lane plus the lot give at most 3.
- Hybrid, cell-only: the same — **no path**. The facing is not the blocker; the yard is.
- Sweep: no path at any rule 9 down to 2. The rule must be deleted (set to 1) before any route appears.
- Relaxed Hybrid, cell-only: the wrong lane (y 37), +8 cost, 55 grass corners, worst articulation 45.4 deg — over the old 45, under the working 50.
- Relaxed Hybrid, facing WEST: the wrong lane plus an S-curve at the gate, +20 cost, 56 grass corners, worst articulation **69.1 deg — past the coupling range 45–60**.
- A* (baseline only): nothing new. Same lane, same cells, same cost (63 / 634, deviation 0.00 m). The optimizer rediscovers the driver's modelled exit — and that is the baseline, not the result.

## Checker

- A* route PASS; relaxed cell-only Hybrid route PASS (under the relaxed rule); relaxed facing-W Hybrid route PASS (under the relaxed rule, goal W); driver exit PASS.
- Gate shut (EXIT blocked): **no path**. One gate, one way out — and it is shut.
- Pull-out B7 to STOP: straight check PASS — **34 steps**, no angle, no drift.
- Fakes, all caught as designed:
  - Doctored A* total (644 vs 634): FAIL.
  - Jumping route (63, 35) to (61, 35): FAIL — 2 m in one step.
  - 90-degree hop (north, then west in one step): FAIL — heading jumps 90 degrees.
  - Jackknife (articulation 90 deg): over 45 yes, over 50 yes — past the coupling range 45–60.
  - A* route, true headings, Hybrid check: FAIL — step 2 arcs after only 0 straights.
  - A* route, cells-only Hybrid check: PASS — the one that shows the forgetting.
  - Doctored relaxed cell-only total (652 vs 642): FAIL.
  - Doctored relaxed facing-W total (664 vs 654): FAIL.
  - Relaxed cell-only route, facing-W check: FAIL — ends heading SW, not W. The route is real; the facing is wrong.
  - Undrivable relaxed facing-W route as a fake: footprint FAIL (56 grass), combo FAIL (worst 69.1 deg, trailer grass 52, curb 4) — the checker passes the route and the judges fail the driving.

## Where it breaks / limits

- EXIT (0, 36) is a model choice — the map does not pin the exit lane. If he names the other half, the target moves and the numbers re-run.
- The exit turn at STOP is a standing turn the fold rule flags; the grid shows it in 2 steps. His showing decides how it really spreads.
- The parking lot north of the lane (x 60–67, y 38–39) is a model guess, his to confirm — the turn's room depends on it. The ray probe measures that room: the lot buys 2 cells on the north-east run, and the turn is still 7 m short.
- The trailer never reaches the gate on the exit (it is still 9.575 m back when the tractor arrives), so no trailer corner is checked past the gate.
- Point planner plus footprint/combo judges — no reversing model in the planner itself; the pull-out is a separate straight line.
- The old 45-degree limit is shown wherever the 50-degree working limit is used: the relaxed cell-only route's 45.4 deg fails 45 and passes 50; the relaxed facing-W route's 69.1 deg fails both, and passes the coupling range too. Both stay visible, never hidden.
- These numbers are measured against the current preset (168 / 166.82 / 1668, bend 5 m further forward, Nov 13). The exit route numbers do not depend on the preset — the exit starts at STOP — but the benchmark quoted is the current one.

## Files

- `exit-optimizer.ipynb` — the Colab notebook..
- `exit-optimizer.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. Hybrid A*, goal EXIT heading WEST, finds NO PATH. The cell-only goal finds NO PATH too. What does that pair prove — is the facing the blocker, or is the yard?
2. The sweep finds no path at any rule from 9 down to 2, facing WEST or cell-only. The ray probe says the turn needs 10 straights between its two arcs. What does the yard give, on the best diagonal — and what is the shortfall, in metres?
3. Relaxed to 1, Hybrid facing WEST finds a route: 63 steps, cost 654. What does it do in its last 8 steps to arrive heading WEST — and what do the footprint and combo checks say about it?
4. A* — the baseline only — finds the driver's exit exactly: 63 steps, cost 634, deviation 0.00 m. What does that prove about A*, and what does it NOT prove about a drivable exit?
5. EXIT (0, 36) is a MODEL CHOICE, not ground truth. What does the map actually pin about the gate — and what would you ask him to confirm before this file claims the numbers?
6. The pull-out is 34 steps on this map, not 5. Where did the 5 come from — and why is 34 the number that belongs in this file?

Then one change to try himself, with a prediction first: move EXIT to (0, 34) — the south half, if he says the exit lane is the south side. Run Hybrid facing WEST again. Does the facing goal get easier from the south half — and does the A* baseline still cost 634? The answer is withheld — run it and see. (The map is symmetric north-south across the lane, so ask what symmetry buys — and what it does not.)
