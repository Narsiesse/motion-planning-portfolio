# Planner comparison — tractor only


## The story of this comparison — his framing

Be honest about it: this turn happens in real-world scenarios. What we are doing shows the difference between following code or rules and what his experience in the field has actually seen and what he knows is possible. **Book smarts and street smarts is his "combo".** The code says the turn fails; his field experience says it happens — and the build has to catch up to the real world, not the other way round.

## Known yard, unknown yard (Nov 12, his)

This is a KNOWN yard — the driver knows the routes, so the preset is the truth and the planners are measured against it. At an UNKNOWN yard there is no preset: the planner has to discover the route, and the driver has to study the yard and talk to the local drivers to find the common scenarios first. That is when the other algorithms earn their place: Hybrid A* for a drivable turn, because it plans with heading and turning radius — and RRT* for exploring a yard with no grid, because it rewires toward the cheapest as it samples. RRT* is later, not built yet.

## What this is

Yard A: a food distribution yard known to the driver. **The whole yard, 226 × 83 m, 1-m cells. TO SCALE — no quadrant limit.** START (10, 35) at the gate, STOP (63, 35) on the gate road, up near the fenced area by the pathway in, grass no-drive, PC parked. The benchmark is the driver's preset path: **239 steps, cost 2388, 238.80 m long** — east along the enter lane, the bend as a square with rounded corners, south down the east road, an arc west at the bottom, west along the apron, a semi-circle turn in the open space, then east along the gate road to STOP.

The question (his, Nov 12): we build scenarios from preset paths we KNOW exist at this yard — paths the driver actually takes. So what does a planner find on its own, on the same yard, same start, same goal? The preset path is the benchmark. The gap between what the planner finds and what the driver knows is where the learning is.

## The scale rebuild — Nov 12, his call (first principles)

The old 20 × 12 grid was never to scale — its cells were not square (226 m / 20 one way, 83 m / 12 the other), and no metre scale had been set. This build starts again at **1-m cells, correct from the start**.

- Yard: 226.01 × 83.05 m (measured on Google Maps, Nov 7). **The modelled area is the whole yard — no quadrant limit.** The extent is the measured yard; the features inside it are placed from his photos and words. He checks them.
- **Quadrant correction — Nov 12, his catch:** the first scale rebuild modelled the quadrant as 100 × 60 m — the width was close (100 vs 113) but the depth was wrong (60 vs 42). A real quadrant is about half the yard each way. That build re-derived it as 113 × 42 m (lane-to-STOP 17.5 m, turns 17 m apart). The 100 × 60 numbers are history (log at the end) — do not carry them forward.
- **Expansion — Nov 12, his call:** the quadrant limit goes away. The combo goes further ahead into the open space in front of the bays — usually no trailers parked in front of the bay doors — up almost to the fenced area by the pathway in, where it does a semi-circle turn and backs into a bay. So the model now covers **the whole yard, 226 × 83 m**, STOP moved from (63, 18) to **(63, 35) on the gate road** (a MODEL GUESS, his to confirm), and the preset is the semi-circle manoeuvre. The 113 × 42 numbers are history (log at the end) — do not carry them forward.
- Tractor: 6.0 m long × 2.6 m wide (standard, assumed). Trailer: 53 ft = 16.15 m × 2.6 m (standard, assumed). Overlap: 1.5 m — the trailer front sits about 1/4 of the tractor onto it (his ballpark — see the sections at the end; **only the overlap is ballpark**). Combo = 6 + 16.15 − 1.5 = **20.65 m, about 21 m**.
- Enter lane: 4 cells wide — the truck is 2.6 m, plus about 2 ft (0.61 m) each side (**his estimate**) = 3.82 m.
- PC: 22 m long, 3 m wide, 1 m clear of the lane edge (a model guess: a parked combo sits the far side of the curb, not flush with moving traffic).
- Bay pitch 4 m (assumed). The line-up point (63, 18) sits 17 m north of the dock face (the back-up is 17 m — the trailer is 16.15 m). STOP sits on the gate road, 35 m north of the dock face (63, 35). The apron runs y 2–21, full width; the west leg runs at y = 14, and the semi-circle turns in the open space up to the gate road (y = 35). Bend shoulder north of the lane at the bend (x 79–226, y 38–41) — the trailer's rear swings there. Swing block (y 18–34, full width) — the open paved area where the wide swing turns. West block (x 1–32, y 2–41) paved — the parking space in front of the bays, up to the gate road (a model guess: the pavement there is his to confirm). Fence: blocked cells along the west edge (x = 0, except the gate opening y 34–37) and the north edge (y = 82) — the fence line is a MODEL GUESS.
- Same yard, same start/goal logic, same PC, same grass no-drive, same planners — but on the correctly scaled grid. **The old 20 × 12 numbers are history (limits section below) — do not carry them forward.**

## The fold, gone — and the radius rule

On the old coarse grid the route folded 180 degrees in 5 cells — east, south, west, all in one tight bend. On the 1-m grid the two 90-degree turns are 21 m apart, so there is no fold to plan: **the fold was the grid's fault, not the driver's.**

## The arc rebuild — Nov 12 (his call)

The turn was a CODE/DEV issue, not a real-world problem (his call). The old preset turned 90 degrees in ONE step at the bend and at the bottom, and the semi-circle turned 45 degrees in one step at each arc — that single-step corner is where the peak articulation came from. The driver makes the same turn over MANY steps: a blend of speed, turning arc, and subtle driver skill. So the preset is now **arcs, not corners**: the bend is a square with rounded corners (two 45-degree arcs, R 6 m, with a 5-m straight between them), the bottom arc is R 6 m (about 9 steps of 10 degrees), and the semi-circle is a TRUE ARC, R 10.5 m (the arc the 21-m leg spacing requires), about 33 steps of 5.5 degrees. The heading changes gradually, the trailer follows smoothly, and the peak is re-measured on the arc. **The preset now PASSES the turn check and the fold check** — the old sharp-corner preset FAILED both; that was the drawing, not the driver.

The radius rule (the fold fix): a real truck cannot turn on a point, so the planner gets a minimum turning radius — **about 10 m** on the tractor's path, a modelling choice. Enforced as MIN_STRAIGHT = 10: at least 10 straight moves between arcs. One 90-degree turn then takes about 16.5 m of travel for 90 degrees, so the radius is about 16.5 / 1.571 = 10.5 m. On this map the rule no longer binds: STOP sits on the gate road, and the planners reach it without turning at all — the sweep at the end shows it (every radius MS 3–10 goes direct, 53/530, final heading E). The old quadrant's loop (MS=10 dipped to y = 2) was the quadrant's shallow depth, 42 m, not the planner. The preset's own bottom arc is R 6 m and its bend is the square — tighter than the rule. The driver turns tighter than the planner's rule allows at the bend. The semi-circle itself is R 10.5 m. A real semi's minimum outer radius is about 12 m.

The fold check: a truck cannot turn 90 degrees or more inside any 5 steps (5 m) — that is the fold on this scale, not a turn. The arc preset spreads each 90 degrees over about 9 steps, so at most about 50 degrees in any 5 — it passes. The old sharp-corner preset turned 90 in 1 step and failed. 90 sits between them, a modelling choice.

## Two pricings, stated plainly

Grid routes (A\*) are priced by GetDistance: a step costs 10 straight, 14 diagonal. Hybrid routes are priced by turn: a straight costs 10, an arc costs 14 — so a diagonal straight is still a straight and costs 10, even though it covers 1.41 m. The preset is CONTINUOUS now (arcs, not cells), so it is priced by length: each ~1-m step costs 10, so its cost is 10 times its length in metres (239 steps, 238.80 m, cost 2388). The checker uses the same pricing as the planner that made the route. (The old sharp-corner preset: 2314 Hybrid-scheme / 2346 GetDistance — history now.)

## The benchmark — the driver's preset path

**239 steps, cost 2388, 238.80 m.** East along the enter lane, the bend as a square with rounded corners (two 45-degree arcs, R 6 m, with a 5-m straight between them), south down the east road, an ARC west at the bottom (R 6 m), west along the apron to (31, 14), a semi-circle turn in the open space (a TRUE ARC, R 10.5 m, up to the gate road at y = 35), then east along the gate road to STOP (63, 35). The turns are arcs now — the turn check and the fold check PASS on the preset. The old sharp-corner preset (229 steps, cost 2346) failed both; that was the drawing, not the driver.

## The three planners

- **A\* on the grid** — the reference, as built in Days 4–7. Eight moves, straight 10, diagonal 14, guess = GetDistance only.
- **RRT** — continuous yard coordinates, random points in the yard itself, **NOT on the grid**. Step 0.8, goal bias 0.1, reach 0.7, max 3000 tries, samples only on pavement (the standard rule: sample in free space). Fixed seeds, 5 runs (11, 22, 33, 44, 55) — the spread is the result, because one random run proves nothing.
- **Hybrid A\*** — heading states (8 headings), straight 10, a 45-degree turn WHILE moving one cell is an arc costing 14, with the radius rule (at least 10 straights between arcs). No turn in place, no reverse, no 90-degree hop. Start heading east. Goal is the STOP cell, any heading — the final heading is reported.

## Judged on

- Route found or not, steps, cost / length.
- Does it match the preset path?
- Turns: no heading change over 45 degrees in one step — a turn is an arc.
- Fold: no 90 degrees or more inside any 5 steps.
- Footprint (STRICT): the tractor is a 6 × 2.6 m rectangle, long axis along its heading. Every corner must sit on pavement. A corner on grass, on a hard obstacle (building, trailer, PC), or outside the yard FAILS, and the first one is named. Grass corners are still counted, so the run shows how much of the route would have been off the pavement. **No curb riding either (his rule, Nov 12):** a corner within one curb width (0.15 m, a standard concrete curb — a modelling choice, his to confirm) of the pavement edge rides the curb — a fail too. Curb contacts are counted the same way, with the first one named.
- Against the flow: west along the top road (the enter lane runs east), or north up the east road (that road runs south).
- Deviation from the preset: worst and average distance, in metres.

## Verified run results (run by the builder, Nov 12, 1-m grid, whole yard, arc preset)

Ran `planner-comparison-tractor.py`, exit 0. Notebook code is identical to the `.py` (checked mechanically) and executes exit 0 with the same output.

### A\* on the grid — 53 steps, cost 530, the lane run

- **A\* finds the lane run:** straight east along the gate road from (10, 35) to STOP (63, 35). **53 steps, cost 530.**
- Turns: PASS. Fold: PASS. Strict footprint: **PASS**, grass 0. Against the flow: 0 steps. Off the driver's preset: worst 0.00 m, avg 0.00 m — its cells are a subset of the preset's own legs.
- Checker: route PASS (53 steps, total 530). Doctored total FAIL (540 vs 530).

### Hybrid A\* — 53 steps, cost 530, same cells as A\*

- Same route as A\*, final heading E. **53 steps, cost 530.**
- Turns: PASS. Fold: PASS. Strict footprint: **PASS**, grass 0. Against the flow: 0 steps. Off the driver's preset: worst 0.00 m, avg 0.00 m.
- Checker: route PASS under Hybrid pricing.

### Radius sweep (in the notebook) — MS 10 down to 3

- Every radius goes direct, east along the lane, final heading E: **MS 10–3 all 53 steps, 530, min y 35, turns PASS, fold PASS, footprint PASS, checker PASS.**
- The rule is slack on this goal: STOP sits on the gate road, and the planners reach it without turning at all. The old quadrant's loop (MS=10 dipped to y = 2) was the quadrant's shallow depth, 42 m, not the planner.

### RRT — 5 fixed seeds

| Seed | Found | Segments | Length | Nodes | Turns | Fold | Footprint | Off preset (worst / avg) |
|------|-------|----------|--------|-------|-------|------|-----------|--------------------------|
| 11 | yes | 75 | 59.61 | 98 | FAIL, −75.3° at step 4 | FAIL, 205.9° at step 1 | FAIL grass step 74, 2 corners | 6.27 / 3.66 m |
| 22 | yes | 77 | 60.71 | 121 | FAIL, −72.9° at step 15 | FAIL, 92.5° at step 11 | FAIL grass step 75, 2 corners | 6.06 / 3.50 m |
| 33 | yes | 80 | 63.56 | 121 | FAIL, 87.1° at step 6 | FAIL, 118.4° at step 1 | FAIL grass step 79, 3 corners | 6.67 / 4.27 m |
| 44 | yes | 74 | 58.32 | 90 | FAIL, −73.2° at step 2 | FAIL, 195.3° at step 1 | FAIL grass step 73, 2 corners | 4.48 / 2.78 m |
| 55 | yes | 75 | 59.28 | 96 | FAIL, −73.6° at step 16 | FAIL, 102.0° at step 12 | FAIL hard (66, 32) step 69, 4 grass corners | 4.69 / 2.57 m |

- Found a path **5 out of 5** times. Lengths 58.32–63.56 — but none is drivable: every run fails the turn check, the fold check, and the footprint (grass near STOP, north of the lane, at y ≈ 38 — the RRT routes wander north of the gate road; seed 55's tractor corner reaches PC's cell (66, 32) at step 69).
- Checker: all five routes PASS (segments clear, lengths add up).

### The driver's preset, judged — 239 steps, cost 2388

- **239 steps, 238.80 m.** Turns: PASS. Fold: PASS. Footprint: **PASS**, grass 0, curb 0. Against the flow: 0. Off the preset: 0.00 / 0.00 m.
- The old sharp-corner preset (229 steps, cost 2346) FAILED the turn and fold checks. The arc preset PASSES both. The preset stays the benchmark because it is the path a truck can actually take — and now the checks agree with it.
- Checker: preset continuous check PASS (no false positive on the real route); preset fold check PASS (the arc spreads the turn); doctored length FAIL (239.80 vs 238.80 — the measured length is real).

## What the numbers say

1. **The arc preset passes the checks the sharp-corner preset failed.** 239 steps, 238.80 m, turns PASS, fold PASS, footprint PASS, grass 0, curb 0. The turn was the code, not the driving.
2. **A\* and Hybrid A\* find the lane run (53/530), straight east to STOP.** It is cheaper and drivable — but it never goes to the bays. The preset is a manoeuvre, not a trip to a goal cell.
3. **The radius rule is slack on this goal.** STOP sits on the gate road; every radius MS 3–10 goes direct, 53/530. The old quadrant's loop was the quadrant's shallow depth, not the planner.
4. **RRT found a path 5/5, lengths 58.32–63.56, but every one fails the turn check, the fold check, and the footprint** (grass near STOP, north of the lane). More open pavement means more wandering, not a better path.
5. **The strict footprint check now works sharply:** the preset's arcs fit (0 grass), the lane run fits; the failures are RRT's wandering routes near STOP.
6. **The bend fix (Nov 12, his square, one knob at a time — see the combo file for the numbers):** the one-arc bend swung the trailer onto the grass (4 corners); his square — turn, straight, turn — fixed it at every straight length tried (bend peak 34.9° at S = 5 m, 0 grass, 0 curb); the wider arc was kinder on the angle but worse on the grass (R 10: 2 corners, R 12: 3 corners + 1 curb); going further forward alone changed nothing on the one-arc bend, but rescues the wide arc at 5 m and buys the square margin (0.47 m to 0.79 m). The tractor is clean on every variant — the trailer is the judge.

## Where it breaks / limits

- **History — the old 20 × 12 grid (superseded Nov 12).** The cells were not square (226 m / 20 one way, 83 m / 12 the other), no metre scale was set. The old numbers (A\* 20/208 = preset, Hybrid 216, RRT 22.26–23.92; then the widened-map numbers 19/202, 19/206, RRT 23.81–26.55) are history — **do not carry them forward**. The new grid is 1-m cells, correct from the start.
- **History — the 100 × 60 scale rebuild (superseded Nov 12, his catch).** The quadrant was modelled 100 m wide by 60 m deep. The width was close (100 vs 113) but the depth was wrong: a real quadrant is about half the yard each way, 113 × 42 m. The old scale-rebuild numbers (A\* 101/1122, Hybrid 119/1206, RRT 121.81–126.27, preset 141/1410) are history — **do not carry them forward**.
- **History — the 1-wide map (fixed Nov 12, his call).** The roads were a centre line, so a 2-wide truck's corners were off the pavement on the straight and the strict footprint check failed every route at step 2. Widened to pavement 1 cell to each side of the centre line.
- **PC clearance is the combo file's story now.** On this map the planners go direct along the gate road and never turn, so they never meet PC. RRT seed 55's tractor corner still reaches PC's cell (66, 32) at step 69. The swing that clears PC is built in the combo file.
- **A\* finds the lane run, not the job.** 53/530 is drivable, but it never goes to the bays — the goal cell does not say what the job is.
- **RRT paths are not drivable as drawn** (turns −73 to 87°, footprint grass on all five).
- **Point planners only.** The tractor's size is checked, not planned with. Stage 2 (combo file) adds the trailer.
- **The departure-heading fix (Nov 12, builder):** the first build of this file took each heading from the direction of the NEXT step, which put the trailer's hitch one step early and the step numbers one off. The judges now use the heading the route took INTO each cell — the heading the truck has at that cell. The tractor verdicts shifted one step (A\* fold step 9 → 10, preset turn step 76 → 77); the combo peak fell from 52.1° to 47.5° (combo file). The routes themselves did not change.
- **The apron fix (Nov 12, builder):** the first corrected-quadrant run had the preset's footprint FAIL at step 133 — the west leg's north corners (y ≈ 19.8) sat one row past the apron's north edge (y = 18). The apron is 19 m deep (y 2–20) for this reason: the back-up is 17 m and the west leg's corners need 2 m more. The preset's footprint now PASSES.
- **Grass as no-drive is a choice.** If the real yard has drivable grass, the map is wrong, not the planner.
- **History — the 113 × 42 quadrant (superseded Nov 12, his call).** The quadrant was modelled 113 m wide by 42 m deep (arithmetic half of the measured yard). The numbers on it (A\* 105/1110, Hybrid 135/1374 looping, RRT 130.85–143.38, preset 138/1380 with sharp corners, swing 55.3° / 2 grass) are history — **do not carry them forward**. The expansion to the whole yard superseded them: STOP moved to (63, 35), the preset is the semi-circle manoeuvre, and the turns are arcs.
- **Rough model, not a survey.** The extent is the measured yard (226.01 × 83.05 m, Nov 7); the truck/combo sizes, the bay pitch, PC's spot and offset, the fence line, the west block's pavement, and the semi-circle's exact radius and STOP point are assumed or model guesses as stated where they appear. The photo is the truth; the grid is the model.

## Runs / breaks / fixed / checked — log to fill in as he runs it

| Date | What I ran | What happened | What broke | What I changed | How I checked it |
|---|---|---|---|---|---|
| 2026-11-12 (builder) | `.py`, exit 0 — old 20 × 12 grid | A\* 20/208 = preset. Hybrid same cells, 216. RRT 5/5 found, 22.26–23.92, all fail turn check. All checker fakes caught. | 1. Grid checker priced Hybrid at 208, not 216. 2. Strict footprint check failed every route at step 2 — the road-width artefact. 3. RRT headings were floored to cells, hiding real turn angles. | 1. Added a Hybrid checker that re-adds straight 10 / arc 14. 2. Reframed the footprint check: hard contacts recorded, grass counted, map limit stated. 3. Headings taken from the continuous points. | Re-ran `.py` and the notebook, exit 0, same numbers. Notebook == `.py` verified mechanically. |
| 2026-11-12 (builder) | `.py`, exit 0 — **map widened, his call** | A\* now 19/202, NOT the preset — cuts the corner through the widened x=16 column, and that route has a 90° heading swing at step 15. Hybrid 19/206, one cell different, turns PASS. RRT 5/5 found, 23.81–26.55 (longer than before). Strict footprint FAIL on all: first fail step 11, PC's cell (15, 9), for both grid planners. All checker fakes caught (doctored totals now 212 vs 202, 216 vs 206). | Widening the road created a shortcut A\* could take and a truck cannot turn. Deviation was measured against A\*'s route, which is circular now that A\* ≠ preset. | Roads widened: pavement 1 cell each side of the centre line (top road rows 9–11, east road x 16–18). Footprint check made strict again: every corner on pavement. Preset hard-coded as PRESET_CELLS; deviation now measured against the driver's path. Explain-back Q1/Q3/Q4 rewritten to match the new map. | Re-ran `.py` and the rebuilt notebook, exit 0, same numbers. Notebook == `.py` verified mechanically. |
| 2026-11-12 (builder) | `.py`, exit 0 — **SCALE REBUILD, 1-m cells** | A\* 101/1122 (diagonal cut, fold step 10, footprint grass step 12). Hybrid 119/1206, turns/fold PASS, footprint FAIL PC (78, 48) step 67. RRT 5/5, 121.81–126.27, all fail turns + footprint. Preset 141/1410, turns/fold FAIL (sharp corners), footprint PASS. All checker fakes caught. | The old grid was never to scale; the fold was the grid's fault. The first build used the next step's heading for the judges (step numbers one off, combo peak inflated to 52.1°). | Rebuilt at 1-m cells from scratch; radius rule MIN_STRAIGHT = 10 (~10.5 m); fold check 90°/5; headings now the direction INTO each cell (combo peak corrected to 47.5°). | Re-ran `.py` and the rebuilt notebook, exit 0, same numbers. Notebook == `.py` verified mechanically. Radius sweep ms 10–13: 119/1206, 122/1240, 125/1270, 130/1320. Circle test: steady articulation at R = 10 m is 29.2°. |
| 2026-11-12 (builder) | `.py`, exit 0 — **QUADRANT CORRECTION, 113 × 42 m** | A\* 105/1110 (diagonal cut, fold step 34, footprint grass step 37). Hybrid 135/1374, loops to the bottom of the apron, arrives heading N, footprint FAIL PC (87, 31) step 76. RRT 5/5, 130.85–143.38, all fail turns + fold + footprint. Preset 138/1380, turns/fold FAIL (sharp corners), footprint PASS. Sweep MS 10→3: direct at MS=4 (112/1136); MS=5 dips 1 m; MS=10 loops. MS=11+ no path (combo file). All checker fakes caught. | The first scale rebuild modelled the quadrant 100 × 60 m — the depth was wrong (60 vs 42, his catch). The preset's footprint failed at step 133: the apron was 17 m deep and the west leg's north corners sat one row past it. | Re-derived the quadrant as 113 × 42 m (arithmetic half of the measured yard); re-placed gate, lane, bend, swing block, apron, STOP, B7, PC; apron deepened to 19 m (back-up 17 m + 2 m for the west leg's corners); added the radius sweep (MS 10→3); explain-back Q1/Q2/Q3/Q4 rewritten to the new numbers. | Re-ran `.py` and the rebuilt notebook, exit 0, same numbers. Notebook == `.py` verified mechanically. |
| 2026-11-12 (builder) | `.py`, exit 0 — **EXPANSION to the whole yard + ARC REBUILD** | A\* 53/530 (the lane run, straight east). Hybrid 53/530, same cells. RRT 5/5, 58.32–63.56, all fail turns + fold + footprint. Preset 233/2338, turns/fold/footprint PASS — the arc fixes the fold. Sweep MS 3–10 all 53/530. All checker fakes caught (incl. preset continuous check PASS, preset fold check PASS, doctored length 234.80 vs 233.80). | The old preset turned 90 degrees in one step at the bend and 45 in one step at each semi-circle arc — that single-step corner is where the peak articulation came from (combo file: 51.5°). The quadrant limit cut the model off at 113 × 42 m, so the semi-circle's open space was not in it. | Rebuilt the preset as straights + arcs (corner arcs R 6 m, semi-circle R 10.5 m, 33 steps of 5.5°); expanded the model to the whole yard 226 × 83 m; STOP moved to (63, 35) on the gate road (MODEL GUESS); preset priced by length (10/m). | Re-ran `.py` and the rebuilt notebook, exit 0, same numbers. Notebook == `.py` verified mechanically. |
| 2026-11-12 (builder) | `.py`, exit 0 — **THE BEND FIX, one knob at a time** | Preset now 239 steps, 238.80 m, cost 2388 (was 233/2338) — the bend is the square (two 45° arcs R 6 m, 5-m straight). Tractor clean on every bend variant (turns/fold PASS, grass 0, curb 0). Sweep: STEP 0 one arc 233/233.80; square S = 3/5/8 → 237/239/242 steps; wide R = 8/10/12 → 233/232/231 steps; further forward E = 5/10/15/20 → 243/253/263/273 steps. A* and Hybrid still 53/530, RRT 58.32–63.56. All checker fakes caught (incl. preset doctored length 239.80 vs 238.80). | The tractor is not the judge on the bend — its footprint clears on every variant. The bend fix is decided in the combo file, where the trailer is the judge. | Same patch as the combo file: `BEND_STRAIGHT = 5.0`, `CURB_W = 0.15 m`, the curb check on the footprint, the geometric bend window, the bend sweep (STEP 0 + three knobs + the two combinations). | Re-ran `.py` and the rebuilt notebook, exit 0, same numbers. Notebook == `.py` verified mechanically. |
| _his run — to fill in_ | | | | | |

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. A\* finds 53 steps, 530 — the lane run, straight east to STOP. The preset is 239 steps, about 238.80 m. Why is A\*'s route so much shorter — and why is the preset still the benchmark, if A\* is cheaper AND drivable?
2. Hybrid A\* finds the same 53 steps, 530. The radius rule (10 straights between arcs, about 10 m) never binds now. Why not — and what did the old quadrant's loop (MS=10 dipped to y = 2, MS=11+ no path) really show? (Clue: STOP is on the gate road; the planners reach it without turning. The loop was the quadrant's shallow depth, 42 m — the expansion removed it. The preset's bend is the square and its bottom arc is R 6 m, tighter than the rule — see the combo file.)
3. RRT found a path too, 5 times out of 5, but its routes are 58.32 to 63.56 long and every one fails the turn check. Why is an RRT path longer and more wandering — and why does the seed change the answer? (Clue: random points in the yard, not cells; it stops at the FIRST branch that reaches, not the cheapest. And the yard is bigger now — more open pavement to wander in.)
4. The OLD preset turned 90 degrees in one step at the bend and at the bottom — it FAILED the turn and fold checks. The NEW preset turns on arcs (the square at the bend, R 6 m at the bottom, R 10.5 m at the semi-circle) and PASSES both. What changed — and why is the preset still the benchmark? (Clue: the turns were the code, not the driving. The driver turns on arcs; the old grid drew corners. The drawing caught up with the driving.)

Then one change to try himself, with a prediction first: run RRT with seed 99. Does it find a path, how long, and does it stay closer to the preset or further away than the five runs here? The answer is withheld — run it and see.

## Files

- `planner-comparison-tractor.ipynb` — the Colab notebook..
- `planner-comparison-tractor.py` — the `.py` twin, same code..
- `README.md` — this file..

## Length correction — Nov 12 (his)
- The trailer OVERLAPS onto the tractor. Ballpark: the trailer front sits about 1 cell onto the tractor's length of 4 cells — about 1/4 of the tractor.
- Combo length = tractor + trailer MINUS the overlap, not tractor + trailer added end to end.
- The old model was wrong here: it put the trailer 0.5 cells BEHIND the tractor rear, with a gap, so the combo was about 1.5 cells too long in the grid yard versus the real world.
- His ballpark, pending a measured value. A correct, shorter combo turns tighter, so the fold numbers change on re-run.

## Ballpark estimate — Nov 12 (his)
- This ballpark is SPECIFIC to the combo length adjustment only: the trailer overlap, about 1/4 of the tractor (trailer front about 1 cell onto the tractor's 4-cell length).
- It is a ballpark estimate from visual cues and driver experience — not a measured value. More accurate measurement can follow on future builds.
- It does NOT cover the other figures in this scenario. Each of those stands on its own source, as stated where it appears.

## Entrance lane clearance — Nov 12 (his)
- About 2 ft on either side of the truck at the entrance lane — an estimate too.

## The 45-degree limit — Nov 12 (his)
- The 45-degree articulation limit was a MODELLING CHOICE with no source — a round number the build picked. It is not a measured standard and not a physical limit. He is right: it is arbitrary.
- Real reference (checked Nov 12): most fifth-wheel couplings allow about 45-60 degrees of horizontal swing. Above 45-60 degrees the loss-of-control risk climbs sharply. A jackknife that develops past about 15 degrees is almost impossible to recover.
- In the real world, trailers DO go beyond 45 degrees in turns, at low speed in a yard — that is normal turning, not a failure.
- In worse weather (wet, slippery), a big fold is riskier: a jackknife develops fast and is hard to recover, so drivers keep the fold smaller.
- Going over the grass is UNACCEPTABLE and does not happen. If the model shows the trailer on grass, the flaw is in the code, the plan, the build, or the combo criteria — not in the driving. The grass check is the hard line; the angle is a reported number, not a pass/fail.
- **Working limit now 50 degrees (his call, Nov 12 — raised from 45).** 50 is the line we judge against, NOT a wall: the articulation CAN go past 50 if the turn has to — the model reports the measured angle as it is; it does not clamp it or forbid it. The old 45 is kept VISIBLE: the swing measured 47.5 degrees, which FAILED the old 45 and PASSES the new 50 — showing it is the point, it shows the thinking. The arc re-measure is under both limits (combo file: semi-circle 27.8 degrees, under both).

## Tractor-to-trailer gap — Nov 12 (his)
- About 5-6 ft from the back of the tractor to the reefer motor face.
- The gap is ADJUSTABLE — sliding fifth wheel ("adjustors"): a few tractors run with the trailer about 8-10 ft behind, but those are rare.
