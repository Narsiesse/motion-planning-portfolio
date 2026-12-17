# Live replan - from where the truck is


## What it is

The comparison build, plus one thing only: **the world changes mid-route, and the truck has to answer from where it is.**

- Time 0 — PC parked in its space (x 66-87, y 30-32). The preset is open; the truck drives.
- Time 1 — PC pulls out and parks across the west leg (x 74-95, y 13-15). The preset is blocked at the bottom-arc exit, cell (96, 14).
- Time 2 — the decision: **WAIT** for PC to clear, or **REPLAN** around it. Both cases run here, with the numbers that decide it.

The replan point is preset **step 102**: tractor at (106.04, 24.50), cell (106, 24), heading due south (-90.0 deg), just past the bend on the east road. Driven so far: 102 steps, 101.88 m, cost 1019. Remaining preset: 66 steps, 64.94 m, cost 649 — the number every replan is measured against.

## Files

- `live-replan.ipynb` — run this in Colab.
- `live-replan.py` — the twin, same code, plain text.
- This README.

## How to run in Colab

Download the `.ipynb` WITHOUT opening it, then Colab **File > Upload notebook**, pick the file, **Run all**.

## The verdict, first

**Wait if PC looks like clearing — it costs 0 extra metres. If PC parks and stays, take detour A: the cheapest replan that passes.** A6 passes too, 40 cost more. That is the whole answer; the table below is the proof.

| Case | Steps | Length | Cost | Extra vs remaining preset | Combo check |
| --- | --- | --- | --- | --- | --- |
| WAIT (resume preset) | 66 | 64.94 m | 649 | 0 | Preset as built: worst 34.9 deg |
| Detour S (swing, R 6 m) | 59 | 58.65 m | 587 | -62 | FAIL — trailer rear corner into PC |
| Detour A (apron, 4 m south) | 74 | 72.94 m | 729 | +80 | PASS — worst 34.9 deg, grass 0, curb 0 |
| Detour A6 (apron, 6 m south) | 78 | 76.94 m | 769 | +120 | PASS — worst 34.9 deg, grass 0, curb 0 |
| A* grid (paper only) | 43 | 47.56 m | 474 | -175 | FAIL — turns, fold, articulation 176.7 deg |
| Hybrid A* | 56 | 65.11 m | 576 / 651 | +2 by length | FAIL — turns, fold, worst 66.8 deg, tractor corner and trailer into PC |

Full journey (driven 1019 + replan + job 340): wait 2008; detour S 1946 (fails); detour A 2088 (passes); detour A6 2128 (passes); A* 1833 (paper only). The whole preset with no PC move is 1668 + 340 = 2008, and the wait case matches it exactly — 1019 + 649 + 340 = 2008.

## What each replan actually does

- **A\* grid, 43 steps, cost 474.** Diagonal north-west 11 steps to (95, 35), then west 32 steps to STOP. The SAME route with PC parked or moved — A\* never used the west leg at all, so the move does not change its answer. And the answer is not drivable: turns FAIL (step 103, -151.8 deg), fold FAIL (step 99, 183.3 deg in 5 steps), articulation 176.7 deg at step 103. The footprint passes and the grass is 0 — the tractor's corners stay on pavement — but the trailer follows a corner the tractor cut on a point. Cheapest on paper, undrivable with a trailer.
- **Hybrid A\*, 56 steps, cost 576 Hybrid-priced, 651 by length, final heading N.** South 1 step to y 23, diagonal south-west to y 12, west along y 12, diagonal north-west to x 63, north to STOP. Turns FAIL (step 104, -69.9 deg), fold FAIL (step 100, 117.3 deg in 5 steps), articulation 66.8 deg at step 104 (over the old 45 AND the working 50) — and the footprint FAILS: first off-pavement corner at step 111, (95.54, 14.33), cell (95, 14), and the trailer fails at step 114, same cell. The centreline is clear of PC; the body is not. Two pricings, stated plainly: Hybrid charges an arc 14 and a diagonal straight 10, so its 576 is not the length cost 651.
- **Detour S (swing block, R 6 m), 59 steps, 58.65 m, cost 587.** Turn west NOW on a 6-m arc, west along the swing block at y 18.50, then a 10-m arc north up STOP's column. SHORTER than the remaining preset by 62 — the shortcut. It does NOT fail on the angle: worst 48.2 deg at step 111 (over the old 45 at step 109, 45.8 deg; under the working 50). It fails on clearance: the trailer's rear corner swings south into PC during the north turn, step 145, corner (83.74, 15.89), cell (83, 15). The shortcut's price is clearance, not angle.
- **Detour A (apron, 4 m south, R 10 m), 74 steps, 72.94 m, cost 729.** Four metres further south, a 10-m arc west, west along the apron at y 10.50, then a 10-m arc north. Turns, fold and footprint all PASS; articulation peaks at 34.9 deg at step 101 — the bend, in the driven part, so the replan part itself peaks lower. It PASSES: the turn sits 5 m further east than the old preset's, and the trailer clears PC (0 corners). On the old preset it failed by 0.08 m: one front corner, (95.94, 13.08), in PC's cell (95, 13), at step 112, during the bottom arc.
- **Detour A6 (apron, 6 m south, R 10 m), 78 steps, 76.94 m, cost 769.** One knob: the turn 2 m further south. West leg y 8.50, then a 10-m arc north. Everything PASSES — turns, fold, footprint, combo — worst articulation 34.9 deg at step 101 (the bend again), none over the old 45, none over the working 50, grass 0, curb 0. It passes too, 40 cost more than A. It costs 120 more than the remaining preset, and 2128 for the full journey.

## The second look: the rigid trailer

The trailer model puts the trailer centre on the route 9.575 m behind the tractor (arc length) and points it at the hitch. On a straight that is exact; in a turn the chord is shorter than the arc, so the modelled centre sits a little off the rigid distance (half the trailer, 8.075 m from the hitch). The second look re-checks the trailer as a rigid bar — same heading, centre pulled to exactly 8.075 m from the hitch — and asks whether a fail is robust or marginal.

- Detour S: the rigid bar REPEATS the fail — 11 rigid corners in PC, first at step 145, (83.85, 15.87), cell (83, 15). A fail the rigid bar repeats is a real fail. Worst model stretch -0.59 m at step 113.
- Detour A: the rigid bar agrees — 0 rigid corners in PC, and the checker passes it too. Worst model stretch -0.37 m at step 94.
- Detour A6: 0 rigid corners in PC, worst stretch -0.37 m at step 94. Passes both ways.
- Hybrid: the rigid bar repeats the fail too — 32 rigid corners in PC, first at step 114, (95.81, 14.60), cell (95, 14). Worst stretch -0.95 m at step 106.
- A\*: worst stretch -5.88 m at step 106 — the model is nonsense around a point corner, which is the point: the trailer cannot follow it at all.

All detours are judged JOINED to the driven preset (steps 0-102), not alone. Judged alone, the trailer starts straight; joined, it is still folded from the bend's square at the replan point, and the detour's first turn meets a trailer that has not straightened out yet. The join is the truth.

## The checker, and the fakes it must catch

All four real routes pass their checkers (A\*, Hybrid, detour S, detour A, detour A6 — route, length and total all re-added and matched). The fakes all fail as designed:

- Doctored total for the A\* replan: FAIL — total 484, measured 474.
- The remaining preset driven through PC's new spot: FAIL — step 119, cell (95, 14) is blocked. The truck cannot ignore the move.
- A replan that jumps two cells: FAIL — step 1 jumps from (106, 24) to (104, 24), not one cell.
- Doctored length for detour S: FAIL — length 59.65, measured 58.65.

The job after STOP is unchanged on every route: line-up STOP to (63, 18), 17 steps, cost 170, route check PASS; back-up (63, 18) to B7, 17 steps, cost 170, route check PASS; job 340. The preset itself was re-verified in this file: 168 steps, 166.82 m, cost 1668, worst articulation 34.9 deg at step 101, grass 0, curb 0.

## What changed vs the comparison build

Only the scene. The map, the preset, the footprint and combo checks, the A\* and Hybrid planners and the checker are reused from the comparison build, not reinvented. One change: the scene can move — `set_scene` rebuilds the blocked set and the grass set around PC's current spot, so the same checks run on the world as it is now. New here: the replan point (preset step 102), the two hand-built detours (arcs, like the preset), the one-knob fix (turn 2 m further south), and the rigid-bar second look.

## Limits

- PC's moved spot (x 74-95, y 13-15) is a MODEL GUESS — where PC parks is his to confirm. Move it and the numbers move with it.
- Waiting has no clock in this file: it costs 0 extra metres, but how long PC takes to clear is not modelled. The driver, watching PC, is the only one who can answer that.
- On the old preset detour A failed by 0.08 m, below what this model can decide — on the new preset it passes clean. See the second look above.
- The trailer model assumes the trailer centres itself on the route behind the tractor; on a corner the real trailer's rear swings wider, so the model is friendly there — and a fail there is a real fail. The bay is one cell deep in this model, so the trailer's body inside the bay is not checked.
- No engineering-title claims, no unverified figures. Simulation only, Colab only.

## Future work

- The wait needs a clock: how long does PC take to clear, and at what wait does A beat waiting?
- Replan from other points on the preset — earlier (still on the gate road) and later (already on the west leg) — the answer will change with the point.
- Live replan while reversing: the line-up and back-up have no replan yet.
