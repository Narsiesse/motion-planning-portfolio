# Run 2 results — the comparison re-run on the corrected yard
### Nov 13, 2026 — Run 2 of the three-run plan

**Governing principle (his, Nov 13, 16:10): "Use the information from the first build to guide this build. All we did was correct the yard so it should work."**

His instructions for this run, recorded as given:

- (16:07) "Use my path like the original version too."
- (16:08) "use the logic we did during the first version and fine tune if it gets the task done and make notes."

So Run 2 is the first build re-run on the corrected yard: Run 1's preset logic (his manoeuvre and the square-corner construction), Run 1's vehicle and cost constants, Run 1's judges and checkers. The ONLY new input is the corrected yard from the resurvey (v6). Fine-tunes were allowed where the corrected yard forced one — each is noted below with what changed, where, why, and by how much. Anything that would alter the manoeuvre itself is not a fine-tune — it is reported as a finding, not built.

The three runs: **Run 1 = the original build** (kept untouched). **Run 2 = his locations** (this run). **Run 3 = postponed** (the white-square variant — postponed, not concealed).

Files built: `frobi-map-run2.py` (the corrected working map; renders `frobi-map-run2.png`) and `run2-comparison-nov13.py` (the re-run; renders `run2-routes-nov13.png`). No Run 1 file was overwritten.

---

## The table — Run 1 vs Run 2

Run 1 figures are quoted from the original files. Run 2 figures are from this build.

| Route | Run 1 | Run 2 |
|---|---|---|
| **Preset** (his manoeuvre) | 168 steps, 166.82 m, cost 1668 | 99 steps, 97.95 m, cost 979 |
| Preset peak articulation — bend | 34.9° | 34.9° |
| Preset peak — bottom arc | 29.7° | 29.2° |
| Preset peak — north turn | 29.2° | 29.2° |
| Preset grass / curb corners | 0 / 0 | **4 / 0 — FAIL, see Finding 1** |
| **A\* START → STOP** | 53 steps, cost 530 | 27 steps, cost 342 |
| **Back-up STOP → B7** | 34 steps, cost 340 (line-up 17/170 + back-up 17/170) | 44 steps, 44.18 m, cost 442 (grid pricing: 44 steps, cost 456) |
| **Exit loop** | 277 steps, cost 2910 | 142 steps, cost 1520 |
| A\* for the exit (B7 → out) | 63 steps, cost 770 | 74 steps, cost 832 |
| Loop minus A\* | +214 steps, +2140 cost | +68 steps, +688 cost |
| **Follower on the loop** (look-ahead 2) | biggest error 7.37 m (step 127); reached YES; final error 0.27 m; 306 steps | biggest error 3.77 m (step 26); reached YES; final error 0.21 m; 150 steps |

Run 1 sources: preset figures from `planner-comparison-combo/planner-comparison-combo.py` (header) and `whole-stack-frobi/README-whole-stack-frobi.md`; the A\* entry (53/530) from the comparison's run output, confirmed by `exit-driver-loop/exit-driver-loop.py`'s entry check; the back-up halves from the whole-stack README and the combo file; the loop, exit A\* and follower figures from `exit-driver-loop/README-exit-driver-loop.md`.

The routes are shorter in Run 2 because the yard is smaller than the old rectangle made it — the corrected START sits at the gate, not at the far west end of a 226 m box. The methods did not change; the map did.

---

## What the map changed (and what it did not)

- **The flaw fixed:** Run 1's map listed six pavement blocks and made everything else grass by default. The Run 2 map makes the lot interior **pavement by default**; grass exists only where measured — the island oval, the car-park patch, and outside the lot boundary.
- The frame is the same (B7 at (63, 1), x east, y north) but taller — 226 × 95 instead of 226 × 83 — because the true north edge, with the entrance corridor on it, rises past the old rectangle's top at the west end. The added rows are all berm/outside; no route uses them.
- Unchanged, copied from Run 1: the combo (tractor 6 × 2.6 m, trailer 16.15 m, overlap 1.5 m, combo 20.65 m), move cost 10 straight / 14 diagonal, the trailer-follow model (lag 9.575 m), the articulation judging line (50°, his ruling; the old 45° kept visible), the curb rule (0.15 m), the footprint/combo judges, and the route checkers.
- Map choices worth naming: the fence is rasterized as the cells within about half a metre of the fence line (a full cell thick in places — this matters in Finding 2). The gate is retracted open (the scenario), so no wall is rasterized at the gate mouth; east of the gate the lot-edge line is a pavement seam inside the jogged fence, not a wall. The 2-ft median at the gate is drawn on the map picture but not rasterized as blocked cells — sub-cell width, like Run 1's curb.

---

## Route by route

### 2a. The preset — his manoeuvre on the true yard

Construction: Run 1's, exactly — east along the gate road from START (92.5, 65.7), the square at the bend (45° arc R6, 5-m straight, 45° arc R6), south past PC, bottom arc R10, west, north arc R10 into STOP (67, 45), arriving heading north.

- Route checker: **PASS**. Turn check: **PASS**. Fold check: **PASS**.
- Peaks: bend **34.9°** — the same peak Run 1 measured, which is expected: the square's geometry did not change. Bottom arc 29.2°, north turn 29.2°. All under the old 45° line as well as the 50° judging line.
- Footprint/combo: **FAIL** — trailer grass corners 4, curb 0. Finding 1.

### The back-up — STOP → B7

One straight reverse, 44.18 m (FT3 below). Checked both ways Run 1 checked its halves:

- Line-up portion (the first ~28 m of the reverse), footprint and combo on the body facing back toward STOP: **PASS / PASS**, grass 0, curb 0, articulation 0.0°.
- The full segment as grid cells, route checker: **PASS** (44 steps, cost 456 by grid pricing; 442 by the continuous pricing the preset uses).
- As in Run 1, the trailer's body inside the bay is not checked — the bay is a notch in the face. Known limit, unchanged.

### 2b. A\* START → STOP

27 steps, cost 342 — much cheaper than the preset, because on the open lot A\* cuts the diagonal from the gate straight to STOP. Route checker: **PASS** (the cell path itself is legal). But judged as a combo route: **FAIL** — the tractor's rectangle clips the island's north edge from the very first step (18 grass corners), the trailer swings over the island (9 grass corners, 3 curb), and the articulation peaks at **71.2°** (step 13) — past the 50° line and past the 45–60° coupling range. Same lesson as Run 1, sharper: a cell-legal A\* path is not a drivable combo route.

### 2c. The exit loop — his loop, re-anchored

142 steps, cost 1520. Route checker: **PASS**. A\* B7 → gate: 74 steps, cost 832 (checker PASS) — so his loop takes 68 more steps and 688 more cost than A\*'s cheapest, a much smaller gap than Run 1's (214 / 2140), because the corrected yard is smaller and more open.

The follower (Run 1's Days 17–18 model, same constants — speed 1.0, steer limit 0.3, the 0.2 m north push, look-ahead 2 with the halving rule), computed identically to Run 1:

- Biggest error **3.77 m** at step 26, on the north-east-up-the-apron leg.
- Reached the gate: **YES**. Final error **0.21 m**. Follower took 150 steps (plan 142).
- Tracking checker: **PASS**. Pavement checker: **PASS** — closest approach to grass 0.99 m (step 92).

The stricter footprint/combo judges (which Run 1 applied to the entry routes, not to this loop) find three things on the loop — Finding 3.

---

## Fine-tunes applied (his 16:08 instruction — each one noted)

- **FT1 — the bend re-anchored.** Run 1's square sat where its map put PC. On the true map the square is placed so its south leg runs at x = 115.0, 10 m east of PC's east end (105) — the bend still sits at PC, as his drawing shows. The square's own numbers (R6 arcs, 5-m straight) are Run 1's, unchanged. Distance moved: the square's entry sits at x = 105.46 on the gate road.
- **FT2 — the north arc delivers STOP directly.** Run 1 had an 11-m north straight after its north arc because its STOP sat 21 m north of the west row. The corrected STOP (67, 45) sits exactly one north-arc radius (10 m) north of the west row (y = 35), so the arc ends on STOP heading north and no straight is needed. The manoeuvre — west, then arc north into STOP — is unchanged.
- **FT3 — the back-up runs as one segment.** Run 1 split STOP → B7 at a line-up point because its STOP sat on B7's column. The corrected STOP is 4 m east of the column (inside the photo's ±3 m), so the same straight reverse runs in one segment, 44.18 m. It was still measured both ways Run 1 measured its halves (see above).
- **FT4 — the exit loop's waypoints re-anchored to the corrected features.** (63, 1) B7 unchanged. Run 1's (100, 8) would drive through the corrected docked trailers (noses reach y 20–22), and the greedy builder's first diagonal out of the bay clipped the building corner at cell (66, 2) — so the pull-out goes straight north up B7's open column to (63, 12) first, then east to (66, 23), clear of the noses. (150, 20) → (128, 25): north of the noses, west of the car-park grass patch; Run 1's cell is outside the corrected lot. (170, 32) → (130, 44): up the east side between the patch and the staging row; Run 1's cell is outside the lot. (120, 36) → (120, 58): the turn onto the gate road, joining the corridor at the top. (0, 36) → (95, 66): the black dot sits at the gate in his exit drawing; the cell is the gate mouth in the exit lane, just south of the median. The construction (greedy 8-direction steps), the pricing and the follower are Run 1's, unchanged. The re-anchored loop costs the same steps as the direct diagonal version would have — the pull-out kink is free.

---

## Findings (reported, not tuned away)

### Finding 1 — the preset's trailer tail crosses the corridor's north fence at the bend

The preset's centreline is legal everywhere (checker PASS) and its articulation is fine. But through the bend (steps 24–29), the trailer's tail swings north across the jog fence line — worst corner (104.66, 71.10) at step 27, **0.73 m past the line**; four of the swung corners land in grass (berm) cells north of the corridor, two in fence cells. Why: the corridor is only 8.2 m wide, the truck runs 1.31 m off its south line, and a 16.15 m trailer swinging through the R6 square throws its tail about 7.6 m north of its centre. In Run 1's yard the road had open apron north of it, so the same swing touched nothing. Fixing this would mean a different turn at the bend — a wider arc, not the square — which is a different manoeuvre, not a fine-tune. **Reported as-is, per his instruction.** On the ground this says: the square-corner bend, as modelled, does not fit the entrance corridor with a 53-ft trailer; the real drive arcs wide over the island instead.

### Finding 2 — at the gate, the combo straddles the rasterized fence (raster thickness, no true contact)

Three corners land in fence-raster cells at the start: the tractor's SW corner at step 1 (0.33 m clear of the true fence line, lot side) and the trailer's corners at steps 10 and 16 (up to 0.99 m clear, road side — at the start the trailer is still out on the road west of the gate, as a real combo at the gate would be). The 1-m raster makes the fence a full cell thick; the true line is not crossed at the gate. Named here so the FAIL on paper is not misread as the truck hitting the fence.

### Finding 3 — the exit loop under the stricter judges

- At steps 0–1 the tractor's rear corners hang south of the map's edge (y < 0): the truck starts docked in the bay, and its rectangle reaches ~3 m behind the B7 point, into the dock. A start artefact of any route that begins at B7 — Run 1 had the same shape of limit (its loop was never footprint-judged).
- Step 86 (up the east side): one tractor corner reaches 0.46 m into the car-park grass patch's west-edge cell (133, 28).
- Step 125 (west along the gate road): one tractor corner crosses the jog fence line by 0.51 m on the diagonal leg down to the gate (step 124's corner touches a fence-raster cell 0.27 m inside the line).
- The combo judge peaks at **79.0°** at the loop's greedy cell corners (first over the 50° line at step 25, peak at step 87) — the cell path turns sharper than any driven path would; the follower, which is the driven version, stays on pavement throughout (its own checkers PASS). The trailer also hangs south of the bay at the loop's start, the same artefact as the tractor's rear corners.

### Finding 4 — A\* is not combo-drivable on this yard (see 2b)

27 steps / cost 342 on cells, but the rectangle clips the island from step 0 and the articulation peaks at 71.2°. The preset remains the drivable reference; A\* remains the cheap-but-naive baseline. Same roles as Run 1.

---

## Map verification (the checks named for this build)

- START cell (92, 65): pavement, not blocked; the START point sits 1.31 m north of the fence line — inside the 8.2 m corridor. ✔
- Island: 159 grass cells, x 81–100, y 52–62 — the 20 × 10 m oval at (91.0, 57.8); centre cell (91, 57) is grass; zero cells shared with PC. ✔
- STOP cell (67, 45): pavement, not blocked, not inside any docked trailer. ✔
- The five docked trailers rasterize at 16.1–17.1 m against the drawn 16.15 m (the +1 is the cell-centre convention). ✔
- B7's column x = 63, y 2–45: no blocked cells — the back-up's line is clear. ✔
- The rendered map (`frobi-map-run2.png`) was checked against the v6 proposal picture: trapezoid lot, corridor and jog at the top, island under the gate, PC on the bend, STOP in the open lot, B7 and the five trailers on the face, staging row NE, dropped row W, building south of the face. ✔

## What did not run

Nothing downstream was rebuilt — tracking-error, cost-on-turn and live-replan stay on Run 1 until their turn, in order. Run 3 remains postponed.


---

# ADDENDUM - THE BEND FIX (tuning, Nov 13)

Appended after the Run 2 results above, under the
driver's instructions of Nov 13, 16:32-16:47. Run
2's files are unchanged; the tuned preset is a new
file, `run2-tuned-preset-nov13.py`, with pictures
`run2-tuned-routes-nov13.png` and
`run2-tuned-bend-zoom-nov13.png`.

## His instructions (verbatim)

16:32: "a different manoeuvre to solve the swing
over jog because this works so fine tune and turn
knobs until no issues and record all charges
[changes] then return"

16:40 - his diagnosis and construction: "Look at
this image see the trucks path is straight out and
almost hits the black fence if yes then adjust and
have the truck turn slightly to follow the fence
then begin the bigger turn to go to front of B7. I
think the truck hit the fence because it was
heading straight at it but if parallel to fence
the trailer will not hit the black fence."

16:44: "Follow the images and use them as the
template, not your assumptions."

16:47: "in your image I see the fence jog - it
seems jagged and not straight. Go look at your
image with the paths and see the jagged fence
which should be a straight line."

## Template check FIRST (16:44) - the fence line vs v6

Before any tuning, the working map's fence was
measured against the v6 template
(`map-proposed-nov13-v6.png` +
`resurvey-proposal-nov13.md`):

- Endpoints: both (24, 79) -> (155, 51). The gate
  foot sits on the line within 0.19 m in both.
- Across the bend's x-range the two lines are
  0.23 m apart at x=95, 0.26 at x=105, 0.30 at
  x=115, 0.34 at x=125 - inside the survey's
  +/-3 m tolerance, and inside the proposal's own
  "berm +/- a metre or two" note.
- Jog offset: 8.2 m in both (v5/v6 text: 8.23 m).
  Corridor width: 8.2 m in both. Run 2's preset
  centreline ran 4.25 m from the jog line at the
  bend entry; v6 draws no route, its drive runs in
  the same 8.2 m corridor.

VERDICT: the fence LINE is the same straight line
as v6's - NOT a map divergence. Tuning proceeded.

What he saw in the working build is the RASTER:
across x 95-125 the fence is drawn as 32 stepped
1 m cells; 18 of them have centres SOUTH of the
true line, and the black cells reach up to
1.18 m into the corridor beyond the line. In the
picture that stepped band reads as the fence
bulging into the driving ground. Per his 16:47
ruling: the fence is drawn as a straight line in
the tuned pictures, clearance is judged against
the true line only, and fence-raster cell contacts
are counted and named but are NOT violations.

## Judging

"NO ISSUES" = route, turn and fold checkers PASS
(Run 2's judges, unchanged); footprint/combo
judged against TRUE geometry - 0 grass corners,
0 hard-obstacle contacts, 0 curb contacts, 0
crossings of the true fence lines; articulation
peaks reported as measured against the 50 deg
judging line (old 45 noted where relevant).
The baseline re-measured this way reproduces
Finding 1 exactly: 99 steps, cost 979, peak
34.9 deg, tail +0.74 m past the jog line at
step 27 (the doc above says 0.73 - rounding),
4 grass corners, west fence min clearance
0.20 m (no true contact at the gate - Finding 2).

## The search

Knobs, per his construction: where the slight
alignment turn happens (pre = flat-east metres
before it), the alignment radius Ra, the parallel
offset (set by pre/Ra - the run's distance inside
the corridor from the lot-edge line), the bigger
turn's radius Rb, and the south leg it exits on
(xs). The tail (south -> west -> north arc into
STOP) and the back-up are untouched.

308 trials in two grids (1-200 coarse, 201-308
refinement); 88 came back fully clean. His
diagnosis held: every clean trial runs fence-
parallel first - no flat-east entry survives,
because the flat entry is what threw the tail at
the fence.

## The winner - trial 217

- Alignment turn: starts at START (pre 0), radius
  10 m, heading 0 -> -12.07 deg (the fence's own
  angle). The turn is slight, as he said.
- Parallel run: centreline 1.53 m inside the
  corridor from the lot-edge line (6.67 m from
  the jog fence), 2.6 m long.
- The bigger turn: radius 20 m, heading -12.07
  -> -90 deg (due south), exiting on the south
  leg x = 113 - 8 m east of PC's east end (105),
  then his tail unchanged.
- Numbers: 91 steps, 89.73 m, cost 897.
- Articulation: entry+bend peak 15.1 deg at
  step 33 (the square's bend peak was 34.9 deg).
  Whole-route peak 29.2 deg at step 88 - set by
  the unchanged R10 tail arcs, same as Run 2.
  Under the 50 deg line everywhere; under 45 too.
- Clearances to the true fence lines: jog line
  minimum 2.88 m (was: 0.74 m PAST the line);
  west fence line minimum 0.18 m at the gate.
- True-geometry judge: grass 0, hard 0, curb 0,
  route/turn/fold PASS - NO ISSUES.
- Fence-raster contacts: 3, all at the gate in
  the first steps (the step-1 tractor corner in
  cell (90, 64) and the trailer corners while it
  is still coming through the gate, 9.575 m
  behind the tractor - the Finding 2 straddle,
  on road pavement, never a line crossing).
  Run 2's raw judges flag exactly those cells
  (footprint first fail (1, (90.56, 64.53),
  (90, 64))) - recorded, not violations, per
  the 16:47 ruling.
- Runner-up, trial 216 (same knobs, xs 112):
  clearance also 2.88 m, cost 879, west min
  0.23 m, but the parallel run is 1.6 m - 217
  was picked because its 2.6 m parallel run is
  the clearer "run parallel with the fence".

Beside Run 2's preset: 99 steps / 97.95 m /
cost 979 -> 91 steps / 89.73 m / cost 897
(-82). Bend peak 34.9 deg -> 15.1 deg. Tail at
the fence: +0.74 m past the line, footprint
FAIL -> 2.88 m clear, NO ISSUES. His
construction is also the shorter route: the
square spent metres folding south-east; the
parallel entry and the one wide arc do not.

## Side-by-side with the template (final check)

The tuned routes picture was checked against the
v6 image's fence/path relationship: in both, the
fence stays on the OUTSIDE (the north edge) as a
straight line, the corridor runs with it, and the
driving ground stays clear below. In the tuned
picture the route runs inside that corridor and
the trailer rectangles stay below the fence line
through the whole bend (zoom picture) - by eye,
and by the measured 2.88 m minimum clearance to
the line.

## Trial table - all 308 trials

Columns: pre = flat-east metres before the
alignment turn; Ra = alignment radius; Rb =
bigger-turn radius; xs = south leg x; offset =
parallel-run offset from the lot-edge line;
par run = parallel length; jog worst = worst
signed distance past the jog fence line
(negative = clear by that much); west min =
minimum distance to the west fence line.

| trial | pre | Ra | Rb | xs | offset | par run | steps | cost | peak | jog worst | west min | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 6 | 12 | 111 | 1.44 | 7.9 | 88 | 881 | 29.2 | -1.70 | 0.03 | west fence min 0.03 m |
| 2 | 0 | 6 | 12 | 113 | 1.44 | 10.0 | 92 | 917 | 29.2 | -1.70 | 0.05 | west fence min 0.05 m |
| 3 | 0 | 6 | 12 | 115 | 1.44 | 12.0 | 95 | 953 | 29.2 | -1.70 | 0.06 | west fence min 0.06 m |
| 4 | 0 | 6 | 12 | 117 | 1.44 | 14.1 | 99 | 989 | 29.2 | -1.70 | 0.07 | west fence min 0.07 m |
| 5 | 0 | 6 | 14 | 111 | 1.44 | 6.3 | 88 | 876 | 29.2 | -2.10 | 0.10 | PASS |
| 6 | 0 | 6 | 14 | 113 | 1.44 | 8.4 | 91 | 912 | 29.2 | -2.10 | 0.08 | west fence min 0.08 m |
| 7 | 0 | 6 | 14 | 115 | 1.44 | 10.4 | 95 | 948 | 29.2 | -2.10 | 0.08 | west fence min 0.08 m |
| 8 | 0 | 6 | 14 | 117 | 1.44 | 12.4 | 98 | 984 | 29.2 | -2.10 | 0.12 | PASS |
| 9 | 0 | 6 | 16 | 111 | 1.44 | 4.7 | 88 | 871 | 29.2 | -2.45 | 0.12 | PASS |
| 10 | 0 | 6 | 16 | 113 | 1.44 | 6.7 | 92 | 907 | 29.2 | -2.45 | 0.02 | west fence min 0.02 m |
| 11 | 0 | 6 | 16 | 115 | 1.44 | 8.8 | 95 | 943 | 29.2 | -2.45 | 0.01 | west fence min 0.01 m |
| 12 | 0 | 6 | 16 | 117 | 1.44 | 10.8 | 99 | 979 | 29.2 | -2.45 | 0.03 | west fence min 0.03 m |
| 13 | 0 | 6 | 18 | 111 | 1.44 | 3.1 | 86 | 865 | 29.2 | -2.73 | 0.12 | PASS |
| 14 | 0 | 6 | 18 | 113 | 1.44 | 5.1 | 90 | 902 | 29.2 | -2.73 | 0.12 | PASS |
| 15 | 0 | 6 | 18 | 115 | 1.44 | 7.2 | 93 | 938 | 29.2 | -2.73 | 0.09 | west fence min 0.09 m |
| 16 | 0 | 6 | 18 | 117 | 1.44 | 9.2 | 97 | 974 | 29.2 | -2.73 | 0.10 | PASS |
| 17 | 0 | 6 | 20 | 111 | 1.44 | 1.5 | 86 | 860 | 29.2 | -2.97 | 0.12 | PASS |
| 18 | 0 | 6 | 20 | 113 | 1.44 | 3.5 | 91 | 896 | 29.2 | -2.97 | 0.12 | PASS |
| 19 | 0 | 6 | 20 | 115 | 1.44 | 5.5 | 95 | 936 | 168.2 | -2.97 | 0.01 | turn FAIL; fold FAIL; peak 168.2 > 50; west fence min 0.01 m |
| 20 | 0 | 6 | 20 | 117 | 1.44 | 7.6 | 99 | 980 | 168.3 | -2.97 | 0.04 | turn FAIL; fold FAIL; peak 168.3 > 50; west fence min 0.04 m |
| 21 | 0 | 10 | 12 | 111 | 1.53 | 7.1 | 88 | 882 | 29.2 | -1.62 | 0.00 | west fence min 0.00 m |
| 22 | 0 | 10 | 12 | 113 | 1.53 | 9.1 | 92 | 918 | 29.2 | -1.62 | 0.03 | west fence min 0.03 m |
| 23 | 0 | 10 | 12 | 115 | 1.53 | 11.2 | 95 | 954 | 29.2 | -1.62 | 0.03 | west fence min 0.03 m |
| 24 | 0 | 10 | 12 | 117 | 1.53 | 13.2 | 99 | 990 | 29.2 | -1.62 | 0.03 | west fence min 0.03 m |
| 25 | 0 | 10 | 14 | 111 | 1.53 | 5.5 | 88 | 877 | 29.2 | -2.01 | 0.19 | PASS |
| 26 | 0 | 10 | 14 | 113 | 1.53 | 7.5 | 92 | 913 | 29.2 | -2.01 | 0.13 | PASS |
| 27 | 0 | 10 | 14 | 115 | 1.53 | 9.5 | 96 | 949 | 29.2 | -2.01 | 0.12 | PASS |
| 28 | 0 | 10 | 14 | 117 | 1.53 | 11.6 | 99 | 985 | 29.2 | -2.01 | 0.09 | west fence min 0.09 m |
| 29 | 0 | 10 | 16 | 111 | 1.53 | 3.8 | 88 | 871 | 29.2 | -2.36 | 0.09 | west fence min 0.09 m |
| 30 | 0 | 10 | 16 | 113 | 1.53 | 5.9 | 92 | 908 | 29.2 | -2.36 | 0.07 | west fence min 0.07 m |
| 31 | 0 | 10 | 16 | 115 | 1.53 | 7.9 | 95 | 944 | 29.2 | -2.36 | 0.03 | west fence min 0.03 m |
| 32 | 0 | 10 | 16 | 117 | 1.53 | 10.0 | 99 | 980 | 29.2 | -2.36 | 0.01 | west fence min 0.01 m |
| 33 | 0 | 10 | 18 | 111 | 1.53 | 2.2 | 86 | 866 | 29.2 | -2.64 | 0.23 | PASS |
| 34 | 0 | 10 | 18 | 113 | 1.53 | 4.3 | 90 | 902 | 29.2 | -2.64 | 0.23 | PASS |
| 35 | 0 | 10 | 18 | 115 | 1.53 | 6.3 | 94 | 939 | 29.2 | -2.64 | 0.09 | west fence min 0.09 m |
| 36 | 0 | 10 | 18 | 117 | 1.53 | 8.4 | 97 | 975 | 29.2 | -2.64 | 0.10 | PASS |
| 37 | 0 | 10 | 20 | 111 | 1.53 | 0.6 | 87 | 861 | 29.2 | -2.88 | 0.23 | PASS |
| 38 | 0 | 10 | 20 | 113 | 1.53 | 2.6 | 91 | 897 | 29.2 | -2.88 | 0.18 | PASS |
| 39 | 0 | 10 | 20 | 115 | 1.53 | 4.7 | 95 | 935 | 168.1 | -2.88 | 0.06 | turn FAIL; fold FAIL; peak 168.1 > 50; west fence min 0.06 m |
| 40 | 0 | 10 | 20 | 117 | 1.53 | 6.7 | 99 | 979 | 168.3 | -2.88 | 0.10 | turn FAIL; fold FAIL; peak 168.3 > 50; west fence min 0.10 m |
| 41 | 3 | 6 | 12 | 111 | 2.07 | 4.9 | 89 | 887 | 29.2 | -1.08 | 0.06 | west fence min 0.06 m |
| 42 | 3 | 6 | 12 | 113 | 2.07 | 6.9 | 92 | 923 | 29.2 | -1.08 | 0.04 | west fence min 0.04 m |
| 43 | 3 | 6 | 12 | 115 | 2.07 | 9.0 | 96 | 959 | 29.2 | -1.08 | 0.02 | west fence min 0.02 m |
| 44 | 3 | 6 | 12 | 117 | 2.07 | 11.0 | 100 | 995 | 29.2 | -1.08 | 0.00 | west fence min 0.00 m |
| 45 | 3 | 6 | 14 | 111 | 2.07 | 3.2 | 88 | 881 | 29.2 | -1.48 | 0.26 | PASS |
| 46 | 3 | 6 | 14 | 113 | 2.07 | 5.3 | 92 | 918 | 29.2 | -1.48 | 0.10 | PASS |
| 47 | 3 | 6 | 14 | 115 | 2.07 | 7.3 | 95 | 954 | 29.2 | -1.48 | 0.14 | PASS |
| 48 | 3 | 6 | 14 | 117 | 2.07 | 9.4 | 99 | 990 | 29.2 | -1.48 | 0.12 | PASS |
| 49 | 3 | 6 | 16 | 111 | 2.07 | 1.6 | 89 | 876 | 29.2 | -1.82 | 0.16 | PASS |
| 50 | 3 | 6 | 16 | 113 | 2.07 | 3.7 | 92 | 912 | 29.2 | -1.82 | 0.11 | PASS |
| 51 | 3 | 6 | 16 | 115 | 2.07 | 5.7 | 96 | 949 | 29.2 | -1.82 | 0.14 | PASS |
| 52 | 3 | 6 | 16 | 117 | 2.07 | 7.8 | 99 | 985 | 29.2 | -1.82 | 0.09 | west fence min 0.09 m |
| 53 | 3 | 6 | 18 | 111 | 2.07 | 0.0 | 87 | 871 | 29.2 | -2.10 | 0.20 | PASS |
| 54 | 3 | 6 | 18 | 113 | 2.07 | 2.1 | 91 | 907 | 29.2 | -2.10 | 0.20 | PASS |
| 55 | 3 | 6 | 18 | 115 | 2.07 | 4.1 | 94 | 944 | 29.2 | -2.10 | 0.11 | PASS |
| 56 | 3 | 6 | 18 | 117 | 2.07 | 6.1 | 98 | 980 | 29.2 | -2.10 | 0.05 | west fence min 0.05 m |
| 57 | 3 | 6 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 58 | 3 | 6 | 20 | 113 | 2.07 | 0.4 | 91 | 902 | 29.2 | -2.34 | 0.27 | PASS |
| 59 | 3 | 6 | 20 | 115 | 2.07 | 2.5 | 94 | 938 | 29.2 | -2.34 | 0.06 | west fence min 0.06 m |
| 60 | 3 | 6 | 20 | 117 | 2.07 | 4.5 | 99 | 975 | 29.2 | -2.34 | 0.20 | PASS |
| 61 | 3 | 10 | 12 | 111 | 2.16 | 4.0 | 89 | 887 | 29.2 | -0.99 | 0.15 | PASS |
| 62 | 3 | 10 | 12 | 113 | 2.16 | 6.1 | 92 | 924 | 29.2 | -0.99 | 0.13 | PASS |
| 63 | 3 | 10 | 12 | 115 | 2.16 | 8.1 | 96 | 960 | 29.2 | -0.99 | 0.12 | PASS |
| 64 | 3 | 10 | 12 | 117 | 2.16 | 10.1 | 100 | 996 | 29.2 | -0.99 | 0.12 | PASS |
| 65 | 3 | 10 | 14 | 111 | 2.16 | 2.4 | 88 | 882 | 29.2 | -1.39 | 0.21 | PASS |
| 66 | 3 | 10 | 14 | 113 | 2.16 | 4.4 | 92 | 918 | 29.2 | -1.39 | 0.01 | west fence min 0.01 m |
| 67 | 3 | 10 | 14 | 115 | 2.16 | 6.5 | 95 | 955 | 29.2 | -1.39 | 0.05 | west fence min 0.05 m |
| 68 | 3 | 10 | 14 | 117 | 2.16 | 8.5 | 100 | 991 | 29.2 | -1.39 | 0.11 | PASS |
| 69 | 3 | 10 | 16 | 111 | 2.16 | 0.8 | 89 | 877 | 29.2 | -1.73 | 0.07 | west fence min 0.07 m |
| 70 | 3 | 10 | 16 | 113 | 2.16 | 2.8 | 92 | 913 | 29.2 | -1.73 | 0.20 | PASS |
| 71 | 3 | 10 | 16 | 115 | 2.16 | 4.9 | 96 | 949 | 29.2 | -1.73 | 0.18 | PASS |
| 72 | 3 | 10 | 16 | 117 | 2.16 | 6.9 | 99 | 986 | 29.2 | -1.73 | 0.18 | PASS |
| 73 | 3 | 10 | 18 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 74 | 3 | 10 | 18 | 113 | 2.16 | 1.2 | 91 | 908 | 29.2 | -2.01 | 0.29 | PASS |
| 75 | 3 | 10 | 18 | 115 | 2.16 | 3.2 | 94 | 944 | 29.2 | -2.01 | 0.02 | west fence min 0.02 m |
| 76 | 3 | 10 | 18 | 117 | 2.16 | 5.3 | 98 | 980 | 29.2 | -2.01 | 0.04 | west fence min 0.04 m |
| 77 | 3 | 10 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 78 | 3 | 10 | 20 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 79 | 3 | 10 | 20 | 115 | 2.16 | 1.6 | 95 | 939 | 29.2 | -2.25 | 0.16 | PASS |
| 80 | 3 | 10 | 20 | 117 | 2.16 | 3.7 | 99 | 975 | 29.2 | -2.25 | 0.17 | PASS |
| 81 | 6 | 6 | 12 | 111 | 2.70 | 1.8 | 89 | 892 | 29.2 | -0.45 | 0.19 | PASS |
| 82 | 6 | 6 | 12 | 113 | 2.70 | 3.8 | 93 | 929 | 29.2 | -0.45 | 0.15 | PASS |
| 83 | 6 | 6 | 12 | 115 | 2.70 | 5.9 | 97 | 965 | 29.2 | -0.45 | 0.17 | PASS |
| 84 | 6 | 6 | 12 | 117 | 2.70 | 7.9 | 100 | 1001 | 29.2 | -0.45 | 0.19 | PASS |
| 85 | 6 | 6 | 14 | 111 | 2.70 | 0.2 | 90 | 887 | 29.2 | -0.85 | 0.28 | PASS |
| 86 | 6 | 6 | 14 | 113 | 2.70 | 2.2 | 92 | 923 | 29.2 | -0.85 | 0.05 | west fence min 0.05 m |
| 87 | 6 | 6 | 14 | 115 | 2.70 | 4.3 | 96 | 960 | 29.2 | -0.85 | 0.10 | PASS |
| 88 | 6 | 6 | 14 | 117 | 2.70 | 6.3 | 100 | 996 | 29.2 | -0.85 | 0.09 | west fence min 0.09 m |
| 89 | 6 | 6 | 16 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 90 | 6 | 6 | 16 | 113 | 2.70 | 0.6 | 93 | 918 | 29.2 | -1.19 | 0.22 | PASS |
| 91 | 6 | 6 | 16 | 115 | 2.70 | 2.6 | 96 | 954 | 29.2 | -1.19 | 0.10 | west fence min 0.10 m |
| 92 | 6 | 6 | 16 | 117 | 2.70 | 4.7 | 100 | 991 | 29.2 | -1.19 | 0.07 | west fence min 0.07 m |
| 93 | 6 | 6 | 18 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 94 | 6 | 6 | 18 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 95 | 6 | 6 | 18 | 115 | 2.70 | 1.0 | 95 | 949 | 29.2 | -1.47 | 0.01 | west fence min 0.01 m |
| 96 | 6 | 6 | 18 | 117 | 2.70 | 3.1 | 98 | 985 | 29.2 | -1.47 | 0.16 | PASS |
| 97 | 6 | 6 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 98 | 6 | 6 | 20 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 99 | 6 | 6 | 20 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 100 | 6 | 6 | 20 | 117 | 2.70 | 1.5 | 98 | 980 | 29.2 | -1.71 | 0.14 | PASS |
| 101 | 6 | 10 | 12 | 111 | 2.79 | 0.9 | 90 | 893 | 29.2 | -0.36 | 0.28 | PASS |
| 102 | 6 | 10 | 12 | 113 | 2.79 | 3.0 | 93 | 929 | 29.2 | -0.36 | 0.06 | west fence min 0.06 m |
| 103 | 6 | 10 | 12 | 115 | 2.79 | 5.0 | 97 | 965 | 29.2 | -0.36 | 0.08 | west fence min 0.08 m |
| 104 | 6 | 10 | 12 | 117 | 2.79 | 7.1 | 100 | 1002 | 29.2 | -0.36 | 0.09 | west fence min 0.09 m |
| 105 | 6 | 10 | 14 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 106 | 6 | 10 | 14 | 113 | 2.79 | 1.4 | 93 | 924 | 29.2 | -0.76 | 0.14 | PASS |
| 107 | 6 | 10 | 14 | 115 | 2.79 | 3.4 | 96 | 960 | 29.2 | -0.76 | 0.19 | PASS |
| 108 | 6 | 10 | 14 | 117 | 2.79 | 5.5 | 100 | 997 | 29.2 | -0.76 | 0.20 | PASS |
| 109 | 6 | 10 | 16 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 110 | 6 | 10 | 16 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 111 | 6 | 10 | 16 | 115 | 2.79 | 1.8 | 96 | 955 | 29.2 | -1.10 | 0.01 | west fence min 0.01 m |
| 112 | 6 | 10 | 16 | 117 | 2.79 | 3.8 | 100 | 991 | 29.2 | -1.10 | 0.02 | west fence min 0.02 m |
| 113 | 6 | 10 | 18 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 114 | 6 | 10 | 18 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 115 | 6 | 10 | 18 | 115 | 2.79 | 0.2 | 96 | 950 | 29.2 | -1.39 | 0.08 | west fence min 0.08 m |
| 116 | 6 | 10 | 18 | 117 | 2.79 | 2.2 | 98 | 986 | 29.2 | -1.39 | 0.23 | PASS |
| 117 | 6 | 10 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 118 | 6 | 10 | 20 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 119 | 6 | 10 | 20 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 120 | 6 | 10 | 20 | 117 | 2.79 | 0.6 | 99 | 981 | 29.2 | -1.62 | 0.05 | west fence min 0.05 m |
| 121 | 9 | 6 | 12 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 122 | 9 | 6 | 12 | 113 | 3.33 | 0.8 | 94 | 934 | 29.2 | +0.18 | 0.02 | jog fence +0.18 m; west fence min 0.02 m |
| 123 | 9 | 6 | 12 | 115 | 3.33 | 2.8 | 97 | 970 | 29.2 | +0.18 | 0.06 | jog fence +0.18 m; grass 1; west fence min 0.06 m |
| 124 | 9 | 6 | 12 | 117 | 3.33 | 4.9 | 101 | 1007 | 29.2 | +0.18 | 0.02 | jog fence +0.18 m; west fence min 0.02 m |
| 125 | 9 | 6 | 14 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 126 | 9 | 6 | 14 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 127 | 9 | 6 | 14 | 115 | 3.33 | 1.2 | 97 | 965 | 29.2 | -0.22 | 0.16 | PASS |
| 128 | 9 | 6 | 14 | 117 | 3.33 | 3.2 | 100 | 1001 | 29.2 | -0.22 | 0.11 | PASS |
| 129 | 9 | 6 | 16 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 130 | 9 | 6 | 16 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 131 | 9 | 6 | 16 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 132 | 9 | 6 | 16 | 117 | 3.33 | 1.6 | 101 | 996 | 29.2 | -0.56 | 0.16 | PASS |
| 133 | 9 | 6 | 18 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 134 | 9 | 6 | 18 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 135 | 9 | 6 | 18 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 136 | 9 | 6 | 18 | 117 | 3.33 | 0.0 | 99 | 991 | 29.2 | -0.85 | 0.21 | PASS |
| 137 | 9 | 6 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 138 | 9 | 6 | 20 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 139 | 9 | 6 | 20 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 140 | 9 | 6 | 20 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 141 | 9 | 10 | 12 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 142 | 9 | 10 | 12 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 143 | 9 | 10 | 12 | 115 | 3.41 | 2.0 | 97 | 971 | 29.2 | +0.27 | 0.15 | jog fence +0.27 m; grass 1 |
| 144 | 9 | 10 | 12 | 117 | 3.41 | 4.0 | 101 | 1007 | 29.2 | +0.27 | 0.12 | jog fence +0.27 m; grass 1 |
| 145 | 9 | 10 | 14 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 146 | 9 | 10 | 14 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 147 | 9 | 10 | 14 | 115 | 3.41 | 0.3 | 98 | 966 | 29.2 | -0.13 | 0.07 | west fence min 0.07 m |
| 148 | 9 | 10 | 14 | 117 | 3.41 | 2.4 | 100 | 1002 | 29.2 | -0.13 | 0.02 | west fence min 0.02 m |
| 149 | 9 | 10 | 16 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 150 | 9 | 10 | 16 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 151 | 9 | 10 | 16 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 152 | 9 | 10 | 16 | 117 | 3.41 | 0.8 | 101 | 997 | 29.2 | -0.48 | 0.22 | PASS |
| 153 | 9 | 10 | 18 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 154 | 9 | 10 | 18 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 155 | 9 | 10 | 18 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 156 | 9 | 10 | 18 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 157 | 9 | 10 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 158 | 9 | 10 | 20 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 159 | 9 | 10 | 20 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 160 | 9 | 10 | 20 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 161 | 12 | 6 | 12 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 162 | 12 | 6 | 12 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 163 | 12 | 6 | 12 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 164 | 12 | 6 | 12 | 117 | 3.95 | 1.8 | 101 | 1012 | 29.2 | +0.80 | 0.15 | jog fence +0.80 m; grass 4 |
| 165 | 12 | 6 | 14 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 166 | 12 | 6 | 14 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 167 | 12 | 6 | 14 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 168 | 12 | 6 | 14 | 117 | 3.95 | 0.2 | 102 | 1007 | 29.2 | +0.41 | 0.11 | jog fence +0.41 m; grass 1 |
| 169 | 12 | 6 | 16 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 170 | 12 | 6 | 16 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 171 | 12 | 6 | 16 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 172 | 12 | 6 | 16 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 173 | 12 | 6 | 18 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 174 | 12 | 6 | 18 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 175 | 12 | 6 | 18 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 176 | 12 | 6 | 18 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 177 | 12 | 6 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 178 | 12 | 6 | 20 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 179 | 12 | 6 | 20 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 180 | 12 | 6 | 20 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 181 | 12 | 10 | 12 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 182 | 12 | 10 | 12 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 183 | 12 | 10 | 12 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 184 | 12 | 10 | 12 | 117 | 4.04 | 0.9 | 102 | 1013 | 29.2 | +0.89 | 0.06 | jog fence +0.89 m; grass 4; west fence min 0.06 m |
| 185 | 12 | 10 | 14 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 186 | 12 | 10 | 14 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 187 | 12 | 10 | 14 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 188 | 12 | 10 | 14 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 189 | 12 | 10 | 16 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 190 | 12 | 10 | 16 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 191 | 12 | 10 | 16 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 192 | 12 | 10 | 16 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 193 | 12 | 10 | 18 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 194 | 12 | 10 | 18 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 195 | 12 | 10 | 18 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 196 | 12 | 10 | 18 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 197 | 12 | 10 | 20 | 111 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 198 | 12 | 10 | 20 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 199 | 12 | 10 | 20 | 115 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 200 | 12 | 10 | 20 | 117 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 201 | 0 | 8 | 19 | 112 | 1.49 | 2.9 | 89 | 881 | 29.2 | -2.80 | 0.07 | west fence min 0.07 m |
| 202 | 0 | 8 | 19 | 113 | 1.49 | 3.9 | 91 | 899 | 29.2 | -2.80 | 0.07 | west fence min 0.07 m |
| 203 | 0 | 8 | 19 | 114 | 1.49 | 4.9 | 93 | 918 | 29.2 | -2.80 | 0.07 | west fence min 0.07 m |
| 204 | 0 | 8 | 20 | 112 | 1.49 | 2.1 | 89 | 879 | 29.2 | -2.92 | 0.07 | west fence min 0.07 m |
| 205 | 0 | 8 | 20 | 113 | 1.49 | 3.1 | 91 | 897 | 29.2 | -2.92 | 0.07 | west fence min 0.07 m |
| 206 | 0 | 8 | 20 | 114 | 1.49 | 4.1 | 93 | 915 | 29.2 | -2.92 | 0.07 | west fence min 0.07 m |
| 207 | 0 | 8 | 21 | 112 | 1.49 | 1.2 | 90 | 882 | 168.8 | -3.04 | 0.07 | turn FAIL; fold FAIL; peak 168.8 > 50; west fence min 0.07 m |
| 208 | 0 | 8 | 21 | 113 | 1.49 | 2.3 | 92 | 904 | 168.8 | -3.03 | 0.07 | turn FAIL; fold FAIL; peak 168.8 > 50; west fence min 0.07 m |
| 209 | 0 | 8 | 21 | 114 | 1.49 | 3.3 | 94 | 926 | 168.9 | -3.03 | 0.07 | turn FAIL; fold FAIL; peak 168.9 > 50; west fence min 0.07 m |
| 210 | 0 | 8 | 22 | 112 | 1.49 | 0.4 | 91 | 895 | 169.4 | -3.15 | 0.07 | turn FAIL; fold FAIL; peak 169.4 > 50; west fence min 0.07 m |
| 211 | 0 | 8 | 22 | 113 | 1.49 | 1.5 | 92 | 918 | 169.4 | -3.13 | 0.07 | turn FAIL; fold FAIL; peak 169.4 > 50; west fence min 0.07 m |
| 212 | 0 | 8 | 22 | 114 | 1.49 | 2.5 | 95 | 940 | 169.5 | -3.13 | 0.07 | turn FAIL; fold FAIL; peak 169.5 > 50; west fence min 0.07 m |
| 213 | 0 | 10 | 19 | 112 | 1.53 | 2.4 | 88 | 882 | 29.2 | -2.76 | 0.23 | PASS |
| 214 | 0 | 10 | 19 | 113 | 1.53 | 3.5 | 90 | 900 | 29.2 | -2.76 | 0.23 | PASS |
| 215 | 0 | 10 | 19 | 114 | 1.53 | 4.5 | 92 | 918 | 29.2 | -2.76 | 0.23 | PASS |
| 216 | 0 | 10 | 20 | 112 | 1.53 | 1.6 | 89 | 879 | 29.2 | -2.88 | 0.23 | PASS |
| 217 | 0 | 10 | 20 | 113 | 1.53 | 2.6 | 91 | 897 | 29.2 | -2.88 | 0.18 | PASS |
| 218 | 0 | 10 | 20 | 114 | 1.53 | 3.7 | 93 | 915 | 29.2 | -2.88 | 0.04 | west fence min 0.04 m |
| 219 | 0 | 10 | 21 | 112 | 1.53 | 0.8 | 90 | 881 | 168.7 | -3.00 | 0.23 | turn FAIL; fold FAIL; peak 168.7 > 50 |
| 220 | 0 | 10 | 21 | 113 | 1.53 | 1.8 | 92 | 904 | 168.8 | -2.98 | 0.23 | turn FAIL; fold FAIL; peak 168.8 > 50 |
| 221 | 0 | 10 | 21 | 114 | 1.53 | 2.9 | 94 | 926 | 168.9 | -2.98 | 0.18 | turn FAIL; fold FAIL; peak 168.9 > 50 |
| 222 | 0 | 10 | 22 | 112 | 1.53 | 0.0 | 90 | 895 | 169.4 | -3.10 | 0.23 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 223 | 0 | 10 | 22 | 113 | 1.53 | 1.0 | 92 | 917 | 169.4 | -3.08 | 0.23 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 224 | 0 | 10 | 22 | 114 | 1.53 | 2.1 | 94 | 939 | 169.5 | -3.08 | 0.23 | turn FAIL; fold FAIL; peak 169.5 > 50 |
| 225 | 0 | 12 | 19 | 112 | 1.58 | 2.0 | 89 | 882 | 29.2 | -2.72 | 0.02 | west fence min 0.02 m |
| 226 | 0 | 12 | 19 | 113 | 1.58 | 3.0 | 91 | 900 | 29.2 | -2.72 | 0.02 | west fence min 0.02 m |
| 227 | 0 | 12 | 19 | 114 | 1.58 | 4.1 | 93 | 918 | 29.2 | -2.72 | 0.02 | west fence min 0.02 m |
| 228 | 0 | 12 | 20 | 112 | 1.58 | 1.2 | 89 | 880 | 29.2 | -2.83 | 0.02 | west fence min 0.02 m |
| 229 | 0 | 12 | 20 | 113 | 1.58 | 2.2 | 91 | 898 | 29.2 | -2.83 | 0.02 | west fence min 0.02 m |
| 230 | 0 | 12 | 20 | 114 | 1.58 | 3.2 | 93 | 916 | 29.2 | -2.83 | 0.00 | west fence min 0.00 m |
| 231 | 0 | 12 | 21 | 112 | 1.58 | 0.4 | 91 | 881 | 168.7 | -2.95 | 0.02 | turn FAIL; fold FAIL; peak 168.7 > 50; west fence min 0.02 m |
| 232 | 0 | 12 | 21 | 113 | 1.58 | 1.4 | 92 | 903 | 168.8 | -2.94 | 0.02 | turn FAIL; fold FAIL; peak 168.8 > 50; west fence min 0.02 m |
| 233 | 0 | 12 | 21 | 114 | 1.58 | 2.4 | 94 | 925 | 168.9 | -2.94 | 0.02 | turn FAIL; fold FAIL; peak 168.9 > 50; west fence min 0.02 m |
| 234 | 0 | 12 | 22 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 235 | 0 | 12 | 22 | 113 | 1.58 | 0.6 | 93 | 917 | 169.4 | -3.04 | 0.02 | turn FAIL; fold FAIL; peak 169.4 > 50; west fence min 0.02 m |
| 236 | 0 | 12 | 22 | 114 | 1.58 | 1.6 | 95 | 939 | 169.5 | -3.04 | 0.02 | turn FAIL; fold FAIL; peak 169.5 > 50; west fence min 0.02 m |
| 237 | 1 | 8 | 19 | 112 | 1.70 | 1.8 | 90 | 883 | 29.2 | -2.60 | 0.33 | PASS |
| 238 | 1 | 8 | 19 | 113 | 1.70 | 2.9 | 91 | 901 | 29.2 | -2.60 | 0.33 | PASS |
| 239 | 1 | 8 | 19 | 114 | 1.70 | 3.9 | 93 | 919 | 29.2 | -2.60 | 0.21 | PASS |
| 240 | 1 | 8 | 20 | 112 | 1.70 | 1.0 | 89 | 881 | 29.2 | -2.71 | 0.23 | PASS |
| 241 | 1 | 8 | 20 | 113 | 1.70 | 2.1 | 91 | 899 | 29.2 | -2.71 | 0.04 | west fence min 0.04 m |
| 242 | 1 | 8 | 20 | 114 | 1.70 | 3.1 | 93 | 917 | 29.2 | -2.71 | 0.11 | PASS |
| 243 | 1 | 8 | 21 | 112 | 1.70 | 0.2 | 91 | 879 | 168.7 | -2.83 | 0.33 | turn FAIL; fold FAIL; peak 168.7 > 50 |
| 244 | 1 | 8 | 21 | 113 | 1.70 | 1.2 | 92 | 902 | 168.8 | -2.82 | 0.21 | turn FAIL; fold FAIL; peak 168.8 > 50 |
| 245 | 1 | 8 | 21 | 114 | 1.70 | 2.3 | 94 | 924 | 168.8 | -2.82 | 0.05 | turn FAIL; fold FAIL; peak 168.8 > 50; west fence min 0.05 m |
| 246 | 1 | 8 | 22 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 247 | 1 | 8 | 22 | 113 | 1.70 | 0.4 | 93 | 915 | 169.4 | -2.92 | 0.33 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 248 | 1 | 8 | 22 | 114 | 1.70 | 1.5 | 94 | 938 | 169.4 | -2.92 | 0.32 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 249 | 1 | 10 | 19 | 112 | 1.74 | 1.4 | 89 | 884 | 29.2 | -2.55 | 0.33 | PASS |
| 250 | 1 | 10 | 19 | 113 | 1.74 | 2.4 | 90 | 902 | 29.2 | -2.55 | 0.30 | PASS |
| 251 | 1 | 10 | 19 | 114 | 1.74 | 3.5 | 92 | 920 | 29.2 | -2.55 | 0.16 | PASS |
| 252 | 1 | 10 | 20 | 112 | 1.74 | 0.6 | 89 | 881 | 29.2 | -2.67 | 0.18 | PASS |
| 253 | 1 | 10 | 20 | 113 | 1.74 | 1.6 | 91 | 899 | 29.2 | -2.67 | 0.01 | west fence min 0.01 m |
| 254 | 1 | 10 | 20 | 114 | 1.74 | 2.6 | 93 | 917 | 29.2 | -2.67 | 0.15 | PASS |
| 255 | 1 | 10 | 21 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 256 | 1 | 10 | 21 | 113 | 1.74 | 0.8 | 92 | 901 | 168.7 | -2.77 | 0.16 | turn FAIL; fold FAIL; peak 168.7 > 50 |
| 257 | 1 | 10 | 21 | 114 | 1.74 | 1.8 | 94 | 924 | 168.8 | -2.77 | 0.00 | turn FAIL; fold FAIL; peak 168.8 > 50; west fence min 0.00 m |
| 258 | 1 | 10 | 22 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 259 | 1 | 10 | 22 | 113 | 1.74 | 0.0 | 92 | 915 | 169.4 | -2.87 | 0.33 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 260 | 1 | 10 | 22 | 114 | 1.74 | 1.0 | 94 | 937 | 169.4 | -2.87 | 0.28 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 261 | 1 | 12 | 19 | 112 | 1.79 | 1.0 | 90 | 884 | 29.2 | -2.51 | 0.33 | PASS |
| 262 | 1 | 12 | 19 | 113 | 1.79 | 2.0 | 91 | 902 | 29.2 | -2.51 | 0.25 | PASS |
| 263 | 1 | 12 | 19 | 114 | 1.79 | 3.0 | 93 | 920 | 29.2 | -2.51 | 0.11 | PASS |
| 264 | 1 | 12 | 20 | 112 | 1.79 | 0.2 | 90 | 881 | 29.2 | -2.62 | 0.14 | PASS |
| 265 | 1 | 12 | 20 | 113 | 1.79 | 1.2 | 91 | 900 | 29.2 | -2.62 | 0.05 | west fence min 0.05 m |
| 266 | 1 | 12 | 20 | 114 | 1.79 | 2.2 | 93 | 918 | 29.2 | -2.62 | 0.20 | PASS |
| 267 | 1 | 12 | 21 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 268 | 1 | 12 | 21 | 113 | 1.79 | 0.4 | 93 | 901 | 168.7 | -2.73 | 0.12 | turn FAIL; fold FAIL; peak 168.7 > 50 |
| 269 | 1 | 12 | 21 | 114 | 1.79 | 1.4 | 94 | 923 | 168.8 | -2.73 | 0.05 | turn FAIL; fold FAIL; peak 168.8 > 50; west fence min 0.05 m |
| 270 | 1 | 12 | 22 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 271 | 1 | 12 | 22 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 272 | 1 | 12 | 22 | 114 | 1.79 | 0.6 | 95 | 937 | 169.4 | -2.83 | 0.23 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 273 | 2 | 8 | 19 | 112 | 1.91 | 0.8 | 90 | 885 | 29.2 | -2.39 | 0.32 | PASS |
| 274 | 2 | 8 | 19 | 113 | 1.91 | 1.8 | 92 | 903 | 29.2 | -2.39 | 0.13 | PASS |
| 275 | 2 | 8 | 19 | 114 | 1.91 | 2.9 | 93 | 921 | 29.2 | -2.39 | 0.01 | west fence min 0.01 m |
| 276 | 2 | 8 | 20 | 112 | 1.91 | 0.0 | 89 | 883 | 29.2 | -2.50 | 0.01 | west fence min 0.01 m |
| 277 | 2 | 8 | 20 | 113 | 1.91 | 1.0 | 91 | 901 | 29.2 | -2.50 | 0.18 | PASS |
| 278 | 2 | 8 | 20 | 114 | 1.91 | 2.1 | 93 | 919 | 29.2 | -2.50 | 0.25 | PASS |
| 279 | 2 | 8 | 21 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 280 | 2 | 8 | 21 | 113 | 1.91 | 0.2 | 93 | 899 | 168.7 | -2.61 | 0.01 | turn FAIL; fold FAIL; peak 168.7 > 50; west fence min 0.01 m |
| 281 | 2 | 8 | 21 | 114 | 1.91 | 1.2 | 94 | 922 | 168.8 | -2.61 | 0.17 | turn FAIL; fold FAIL; peak 168.8 > 50 |
| 282 | 2 | 8 | 22 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 283 | 2 | 8 | 22 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 284 | 2 | 8 | 22 | 114 | 1.91 | 0.4 | 95 | 935 | 169.4 | -2.71 | 0.11 | turn FAIL; fold FAIL; peak 169.4 > 50 |
| 285 | 2 | 10 | 19 | 112 | 1.95 | 0.4 | 90 | 886 | 29.2 | -2.34 | 0.28 | PASS |
| 286 | 2 | 10 | 19 | 113 | 1.95 | 1.4 | 91 | 904 | 29.2 | -2.34 | 0.09 | west fence min 0.09 m |
| 287 | 2 | 10 | 19 | 114 | 1.95 | 2.4 | 92 | 922 | 29.2 | -2.34 | 0.05 | west fence min 0.05 m |
| 288 | 2 | 10 | 20 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 289 | 2 | 10 | 20 | 113 | 1.95 | 0.6 | 91 | 901 | 29.2 | -2.46 | 0.22 | PASS |
| 290 | 2 | 10 | 20 | 114 | 1.95 | 1.6 | 93 | 919 | 29.2 | -2.46 | 0.20 | PASS |
| 291 | 2 | 10 | 21 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 292 | 2 | 10 | 21 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 293 | 2 | 10 | 21 | 114 | 1.95 | 0.8 | 94 | 921 | 168.7 | -2.57 | 0.21 | turn FAIL; fold FAIL; peak 168.7 > 50 |
| 294 | 2 | 10 | 22 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 295 | 2 | 10 | 22 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 296 | 2 | 10 | 22 | 114 | 1.95 | 0.0 | 94 | 935 | 169.4 | -2.67 | 0.06 | turn FAIL; fold FAIL; peak 169.4 > 50; west fence min 0.06 m |
| 297 | 2 | 12 | 19 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 298 | 2 | 12 | 19 | 113 | 1.99 | 1.0 | 92 | 904 | 29.2 | -2.30 | 0.04 | west fence min 0.04 m |
| 299 | 2 | 12 | 19 | 114 | 1.99 | 2.0 | 93 | 922 | 29.2 | -2.30 | 0.10 | west fence min 0.10 m |
| 300 | 2 | 12 | 20 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 301 | 2 | 12 | 20 | 113 | 1.99 | 0.2 | 92 | 901 | 29.2 | -2.42 | 0.27 | PASS |
| 302 | 2 | 12 | 20 | 114 | 1.99 | 1.2 | 93 | 920 | 29.2 | -2.42 | 0.15 | PASS |
| 303 | 2 | 12 | 21 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 304 | 2 | 12 | 21 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 305 | 2 | 12 | 21 | 114 | 1.99 | 0.4 | 95 | 921 | 168.7 | -2.52 | 0.26 | turn FAIL; fold FAIL; peak 168.7 > 50 |
| 306 | 2 | 12 | 22 | 112 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 307 | 2 | 12 | 22 | 113 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |
| 308 | 2 | 12 | 22 | 114 | - | - | - | - | - | - | - | invalid - big turn would start before the entry ends |

End of tuning addendum. The tuned preset stands
as the preset of record for the entry + bend;
Run 2's A*, back-up and exit loop are unchanged.

---

# FOLLOW-UP ADDENDUM - THE GATE MOVE + THE STRAIGHT-OUT VARIANTS (Nov 13, 17:11)

Appended under the driver's instructions of
Nov 13, 17:11. Work is in the tuned layer only -
`run2-tuned-gate-variants-nov13.py`. Run 2's
files, including `frobi-map-run2.py`, are NOT
overwritten; Run 2 stands as Run 2.

## His instructions (verbatim)

Task 1: "The gate is not in the way so move the
gate back. Use common sense: the truck only hits
the gate if it is in its path, and when the gate
is open it is nowhere near a vehicle passing by.
Move the gate cell."

Task 2, his question: "can the truck also go
straight out a few cells more then turn right?"

## Task 1 - move the gate back

First, what the raster actually holds (measured
before moving anything):

- The gate point (96, 67) is a drawn marker on
  open pavement. Its cell is NOT blocked and NOT
  fence - per the map's own header the gate was
  already modelled retracted open, with no wall
  rasterized at the mouth. There is no gate square
  standing in the opening.
- The tuned winner's 3 fence-raster contacts are
  corners grazing the WEST fence segment's raster
  band (the cells within about 0.55 m of the true
  line) at the entrance end:

  | vehicle | step | corner | cell | dist to gate foot |
  |---|---|---|---|---|
  | tractor | 1 | (90.56, 64.53) | (90, 64) | 4.57 m |
  | trailer | 10 | (84.76, 66.20) | (84, 66) | 10.57 m |
  | trailer | 11 | (85.79, 66.47) | (85, 66) | 9.63 m |

  All three are the Finding 2 straddle: the
  trailer is still out on the road coming through
  the gate, running beside the fence end. No
  corner crosses the true line (west fence
  minimum clearance 0.18 m).

The move (his ruling applied to the gate
assembly's raster at the opening):

- The gate cells = the west-segment fence cells
  within the gate's reach of the opening: cell
  centre within 11 m of the gate foot and within
  0.6 m of the west segment. 9 cells: (84, 66),
  (85, 65), (85, 66), (86, 65), (87, 65),
  (88, 65), (89, 65), (90, 64), (90, 65) -
  centres 4.63-10.89 m from the gate foot.
- Moved BACK to where an open gate sits: each
  cell translated 11 m west along the fence
  line, retracted against the fence run. Landing
  cells: (73, 68), (74, 67), (74, 68), (75, 67),
  (76, 67), (77, 67), (78, 67), (79, 66),
  (79, 67). 6 of the 9 land exactly on existing
  fence cells, the rest within a cell of the
  line - the retracted panel lies ON the fence,
  so no new obstacle cells are added anywhere;
  the net raster change is the gate's cells
  leaving the opening, clear of any passing
  vehicle, exactly as he said an open gate is.
- The v6 fence LINE does not move. The lot-edge
  line and the jog line do not move. Only the
  gate structure's rasterized position went to
  its open spot. All true-geometry judging is
  line-based, so it is untouched by construction
  - and the re-run confirms it.

Trial 217 re-run, before / after the move:

| | before | after |
|---|---|---|
| steps / cost | 91 / 897 | 91 / 897 |
| fence-raster contacts | 3 | **0** |
| raw footprint judge | FAIL - step 1, cell (90, 64) | **PASS** |
| raw combo judge | FAIL - trailer, step 10, cell (84, 66) | **PASS** |
| true judge grass / hard / curb | 0 / 0 / 0 | 0 / 0 / 0 |
| tail clearance to the jog line | 2.88 m | 2.88 m |
| west fence minimum | 0.18 m | 0.18 m |
| NO ISSUES (true geometry) | yes | yes |

Finding 2's paper FAIL is closed by his ruling:
with the gate where an open gate actually sits,
nothing at the entrance is in the truck's path -
not on the true line, and now not on the raster
either.

## Task 2 - straight out a few cells more, then turn right

Method: from START, run straight east +2 / +4 /
+6 / +8 m more than the winner (which turns at
once), then his construction unchanged - align
to the fence angle, parallel run, the R20 bigger
turn, his tail into STOP. Winner knobs first
(Ra 10, Rb 20, south leg xs 113); the immediate
knobs re-tuned only as needed for each variant's
fair best shot, every adjustment recorded below.
Judged with the same true-geometry judge and
Run 2's checkers, on the gate-moved map (raster
contacts: 0 in every try).

| variant | build | verdict | steps | cost | bend peak | tail to jog line | west fence min |
|---|---|---|---|---|---|---|---|
| 217 (winner) | turn at once | CLEAN | 91 | 897 | 15.1 deg | 2.88 m clear | 0.18 m |
| +2 m | winner knobs as-is | **CLEAN** | 91 | 901 | 15.2 deg | 2.46 m clear | 0.22 m |
| +4 m | xs 113 -> 115 (see below) | **CLEAN** | 95 | 941 | 15.2 deg | 2.04 m clear | 0.19 m |
| +6 m | best sane try: xs 119 | NOT CLEAN | 103 | 1017 | 15.1 deg | 1.62 m clear | **0.08 m** |
| +8 m | best sane try: xs 121 | NOT CLEAN | 107 | 1057 | 15.1 deg | 1.21 m clear | **0.08 m** |

What was adjusted, and how the failures fail:

- **+2 m** needed nothing: winner knobs as-is,
  clean. (Cross-check: identical numbers to the
  original search's trial 289 on the unmoved map
  - 91 steps, cost 901, tail 2.46 m, west 0.22 m.
  The gate move touches only the raster, as it
  should.) Parallel run 0.6 m at offset 1.95 m.
- **+4 m** at xs 113 does not build: the parallel
  run comes out at -1.4 m - the big turn would
  have to start before the alignment turn ends -
  and the built path flips heading about 180 deg
  at step 7 (turn FAIL, fold FAIL). One
  adjustment: the south leg 2 m east, xs 113 ->
  115, restoring a 0.6 m parallel run. Clean:
  95 steps, 94.11 m, cost 941.
- **+6 m**: 7 tries (xs 113-121 at Rb 20, then
  Rb 22 and 25). The tries that build sanely -
  xs 117 (99 steps, cost 981) and xs 119 (103,
  1017), parallel runs 0.6 / 2.6 m, peaks fine,
  tail 1.62 m clear of the jog - fail on the
  WEST fence: the trailer, still out on the road
  during the longer flat run, passes 0.05 m
  (xs 117) / 0.08 m (xs 119) from the west fence
  line, under the judge's 0.10 m floor. It never
  crosses the line; it crowds it. The remaining
  tries break the entry geometry (negative
  parallel run, heading flips of about 180 deg,
  turn/fold FAIL, peaks 162-179 deg; at xs 113 /
  Rb 22 the tail also crosses the jog line
  +2.14 m at step 14 with 16 grass corners).
- **+8 m**: 7 tries, the same shape. Sane tries
  xs 119 (103 steps, cost 1021) and xs 121 (107,
  1057) keep the tail 1.21 m clear of the jog
  but pass 0.04 / 0.08 m from the west fence
  line - not clean. The base try (xs 113) also
  throws the tail +0.65 m PAST the jog line at
  step 17 with 6 grass corners, on a broken
  entry.

The answer to his question: **yes, the truck can
go straight out a few cells more and then turn
right - +2 m and +4 m both run clean.** At +6 m
and +8 m it cannot, in this construction: the
longer flat run crowds the trailer against the
west fence at the gate end (4-8 cm from the
line, under the 10 cm floor), and the entry
stops building cleanly without moving the south
leg east.

Beside trial 217: the clean variants are clean,
but both cost more (+2: 901 vs 897; +4: 941) and
both run closer to the jog fence (2.46 / 2.04 m
vs 2.88 m clear). **No variant beats trial 217
on both cleanliness and cost, so trial 217
remains the recorded winner** - stated
explicitly, per the instruction not to pick a
winner for him. The variant numbers stand here
for his decision; `run2-tuned-preset-nov13.py`
is unchanged.

Picture: `run2-tuned-variant-best-nov13.png` -
the +2 m variant (the best of the four: clean,
cheapest), fence drawn as v6's straight line,
the gate drawn at its moved-back open position
along the fence, west of the opening.

End of follow-up addendum.

---

# ADDENDUM - EXIT LOOP ADJUSTMENTS (Nov 13, 17:33)

His instruction, verbatim (17:33): "Apply them but
my path works so fine-tune the knob to turn" - on
the three Finding 3 items. His standing rulings
cover the judging: the fence is v6's straight
line, judged to the line (16:47), and the gate
sits at its moved-back open position (17:11) -
the tuned map layer from
run2-tuned-gate-variants-nov13.py. Files:
run2-tuned-exit-nov13.py and
run2-tuned-exit-nov13.png. Run 2's files and the
tuned-entry files are untouched.

Scope held: the loop is HIS path - B7 (63, 1),
pull-out (63, 12), (66, 23), east side (128, 25)
/ (130, 44), turn (120, 58), gate (95, 66). Only
the knob named for each item turned, metres-
level; the waypoint intent and the loop's shape
are unchanged. The docked-start artefact (steps
0-1) was NOT an item and was not "fixed" - B7
and the start stand exactly where Run 2 put
them.

## Baseline first (T0) - Finding 3 reproduced on the tuned layer, plus one item Finding 3 did not name

- 142 steps, cost 1520 - matches Run 2.
- Patch: 1 tractor corner in cell (133, 28),
  0.46 m into the patch's true rectangle, at
  step 86 - matches Finding 3.
- Jog line, measured to the TRUE line: tractor
  worst **+0.54 m at step 125**. (Finding 3
  above says 0.51 m; the perpendicular signed
  distance to the line itself measures 0.54.)
  Plus the graze Finding 3 noted: tractor step
  124 in a fence-raster cell at -0.23 m - inside
  the line, not a crossing (16:47 ruling).
- **New: the trailer crosses the jog line too -
  worst +0.68 m at step 135**, corners past the
  line at steps 134-139 while the trailer is
  still settling from the descent onto the west
  run (the step-135 corner at (119.95, 67.77)).
  Finding 3 named only the tractor; the
  trailer's crossing is the larger one, and
  knob 2 had to clear both. The 1 grass corner
  at baseline is one of these trailer corners,
  on the berm past the line.
- Combo peak **79.0 deg at step 87** - matches.
- Follower: reached the gate, 150 steps,
  biggest error **3.77 m** (step 26), final
  **0.21 m** - matches. Pavement closest
  approach 0.99 m.
- Artefact contacts at baseline: 15 (tractor
  rear off the south edge at steps 0-1; trailer
  rear off the edge while leaving the dock).

## Trial table - every knob turn

| Trial | Knob | Old -> new | Result |
|---|---|---|---|
| T0 | baseline | Run 2 waypoints (FT4), no knob turned | 142 steps, cost 1520; patch cells 1 (deepest 0.46 m); jog tractor +0.54 (step 125), trailer +0.68 (step 135); grass 1 (the past-the-line corner), hard 0, outside 0, curb 0; fence-raster contacts 7; artefact 15; combo peak 79.0 deg (step 87) |
| K1a | 1 - east-side leg west | (130, 44) -> (129, 44) | 142 steps, cost 1512; **patch cells 0, deepest 0.00 m - ITEM 1 CLEAR**; jog unchanged (+0.54 / +0.68, knob 2's item); nothing new; combo peak 86.5 deg (step 86) on the cell path - the staircase peak moved, knob 3's item. SETTLED - no further west shift needed |
| K2a | 2 - gate-road approach | turn point (120, 58) -> (120, 57) | 141 steps, cost 1506; jog tractor +0.33 (step 125), trailer +0.47 (step 135) - still crossing; patch 0; grass 0 |
| K2b | 2 - gate-road approach | turn point (120, 58) -> (120, 56) | 140 steps, cost 1500; jog tractor +0.12 (step 125), trailer +0.26 (step 135) - still crossing; patch 0; grass 0 |
| K2c | 2 - gate-road approach | turn point (120, 56) and gate end (95, 66) -> (95, 65) | 140 steps, cost 1496; **jog tractor -0.65 (step 124), trailer -0.51 (step 134) - ITEM 2 CLEAR**; patch 0; grass 0; fence-raster contacts 1 (a graze inside the line). SETTLED. Cell path after knobs 1-2: 140 steps / cost 1496 |
| K3F-R3 | 3 - smoothing, plain fillets | one fillet per staircase corner, R 3 m | 148 steps, 148.58 m, cost 1486; combo peak 81.1 deg (step 89); fold FAIL; patch 0, jog clear (tractor -1.29, trailer -0.73), all else 0 |
| K3F-R5 | 3 - smoothing, plain fillets | R 5 m | 153 steps, 148.22 m, cost 1482; peak 81.0 deg (step 92); fold FAIL; contacts all 0 |
| K3F-R8 | 3 - smoothing, plain fillets | R 8 m | 153 steps, 147.96 m, cost 1480; peak 81.2 deg (step 92); fold FAIL; contacts all 0 |
| K3M-R4 | 3 - smoothing, merged corners | double-kinks merged into single corners, then fillets, R 4 m | 147 steps, 147.18 m, cost 1472; peak 63.0 deg (step 26); fold PASS; patch 0, jog clear (tractor -1.36, trailer -0.78), all else 0 - better, still over the 50 deg line |
| K3M-R6 | 3 - smoothing, merged corners | R 6 m | **149 steps, 145.23 m, cost 1452; peak 48.2 deg (step 89) - ITEM 3 CLEAR, under the 50 deg working line**; checker / turn / fold PASS; patch 0; jog tractor -1.70, trailer -0.89; grass / hard / outside / curb 0; fence-raster 0; raw judges fail only on the named artefact. SETTLED |

One build note, for the record: the first fillet
code written for knob 3 had the tangent length
inverted (R / tan instead of R x tan), which
fitted arcs that were not tangent to the second
run and pushed corners toward the patch. The
scan caught it before any trial was recorded;
the formula was corrected and every K3 trial in
the table ran with the corrected construction.

## Per item, before -> after

1. **Patch corner (step 86).** Before: 1 corner,
   0.46 m into the car-park patch's cell
   (133, 28). Knob: the east-side leg 1 m west -
   waypoint (130, 44) -> (129, 44) (K1a). After:
   patch cells 0, the corner never enters the
   patch's rectangle (deepest reach 0.00 m), on
   the cell path and on the smoothed path.
2. **Jog crossing (step 125, and the trailer's
   at steps 134-139).** Before: tractor +0.54 m,
   trailer +0.68 m past the true line. Knobs:
   the turn point south in 1 m steps (120, 58)
   -> (120, 57) -> (120, 56), then the gate end
   (95, 66) -> (95, 65) (K2c) - the descent now
   levels a metre lower and the west run runs a
   metre further from the fence. After: no
   corner crosses the line; on the smoothed
   path the clearances are tractor 1.70 m,
   trailer 0.89 m.
3. **Staircase peak 79.0 deg.** Plain fillets
   could not fix it (K3F): each staircase
   double-corner turns 90 deg across a 1.4-2.8 m
   diagonal tread, so a per-corner fillet clamps
   to about R 1.5 m and the pair still turns
   inside the trailer's lag window - peak stays
   about 81 deg, fold check FAIL. The fix that
   worked is the bend's own treatment: merge
   each same-sign double-kink into the one
   corner a driver actually turns - the two
   outer runs' lines meet at (66.5, 25.5) on the
   apron and (129.5, 25.5) at the east side -
   and fit one arc to it. At R 6 m the peak is
   **48.2 deg**. Fitted radii: R 6.0 at the two
   merged corners, at the east-side top
   (129.5, 44.5) and at the gate-road levelling
   corner (111.5, 65.5); R 5.0 at the pull-out
   pair (63.5, 12.5) and (66.5, 15.5); R 3.5 at
   the two gate-road turn corners (120.5, 53.5)
   and (120.5, 56.5), clamped because those two
   corners share a 3 m run.

## Final numbers

- Waypoints: (63, 1), (63, 12), (66, 23),
  (128, 25), **(129, 44)**, **(120, 56)**,
  **(95, 65)** - three 1-2 m moves, nothing
  else. His loop's shape and intent unchanged.
- The tuned loop (smoothed): **149 steps,
  145.23 m, cost 1452** (continuous pricing at
  the preset's 10/m rate). Beside it, the cell
  path after knobs 1-2: 140 steps, cost 1496
  (grid pricing), and Run 2's 142 steps, cost
  1520 (grid pricing).
- Judges on the smoothed loop: route checker
  PASS, turn PASS, fold PASS. True-geometry
  scan: patch 0; jog crossings 0 (clearances
  tractor 1.70 m, trailer 0.89 m); grass 0,
  hard 0, outside 0, curb 0; fence-raster
  contacts 0. The raw Run 2 footprint/combo
  judges fail ONLY on the named artefact
  below; combo grass 0, curb 0.
- Combo peak: 79.0 deg -> **48.2 deg** (step
  89, the east-side corner) - a driven peak,
  under the 50 deg working line.
- Follower (look-ahead 2, Run 2's model
  unchanged) on the smoothed loop: **reached
  the gate YES, 138 steps; biggest error
  2.56 m at step 19 (Run 2: 3.77 m); final
  error 0.24 m (Run 2: 0.21 m - 3 cm worse,
  recorded as measured)**; tracking checker
  PASS; pavement checker PASS - closest
  approach to the grass 3.76 m (Run 2: 0.99 m).

## Left unclean - the named artefact only, nothing else

21 corner contacts, every one at the docked
start, every one the artefact Finding 3 named -
counted and located here, not hidden:

- Tractor steps 0-1: 4 rear corners south of
  the map's edge (y -1.42 and -0.43) - the
  tractor's rear hangs behind the B7 point,
  into the dock.
- Trailer steps 10-16: 14 rear corners south of
  the map's edge while the trailer is still
  leaving the dock.
- Trailer steps 17-18: 3 rear corners still
  south of the dock face line in the last steps
  before the trailer clears the face - at
  (59.79, 0.76) and (59.45, 1.93), just west of
  the bay notch in the dock wall, and
  (62.19, -0.05) off the edge.

(The smoothed path samples the start more
finely than the cell path, so the same physical
artefact counts 21 corners against the
baseline's 15.) Nothing was moved to hide
these: B7 and the start stand where Run 2 put
them. Everything else on the loop is clean.

End of exit-adjustments addendum.


---

# Addendum - the post run (separate): the moved target and the FOB post
### Nov 13, 2026 - a separate run, as he asked ("keep it separate as I just thought of this post obstacle")

His instructions, as given (18:24-18:34):

- (18:24) "The target cell for the exit is actually about 100 ft outside the gate area and on the driveway in and out of FROBI. Reason: the combo has to successfully pass by the fob/intercom post on the inside about six feet from where a closed gate would be and this post is centered in the entryway."
- (18:24) The real exit winds: straight out of B7, turn right once the trailer misses the nearby parked trailer on the right, parallel to PC, then a swerve right in anticipation of the wide left out, to miss the concrete post - "but we can do that next."
- (18:24) "I want you to do another run with a right turn just before the big wide left turn to exit the yard... Ask questions before proceeding."
- (18:30) Answers: the target moves out and GUIDES this build; the post is on the DRIVER side (at night the driver uses a FOB to exit); the swerve's size comes from trial and error - "to a bit extreme then we can soften the right turn"; he has seen clip scrapes on the post from trailers. "This yard enter and exit is for experienced drivers."
- (18:30) "So the same build as you just did but move the target end Waypoint only then we fine tune... keep it separate."
- (18:34) "Also use your experience with previous builds to help guide your decisions."

Build: `run2-exit-post-nov13.py` (new file; Run 2 and the tuned exit untouched), picture `run2-exit-post-nov13.png`. The base is the tuned exit loop on the tuned map layer (gate moved back, fence judged to the true straight line), its machinery reused whole.

## The post and the target, as modelled

- **The post** stands at **(97.75, 67.63)**: on the median centreline (the map's `median_segment` centre, offset 4.29 m in fence-line coords), **1.83 m (6 ft) yard-side of the gate foot's along position**, where a closed gate would stand. Modelled as a hard disc of radius 0.30 m. The exit lane runs north of it, so it passes on the driver's left heading west, FOB side.
- **The target** is **30.5 m (100 ft) west of the gate foot** along the driveway line. As first built (lane offset 5.5) the target point was (66.42, 75.75); in the settled build (target offset 4.4) it is **(66.19, 74.68)**.

## Pre-tune - target moved only (trial P0)

The tuned loop with only the end moved out, the post in place, no swerve: 179 steps, cost 1757, combo peak 48.2°. The post was NOT the binding problem - tractor clearance +0.66 m, trailer +0.64 m. The jog line held (-0.48 / -0.46 m) and the west fence line was never crossed. What failed: **grass 88, curb 7** - the rig's north corners rode past the north edge of the approach road the whole driveway leg. West of the gate foot the road band is **7.0 m wide, not the corridor's 8.2 m**, and the first lane (pass offset 6.3, target 5.5) put the corners at true offsets up to 7.6 m. The follower still reached the target (biggest error 2.56 m, final 0.29 m) - on the plan, not on the corners.

## What the knobs found

- **Knob 2 (lane offsets, trials K2):** lowering the target offset cut the grass steadily (88 -> 48 -> 30 -> 18 -> 4 across the series) but the pass offset is floored by the post: at pass 5.5 the trailer CLIPS (-0.14 m). The window is narrow by construction: the post (centre offset 4.29, radius 0.30) needs the lane centre at ~5.7 or higher; the 7.0 m road needs it at ~5.7 or lower once west.
- **Knob 3 (settle point, trials K3):** a settle point 8 m west of the gate, meant to drop the lane early, BACKFIRED on the post - trailer clearance pinned near -0.17 m in every 8 m build, because the descent's arc reaches back to the post (~10 m away) and the trailer is already yawing into its southward cut as it passes. Moving the settle to **16 m west** separated the arcs (prior-build lesson: one wide arc, room to run): trailer clearance back to +0.22...+0.24 m. The remaining contacts then sat in one place: the gate seam (below).
- **Knob 4 + the swerve (trials K4):** the final construction - pass 5.7, an early lane point at along 84 so the rig is fence-parallel before the gate, settle 16 m west at 4.2, target 4.4 - with the swerve series run extreme (5 m) to soft (0 m) on top, radii 8 and 6. The swerve turned out to be nearly neutral for the post (clearance +0.03...+0.04 m trailer at every amp) and for the seam; its measured effect is on the fold: amps 1-2 m FAIL the combo limit (peaks 69-87° - the small S-kink sharpens into a fold, the staircase lesson again), amp 5 m crosses the jog (+0.75 m tractor at R 8), **amp 3 m is the smallest swerve that meets the bar** (amp 0 also meets it, but his path includes the right turn).
- A build-method dead end, recorded: the first attempt built the extension from 1-m cells, and the staircase's 45° diagonal steps bulged ~4.5 m north of the true driveway line (spine offset 10.9 m against the line's ~6 m; grass ~200). The extension is built as a continuous spine instead - the same reason the fence is judged to its true line. Those early numbers measured the staircase, not the swerve, and are not in the table.

## The settled build - K4-S3-R8

Swerve amp 3 m, fillet R 8, pass 5.7 / settle (16 m west, 4.2) / target 4.4:

- **178 steps, 174.11 m, cost 1741** (the tuned exit: 149 steps, cost 1452 - the run is longer because the target is 30 m further out).
- Combo peak **44.9°** (under the 50° line).
- **The post is missed by both vehicles: tractor +0.15 m, trailer +0.04 m.** Four centimetres for the trailer - the tightest number in the run, and the reason the pass offset cannot go lower. His clip scrapes say the real yard agrees that it is tight.
- Jog line never crossed (worst tractor -0.70 m, trailer -0.60 m); west fence line never crossed (minimum corner offset +2.92 m); patch clear; hard 0; outside 0.
- **Follower: reaches the moved target** - biggest error **2.62 m** (step 122), final error **0.39 m**; pavement check passes (closest grass approach 0.77 m). Against the tuned exit's follower (2.56 / 0.24 m to the gate mouth), the longer run costs a little final error and nothing else.

## Left unclean - the gate seam, named and located

No build in the tried range is fully clean on the tuned layer's cell scan, and none was forced. The settled build's scan reads grass 3, curb 5 - **all eight contacts in one stretch: along 69-73, within ~4 m of the gate foot**, the rig's north corners against the driveway's north edge where the road narrows from the 8.2 m corridor to the 7.0 m approach road. Judged to the true line (his 16:47 treatment, the same one the fence gets):

- **3 corners past the true 7.0 m line**: tractor step 145, corner (95.81, 70.97), **+0.16 m** (0.8 m west of the gate foot); tractor step 146, (95.08, 70.97), +0.01 m; trailer step 165, (96.41, 70.69), +0.01 m.
- The other 5 contacts are inside the true line (offsets 6.71-6.86 m) and are flagged only because their 1-m cells' centres fall past the rasterized edge - the raster seam, counted and named, not violations of the line.

Why it would not tune away: the trailer spans the seam while still at pass height - it follows the track the tractor laid past the post ~10 m earlier, and that track cannot drop between the post and the seam 1.8 m later. Lowering the pass to save the seam clips the post (K2 series); raising it to spare the post widens the seam overrun. The 3 corners stand as the measured compromise, worst +0.16 m, all within 1.5 m of the gate foot. The docked-start artefact stands as before (21 contacts, named in the exit addendum, nothing moved).

## Trial table - all trials of the final script (39)

| trial | knob | change | result |
|---|---|---|---|
| P0 | target only | tuned loop spine cut at (120, 56); the extension appended as the pass point (98.2, 69.8) and the target point (66.4, 75.8); merged corners 2; fillet R 6 | 179 steps, 175.74 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.48 m, trailer -0.46 m; grass 88, hard 0, outside 0, curb 7, patch pen 0.00 m; POST clearance tractor +0.66 m (step 143), trailer +0.64 m (step 148); west line min offset +4.35 m, crossed 0; artefact contacts 21 (named, docked start)
| K2-6.3/4.6 | lane offsets | no swerve; pass offset 6.3, target offset 4.6; fillet R 6 | 179 steps, 175.77 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.49 m, trailer -0.27 m; grass 48, hard 0, outside 0, curb 15, patch pen 0.00 m; POST clearance tractor +0.68 m (step 143), trailer +0.63 m (step 148); west line min offset +3.37 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K2-5.9/4.6 | lane offsets | no swerve; pass offset 5.9, target offset 4.6; fillet R 6 | 179 steps, 175.71 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.92 m, trailer -0.75 m; grass 30, hard 0, outside 0, curb 16, patch pen 0.00 m; POST clearance tractor +0.31 m (step 143), trailer +0.25 m (step 164); west line min offset +3.41 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K2-5.7/4.4 | lane offsets | no swerve; pass offset 5.7, target offset 4.4; fillet R 6 | 179 steps, 175.69 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.14 m, trailer -0.95 m; grass 18, hard 0, outside 0, curb 11, patch pen 0.00 m; POST clearance tractor +0.14 m (step 143), trailer +0.06 m (step 164); west line min offset +3.21 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K2-5.9/4.2 | lane offsets | no swerve; pass offset 5.9, target offset 4.2; fillet R 6 | 179 steps, 175.73 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.92 m, trailer -0.66 m; grass 24, hard 0, outside 0, curb 11, patch pen 0.00 m; POST clearance tractor +0.32 m (step 143), trailer +0.25 m (step 164); west line min offset +2.97 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K2-5.5/4.2 | lane offsets | no swerve; pass offset 5.5, target offset 4.2; fillet R 6 | 179 steps, 175.68 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.21 m, trailer -1.15 m; grass 4, hard 0, outside 0, curb 10, patch pen 0.00 m; POST clearance tractor +0.00 m (step 143), trailer -0.14 m (step 164); west line min offset +3.01 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.7/4.4s5.0w8 | settle point | no swerve; pass 5.7, settle (8 m west, 5.0), target 4.4; fillet R 6 | 179 steps, 175.70 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.13 m, trailer -0.68 m; grass 5, hard 0, outside 0, curb 6, patch pen 0.00 m; POST clearance tractor +0.19 m (step 143), trailer -0.14 m (step 164); west line min offset +3.25 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.7/4.4s4.6w8 | settle point | no swerve; pass 5.7, settle (8 m west, 4.6), target 4.4; fillet R 6 | 179 steps, 175.73 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.08 m, trailer -0.39 m; grass 2, hard 0, outside 0, curb 3, patch pen 0.00 m; POST clearance tractor +0.22 m (step 144), trailer -0.18 m (step 163); west line min offset +3.24 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.7/4.4s4.2w8 | settle point | no swerve; pass 5.7, settle (8 m west, 4.2), target 4.4; fillet R 6 | 179 steps, 175.77 m, cost 1758; combo peak 48.2 deg; jog worst tractor -1.05 m, trailer -0.15 m; grass 1, hard 0, outside 0, curb 1, patch pen 0.00 m; POST clearance tractor +0.18 m (step 144), trailer -0.17 m (step 164); west line min offset +2.77 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.4s5.0w8 | settle point | no swerve; pass 5.9, settle (8 m west, 5.0), target 4.4; fillet R 6 | 179 steps, 175.73 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.91 m, trailer -0.33 m; grass 7, hard 0, outside 0, curb 6, patch pen 0.00 m; POST clearance tractor +0.37 m (step 143), trailer -0.06 m (step 164); west line min offset +3.25 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.4s4.6w8 | settle point | no swerve; pass 5.9, settle (8 m west, 4.6), target 4.4; fillet R 6 | 179 steps, 175.77 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.87 m, trailer -0.06 m; grass 5, hard 0, outside 0, curb 3, patch pen 0.00 m; POST clearance tractor +0.37 m (step 150), trailer -0.17 m (step 164); west line min offset +3.20 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.4s4.2w8 | settle point | no swerve; pass 5.9, settle (8 m west, 4.2), target 4.4; fillet R 6 | 179 steps, 175.82 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.84 m, trailer +0.17 m; grass 3, hard 0, outside 0, curb 0, patch pen 0.00 m; POST clearance tractor +0.33 m (step 144), trailer -0.23 m (step 163); west line min offset +2.74 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.6s5.0w8 | settle point | no swerve; pass 5.9, settle (8 m west, 5.0), target 4.6; fillet R 6 | 179 steps, 175.73 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.91 m, trailer -0.33 m; grass 7, hard 0, outside 0, curb 6, patch pen 0.00 m; POST clearance tractor +0.37 m (step 143), trailer -0.12 m (step 164); west line min offset +3.47 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.6s4.6w8 | settle point | no swerve; pass 5.9, settle (8 m west, 4.6), target 4.6; fillet R 6 | 179 steps, 175.76 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.87 m, trailer -0.06 m; grass 5, hard 0, outside 0, curb 3, patch pen 0.00 m; POST clearance tractor +0.37 m (step 150), trailer -0.12 m (step 164); west line min offset +3.20 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.6s4.2w8 | settle point | no swerve; pass 5.9, settle (8 m west, 4.2), target 4.6; fillet R 6 | 179 steps, 175.82 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.84 m, trailer +0.16 m; grass 3, hard 0, outside 0, curb 0, patch pen 0.00 m; POST clearance tractor +0.33 m (step 144), trailer -0.24 m (step 164); west line min offset +2.74 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.4s4.6w12 | settle point | no swerve; pass 5.9, settle (12 m west, 4.6), target 4.4; fillet R 6 | 179 steps, 175.75 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.91 m, trailer -0.38 m; grass 7, hard 0, outside 0, curb 3, patch pen 0.00 m; POST clearance tractor +0.37 m (step 143), trailer +0.15 m (step 164); west line min offset +3.28 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.4s4.2w12 | settle point | no swerve; pass 5.9, settle (12 m west, 4.2), target 4.4; fillet R 6 | 179 steps, 175.78 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.88 m, trailer -0.19 m; grass 5, hard 0, outside 0, curb 4, patch pen 0.00 m; POST clearance tractor +0.37 m (step 150), trailer +0.02 m (step 164); west line min offset +2.83 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.4s4.6w16 | settle point | no swerve; pass 5.9, settle (16 m west, 4.6), target 4.4; fillet R 6 | 179 steps, 175.73 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.93 m, trailer -0.53 m; grass 10, hard 0, outside 0, curb 10, patch pen 0.00 m; POST clearance tractor +0.34 m (step 143), trailer +0.24 m (step 149); west line min offset +3.28 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.4s4.2w16 | settle point | no swerve; pass 5.9, settle (16 m west, 4.2), target 4.4; fillet R 6 | 179 steps, 175.76 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.90 m, trailer -0.38 m; grass 7, hard 0, outside 0, curb 7, patch pen 0.00 m; POST clearance tractor +0.37 m (step 150), trailer +0.22 m (step 149); west line min offset +2.88 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.7/4.4s4.6w12 | settle point | no swerve; pass 5.7, settle (12 m west, 4.6), target 4.4; fillet R 6 | 179 steps, 175.71 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.12 m, trailer -0.67 m; grass 5, hard 0, outside 0, curb 3, patch pen 0.00 m; POST clearance tractor +0.20 m (step 143), trailer -0.02 m (step 164); west line min offset +3.29 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.7/4.4s4.2w12 | settle point | no swerve; pass 5.7, settle (12 m west, 4.2), target 4.4; fillet R 6 | 179 steps, 175.75 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.09 m, trailer -0.47 m; grass 2, hard 0, outside 0, curb 3, patch pen 0.00 m; POST clearance tractor +0.22 m (step 144), trailer -0.14 m (step 164); west line min offset +2.86 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.7/4.4s4.6w16 | settle point | no swerve; pass 5.7, settle (16 m west, 4.6), target 4.4; fillet R 6 | 179 steps, 175.70 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.14 m, trailer -0.79 m; grass 7, hard 0, outside 0, curb 6, patch pen 0.00 m; POST clearance tractor +0.17 m (step 143), trailer +0.05 m (step 149); west line min offset +3.28 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.7/4.4s4.2w16 | settle point | no swerve; pass 5.7, settle (16 m west, 4.2), target 4.4; fillet R 6 | 179 steps, 175.73 m, cost 1757; combo peak 48.2 deg; jog worst tractor -1.11 m, trailer -0.64 m; grass 4, hard 0, outside 0, curb 4, patch pen 0.00 m; POST clearance tractor +0.21 m (step 143), trailer +0.03 m (step 164); west line min offset +2.91 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.6s4.6w12 | settle point | no swerve; pass 5.9, settle (12 m west, 4.6), target 4.6; fillet R 6 | 179 steps, 175.74 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.91 m, trailer -0.38 m; grass 7, hard 0, outside 0, curb 3, patch pen 0.00 m; POST clearance tractor +0.37 m (step 143), trailer +0.12 m (step 164); west line min offset +3.28 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.6s4.2w12 | settle point | no swerve; pass 5.9, settle (12 m west, 4.2), target 4.6; fillet R 6 | 179 steps, 175.79 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.88 m, trailer -0.20 m; grass 5, hard 0, outside 0, curb 4, patch pen 0.00 m; POST clearance tractor +0.37 m (step 150), trailer -0.01 m (step 164); west line min offset +2.83 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.6s4.6w16 | settle point | no swerve; pass 5.9, settle (16 m west, 4.6), target 4.6; fillet R 6 | 179 steps, 175.73 m, cost 1757; combo peak 48.2 deg; jog worst tractor -0.93 m, trailer -0.53 m; grass 9, hard 0, outside 0, curb 11, patch pen 0.00 m; POST clearance tractor +0.34 m (step 143), trailer +0.23 m (step 164); west line min offset +3.33 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K3-5.9/4.6s4.2w16 | settle point | no swerve; pass 5.9, settle (16 m west, 4.2), target 4.6; fillet R 6 | 179 steps, 175.77 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.90 m, trailer -0.38 m; grass 7, hard 0, outside 0, curb 7, patch pen 0.00 m; POST clearance tractor +0.37 m (step 150), trailer +0.22 m (step 149); west line min offset +2.89 m, crossed 0; artefact contacts 21 (named, docked start); clean: False
| K4-S5-R8 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 5 m; fillet R 8 | 181 steps, 174.70 m, cost 1747; combo peak 59.1 deg; jog worst tractor +0.75 m, trailer +0.04 m; grass 5, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.15 m (step 152), trailer +0.04 m (step 166); west line min offset +2.92 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: False; strict clean: False
| K4-S4-R8 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 4 m; fillet R 8 | 180 steps, 174.25 m, cost 1742; combo peak 44.9 deg; jog worst tractor -0.38 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.15 m (step 151), trailer +0.04 m (step 165); west line min offset +2.92 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: True; strict clean: False
| K4-S3-R8 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 3 m; fillet R 8 | 178 steps, 174.11 m, cost 1741; combo peak 44.9 deg; jog worst tractor -0.70 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.15 m (step 149), trailer +0.04 m (step 163); west line min offset +2.92 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: True; strict clean: False
| K4-S2-R8 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 2 m; fillet R 8 | 181 steps, 174.36 m, cost 1744; combo peak 69.3 deg; jog worst tractor -0.65 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.15 m (step 152), trailer +0.04 m (step 166); west line min offset +2.92 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: False; strict clean: False
| K4-S1-R8 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 1 m; fillet R 8 | 180 steps, 174.88 m, cost 1749; combo peak 85.3 deg; jog worst tractor -0.52 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.15 m (step 151), trailer +0.04 m (step 165); west line min offset +2.92 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: False; strict clean: False
| K4-S0-R8 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 0 m; fillet R 8 | 177 steps, 174.11 m, cost 1741; combo peak 44.9 deg; jog worst tractor -0.86 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.15 m (step 148), trailer +0.04 m (step 162); west line min offset +2.92 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: True; strict clean: False
| K4-S5-R6 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 5 m; fillet R 6 | 181 steps, 176.34 m, cost 1763; combo peak 58.0 deg; jog worst tractor +0.67 m, trailer -0.10 m; grass 4, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.11 m (step 152), trailer +0.03 m (step 166); west line min offset +2.91 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: False; strict clean: False
| K4-S4-R6 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 4 m; fillet R 6 | 181 steps, 175.94 m, cost 1759; combo peak 48.2 deg; jog worst tractor -0.38 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.11 m (step 152), trailer +0.03 m (step 166); west line min offset +2.91 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: True; strict clean: False
| K4-S3-R6 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 3 m; fillet R 6 | 179 steps, 175.81 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.68 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.11 m (step 150), trailer +0.03 m (step 164); west line min offset +2.91 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: True; strict clean: False
| K4-S2-R6 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 2 m; fillet R 6 | 181 steps, 176.07 m, cost 1761; combo peak 69.5 deg; jog worst tractor -0.52 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.11 m (step 152), trailer +0.03 m (step 166); west line min offset +2.91 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: False; strict clean: False
| K4-S1-R6 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 1 m; fillet R 6 | 182 steps, 176.47 m, cost 1765; combo peak 86.9 deg; jog worst tractor -0.49 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.10 m (step 146), trailer +0.03 m (step 167); west line min offset +2.91 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: False; strict clean: False
| K4-S0-R6 | final construction + swerve | pass 5.7, early-parallel point, settle (16 m west, 4.2), target 4.4; swerve amp 0 m; fillet R 6 | 179 steps, 175.82 m, cost 1758; combo peak 48.2 deg; jog worst tractor -0.82 m, trailer -0.60 m; grass 3, hard 0, outside 0, curb 5, patch pen 0.00 m; POST clearance tractor +0.10 m (step 143), trailer +0.03 m (step 164); west line min offset +2.91 m, crossed 0; artefact contacts 21 (named, docked start); seam corners past the 7.0 m line: 3 (worst +7.16 m); true-bar: True; strict clean: False

End of post-run addendum.

---

## Addendum — post run, FIX-THE-REST pass (Nov 13, 19:01)

His instruction: *"Did the left unclean issues and how do we
dwl [deal] with the opening? It shrunk for some reason. Make
more adjustments to fix all errors or issues."*

Script: `run2-exit-post-fixed-nov13.py` (the post-run script
`run2-exit-post-nov13.py` is untouched; its record stands).
Picture: `run2-exit-post-fixed-nov13.png`. Prior-build lessons
applied: template check before any map change (the fence
lesson); trailer judged first; wide single arcs and merged
corners kept (amp 3, R 8 unchanged); one knob at a time.

### STEP 1 — the shrink: it is the TEMPLATE's own number. No correction.

- The proposal (`resurvey-proposal-nov13.md`, his v2
  correction, carried unchanged through v6): the road along
  the fence is *"a band about 7 m wide just north of the
  fence line"*; the 8.2 m figure is the entrance corridor
  EAST of the gate, where the fence jogs up around the band.
- Measured off the v6 render itself
  (`map-proposed-nov13-v6.png`, perpendicular thickness,
  median over ~35 columns): band west of the gate = 93.1 px;
  entrance corridor east = 109.0 px. 93.1 / 109.0 x 8.2 m =
  **7.01 m**.
- The proposal's photo measure (section d): the entrance
  drive measures about 7–8 m wide — 7.0 m sits inside the
  photo's own range.
- The tuned layer (`frobi-map-run2.py`, `band_cells`)
  implements exactly this: 7.0 m west of the gate foot,
  8.2 m east; the fence line itself was template-checked
  earlier at 0.23–0.34 m across the bend.

**Verdict: the driveway did not shrink in the build.** The
step 8.2 → 7.0 m at the gate foot is drawn in v6 itself —
the 8.2 m spec applies where the fence jogs (east of the
gate); the approach road west of the gate was
photo-measured at 7–8 m and drawn at 7.0 m. **No map change
was made** — the post did not move, the fence lines did not
move — and the tuning below ran against 7.0 m as truth.

### The squeeze, in numbers (why the last centimetres fight)

- Post centre sits 4.293 m off the road-edge line; the post
  disc (0.30 m radius) reaches to offset **4.593 m**.
- Trailer half-width 1.30 m: a rig running PARALLEL past
  the post needs its centreline at offset ≥ 5.893 m at the
  post, and ≤ 5.700 m to keep its north corners inside the
  7.0 m band. **Static window: −0.19 m — parallel passage
  does not exist.** The pass only works because the rig is
  articulated: the post stands 1.83 m east of the step, and
  by the time the trailer reaches the post it is already
  yawed into the descent, sweeping a different line than a
  parallel pass would.
- Where K4-S3-R8 grazed: tractor front-north corners,
  steps 145–148, 0.6–3.7 m west of the gate foot, true
  offsets up to **7.16 m**. The centreline was still at the
  pass height (~5.86) crossing the foot because the descent
  only began at the pass point, 1.83 m EAST of the foot;
  5.86 + 1.30 = 7.16. The trailer followed at 6.76–6.84
  there — inside the line, but inside the raster seam.

### STEP 2 — the adjustments (106 trials, stages F0–F7)

- F0 reproduced K4-S3-R8 exactly (178 steps, cost 1741,
  peak 44.9°, post +0.15/+0.04, seam 3 past worst +0.16) —
  the base is faithful before anything moved.
- The descent knobs trade against each other through the
  trailer: settles 8–12 m west of the foot cleared the seam
  but pulled the trailer onto the post (−0.20…−0.03). A
  centreline "dip" to ~5.0 at the foot cleared every seam
  AND raster contact — and put the trailer's front swing
  across the post at −0.26 m in **all 12 dip trials**. That
  family is closed: it is structural, not a tuning miss.
- **The clearing move: the pass shift.** Moving the pass
  point west along the road — pass height 5.78 held at the
  post's own longitude (shift +2.0 m puts the pass point
  0.17 m west of the post) — starts the descent AT the post
  instead of after it. The tractor is already down when it
  crosses the foot; the trailer, 9.6 m behind, still meets
  the post on the high line. With the settle at (14, 4.6)
  the descent completes just west of the foot. His path
  does not change shape: same loop, same right swerve
  (amp 3), same wide left (R 8), same target out the
  driveway.
- Knob changes, settled build vs K4-S3-R8: pass offset
  5.85 → 5.78; pass shift 0 → +2.0 m (new knob); settle
  (16, 4.2) → (14, 4.6). Everything else unchanged.

### Settled build (trial F7-6) vs K4-S3-R8

| measure | K4-S3-R8 | F7-6 |
|---|---|---|
| steps / length / cost | 178 / 174.11 m / 1741 | 180 / 174.12 m / 1741 |
| combo peak | 44.9° | 44.9° |
| post clearance, tractor | +0.15 m | +0.14 m (step 151) |
| post clearance, trailer | +0.04 m | +0.04 m (step 150) |
| corners past the 7.0 m line | **3 (worst +0.16)** | **0 (worst corner 6.959 — 4.1 cm inside)** |
| jog fence worst (tractor/trailer) | never crossed | −0.72 / −0.65 m (clear) |
| west fence line | crossed 0 | crossed 0 (min offset +3.29 m) |
| patch / hard / outside | 0 / 0 / 0 | 0 / 0 / 0 |
| follower | reaches, biggest 2.62, final 0.39 | reaches, biggest 2.68, final 0.60, pavement clean (closest grass approach 0.74 m) |

On the true-geometry judges the settled build is CLEAN:
0 corners past the road-edge line at the gate foot, the
post MISSED by tractor and trailer, no fence line crossed,
peak 44.9° under the 50° line, follower reaches the target
on pavement.

### What remains, named (nothing hidden, nothing re-labelled)

- **8 raster-seam corner contacts** (grass 4, curb 4) —
  every one INSIDE the true 7.0 m line, verified corner by
  corner: grass at true offsets 6.76–6.82 (steps 149, 150,
  155 tractor; 154 trailer), curb at 6.42–6.89 (steps 148,
  154, 155 tractor; 153 trailer). These are corners in the
  map's edge cells / raster curb band — the same class as
  the fence-raster contacts under his 16:47 ruling (judged
  to the true line; raster contacts counted and named).
  Zeroing them needs the centreline at ~5.1 through the
  foot; every build that went there (12 dip trials) put
  the trailer across the post (−0.20…−0.27). The binding
  constraint, stated plainly: **road 7.0 m at the gate foot
  vs rig 2.6 m wide vs post disc edge at offset 4.59 m —
  the static window is −0.19 m**, so the raster seam and
  the post margin trade directly, and the post (a real
  object, with scrape marks in the real yard) wins.
- 6 fence-raster contacts east of the gate (true offsets
  7.51–7.70, inside the 8.2 m corridor, 0.65–0.72 m clear
  of the true jog line) and the 21 named docked-start
  artefact contacts — both pre-named classes, unchanged.
- The post margins are centimetres (+0.14 / +0.04) — a
  genuine miss, not a clip, reported as measured.
  Centimetres are all the geometry offers in a 7.0 m
  opening with a centred post. Sibling builds that also
  meet the true-line bar: F5-7 (post +0.14/+0.02, raster
  12), F5-11 (+0.15/+0.01, raster 7), F7-3 (+0.15/+0.01,
  raster 7). F7-6 was selected for the fattest trailer
  margin among them.

### Full trial table (106 trials, this pass)
| F0 | K4-S3-R8 as recorded (pass 5.7, settle (16, 4.2), target 4.4, amp 3, R 8) | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.15, trailer +0.04; seam 3 past (worst +0.16); grass 3, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F1-5.70-s8/4.6 | pass 5.70, settle (8 m west, 4.6) | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.18, trailer -0.20; seam 1 past (worst +0.16); grass 0, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F1-5.70-s10/4.6 | pass 5.70, settle (10 m west, 4.6) | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.18, trailer -0.23; seam 1 past (worst +0.16); grass 0, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F1-5.70-s12/4.6 | pass 5.70, settle (12 m west, 4.6) | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.17, trailer -0.03; seam 2 past (worst +0.16); grass 4, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F1-5.70-s12/5.0 | pass 5.70, settle (12 m west, 5.0) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.05, trailer +0.07; seam 5 past (worst +0.16); grass 12, curb 9, hard 0, outside 0; true-bar: False; strict: False
| F1-5.70-s16/4.6 | pass 5.70, settle (16 m west, 4.6) | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.14, trailer +0.05; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F1-5.70-s20/4.8 | pass 5.70, settle (20 m west, 4.8) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.06, trailer +0.07; seam 8 past (worst +0.16); grass 18, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F1-5.85-s8/4.6 | pass 5.85, settle (8 m west, 4.6) | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.28, trailer -0.14; seam 2 past (worst +0.31); grass 2, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F1-5.85-s10/4.6 | pass 5.85, settle (10 m west, 4.6) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.28, trailer -0.14; seam 4 past (worst +0.31); grass 5, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F1-5.85-s12/4.6 | pass 5.85, settle (12 m west, 4.6) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.28, trailer +0.09; seam 4 past (worst +0.31); grass 7, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F1-5.85-s12/5.0 | pass 5.85, settle (12 m west, 5.0) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.27, trailer +0.21; seam 10 past (worst +0.31); grass 11, curb 12, hard 0, outside 0; true-bar: False; strict: False
| F1-5.85-s16/4.6 | pass 5.85, settle (16 m west, 4.6) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.26, trailer +0.18; seam 8 past (worst +0.31); grass 11, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F1-5.85-s20/4.8 | pass 5.85, settle (20 m west, 4.8) | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.20, trailer +0.22; seam 20 past (worst +0.31); grass 23, curb 12, hard 0, outside 0; true-bar: False; strict: False
| F1-6.00-s8/4.6 | pass 6.00, settle (8 m west, 4.6) | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.39, trailer -0.18; seam 5 past (worst +0.46); grass 6, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F1-6.00-s10/4.6 | pass 6.00, settle (10 m west, 4.6) | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.40, trailer -0.05; seam 6 past (worst +0.46); grass 8, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F1-6.00-s12/4.6 | pass 6.00, settle (12 m west, 4.6) | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.40, trailer +0.21; seam 7 past (worst +0.46); grass 10, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F1-6.00-s12/5.0 | pass 6.00, settle (12 m west, 5.0) | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.40, trailer +0.34; seam 14 past (worst +0.46); grass 16, curb 10, hard 0, outside 0; true-bar: False; strict: False
| F1-6.00-s16/4.6 | pass 6.00, settle (16 m west, 4.6) | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.39, trailer +0.33; seam 14 past (worst +0.46); grass 17, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F1-6.00-s20/4.8 | pass 6.00, settle (20 m west, 4.8) | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.34, trailer +0.37; seam 28 past (worst +0.46); grass 29, curb 11, hard 0, outside 0; true-bar: False; strict: False
| F2-5.70-S | pass 5.70, settles ((6.0, 5.3), (16.0, 4.4)) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.16, trailer +0.09; seam 6 past (worst +0.31); grass 11, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F2-5.70-S | pass 5.70, settles ((8.0, 5.2), (18.0, 4.5)) | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.04, trailer +0.06; seam 8 past (worst +0.19); grass 13, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F2-5.70-S | pass 5.70, settles ((6.0, 5.4), (14.0, 4.5)) | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.14, trailer +0.09; seam 11 past (worst +0.32); grass 12, curb 9, hard 0, outside 0; true-bar: False; strict: False
| F2-5.70-S | pass 5.70, settles ((10.0, 5.1), (20.0, 4.6)) | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.05, trailer +0.07; seam 6 past (worst +0.16); grass 14, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F2-5.85-S | pass 5.85, settles ((6.0, 5.3), (16.0, 4.4)) | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.28, trailer +0.23; seam 9 past (worst +0.31); grass 11, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F2-5.85-S | pass 5.85, settles ((8.0, 5.2), (18.0, 4.5)) | 181 steps, cost 1741; peak 44.9 deg; post tractor +0.19, trailer +0.21; seam 12 past (worst +0.31); grass 16, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F2-5.85-S | pass 5.85, settles ((6.0, 5.4), (14.0, 4.5)) | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.26, trailer +0.23; seam 14 past (worst +0.32); grass 12, curb 10, hard 0, outside 0; true-bar: False; strict: False
| F2-5.85-S | pass 5.85, settles ((10.0, 5.1), (20.0, 4.6)) | 181 steps, cost 1741; peak 44.9 deg; post tractor +0.19, trailer +0.19; seam 11 past (worst +0.31); grass 16, curb 10, hard 0, outside 0; true-bar: False; strict: False
| F3-1 | amp 2 | 181 steps, cost 1743; peak 69.3 deg; post tractor +0.13, trailer +0.05; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-2 | amp 4 | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.14, trailer +0.05; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-3 | R 6 | 180 steps, cost 1758; peak 48.2 deg; post tractor +0.04, trailer +0.06; seam 4 past (worst +0.16); grass 8, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F3-4 | R 10 | 178 steps, cost 1730; peak 44.9 deg; post tractor +0.12, trailer +0.04; seam 3 past (worst +0.16); grass 6, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F3-5 | R 12 | 176 steps, cost 1720; peak 44.7 deg; post tractor +0.19, trailer +0.03; seam 3 past (worst +0.16); grass 6, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F3-6 | target 4.2 | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.15, trailer +0.08; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-7 | target 4.8 | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.13, trailer +0.03; seam 3 past (worst +0.16); grass 4, curb 10, hard 0, outside 0; true-bar: False; strict: False
| F3-8 | early 80.0 | 179 steps, cost 1740; peak 44.9 deg; post tractor +0.07, trailer +0.05; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-9 | early 88.0 | 181 steps, cost 1747; peak 124.4 deg; post tractor +0.14, trailer +0.05; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-10 | early None | 180 steps, cost 1740; peak 44.9 deg; post tractor +0.19, trailer +0.03; seam 2 past (worst +0.32); grass 6, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-11 | swerve phase 0.4 | 179 steps, cost 1746; peak 169.9 deg; post tractor +0.14, trailer +0.05; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-12 | swerve phase 0.6 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.14, trailer +0.05; seam 3 past (worst +0.16); grass 5, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-13 | pass shift -2 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.19, trailer +0.03; seam 9 past (worst +0.16); grass 10, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F3-14 | pass shift +2 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.10, trailer -0.03; seam 0 past (worst +0.00); grass 3, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F3-15 | settles -4 m | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.17, trailer -0.03; seam 2 past (worst +0.16); grass 4, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F3-16 | settles +4 m | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.06, trailer +0.07; seam 6 past (worst +0.16); grass 13, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F3-17 | last settle -0.4 | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.15, trailer +0.04; seam 3 past (worst +0.16); grass 3, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F3-18 | last settle +0.4 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.05, trailer +0.07; seam 8 past (worst +0.16); grass 19, curb 9, hard 0, outside 0; true-bar: False; strict: False
| F4-5.70-ps1.0-s4.6 | pass 5.70, settle (16, 4.6), pass shift +1.0 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.12, trailer +0.01; seam 1 past (worst +0.06); grass 4, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F4-5.70-ps1.5-s4.6 | pass 5.70, settle (16, 4.6), pass shift +1.5 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.04, trailer -0.06; seam 0 past (worst +0.00); grass 3, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F4-5.70-ps2.0-s4.6 | pass 5.70, settle (16, 4.6), pass shift +2.0 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.10, trailer -0.03; seam 0 past (worst +0.00); grass 3, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F4-5.80-ps1.0-s4.6 | pass 5.80, settle (16, 4.6), pass shift +1.0 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.18, trailer +0.08; seam 3 past (worst +0.15); grass 6, curb 9, hard 0, outside 0; true-bar: False; strict: False
| F4-5.80-ps1.5-s4.6 | pass 5.80, settle (16, 4.6), pass shift +1.5 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.13, trailer +0.03; seam 2 past (worst +0.05); grass 6, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F4-5.80-ps2.0-s4.6 | pass 5.80, settle (16, 4.6), pass shift +2.0 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.15, trailer +0.04; seam 1 past (worst +0.00); grass 4, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F4-5.70-ps1.0-s4.2 | pass 5.70, settle (16, 4.2), pass shift +1.0 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.10, trailer -0.05; seam 1 past (worst +0.02); grass 1, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F4-5.70-ps1.5-s4.2 | pass 5.70, settle (16, 4.2), pass shift +1.5 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.01, trailer -0.10; seam 0 past (worst +0.00); grass 0, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F4-5.70-ps2.0-s4.2 | pass 5.70, settle (16, 4.2), pass shift +2.0 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.07, trailer -0.12; seam 0 past (worst +0.00); grass 0, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F4-5.80-ps1.0-s4.2 | pass 5.80, settle (16, 4.2), pass shift +1.0 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.16, trailer +0.05; seam 2 past (worst +0.11); grass 3, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F4-5.80-ps1.5-s4.2 | pass 5.80, settle (16, 4.2), pass shift +1.5 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.10, trailer -0.01; seam 0 past (worst +0.00); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F4-5.80-ps2.0-s4.2 | pass 5.80, settle (16, 4.2), pass shift +2.0 | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.11, trailer -0.03; seam 0 past (worst +0.00); grass 0, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.5/5.0-5.70-ps0 | dip settles ((1.5, 5.0), (16.0, 4.2)), pass 5.70, shift +0 | 178 steps, cost 1741; peak 44.9 deg; post tractor +0.03, trailer -0.26; seam 1 past (worst +0.16); grass 0, curb 2, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.5/5.0-5.70-ps1 | dip settles ((1.5, 5.0), (16.0, 4.2)), pass 5.70, shift +1 | 179 steps, cost 1741; peak 44.9 deg; post tractor -0.08, trailer -0.26; seam 0 past (worst +0.00); grass 0, curb 0, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.5/5.0-5.85-ps0 | dip settles ((1.5, 5.0), (16.0, 4.2)), pass 5.85, shift +0 | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.05, trailer -0.27; seam 2 past (worst +0.31); grass 0, curb 2, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.5/5.0-5.85-ps1 | dip settles ((1.5, 5.0), (16.0, 4.2)), pass 5.85, shift +1 | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.09, trailer -0.26; seam 1 past (worst +0.13); grass 0, curb 0, hard 0, outside 0; true-bar: False; strict: False
| F4-dip2.5/5.1-5.70-ps0 | dip settles ((2.5, 5.1), (14.0, 4.3)), pass 5.70, shift +0 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.02, trailer -0.20; seam 1 past (worst +0.16); grass 0, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F4-dip2.5/5.1-5.70-ps1 | dip settles ((2.5, 5.1), (14.0, 4.3)), pass 5.70, shift +1 | 180 steps, cost 1741; peak 44.9 deg; post tractor -0.04, trailer -0.20; seam 0 past (worst +0.00); grass 0, curb 1, hard 0, outside 0; true-bar: False; strict: False
| F4-dip2.5/5.1-5.85-ps0 | dip settles ((2.5, 5.1), (14.0, 4.3)), pass 5.85, shift +0 | 179 steps, cost 1742; peak 44.9 deg; post tractor +0.25, trailer -0.20; seam 1 past (worst +0.31); grass 1, curb 2, hard 0, outside 0; true-bar: False; strict: False
| F4-dip2.5/5.1-5.85-ps1 | dip settles ((2.5, 5.1), (14.0, 4.3)), pass 5.85, shift +1 | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.03, trailer -0.20; seam 1 past (worst +0.02); grass 0, curb 2, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.0/4.9-5.70-ps0 | dip settles ((1.0, 4.9), (16.0, 4.2)), pass 5.70, shift +0 | 178 steps, cost 1742; peak 44.9 deg; post tractor -0.00, trailer -0.26; seam 0 past (worst +0.00); grass 0, curb 0, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.0/4.9-5.70-ps1 | dip settles ((1.0, 4.9), (16.0, 4.2)), pass 5.70, shift +1 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.06, trailer -0.27; seam 0 past (worst +0.00); grass 0, curb 0, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.0/4.9-5.85-ps0 | dip settles ((1.0, 4.9), (16.0, 4.2)), pass 5.85, shift +0 | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.13, trailer -0.26; seam 1 past (worst +0.10); grass 0, curb 2, hard 0, outside 0; true-bar: False; strict: False
| F4-dip1.0/4.9-5.85-ps1 | dip settles ((1.0, 4.9), (16.0, 4.2)), pass 5.85, shift +1 | 179 steps, cost 1742; peak 44.9 deg; post tractor -0.09, trailer -0.27; seam 1 past (worst +0.07); grass 0, curb 0, hard 0, outside 0; true-bar: False; strict: False
| F5-1 | R 6 | 182 steps, cost 1758; peak 48.2 deg; post tractor +0.01, trailer +0.04; seam 2 past (worst +0.01); grass 6, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F5-2 | R 10 | 179 steps, cost 1731; peak 44.9 deg; post tractor +0.18, trailer +0.02; seam 1 past (worst +0.00); grass 5, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F5-3 | pass shift +0.5 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.18, trailer +0.09; seam 7 past (worst +0.26); grass 7, curb 9, hard 0, outside 0; true-bar: False; strict: False
| F5-4 | pass shift +1.5 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.13, trailer +0.03; seam 2 past (worst +0.05); grass 6, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F5-5 | pass shift +2.5 | 181 steps, cost 1741; peak 44.9 deg; post tractor +0.08, trailer -0.02; seam 1 past (worst +0.00); grass 3, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F5-6 | pass 5.62 | 181 steps, cost 1741; peak 47.0 deg; post tractor -0.13, trailer -0.11; seam 0 past (worst +0.00); grass 3, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F5-7 | pass 5.78 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.14, trailer +0.02; seam 0 past (worst +0.00); grass 4, curb 8, hard 0, outside 0; true-bar: True; strict: False
| F5-8 | pass 5.90 | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.22, trailer +0.11; seam 5 past (worst +0.08); grass 8, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F5-9 | last settle -0.3 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.12, trailer -0.02; seam 0 past (worst +0.00); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F5-10 | last settle +0.3 | 181 steps, cost 1741; peak 44.9 deg; post tractor +0.05, trailer +0.08; seam 7 past (worst +0.07); grass 11, curb 13, hard 0, outside 0; true-bar: False; strict: False
| F5-11 | settles -3 m | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.15, trailer +0.01; seam 0 past (worst +0.00); grass 3, curb 4, hard 0, outside 0; true-bar: True; strict: False
| F5-12 | settles +3 m | 181 steps, cost 1741; peak 44.9 deg; post tractor +0.04, trailer +0.06; seam 4 past (worst +0.04); grass 11, curb 6, hard 0, outside 0; true-bar: False; strict: False
| F5-13 | target 4.2 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.16, trailer +0.06; seam 1 past (worst +0.00); grass 5, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F5-14 | target 4.8 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.13, trailer +0.01; seam 1 past (worst +0.01); grass 4, curb 8, hard 0, outside 0; true-bar: False; strict: False
| F6-5.80-ps1.25-s16/4.2 | pass 5.80, settle ((16.0, 4.2),), shift +1.25 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.04, trailer +0.03; seam 2 past (worst +0.11); grass 2, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F6-5.80-ps1.75-s16/4.2 | pass 5.80, settle ((16.0, 4.2),), shift +1.75 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.16, trailer -0.01; seam 0 past (worst +0.00); grass 2, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F6-5.82-ps1.50-s16/4.2 | pass 5.82, settle ((16.0, 4.2),), shift +1.50 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.11, trailer +0.01; seam 1 past (worst +0.01); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F6-5.85-ps1.50-s16/4.2 | pass 5.85, settle ((16.0, 4.2),), shift +1.50 | 180 steps, cost 1742; peak 44.9 deg; post tractor +0.14, trailer +0.04; seam 2 past (worst +0.03); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F6-5.80-ps1.50-s16/4.3 | pass 5.80, settle ((16.0, 4.3),), shift +1.50 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.10, trailer +0.00; seam 2 past (worst +0.01); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F6-5.80-ps1.50-s15/4.2 | pass 5.80, settle ((15.0, 4.2),), shift +1.50 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.09, trailer -0.01; seam 0 past (worst +0.00); grass 2, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F6-5.80-ps1.50-s17/4.2 | pass 5.80, settle ((17.0, 4.2),), shift +1.50 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.10, trailer +0.00; seam 1 past (worst +0.03); grass 3, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F6-5.80-ps1.50-s16/4.2 | pass 5.80, settle ((16.0, 4.2),), shift +1.50 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.10, trailer -0.01; seam 0 past (worst +0.00); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F6-5.70-ps0.75-s16/4.6 | pass 5.70, settle ((16.0, 4.6),), shift +0.75 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.08, trailer +0.02; seam 2 past (worst +0.16); grass 3, curb 9, hard 0, outside 0; true-bar: False; strict: False
| F6-5.70-ps1.25-s16/4.6 | pass 5.70, settle ((16.0, 4.6),), shift +1.25 | 180 steps, cost 1741; peak 44.9 deg; post tractor -0.02, trailer -0.03; seam 1 past (worst +0.06); grass 4, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F6-5.70-ps1.00-s16/4.5 | pass 5.70, settle ((16.0, 4.5),), shift +1.00 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.11, trailer -0.02; seam 1 past (worst +0.05); grass 4, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F6-5.75-ps1.00-s16/4.6 | pass 5.75, settle ((16.0, 4.6),), shift +1.00 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.15, trailer +0.04; seam 1 past (worst +0.11); grass 5, curb 7, hard 0, outside 0; true-bar: False; strict: False
| F6-5.70-ps1.00-s14/4.6 | pass 5.70, settle ((14.0, 4.6),), shift +1.00 | 179 steps, cost 1741; peak 44.9 deg; post tractor +0.12, trailer +0.02; seam 1 past (worst +0.05); grass 3, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F6-R6 | frontier family at R 6 | 182 steps, cost 1758; peak 48.2 deg; post tractor +0.11, trailer -0.01; seam 1 past (worst +0.01); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F6-R10 | frontier family at R 10 | 179 steps, cost 1731; peak 44.9 deg; post tractor +0.08, trailer -0.00; seam 1 past (worst +0.10); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F7-1 | shift +1.9 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.19, trailer -0.00; seam 0 past (worst +0.00); grass 3, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F7-2 | shift +2.1 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.09, trailer -0.02; seam 0 past (worst +0.00); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F7-3 | pass 5.80 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.15, trailer +0.01; seam 0 past (worst +0.00); grass 3, curb 4, hard 0, outside 0; true-bar: True; strict: False
| F7-4 | settle (13, 4.5) | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.13, trailer -0.04; seam 0 past (worst +0.00); grass 1, curb 4, hard 0, outside 0; true-bar: False; strict: False
| F7-5 | settle (12, 4.6) | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.14, trailer -0.09; seam 0 past (worst +0.00); grass 1, curb 5, hard 0, outside 0; true-bar: False; strict: False
| F7-6 | settle (14, 4.6) | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.14, trailer +0.04; seam 0 past (worst +0.00); grass 4, curb 4, hard 0, outside 0; true-bar: True; strict: False
| F7-7 | target 4.5 | 180 steps, cost 1741; peak 44.9 deg; post tractor +0.14, trailer -0.02; seam 0 past (worst +0.00); grass 3, curb 3, hard 0, outside 0; true-bar: False; strict: False
| F7-8 | settle (16, 4.6) = F5-7 base, shift +2.1 | 181 steps, cost 1741; peak 44.9 deg; post tractor -0.01, trailer +0.01; seam 0 past (worst +0.00); grass 6, curb 8, hard 0, outside 0; true-bar: False; strict: False

End of fix-the-rest addendum.

---

ADDENDUM - THE EXIT REVERSED FROM THE ENTRY
(Nov 13, 19:27, separate pass:
run2-exit-post-reversed-nov13.py /
run2-exit-post-reversed-nov13.png)

His instruction, verbatim: "Go back and look
at the build we did for the entry and stop
and back up into B7, and reverse-engineer
that to exit." The 19:20 directions stand
inside it (bigger swerve searched upward,
maximise the trailer's post clearance,
straight then one hard left, close misses
are normal). This pass REPLACES the
endgame-patching construction begun under
the 19:20 instruction - stopped on the
19:27 change of base before it was
recorded; it never produced a clean build.
The F7-6 record above stands untouched.
This line exits via STOP and the ENTRY
CORRIDOR - a different line from the tuned
east-side loop.

THE DERIVATION (segment by segment):
- entry back-up, STOP -> B7 (reverse gear,
  one straight 44.18 m segment)
  <-> exit opening: B7 -> STOP, forward
      along the same line.
- entry north arc R10 (west leg -> STOP,
  arriving heading north)
  <-> exit: STOP -> east leg, the arc
      reversed.
- entry west leg <-> exit east leg.
- entry bottom arc R10 <-> exit bottom arc
  reversed (east leg -> north leg).
- entry south leg x = 113 past PC (PC on
  the west side) <-> exit north leg, PC
  still on the west side, clearance
  measured: tractor +5.59 m, trailer
  +5.45 m (corner to PC cell centre minus
  the cell half-diagonal - an
  approximation; the corner scan's hard
  count is 0). The northbound PC leg is
  NOT a conflict.
- entry R20 bend + parallel run + R10
  alignment turn at the gate
  <-> exit: bend reversed, parallel run
      westbound to START, then his endgame:
      the right swerve on a climb out of
      START's own offset, a straight at the
      pass height, ONE hard-left arc (the
      entry's opening alignment turn
      reversed; radius a knob, turn angle
      solved so the exit ray passes exactly
      through the target), out to the target
      (66.19, 74.68).

DIAGNOSTIC D0 - the reversed entry alone
(B7 -> STOP -> START), post scan only:
tractor +0.98 m (step 126), trailer
+1.25 m (step 131). The post is passed on
the corridor run, BEFORE the endgame
starts. No endgame knob moves it - the
post numbers are identical in all 17
trials below.

CONFLICTS THE ENTRY NEVER FACED (built
exactly as derived, measured, reported -
not quietly rerouted):
1. THE STOP JOINT. In the entry build the
   truck changed GEAR at STOP (forward in,
   reverse out, still facing north). Driven
   forward in reverse order, the exit
   changes HEADING at STOP by ~175 deg:
   the judges' fold peaks 172.4 deg at
   step 44 and the trailer's swing decays
   over the next ~16 steps. The FOLLOWER
   rounds it the way a driver would, across
   the open apron in front of the bays (the
   loop visible at STOP in the picture):
   reached the target YES, biggest error
   7.56 m (at the turnaround), final
   0.29 m, on pavement throughout (closest
   grass approach 1.46 m).
2. THE BOTTOM ARC REVERSED. The line's own
   articulation peak is 54.9 deg at steps
   96-101 - the trailer still on the bottom
   arc as the tractor turns north up
   x = 113 - over the 50 deg line. Over
   the same arc the entry direction peaked
   at 29.2 deg (its whole-route peak).
   Trailer transients are not symmetric
   under reversal.
3. THE TAIL AT THE GATE. START sits
   1.31 m off the south line and the
   trailer's half-width is 1.30 m, so ANY
   climb out of START swings the trailer's
   tail across that line west of the gate
   foot: -2.28 m on the settled build
   (steps ~146-154), and the floor over
   every shape tried is -1.53 m (a pure
   gentle diagonal, no swerve at all).
   The inherited west scan's window missed
   these corners (it reported only the
   START straddle); they are measured
   directly by the tail_scan in this build.
   The settled build's 6 raster grass
   cells (steps 148-153, cells (91-95,
   61-62)) are this same swing seen in the
   fence band at the gate mouth.
Also standing, named: the docked-start
transient (the trailer behind B7 / outside
the yard line in the first steps - the
tuned loop's named class), one tractor
corner -0.40 m past the fence line's
extension AT the START point (the
gate-mouth straddle, Finding 2's class),
raster curb 1 (corner-scan count).

CONSTRUCTION NOTES (found and fixed while
building, per standing practice):
- the first endgame put the swerve apex
  4 m west of START at the full pass height
  + amp (offset 8.9 m): a wall, not a bump
  (~175 deg folds all along the driveway).
  Replaced by a climb out of START's own
  offset, the bump riding the climb.
- M.headings_of returns scaled, unwrapped
  values; subtracting them directly gave a
  phantom constant 116 deg across the
  parallel run. Peaks here are computed
  from path/trailer tangents and
  cross-checked against the judges' combo
  (172.4 deg at the joint - agreement).
- the hard-left arc placed at along 46
  never solves (the exit run would be
  under 6 m); at along 50 and 52 it solves
  at every radius tried. Solved turn
  angles are small (1.2-1.5 deg at the
  4.6 m straight height, 6.2 at 5.2, 10.6
  at 5.7): on this line the straight and
  the target ray nearly align, so the
  "hard left" the map actually offers is a
  single definite arc of a few degrees -
  recorded as measured, not inflated.

TRIALS (17 recorded). In EVERY trial:
joint fold 172.4 deg at step 44, post
tractor +0.98 / trailer +1.25, jog worst
-5.33 / -5.63 (never crossed), PC approx
+5.59 / +5.45 - all set by the derived
base path. Line peak 54.9 deg except
where noted.

Stage A - swerve amplitude up from 3
(R 10 at along 50, straight height 4.6):
| A-amp3.0 | 166 steps, cost 1612; tail -2.28 (trailer, step 149); seam 0; grass 6, curb 1; west crossed 1
| A-amp3.5 | 164 steps, cost 1614; tail -2.63 (148); seam 2; grass 8, curb 0; west 1
| A-amp4.0 | 165 steps, cost 1616; tail -3.00 (148); seam 7; grass 15, curb 2; west 1
| A-amp4.5 | 166 steps, cost 1619; tail -3.34 (149); seam 13; grass 18, curb 4; west 1
| A-amp5.0 | 166 steps, cost 1623; tail -3.65 (149); seam 19; grass 25, curb 3; west 1
| A-amp5.5 | 167 steps, cost 1627; tail -3.93 (149); seam 27; grass 35, curb 7; west 1; line peak 58.9 (the endgame's own now exceeds the bottom arc's)
| A-amp6.0 | 166 steps, cost 1630; tail -4.14 (149); seam 31; grass 44, curb 1; west 1; line peak 67.9
Reading of the swerve series on THIS line:
the swerve buys nothing at the post (the
post is passed earlier, on the corridor)
and costs tail and north-edge room from
the first step up. Amp 3.0 - his standing
swerve - is the largest that keeps the
north side (seam) fully clean.

Stage B - the hard-left arc, radius x
place (amp 3.0, height 4.6):
| B-R6@52 | 165 steps, cost 1612; delta 1.2 deg, run 9.7 m; tail -2.87 (148); seam 1; grass 8, curb 0; west 2
| B-R6@46 | no delta solves the target
| B-R10@52 | 165 steps, cost 1612; delta 1.2, run 9.6; tail -2.87 (148); seam 1; grass 8, curb 0; west 2
| B-R10@46 | no delta solves the target
| B-R15@52 | 165 steps, cost 1612; delta 1.2, run 9.5; tail -2.87 (148); seam 1; grass 10, curb 2; west 2
| B-R15@46 | no delta solves the target
| B-R20@52 | 164 steps, cost 1612; delta 1.2, run 9.4; tail -2.87 (148); seam 1; grass 9, curb 2; west 2
| B-R20@46 | no delta solves the target
Radius changes nothing the judges can see
(delta re-solves); the along-50 start
(stage A) keeps seam 0 where along-52
leaves 1 corner.

Stage C - straight height (amp 3.0,
R 10 at along 50):
| C-o5.2 | 163 steps, cost 1614; delta 6.2 deg, run 6.8 m; tail -2.52 (149); seam 6; grass 14, curb 4; west 2
| C-o5.7 | 163 steps, cost 1616; delta 10.6, run 6.1; tail -2.70 (150); seam 28; grass 27, curb 8; west 3
Higher straights steepen the arc but drag
the trailer across the north edge - the
4.6 m height stands.

THE SETTLED BUILD (A-amp3.0): swerve amp
3.0 on the climb (climb line offset
2.0 m), straight at offset 4.79 m (rel
4.6), one hard-left arc R 10 at along 50,
solved turn 1.5 deg, exit run 7.6 m.
166 steps, 161.17 m, cost 1612. Post
tractor +0.98 m, trailer +1.25 m. Seam 0
corners past the 7.0 m line. Jog fence
never crossed. PC approx +5.59 / +5.45.
Follower reaches the target on pavement
(biggest 7.56 m at the STOP turnaround,
final 0.29 m). Left unclean, named:
conflicts 1-3 above (fold 172.4, line peak
54.9, tail -2.28), the START straddle
corner (-0.40), the docked-start
transient, raster grass 6 / curb 1 (the
tail swing's cells, gate mouth).

COMPARISON - the three Run 2 exits:
- tuned east-side loop: 149 steps, cost
  1452, peak 48.2 deg; ends at the gate
  (no post, no 100-ft target on that line).
- F7-6 (the loop + the post endgame):
  180 steps, cost 1741, peak 44.9 deg;
  post +0.14 / +0.04; gate-foot grazes 0
  on the true lines.
- reversed entry exit (this pass):
  166 steps, cost 1612; post +0.98 /
  +1.25 - about 31x F7-6's trailer margin;
  the post problem that cost the loop line
  its whole fix-the-rest pass does not
  exist on the entry corridor. What this
  line pays instead is at STOP (the
  turnaround fold) and at the gate (the
  tail swing) - the two places where
  driving the entry backwards is not the
  same job as driving it forwards.

Lessons carried into this build, per the
standing rule: the v6 template's straight
fence lines are the judges (16:47 ruling);
one arc over drifts and staircases (the
tuned loop's fix); the trailer is judged
first everywhere (its tail, not the
tractor, binds at the gate); raster
contacts named, not counted, true lines
decide (the fix-the-rest pass); a knob
that cannot move the number that matters
is reported as such (the swerve here).
The picture is drawn by the post runs'
shared renderer - its family suptitle line
is the renderer's own; this build's title
line carries its numbers.

End of reversed-entry addendum.

---

## WITHDRAWAL — the reversed-path exit build (Nov 13, 19:44–19:47, his correction)

The build recorded above as `run2-exit-post-reversed-nov13.py` is WITHDRAWN as an exit, on the user's correction, in his words: "there is no reverse to exit. Only reverse to enter... The reverse engineering was about the turns. It was the right and left turns. So remove all reversing with an exit."

- The only reverse-gear move at this yard is the back-up into B7 during ENTRY. The exit is forward the whole way.
- "Reverse-engineer" meant: derive the exit's design from the entry build — the TURNS mirrored (the entry's gate turn is to the right; the exit's is to the left). It never meant driving the entry path backwards, and he said nothing about backing up.
- The three "reversal conflicts" reported for that build (the STOP 172 deg turnaround, the 54.9 deg reversed bottom-arc peak, the tail swing at the gate) were artefacts of splicing a forward pull-out onto a backwards-traversed path. They are NOT findings about the yard and are withdrawn with the build.
- The one measurement that survives, because it is about the corridor's geometry and not the reversed drive: a rig travelling the entry corridor line passes the post with about 1.25 m (trailer) of room.
- The standing forward exit remains the F7-6 post run (run2-exit-post-fixed-nov13.py). The withdrawn build's files are kept on disk, struck by this note, as the record of the error and its correction.

---

## Addendum — the behaviour layer ported onto Run 2 (Nov 13, 20:33, his order: "Add behaviour layers")

His order, with the rider "no learning today" — build and report only, no study material put to him. The Run 1 behaviour layer (behaviour-layer-frobi: the GO/WAIT/HOLD decider, scenarios A–D, run on the old 20 x 12 grid) ported onto the corrected map: the same decider, the same three questions, the same four scenarios and wait rules (his Nov 12 encounter scenarios), driven over Run 2's settled lines — the TUNED ENTRY preset (trial 217, cost 897) for A/B/C and the STANDING EXIT (F7-6, cost 1741, post at (97.75, 67.63), r 0.30) for D. New files only, in frobi-layers/behaviour-layer-run2/: behaviour-layer-run2.py, behaviour-layer-run2.ipynb (built from the .py, code == .py apart from the cell separators), README.md, behaviour-layer-run2.png. No Run 1 or Run 2 file modified.

What the port changed under the tree (the map's doing, not the tree's): Run 1's truck was one cell; Run 2's rig is the full combo (6 x 2.6 m tractor, 16.15 m trailer on the map's follow model), so the three questions are asked about rectangles — way_clear unchanged (PC parks at time t), person/oncoming as distance tests against the rig's body at the next pose, now and next step. Events re-placed on the corrected geometry: PC on the road = a combo on the south leg at (112.6, 49.4), heading -77 deg, until time 5; the person crosses the west leg at (84.5, 35.0) (between entry steps 67-68), on the point at times 65-67 (Run 1's keying — the three times ending as the rig's BODY reaches the point; the nose reaches it ~time 65); the oncoming in D is an entering rig on the entry line, offset 151 so its step 1 lands on our exit step 152 — the gate sync, the only place the two lines share. Hold points beside PC (his rule; the point is the model's, as Run 1's HOLD cell was): entry step 28 (112.6, 49.4), hold pose 4.0 m aside toward PC at (108.6, 49.3); exit step 52 (95.4, 25.5), hold pose (95.3, 29.5). No reversing anywhere: a wait is a stop in place; the back-up stays in the entry build, untouched.

### Results (builder-run, exit 0; notebook output == .py output)

- A (entry, all clear): PASS. 91 drive steps, 0 waits, total time 91, cost 897. Driven judge clean: route/turn/fold PASS, peak 29.2 deg, grass 0, hard 0, outside 0, curb 0, jog worst tractor -5.20 m / trailer -2.88 m, fence-raster 0, artefact 0. (Run 1: PASS, 0 waits.)
- B (entry, PC on the road): PASS — verdict AND count unchanged. 5 waits at the gate START (92.5, 65.7), t=0-4 (PC parks at time 5 in both runs); 91 drive steps, total time 96, cost 897; checker confirms no advance while PC was on the road and no contact in either PC position; driven judge as A.
- C (entry, person at the apron): PASS, waits 2 -> 5 (Finding 2). 5 waits at (88.0, 35.0), t=64-68; 91 drive steps, total time 96, cost 897; the person never closer than 0.58 m; driven judge as A.
- D (exit, one in one out): FAIL — verdict changed (Finding 1). The tree drove to step 164, waited on the driveway at (82.2, 71.5), t=164-172 (9 waits), resumed and reached the target (180 drive steps, total time 189, cost 1741) — but the behaviour checker fails the run at t=165: the ENTERING rig's trailer touches OUR trailer (ours centre (91.63, 70.08) heading 171.9 deg; theirs centre (96.68, 65.03) heading -22.1 deg, its tractor at its step 14, (105.33, 61.12), already turned -37 deg down the big arc — the tail swing). Separation before contact: 0.63 m (t=162), 0.37 (163), 0.14 (164), contact 165. On the no-wait timelines the trailers overlap t=165-169 anyway: at this sync the gate cannot be driven by both at once. The driven result itself passes the whole checker set (route/turn/fold, peak 44.9 deg, post tractor +0.14 / trailer +0.04 unchanged by the waits, 0 corners past the 7.0 m edge, jog -0.72/-0.65; grass 4 + curb 4 are F7-6's named raster-seam contacts inside the true line, fence-raster 6 named, docked-start artefact 21 named). HOLD did not fire — the block appeared at step 164; the hold point is step 52 (Finding 3).
- Fakes, all FAIL as designed: doctored total (reported 907, measured 897); straight-through on C's bare line (t=65, the person inside the rig); jumping timeline (step 0 to step 2).
- Branch check (synthetic, not a yard scenario): an oncoming rig stopped on the entry line two steps past the hold point, trailer straight, appearing as our rig reaches the hold point — HOLD fired at t=28 to (108.6, 49.3), 4 waits at the hold (t=29-32), RETURN at t=33, finished: 93 drive steps, cost 977 (897 + 80 for the 8 m out-and-back), closest approach 1.21 m, behaviour check PASS. The ported branch works on this geometry; D's geometry never puts a block in front of it.

### Findings

1. D's verdict changed PASS -> FAIL on geometry Run 1 could not represent: cells cannot swing. Both rigs now carry 16.15 m trailers; the entering trailer's tail swings north across the driveway's east end while its tractor is already down the arc, and our exiting trailer passes exactly there. The tree waited correctly — but in the swing zone, and the swing arrived anyway: waiting in place is not the same as being clear. Run 1's README named this gap in advance ("the tree would wait on the road — and that is a gap, not a feature"); on the corrected yard it bites. His beside-PC rule is the driver's fix — see 3.
2. C's waits 2 -> 5, verdict unchanged: same questions, same rule; the truck changed. A point only clears a point; the real rig stops with its nose clear (person never closer than 0.58 m) and waits until the person clears its whole 6 x 2.6 m body space walking south — three more time units. The wait also sits one step further east, at (88.0, 35.0). The count is the rig's length measured in time, not added caution.
3. The beside-PC hold is ported and proven (branch check), but D cannot use it: the branch fires only when the block appears while the rig is AT the hold point (exit step 52); the gate block appears at step 164. Using the hold as his rule does means deciding at step 52 about a rig reaching the gate ~100 steps later; the tree sees one step. Stated as the layer's limit, not patched over — and the encounter was NOT retimed to make the branch fire.
4. Porting catch in a borrowed helper: the post run's point-to-rectangle helper (P._rect_dist) tests inside-ness against a diagonal kite across the rectangle, not the rectangle — in this port's first run it scored a person at a rig's centre as +1.3 m clear and the straight-through fake PASSED. Replaced in this layer with its own boundary-true point_rect_dist; all fakes then failed as designed. The post scan is unaffected (its test point is always outside the rectangles, where the helper is exact); D's post numbers (+0.14/+0.04) come from that scan, unchanged.

### Lessons carried into this build (predecessor lesson -> the choice it decided)

- Judge to the TRUE lines, raster contacts named not counted (the fence/template rulings, 16:47 onward) -> every driven result is judged by the tuned exit's corner scan against the straight fence lines; D's 6 fence-raster contacts, 8 raster-seam contacts and 21 docked-start artefact contacts are counted and named, and the seam scan (0 past the 7.0 m true edge) is reported beside them.
- Grass/curb/post hard; the post never moves (the post runs) -> the post stays a hard disc in D's driven judge; its margins are reported as measured (+0.14/+0.04), and no event was placed to "help" them.
- The trailer is usually the binding corner (the bend tuning, the post runs) -> the decider's questions and the checker test the WHOLE rig (tractor + trailer rectangles), which is exactly what surfaces Finding 1: the contact is trailer-to-trailer.
- Wide arcs over kinks; the settled lines are the lines (Run 2's builds stand) -> the layer drives the tuned preset and F7-6 exactly as settled — no re-smoothing, no re-knobbing; the behaviour is added on top, nothing underneath moved.
- Report peaks as measured against the 50 deg line -> driven peaks reported as measured (entry 29.2 deg, exit 44.9 deg), no rounding toward a verdict.
- His exact verbs / never force a match (the slide lesson; the port brief) -> verdicts and counts are reported as they came out: B unchanged, C's count moved with its reason, D's verdict flipped with its reason. No event was moved and no timing retuned to reproduce Run 1's pattern.
- Check your own work before sending (his Nov 9 rule) -> the first run's two false results (the straight-through fake passing, the branch check stalling) were caught by the port's own fakes/branch check, fixed at the cause (the helper; the synthetic's timing and its parked-at-STOP tail blocking our own arrival), and re-run; the final .py exits 0 and the notebook's output matches it exactly.

End of behaviour-layer addendum.

---

## Addendum — the Scenario D stop fix (Nov 13, 21:17, his order: "Bake into code the stop location... We record this scenario fail but fix it")

His orders, verbatim sense: "Bake into code the stop location so this is avoided but keep the data as it can happen. So we find a solve not let it go. We deal with it and retest until fixed." and "We record this scenario fail but fix it." The recorded D fail in the behaviour-layer addendum above stands exactly as written — nothing in behaviour-layer-run2/ was modified (its picture step was even stubbed during this build's loads so its files stayed byte-for-byte; the .pycache by-product of the load was removed). The fix is a NEW sibling directory, frobi-layers/behaviour-layer-run2-stopfix/: behaviour-layer-run2-stopfix.py, behaviour-layer-run2-stopfix.ipynb (built from the .py, code == .py apart from the cell separators), README.md, behaviour-layer-run2-stopfix.png. The build loads the port for its lines, decider questions, checker and judges — one source of truth; the decider change touches only the encounter branch.

### The fix (baked into the code as named constants + a branch)

- STOP LOCATION: STOP_I = 65, STOP_POSE = exit line step 65 at (108.4, 25.5), heading east (0 deg), on the F7-6 bottom leg beside PC. The stopped rig lies parallel to PC: trailer centre (98.8, 25.5) under PC's span, tractor just past PC's east end. This is his Nov 12 rule — the exiting truck goes parallel to PC, stops beside PC, waits for the entering truck — given an exact, measured point.
- DECISION AT EXIT START: if an entering rig is inbound (present in the world at t=0 as a scheduled entry — yard-level awareness, the way a driver sees one coming), our rig drives to the baked stop and waits there. The port's three questions still guard every step. This replaces the port's geometry problem (Finding 3 of the port): the hold branch could only fire at step 52 and the block appeared at step 164; the decision now happens where a driver makes it.
- CLEAR CONDITION: entering_clear — the entering rig has reached STOP, its last entry pose (step 91): tractor at (67.0, 45.0), whole trailer strung out south of the corridor along its own line; nothing of it in the corridor or the gate swing. Only then does our rig proceed, on the unchanged F7-6 line.

### How the stop point was chosen (measurement)

All 47 candidates on the bottom leg (the straight run at y = 25.5, heading east) were measured: the closest the STOPPED combo (both rectangles) comes to the entering combo across its entire run (all 92 poses, gate to STOP), plus distance to PC drawn as the full combo. West stretch: 2.50 m, bound by the entering rig's last steps into STOP (entry steps 88-89, its trailer swinging in). The beside-PC stretch (trailer centre under PC's span along the face — 21 of 47) peaks at 6.48 m over steps 65-73, bound at entry step 46 (the entering tractor, just turned onto the west leg at (105.9, 35.4), passing north of our stopped trailer's east end: our trailer vs their tractor). Chosen: step 65, the first of the plateau — 6.48 m stopped separation, 20.94 m from PC itself. Recorded honestly: the leg's far end (step 78) measures 6.50 m, 2 cm better, but it is past PC at the turn — outside his beside-PC rule, and 2 cm does not buy breaking the rule. The port's old hold point (step 52) measures 2.55 m in the same scan — it was placed by a nearest-point rule, never measured against the entering run; the fallback hold-at-the-bay was therefore NOT needed: a beside-PC point on the line is clear across the whole entering run, by 6.48 m.

### Trial record (retest until fixed)

- Trial 0 — the recorded fail (the port): wait-where-you-stand at (82.2, 71.5); contact at t=165. FAIL (kept).
- Trial 1 — stop at step 65 (108.4, 25.5), clear = entering rig at STOP. Original sync (offset 151): PASS — GO t=0-64, WAIT t=65-241 at the stop (177 waits), GO t=242-356; 180 drive steps, total time 357, cost 1741; closest approach 6.48 m. Sweep: ALL PASS. FIXED on trial 1 — the measurement did the choosing (47 candidates scanned before any driving trial); the code's trial loop tries the ranked beside-PC candidates in order and would have logged a failure and moved on if any sync had failed.

### Retest results

- Original sync (offset 151, the sync that failed): behaviour check PASS. Driven judge identical to the settled line's record: route/turn/fold PASS, peak 44.9 deg, grass 4 + curb 4 = F7-6's named raster-seam contacts inside the true line (0 corners past the 7.0 m road edge), jog worst tractor -0.72 m / trailer -0.65 m, fence-raster 6 named, docked-start artefact 21 named. The stopped pose adds no contacts (hard 0, outside 0 across the driven result). Post passage measured on the fixed run, not assumed: tractor +0.14 m, trailer +0.04 m — identical to the port's record; the waits happen ~60 steps before the gate and the post-passage line is unchanged.
- Sync sweep (25 syncs): offsets -90 (entering rig already in at STOP before our rig moves), 0, and every 10 from 41 to 261. ALL PASS — no contact at any step in any sync. Worst sync: offset -90, closest 2.12 m at t=29 — the entering rig parked at STOP, its trailer strung south of it, while our rig drives the bottom leg at (72.3, 25.2); a property of the two lines whenever the entering rig is fully in before we start, and it is 2.12 m of air. On the original sync the run's closest approach is the stopped separation itself, 6.48 m.
- The cost of the fix, stated plainly: total time 357 on the original sync vs the failed run's 189. The 189 ended in a contact; waiting properly is slower. At offset -90 the fixed run has 0 waits.
- Regression (port's own runner, untouched): A PASS, 0 waits, cost 897. B PASS, 5 waits at the gate, cost 897. C PASS, 5 waits, person closest 0.58 m, cost 897. Verdicts and counts identical to the port, line for line.
- Fakes, all FAIL as designed: doctored total (reported 907, measured 897); straight-through on C's bare line (t=65, the person inside the rig); jumping timeline (step 0 to step 2); and the recorded D failure itself — the port's old timeline replayed through this build's checker FAILS at time 165 ("the rig touches the oncoming rig"). The fail stays live data: recorded, still caught, not erased by its own fix.

### Verification (his check-your-own-work rule)

.py runs exit 0; a fresh re-run reproduces the verified output exactly (diff-clean) — and, as first built, the run caught one wrong choice of mine: the raw argmax over the whole leg picked step 78 (6.50 m), past PC at the turn; the beside-PC constraint from his rule was then applied in the open (the scan table and the 2 cm are printed in the run and written above), and the baked point is step 65. Notebook built from the .py: extracted code == .py apart from the separators, and the extracted code run from this folder reproduces the .py output exactly. Every number in the README and this addendum was read off the run output (candidate table, trial line, fixed-D record, regression block, fakes, summary). The picture was opened and checked against the map: corrected yard, both lines, fence as straight lines, PC parked drawn as the full combo, the stopped rig's two rectangles on the bottom leg parallel under PC with its label, the post and the 100-ft target, STOP and B7 marked, and a truck rectangle with a direction arrow at the exit's start (63.5, 1.5) pointing north out of the bay.

### Lessons carried into this build (predecessor lesson -> the choice it decided)

- His exact verbs govern (the slide lesson; the template clause) -> the stop had to be BESIDE PC because his rule says beside PC; when the raw measurement preferred a point past PC by 2 cm, the rule won and the 2 cm was recorded, not taken.
- Measure, then tune; report peaks and numbers as measured (the bend tuning; the post runs) -> the stop point was chosen by a printed 47-candidate scan against the entering rig's entire run, and the post margins on the fixed run were re-measured (+0.14/+0.04) rather than carried over as an assumption.
- The trailer is usually the binding corner ( the bend tuning; Finding 1 itself) -> the scan measures both rectangles of both rigs at every entering pose; the chosen point's binding pair is our trailer vs their tractor, and the west stretch's is their trailer swinging into STOP.
- Never force a match / never retime an encounter to make a branch fire (the port's Finding 3 discipline) -> the original failing sync was retested FIRST, unchanged, and the sweep was widened around it (already-in to +110 steps) instead of tuned to it; the old timeline is kept as a fake that must still FAIL.
- The settled lines are the lines (Run 2's builds stand) -> the fix adds a decision and a stop point on top of F7-6 and the tuned preset; neither line moved a centimetre, and the driven judge's numbers on the fixed run are the settled line's own numbers.
- Check your own work before sending (his Nov 9 rule) -> the first full run's step-78 bake was caught against his rule before delivery, corrected in the open, and re-run; final .py exit 0, notebook output identical, picture opened and checked.

End of stop-fix addendum.

---

## Addendum — the cooperative encounter + the jog (Nov 13, 21:26, his order: "hard no and wait rule... solve 100%")

His words, the governing ground truth: "Exit path can go wider too. I see a slight jog on exit — this a flaw too. The cheapest path is not safest, so we add a penalty to hit an obstacle or a hard not hit rule. I go with hard no and wait rule. Experienced drivers would not allow this to happen. They would communicate with honks or speak to each other. The entry combo would wait at gate and not enter, and the exit drive would go wider knowing a truck was at the gate. This is not an edge case but a regular issue to show and solve 100%."

The build is a NEW sibling directory, frobi-layers/behaviour-layer-run2-coop/: behaviour-layer-run2-coop.py, behaviour-layer-run2-coop.ipynb (built from the .py, code == .py apart from the cell separators), README.md, behaviour-layer-run2-coop.png. Nothing in behaviour-layer-run2/ or behaviour-layer-run2-stopfix/ and no Run 1 or Run 2 file was modified (the port and the post run are loaded with their picture steps stubbed, so their files stay byte-for-byte). F7-6 remains the standard exit line; the wide line below is the ENCOUNTER line. The port's recorded D fail and the stop fix's beside-PC stop both stand exactly as recorded — this is a second, cooperative solution to the same regular problem, not a replacement of either.

### Part 1 — the jog, named (a recorded flaw in the standing line)

Heading trace of F7-6, scanned with a reversal detector (opposite-sign heading-change runs, onsets within 12 steps, smaller total >= 3 deg): 5 reversal pairs. THE jog — the one visible at picture scale: steps 114-121 on the NW leg. The leg runs at 135 deg except steps 114-121 (135 -> 127.5 -> 112.5 -> 97.5 -> 90 -> 97.5 -> 112.5 -> 127.5 -> 135): RIGHT 45.0 deg to due north at step 117 (120.50, 55.03), then LEFT 45.0 deg back to 135 at step 121 (118.76, 58.24). Sideways deviation from the direct NW chord over steps 107-131: 1.05 m, worst at step 120 (119.5, 57.5). Cause: the base-spine vertices (120.5, 53.5) -> (120.5, 56.5) — the cell staircase stepped NW, then due NORTH for 3.0 m, then NW again, around the (120, 56) waypoint; the two corners turn opposite ways, so merge_spine (same-sign pairs only) leaves the S in and the R8 fillet rounds it. A dogleg that serves no turn. Ranked lesser artefacts: the pull-out (steps 10-19, heading 90 -> 45 -> 90 — the real 3 m east shift at staircase vertex (66.5, 15.5) taken as an S, not one diagonal), and inside the gate turn (steps 132-140, overshoot to 169.6 deg at step 133, correction -15.1 deg to 154.5 before settling — the swerve/early/pass spine points and the fillet). The flaw is recorded, not edited away: F7-6 keeps it.

### Part 2 — the wide exit line (the encounter line)

Construction: a continuous waypoint spine — no cells, no staircase — (63.5, 1.5) -> (63.5, 13.0) -> (70.0, 27.0) -> (129.5, 27.0) -> (129.5, 45.0) -> (120.5, 56.5), one fillet radius R 12 throughout, with F7-6's recorded endgame tail appended unchanged (pass_off 5.78, target_off 4.4, settles ((14.0, 4.6),), swerve amp 3.0, early_along 84.0, pass_shift +2.0, swerve_frac 0.5). Baked constants in the code: WIDE_YB = 27.0, WIDE_XE = 129.5, WIDE_R = 12.0.

Trial log. Grid, 27 builds (bottom-leg height yb 27.0/28.5/30.0 x east leg xe 129.5/131.0/132.5 x radius 8/10/12): every row 0 heading wiggles. xe = 129.5: all 9 pass the true-line bar, patch penetration 0.00. xe = 131.0: patch pen 0.00-0.37, true-bar mixed (False wherever pen > 0). xe = 132.5: patch pen 0.90-1.55, true-bar False throughout. Post margins across the grid: tractor +0.14 (R8) / +0.17 (R10) / +0.19 (R12), trailer +0.04. Reading: at 132.5 every line cuts into the car-park patch; at 131.0 most graze it and the few that clear it win nothing — clearance binds at the bottom leg and the mirror, not the east leg. The east leg stays at F7-6's x; the width comes from the bottom leg and the radius.

Finalist clearances (both rig rectangles, corner to obstacle; building over steps >= 40 only — before that the rig is in the bay): F7-6 — PC 13.44 m (step 137), island 5.58 (173), docked trailers 2.23 (49), building 11.20 (92). Flat 27.0 R12 — PC 13.31 (130), island 5.58 (165), docked 3.46 (78), building 14.24 (90). Flat 28.5 R12 — docked 4.66 (24), building > 15 m (none within the 15 m window). Flat 30.0 R12 — docked 5.11 (18), building > 15 m. Rise 28.5 R12 — docked 2.34 (47), 1 wiggle. Rise 30.0 R12 — docked 1.70 (47), 1 wiggle. Rise 30.0 R10 — docked 1.60 (48), 1 wiggle. Reading: the rises LOSE docked-trailer clearance (the trailer dips across the rise, steps 47-48) and each carries a wiggle; the flat legs gain clearance with height — and Part 3's mirror caps the height (below).

Wide vs F7-6, as run: steps 173 / 180; length 170.75 m / 174.12 m; cost 1707 / 1741; peak articulation 24.4 deg / 44.9 deg (the 50 deg line is a line to judge, not a wall); post tractor +0.19 / +0.14 m, trailer +0.04 / +0.04 m; corners past the true 7.0 m road edge 0 / 0; raster-seam contacts inside the true line grass 3 / 4, curb 5 / 4 (same named class); heading-reversal pairs 0 / 5 — the jog is gone, the pull-out shift is one diagonal, the gate turn one settling turn. Clearance gains, as measured: docked trailers 2.23 -> 3.46 m; building 11.20 -> 14.24 m. PC 13.44 -> 13.31 m and island 5.58 -> 5.58 m are unchanged in practice — both bind on the shared top/endgame geometry and were already metres of air; no improvement is claimed there.

### Part 3 — the cooperative encounter

Mechanism, grounded in his ground truth: both decisions are taken at the start with yard-level awareness — the model's form of the honks / a word between drivers. The entering rig holds at the gate; ours takes the wide line knowing a truck is at the gate. Entering timeline under the cooperative rules, offset = the entering rig's step-0 arrival time at the gate (the stop fix's convention): if 0 <= offset < our finish, it is [GATE_HOLD] x (finish - offset) + ENTRY — it holds from arrival until our rig reaches the target, then enters; if offset < 0 it is already inside (plain ENTRY poses); if offset >= our finish it arrives after we are out (plain ENTRY poses).

THE GATE HOLD, measured. Hold pose = an entry-line pose for the tractor; the trailer is placed a lag of 9.575 m behind the tractor ALONG THE DRIVEWAY, fence-parallel (fence heading -12.1 deg) — a rig waiting at the gate still has its trailer out on the driveway, the gate straddle the post run named. Candidates (combined rectangle corner offsets from the fence line; the corridor runs 0 to 8.2 m, the median/post centreline at 4.29 m, the entry lane the south half): entry step 0 — offsets -0.40..3.02 m, post +2.10 m, separation from a passing combo 0.77 m (standard line) / 0.78 m (wide); step 1 — -0.23..3.19, +1.19, 0.60 / 0.61; step 2 — +0.11..2.95, +1.05, 0.55 / 0.56; step 3 — +0.26..2.80, +1.19, 0.55 / 0.56. BAKED: entry step 0 — tractor (92.5, 65.7) heading -3.0 deg; trailer centre (83.1, 67.7) on the driveway, fence-parallel. Per rectangle, from the run: tractor corners -0.40..3.02 m; trailer corners +0.04..2.58 m — the trailer fully in the entry lane; the one -0.40 m corner is the tractor at the gate mouth itself, where the fence has ended, the same straddle the settled entry carries at its own first pose.

Original failing sync (offset 151), cooperative rules: PASS. Ours: the wide line driven as drawn, 0 waits, 173 drive steps, total time 173, driven cost 1707; behaviour check PASS; closest to the entering rig 0.78 m; driven judge route/turn/fold True, peak 24.4 deg, grass 3, hard 0, outside 0, curb 5, jog worst tractor -0.76 m / trailer -0.66 m, fence-raster contacts 5 named, docked-start artefact contacts 18 named, post +0.19 / +0.04, corners past the 7.0 m edge 0. Their side: holds at the gate t=151 to our finish t=173 (22 waits), then drives ENTRY to STOP; its own timeline checked — PASS, 91 drive steps, 22 waits, total cost 897; closest to our rig standing at the target 0.87 m; their driven judge clean (peak 29.2 deg, all contacts 0).

THE SWEEP — 25 syncs, cooperative rules: 25 of 25 PASS. Offsets -90: closest 1.21 m; offsets 0, 41, 51, 61, 71, 81, 91, 101, 111, 121, 131, 141, 151: 0.78 m; offsets 161, 171: 0.87 m; offsets 181, 191, 201, 211, 221, 231, 241, 251, 261: PASS, no encounter (the entering rig arrives after our exit has finished). Worst sync: offset 0, closest 0.78 m — the entering rig at the gate from the very start, our combo passing it on the driveway: the two-lane pass itself, with air at every step. Our rig waits 0 times in every sync.

THE MIRROR COURTESY (offset -90): the entering rig is already in at STOP before we move; PASS, closest 1.21 m — our bottom leg passes south of its parked trailer's tail (tractor (67, 45) heading 92.8 deg, trailer centre (71.25, 36.83) heading 122.1 deg, tail reaching to about (75.5, 30)).

HEIGHT CHECK — the mirror sync against the higher legs: flat 28.5 R12 FAIL, contact at t=29; flat 30.0 R12 FAIL, contact at t=29. Cause: the parked trailer's tail at (75.5, 30); a higher bottom leg drives into that ground. The baked 27.0 leg passes it at 1.21 m. This is why the wide line is the LOWEST of the flat finalists despite the higher legs' better docked-trailer numbers.

THE BESIDE-PC STOP: NOT USED anywhere in this version. Under the wait rule the remaining conflict windows are the gate pass and the already-inside rig; position — the gate hold + the wide line — settles both. Had any sync made contact, the stop was the next layer to add for that case; none did. The stop fix stands untouched as the recorded answer for the unannounced case.

ABLATIONS (offset 151): (c) gate hold + STANDARD line — PASS, closest 0.77 m, 180 drive steps, cost 1741: the wait alone solves the failing sync. (d) wide line + NO hold (the port's tree) — FAIL, contact at t=165; the tree waits 5 times and it is not enough: width alone does not solve it. Reading, stated exactly: the WAIT is what solves the encounter; the width is the margin. Together — hold + wide — 25 of 25, with the widest air the yard offers.

### Regression + fakes

Regression through the port's own runner, identical to the port: A PASS, 0 waits, cost 897. B PASS, 5 waits at the gate, cost 897. C PASS, 5 waits, person closest 0.58 m, cost 897. Fakes, all FAIL as designed: doctored total on the cooperative D (reported 1717, measured 1707); the port's recorded wait-where-you-stand D timeline replayed — FAIL at t=165; a fresh non-cooperative D (entering rig does not hold, ours on the standard line under the port's tree) — FAIL at t=165, proving the cooperative rules are what solve it.

### Verification (his check-your-own-work rule)

.py exit 0; a fresh re-run reproduces the output exactly (diff-clean across three runs, including after a picture-label fix that changed no number). Notebook built from the .py: extracted code == .py apart from the # --- CELL --- separators, and the extracted code run from this folder reproduces the .py output exactly. Two defects in the first full run were caught and fixed before delivery, in the open: the final summary printed the jog's sideways deviation as -0.44 m (a variable reused by the island polygon) — the measured value is 1.05 m, printed in Part 1 and now in the summary; and the building clearance printed a raw sentinel (1000000000.00) for finalists with no building cell inside the 15 m window — now printed honestly as ">15 m". A third wording fix: the grid reading first claimed every east leg past 129.5 enters the car-park patch; the table shows three 131.0 rows with penetration 0.00, and the reading now says what the table says. The picture was opened and checked against the map: corrected yard, entry line, the standard exit faint WITH the jog visible inside its marked circle on the NW leg at (120.5, 55), the wide exit bold and smooth through the same ground, the gate-hold rig's two rectangles waiting at the gate, the post and the 100-ft target labelled, PC parked, STOP and B7 marked, a truck rectangle with a direction arrow at the exit's start pointing north out of the bay, fence as straight lines. Every number in the README and this addendum was read off the run output.

### Lessons carried into this build (predecessor lesson -> the choice it decided)

- True lines judge, raster contacts are named not violations (the fence/template rulings) -> the wide line is accepted on the full_judge true-line bar with its seam contacts counted and named (grass 3, curb 5), never traded against a hard line.
- Wide arcs beat kinks; one arc over drifts and staircases (the bend tuning) -> the wide line is a continuous waypoint spine with one R12 fillet, no cells and no staircase; the staircase artefact it replaces is named in Part 1 with its cause, and the same reversal detector proves the new trace clean (0 pairs).
- The trailer binds (the bend tuning; the port's Finding 1) -> every clearance in Part 2 and every separation in Part 3 is measured rectangle-to-rectangle for BOTH units of BOTH rigs; the mirror height cap exists because a parked trailer's TAIL, not its tractor, reaches (75.5, 30).
- The settled lines are the lines (Run 2's builds stand) -> F7-6's endgame tail is reused as recorded, F7-6 itself is untouched and remains the standard line, and the jog is reported on it rather than smoothed over.
- Report peaks as measured (the 50 deg line is a line to judge, not a wall) -> the wide line's 24.4 deg is reported against F7-6's 44.9 deg as a measurement, not as a pass bought by rounding.
- His exact verbs govern; the guide states the rule (Nov 12) -> the principle is his, verbatim, at the head of the README: hard no-hit, wait rule, communication as awareness at decision time; where his rule and a prettier number disagreed (the higher legs), his encounter decided — the mirror is his courtesy case, and it capped the height.

End of cooperative-encounter addendum.


## Addendum — the decision tree (Nov 13, 21:47, his ground truth: "This is a decision tree moment...")

New sibling build: `behaviour-layer-run2-tree/` (.py + .ipynb + README.md + .png). Nothing in the port, the stop fix, the cooperative build, or any Run 1 / Run 2 file was modified. The build takes the cooperative build's world as it stands (wide exit line, baked gate hold, tuned entry) and bakes HIS encounter decision tree into it, verbatim at the head of its README: entry waits for the exit vehicle to go passed gate; if the entry comes in anyway, the exit driver honks with the city horn; if the entry does not stop, the highway horn, our stop, and the walk-over to calmly communicate; the foundation is that it is in both drivers' best interest to avoid a collision.

THE RELEASE — CHANGED TO HIS WORDS: the cooperative build released the waiting enterer at target-reach (our step 173). His words say "passed gate". This build defines the gate pass as ALL of the combo past the gate: every corner west of the gate foot's line along the road (gate foot 72.66 m in the fence frame). Centres alone are past from step 152; the whole combo from step 161 — G_PASS = 161, the release used. Re-measured (variant A): the enterer's waits fall by exactly the 12 steps (offset 151: 22 -> 10); the price is the overlap window while we finish the endgame — worst separation 0.78 -> 0.67 m (t=163, our step 163 vs their step 2, diverging). A pass at all 25 timings.

THE TREE AS IMPLEMENTED: constants, all stated in the code: the SIGHT trigger / CITY HORN fires the moment the enterer starts in off the gate — its step 1 (tractor (93.6, 65.6), trailer on the driveway (84.2, 67.6)) — while our exit is in progress; the HIGHWAY HORN 2 steps after the city horn; the enterer brakes to a stop 3 steps past it, at its step 6 (tractor (98.2, 64.7)); the WALK-OVER is a 30-time-unit stop for both rigs. Our last safe point is SEARCHED, descending from the target, accepting only a stop statically clear of the enterer's FULL path (the worst-case test) and contact-free through the whole modelled ladder. The entering rig's poses join the cooperative build's two trailer models at entry step 10 (0.45 m centre difference at the switch — the named seam, inherited).

RESULTS — 75 of 75 PASS (25 timings × 3 behaviours; every run also joint-checked at every time step, trace-discipline-checked, and our timeline port-checked):

- Variant A (COURTEOUS, gate-pass release): 25/25. Worst 0.67 m (offsets 0–161 at t=163, the release overlap; offsets 171+ the same 0.67 against our parked target; offset −90: 1.21 m @t=43). Our rig waits 0 times everywhere. Their entry at 151 port-checked on its own line: PASS, 91 steps, 10 waits, cost 897.
- Variant B (CITY HORN): 25/25. Worst 0.61 m @t=156 (offsets 0–151) — the pass of their stopped step-1 pose against our step 156. At 151: horn t=152, their waits 9, total 251; their run port-checked PASS (91 steps, 9 waits, 897). Their stopped pose clears the post (tractor +1.19, trailer +5.31). At offsets 161/171 the horn fires at t=162/172 and they resume almost at once; the binding pass is the parked target, 0.67 m.
- Variant C (HIGHWAY HORN + STOP + WALK-OVER): 25/25. THE SEARCH FOUND THE TARGET (step 173) AS OUR LAST SAFE POINT AT EVERY ENCOUNTER TIMING — the first candidate tried, accepted everywhere: statically 0.67 m clear of the enterer's full path, contact-free through the whole ladder. Total time 300 at every ladder offset. At 151: city horn t=152, highway horn t=154, their stop (step 6) t=157, both stopped from t=173, talk 30, back-out 6 steps done t=209, they proceed in, home t=300; their stopped steps 46, ours 0; the encounter's closest is 0.61 m @t=156 (before either horn). Offset 171: city horn t=172, we clear out at t=173 — the highway horn is never needed. Static picture behind the search: wide poses 132–167 each touch SOME entering pose (the dead window); the thin clear margins at its edges are 0.29 m (step 131) and 0.07 m (step 168).

THE WALK-OVER BACK-OUT — MEASURED SAFE: the entering rig backs out along its own entry line (steps 6 -> 0, one step per time, poses replayed from its own driven run — an enterer correcting itself; the exiting rig's timeline is forward-only at every timing, verified). The joint checker covers the back-out: no contact anywhere (encounter closest 0.61 m). Every back-out pose clears the post (worst tractor +1.05 at hold step 2, trailer +1.36 at hold step 6). Their final entry, driven-judged clean and port-checked against our rig parked at the target: PASS, 91 steps, 0 waits, cost 897. The branch passes THROUGH both-stopped (t=173) before the back-out begins — the terminal proof stands underneath the resolution. The beside-PC stop was NOT needed anywhere in any variant; the tree's own stops (gate hold, horn stops, the target) cover every timing. Stated plainly per the build's instructions.

ROBUSTNESS — THE NEVER-STOP WORLD (not a branch; the boundary, measured): if both rigs simply drove on, they meet at offsets 111, 121, 131, 141, 151 (at 151: 1.07 @161, 0.62 @162, 0.29 @163, 0.00 @164–165, 0.69 @166 — the same trailer-swing window as the port's t=165, a closing window not a wall); at the other 10 encounter timings even driving on never meets. A synchronized-safe stop against a never-stopping enterer exists at offsets 111/121 (step 131, static margin 0.29 — thin, named thin) and at the escape timings (the target). At offsets 131/141/151 NO feasible synchronized stop exists: at highway-horn time our index (134/144/154) is already inside the dead window and the escape drive itself is caught. The ladder's guarantee at those timings rests on rung 3's model — the enterer stops for the highway horn — and the record says so, unhidden.

HEADLINE JUDGES (offset 151): our driven wide line identical in A/B/C — route/turn/fold True, peak 24.4 deg, grass 3 / curb 5 raster-seam contacts (named, inside the true line), jog −0.76 / −0.66 m, fence-raster 5, docked artefact 18, post +0.19 / +0.04 by the post run's scanner (see the finding below), corners past the 7.0 m line 0. Their entry in A and B and their final entry in C: all clean, peak 29.2 deg, jog −5.20 / −2.88 m.

A FINDING — THE POST, BOUNDARY-TRUE (this build is the first to post-judge the entry, and it re-measured the exit with the port's boundary-true helper, spot-checked against ray casting — they agree at every binding pose): the ENTERING trailer's sweep covers the post point on the turn-in, steps 19–21 — at step 20 the point sits 0.64 m inside the trailer rectangle (disc-cleared −0.94 m; its tractor clears +1.05 at step 2). OUR exit's trailer clears the post POINT by 0.20 m — the 0.30 m disc overlaps the swept rectangle by 0.10 (wide step 145; tractor: disc overlap 0.02 at step 143). The post run's own scanner recorded +0.19 / +0.04 for the exit: it tests a diagonal kite, not the rectangle, and overstates near an edge. The boundary-true numbers are these. Neither fact moves the tree (the tree's stopped poses all clear the post: gate hold +2.10 / +6.35, city stop +1.19 / +5.31, highway stop +1.19 / +1.36). The lines are inherited; reported, not retuned. It sits with his ground truth that the post carries clip scrapes from trailers.

REGRESSION + FAKES: A PASS 0 waits, B PASS 5 waits at the gate, C PASS 5 waits, person 0.58 m — identical to the port's record, through the port's own runner. Fakes all FAIL as designed: a doctored total on variant A at 151 (reported 1717 vs measured 1707); the port's recorded wait-where-you-stand D replayed (FAIL t=165); a fresh NO-TREE D — no gate wait, no horns (FAIL t=165).

TRIAL RECORD: design prototyped in three throwaway probes (gate-pass step, per-variant sweeps, the dead-window/static diagnosis and the ladder search) before the build was written. In the build itself: 75 sweep encounters evaluated (each joint-checked, trace-checked, port-checked), the variant-C stop search evaluated 15 candidate builds — the first candidate (the target) accepted at every encounter timing — and the robustness search ran 15 both-drive-on profiles plus 36 candidate-stop simulations across the five meeting offsets (7 + 7 + 10 + 6 + 6). Two measurement defects were caught during verification and fixed in the open: the first full run's post clearances for the entering rig came from a helper whose one disagreeing spot-check (+0.34 by a winding-assuming test) turned out to be the TEST's error, not the helper's — settled by winding-free ray casting before anything was printed in the README; and three print wordings called the −0.94 m post value a "miss" — corrected to name the turn-in sweep. A picture pass moved four labels apart in the gate cluster; no number changed.

### Verification (his check-your-own-work rule)

.py exit 0; fresh re-runs reproduce the output exactly (the text output is byte-identical across the pre-fix, post-fix and label-fix runs except for the intended new lines). Notebook built from the .py (13 cells): extracted code == .py apart from the # --- CELL --- separators, and the extracted code run from this folder reproduces the .py output exactly. Every line of the .py is <= 64 chars. The picture was opened and checked against the map: corrected yard, wide line bold over the standard line faint, entry line, gate-hold rectangles at the gate, the city-horn and highway-horn stop rectangles in the gate ground, our stopped combo at the target 100 ft out, the post labelled, PC parked, STOP and B7 marked, truck rectangle with a direction arrow at the exit's start. Every number in the README and this addendum was read off the run output or off the verification probes named above.

### Lessons carried into this build (predecessor lesson -> the choice it decided)

- His words govern over the implementation (the guide rule; the template clause) -> where the cooperative build's release (target-reach) and his words ("passed gate") differed, his words were implemented and the difference re-measured and reported, not smoothed over.
- Waiting in place is not being clear (the port's D fail) -> the ladder's stop is searched against the enterer's FULL path, not its current pose; the same test is what certifies the target and what condemns the dead window (steps 132–167).
- Verify the helper before the number (the port's kite catch) -> the post numbers were cross-checked with a second, elementary method (ray casting) after the first spot-check disagreed; the disagreement was traced to the check, and the finding is reported with the helper named.
- Report, don't redesign (the fallback fork) -> the post findings on the inherited lines are reported with numbers; no line was retuned inside a behaviour build.
- The tree's stops first (his build instruction) -> the beside-PC stop stayed an unused fallback, and its non-use is stated as a result.

End of decision-tree addendum.

## Addendum — the wait driver, already inside (Nov 13, 23:24, his instalment 2)

His ground truth (23:17, verbatim beats): entry driver already in the yard, exit driver on the way out — (1) entry waits until the exit makes his first left and straightens pointing perpendicular to the avenue; (2) if safe, entry creeps forward slightly, anticipating the exit combo coming close to his trailer; (3) once the exit passes by, entry moves forward more, making room for the wide left out the gate; (4) entry veers right on his forward path if safe and possible; (5) once safe, entry resumes his yard turn to his designated bay. His test language (23:21): success / fail / condition running / fallback. Build: `behaviour-layer-run2-waitdriver/` (.py + .ipynb + README.md + .png). Exit rig on the WIDE line; enterer staged at entry step 14 (105.3, 61.1) — the recorded collision frame's own pose.

- Sit-still scan (context): entry steps 13-26 ALL get touched by the wide line (first touches t=164 down to t=132); step 27 is the first clear pose (0.06 m). The whole descent from the gate is the swept band.
- BASELINE (enterer frozen at 14): touch at exit t=146 — FAIL, same spot as the frame, new line.
- CHOREOGRAPHY: phase 1 at exit step 90 (129.3, 37.0), heading 78 deg. Creep opened t=90, ran 12 steps (pace 1 step / 3 ticks). Passed-by at t=128 (exit heading >= 150 deg — committed into the wide left). Advance: full 10 steps with the veer (1.2 m right of heading, ramped over 8 steps), done t=149. Resume to STOP; veer held to the line's end, final stop (68.2, 45.1), 1.2 m right of the plain STOP point. **Min separation 0.41 m at t=135; no touch; 0 corners off the road — PASS.**
- FOLLOWER (project follower, look-ahead 2, gated in lockstep to the choreography clock): 205 ticks, reached STOP YES, biggest error 2.49 m, final error 0.52 m. Driven rig re-checked on the clock: **min separation 0.21 m at t=135, no touch, 0 off-road — PASS**, with the finding stated plainly: the follower's tracking error ate half the plan's margin at the closest moment.
- Knobs and build history (all recorded, his beats and order never changed): Run 1 judged the pass on the exit TRACTOR and capped the creep at 8 — stranded mid-band, touch t=132 (FAIL, kept). Run 2 ran the creep uncapped at full speed — it ate the whole route, the advance and veer never fired; its follower check was also broken (marks mapped by path index alone teleported the driven rig to STOP, a meaningless 24.86 m — caught, rebuilt in lockstep). Run 3 (standing): creep pace 1/3 ticks, advance 1/2 ticks, pass = exit heading >= 150 deg or its trailer centre west of the wait spot. The fallback (a refused step = hold) is in every gate and fired in Run 1's advance.

## Addendum — the gate measure (Nov 14, 00:02, his tape — the 11:45 reminder's "Measure entry at FROBI")

His words: "367+88 cm is the total width from inside of curb to concrete post base on exit side of gate. Entry is 367+200 cm so lots of space. Both measurements were at the same location at the inside post with fob and intercom systems. And the post is 366+88 cm total from a closed gate measured the furthest in part of the post."

Added (his ask):
- EXIT side, inside of curb to post base: 367 + 88 = **455 cm = 4.55 m**.
- ENTRY side: 367 + 200 = **567 cm = 5.67 m** — entry has **1.12 m** more room than exit at the post.
- Post, from the closed gate to the furthest-in part of the post: 366 + 88 = **454 cm = 4.54 m**. (Cross-check: the two long reads of the exit-side span, 455 vs 454, agree within 1 cm.)
- Clear width across both lanes at the post station: 5.67 + 4.55 = **10.22 m** (plus the post itself) — against the model's 8.2 m entrance corridor. The gate station is a flare, wider than the corridor.
- Supersedes the modelled post: the 0.30 m disc at the median centreline, 1.83 m (his earlier ~6 ft estimate) inside the gate, was a modelling choice. The tree build's post finding (the entering trailer's sweep covering the post point, worst -0.94 m) was judged against that disc; it is to be re-judged on these tape numbers — the entry side's 5.67 m is room the model never gave the entering rig. Rebuild on his word, not before.

## Addendum — the post on his tape: verification run (Nov 14, 00:04-00:15, his order)

Build: behaviour-layer-run2-post-tape/post-tape-check.py (+ .png). His question: "Does this effect the exit of a combo or not? Run to verify. But it should be ok if not fine tune the turn or knobs!!!"

Method (two attempts, both on the record in the file): (1) a rectangle anchored to the model's corridor edges — the tape cannot be anchored there: the model's lanes at the gate sit 4.49 m apart (fence-frame offsets: entry +1.13, exit +5.61, selected by distance to the gate foot after an along-window first pass caught the entry's descent leg) inside the 8.2 m corridor, while the tape's two passages alone total 10.22 m plus the post. The model's gate station is compressed; the real one is a flare (his tape: ~10.22 m clear at the inside post — near Beulah's superseded ~10 m estimate; the 8.2 m stands for the corridor). (2) THE CHECK: each lane judged against its own taped passage, rig centred in the passage (the middle case; hugging the post for FOB reach is operations, not a failure), faces running the post's taped 4.54 m length from the gate line. Disc scores reproduced exactly first (exit -0.10, entry -0.94) as the method sanity check.

- EXIT: NOT AFFECTED. Wide line: tractor +1.11 m (pose 140), trailer +1.01 m (pose 160). Standard line (F7-6): tractor +1.11 (147), trailer +1.02 (167). No fine-tune needed — his "it should be ok" was right.
- ENTRY: tractor +0.77 (pose 1); trailer 0.00 at pose 17 against the assumed south face. The disc finding (-0.94) is dead — the real south face is nowhere near the modelled disc — but the trailer's kiss lands on a face placed by the centred assumption inside a gate cross-section the tape has shown is compressed (the two faces fall 0.62 m apart in the model's frame). The honest last word on the entry trailer needs the gate station rebuilt to tape — a map decision, his word, not a knob. NOT fine-tuned.
- Reefer-motor note (Nov 14, 00:08) filed in the FROBI feasibility README: the ~6 ft parked gap at a bay is to the reefer unit, which protrudes 18-20 in; true box-face gap 4 ft 4 in - 4 ft 6 in; a parked reefer's effective front extends ~0.5 m for turn set-up.

## Addendum — localization, first build (Nov 14, 00:52-01:05, his order)

Build: localization-run2/localization-run2.py (+ .ipynb, README.md, .png). The stack's second job (KNOW WHERE YOU ARE) on the wide exit line: checker keeps truth; estimator dead-reckons (odometry +1% scale, 0.03 m noise; gyro bias 0.03 deg/tick, 0.15 noise), corrected by GPS-style fixes (every 25 ticks, sigma 1.5 m, position only) and surveyed landmarks (PC, island, the gate post at its TAPE position, gate foot; 15 m range). Integrator check (noise zeroed): 0.000 m / 0.000 deg PASS. Three seeds each, worst seed headlined. Bar: max position error < 1.0 m.

- Mode A (dead reckoning only): max 4.72 m, mean 1.51, heading 7.1 deg. OVER.
- Mode B (+ GPS): max 4.42 m, mean 1.41, heading 7.8 deg. OVER — position fixes cannot fix a heading problem; error regrows between fixes.
- Mode C (+ landmarks): max 4.21 m, mean 0.95 (best), heading max 14.0 deg. OVER the bar, reported not tuned away. Peaks live in the landmark gaps: the bottom leg runs ~22 m from PC (out of range the whole leg) and the run past the gate outruns the gate landmarks, so the tail re-drifts.
- First version of C EXPLODED (heading locked 180 deg out; diagnosed from the trace — est heading 350 vs true 172 at tick 155 with position still glued, then the estimate drove backwards): bearing-based heading corrections fired every tick, each computed from a still-off position, compounding. Fix: correct once per landmark approach, after the position blend, 6 m+ only, capped 3 deg. Explosion gone; the 14.0 deg worst heading stands on the record.
- Payoff at the post (true clearance +1.01 m, tape face): C believes +0.75 (off -0.26 — trustworthy); A believes +0.35 (off -0.66); B believes 0.00 — it would brake for a post the rig clears by a metre. Belief quality is the gate test.
- Next steps named, not built: more surveyed landmarks (docked-trailer row, bay doors), course-over-ground heading from successive fixes, follower-in-the-loop on the estimate.
- Drive ground truth completed the same night (filed in the drive README): the roundabout is where the avenue meets the cross street (sign photo, share _113); Light 2 is the arena entry road. Lights 3-4 still his to name.

## Addendum — localization v2, the fix build (Nov 14, 01:22-01:45, his order)

Build: localization-run2-v2/ (.py + .ipynb + README.md + .png). His ruling: "I am ok with a fail as long as we solve it — troubleshoot to solve it." v1 untouched.

- Attempt 1 (landmarks + B7 door + 5 docked fronts; heading corrected on range-exit; course-over-ground from GPS fixes): WORSE — B max 8.24 m, C max 6.77, C heading 23.4 deg (worst of 5 seeds).
- One knob: CoG gated to straight legs (total turn since last fix < 5 deg) → B recovered: 4.50 m, heading 6.7. Proven: mid-turn, the chord between fixes is not the heading.
- C still bad (9.05 m, heading 27.5). Bisection, one channel off at a time: CoG off → C identical (9.05/27.5); bearing corrections off → C 2.66 m / 5.6 deg on the SAME noise stream (the diagnostic never applied the correction but kept every random draw, so the comparison is clean). Cause isolated: a single landmark bearing cannot separate heading error from position error; judged against a still-off position it injects more error than the gyro drift it fights. The channel is removed in final v2, with the reasoning in the code.
- FINAL v2 (extra landmarks, gated CoG, position-only landmark fixes): A 4.96 / B 4.50 / C max 4.16, mean 0.88, final 1.63, heading 5.8 deg; post belief +0.65 vs true +1.01 (off -0.36). Mean, final and heading beat v1; the max is a wash with v1's 4.21. Worst-seed headlines swing with the noise draws (2.66 on the bisection stream, 4.16 on the final file's) — the bar verdict does not: STILL OVER 1.0 m. Residual peak: the east-side climb, a landmark desert at 15 m range (staging row ~25 m away). v3 path named: bearing-PAIR resection for heading; east side surveyed at range. Not built — his call.
- Teaching owed (his ask, Nov 14 01:25): a plain-words localization lesson for focused time — "deep unknown water" — meaning first, then his explain-back, same as E05/E06. Logged in the questions list.

## Addendum — localization v3, the fine-tune build (Nov 14, 01:33-01:55, his order: knobs in the listed order)

Build: localization-run2-v3/ (.py + .ipynb + README.md + .png). Worst of TEN seeds; bar unchanged (max < 1.0 m). The ladder, mode C, one knob at a time:
- S0 (v2 final config, re-graded on 10 seeds): max 4.16, mean 0.88, final 1.63, heading 5.8 deg. (Matches v2's 5-seed headline exactly — same worst seed, reproducibility confirmed.)
- S1 + bearing pairs (resection, 15-deg separation gate, 67-68 pair fixes/run): max 3.22, mean 0.64, final 0.31, heading 7.7. Pairs buy real position/final gains; their heading blends add a little noise.
- S2 + staging row at 30 m (sigma 0.8, honestly worse): max 2.35, mean 0.50, final 0.99, heading 6.4. The east-side desert shrinks as designed.
- S3 + distance-weighted gains: max 2.29, mean 0.49, final 1.40. Nearly free, buys almost nothing — effect inside the noise; recorded as measured-neutral.
- Knob 4 (hitch angle, graded on the payoff): believed trailer clearance on the worst seed: follow-model +0.06 (off -0.95) -> hitch +0.22 (off -0.79) vs true +1.01. Better, still weak on the worst draw.
- FINAL v3 mode C: max 2.29, mean 0.49, final 1.40, heading 6.4 — bar STILL NOT MET on the max; the mean is half of v2's. Peak located (diagnostic run): worst seed 111, tick 123 at (113.0, 63.6) — the NW-leg-to-endgame transition, after the island, before the gate pair is in range, heading error 5.4 deg. By thirds: start/bottom leg max 0.67 (under the bar — the docked row + pairs hold it), east climb/NW 1.87, endgame 2.29.
- Version line for the layer: v1 C 4.21/0.95 -> v2 C 4.16/0.88 -> v3 C 2.29/0.49 (max/mean). Next lever named, not built: the fence line itself as a continuous line landmark on the parallel stretches.

## Addendum — localization v4, the fence line (Nov 14, 01:41-02:00, his call)

Build: localization-run2-v4/ (.py + .ipynb + README.md + .png). One knob on v3's final config: the fence line (lot-edge line, jog, NE stretch — the map's own polyline) as a continuous landmark: side-range to the nearest segment, 12 m reach, sigma 0.15, cross-track correction only, gain 0.5. Worst of 10 seeds.
- S3 (v3 final, baseline): max 2.29, mean 0.49, final 1.40, heading 6.4 deg.
- S4 (+ fence): max 1.84, mean 0.31, final 0.12, heading 7.0 deg. Payoff beliefs (worst seed): follow-model +0.30 (v3: +0.06), hitch +0.62 (v3: +0.22) vs true +1.01 — best beliefs yet.
- Peak located (diagnostic): seed 55, tick 149 at (89.7, 70.4) — ON the driveway past the gate. By thirds: bottom leg 0.68, east climb/NW 0.95 — the whole yard now runs under the bar; only the endgame third is over. The fence sees cross-track there (rig ~5 m from the line, in range) but a line cannot see ALONG-track: the residual is the 7.0-deg heading error expressing along the driveway, past the last point landmarks. Named for a possible v5: a second line (the road's far curb) makes a two-line corridor, and heading becomes observable from the pair of ranges.
- Layer trend: max 4.21 (v1) -> 4.16 (v2) -> 2.29 (v3) -> 1.84 (v4); mean 0.95 -> 0.88 -> 0.49 -> 0.31. Bar (max < 1.0 m) still unmet — now by one stretch of one run phase, not by the whole yard.

## Addendum — v4 double-check + localization v5, the two-line corridor (Nov 14, 01:46-02:10, his orders)

V4 DOUBLE-CHECK (his ask, fresh independent driver): every headline number reproduced EXACTLY — S4 max 1.84, mean 0.31, final 0.12, heading 7.0 deg, worst seed 55, peak tick 149 at (89.7, 70.4). V4 stands verified.
Build: localization-run2-v5/ (.py + .ipynb + README.md + .png). Knob: the driveway's two edges (south = fence direction west from the gate foot; north parallel at the measured 7.0 m width — placed, not independently surveyed, stated in the build) join the line set; plus a corridor heading from the RATES of the two ranges, sampled every 5 m of travel, gain 0.5, gated 20 deg.
- S4 (v4 final): max 1.84, mean 0.31, final 0.12, heading 7.0.
- S5 (+ corridor): max 1.42, mean 0.30, final 0.07, heading 7.4. Payoff beliefs (worst seed): follow-model +0.58, HITCH +0.88 vs true +1.01 — off by only -0.13 m, the belief is nearly true.
- Honest split of the credit: the corridor HEADING fixes fired only ~1 per run (10 across 10 seeds — the driveway window is short); the endgame gain came mostly from the second edge's cross-track coverage. By thirds the endgame is now UNDER the bar (0.85). The peak MOVED: seed 33, tick 82 at (125.6, 30.2), the top of the east climb — a coverage edge: ~1.5 m beyond the staging row's 30 m reach, the fence's NE segment ~25 m away. Heading error there only 2.3 deg — a position gap, not a heading gap.
- Layer trend: max 4.21 -> 4.16 -> 2.29 -> 1.84 -> 1.42; mean 0.95 -> 0.88 -> 0.49 -> 0.31 -> 0.30. The bar (max < 1.0) still unmet, by one corner of the yard.

## Addendum — localization v6, the east curb: a NEGATIVE result (Nov 14, 02:04-02:15, his landmark call)

Build: localization-run2-v6/ (.py + .ipynb + README.md + .png). His call: the curb beside the parked-car row at the gap is the best fixed reference. Located on the satellite photo (two grounded points where the car row meets the grass, converted through the B7/STOP/gate anchors): segment (134.8, 32.1) -> (132.8, 2.9), x~134 running the climb's length; the gap point is 9.1 m from it; the climb passes 6.6-12 m west of it. Channel: line fixes like the fence, range 18 m, sigma 0.25, gain 0.3 (modest, for the photo's +/-3-4 m placement uncertainty).
- RESULT: WORSE. S6 max 1.99, mean 0.43, final 0.35 vs S5's 1.42 / 0.30 / 0.07. The curb channel is REJECTED on the numbers; S5 stands as the best configuration. Beliefs at the post stayed good (follow-model +0.87) — the damage is on the climb itself.
- Why, as far as the geometry shows: the segment's top end (y=32.1) sits right AT the gap, and the climb runs on to y~45 — past the end, the closest point stops sliding and the fixes pull diagonally off the segment's end; and a single line leaned on every tick at gain 0.3 fights the point fixes where they disagree. The lesson the layer banks: a photo-placed line (+/-4 m) is a survey DRAFT, not a witness — the gate post only became decisive when he TAPED it. The corner stays open until a feature there is measured on the ground (his own call, earlier tonight: a physical visit is required).

## Addendum — localization v7, the curb curve on the satellite estimate (Nov 14, 02:33-02:50, his plan: v7 estimate, v8 taped)

Estimate, double-checked two ways (his asks): (1) two circle fits — 3-point exact centre (136.2, 35.8) R 3.17 vs 4-point least squares centre (136.1, 35.6) R 3.34, agreeing within 0.29 m / 0.17 m; (2) the YARD-SCALE check (his: "use the yard scale you create too — it worked for the follower"): photo distances vs model distances for the same feature pairs — curve-top to curb-top: photo 7.0 m vs model 6.9 m; curve-right to curb-top: photo 0.94 m vs model 1.08 m. Placement consistent with the yard's own scale. Arc built as a 5-degree polyline, centre (136.1, 35.6), R 3.34, span -111 to +135 deg; channel range 15 m, sigma 0.25, gain 0.4. Tie for his future taping corrected by him: to the WHITE POWER BOX, not a trailer.
- RESULT, split honestly: ON ITS OWN GROUND THE ARC WORKED — worst error at tick 82 across seeds 1.42 (S5) -> 1.02 (S7); the climb/NW third's max 1.42 -> 1.23; worst heading 7.4 -> 5.6 deg. AS A CONFIGURATION IT DOES NOT BEAT S5: headline max 2.23 vs 1.42 — but the new peak is a different seed's ENDGAME draw (seed 111, tick 152 at (86.7, 70.8), ~60 m from the arc, heading error only 3.1 deg): adding a channel re-rolls the noise stream for the whole run, and this roll came up bad where the arc cannot reach. Mean 0.34 vs 0.30, final 0.11 vs 0.07.
- Standing: S5 remains the best configuration. The arc's shape is validated on its own ground; its placement is photo-grade. V8 = the same build with his TAPED chord/rise/tie (to the white box) whenever he measures — the decisive test of placement, per his plan. If v8 also fails to beat S5 as a configuration, we live with S5 (his ruling), short of a senior-MPE-pattern answer.

## Addendum — ADOPTION: v5 is the standing localization build (Nov 14, 02:45, his call)

His words, adopted as the layer's standing statement: until a physical measurement is done in situ, v5 is the best localization estimate. V5 (max 1.42 m, mean 0.30 m, final 0.07 m, worst of ten seeds; hitch belief at the gate post +0.88 m against the true +1.01 m) is the localization layer's answer for the portfolio. V6 (straight curb) and v7 (curb curve, satellite estimate) are kept as graded attempts; v8 — the curve on his taped chord/rise/tie-to-the-box — is the named challenger, entered only when the in-situ measurements exist.

## Addendum — localization v7t, triangulation (Nov 14, 02:58-03:15, his last idea of the night)

Build: localization-run2-v7t/ (.py + .ipynb + README.md + .png). His idea: the OUTER curb curve by the gap + a witness line to the BUILDING CORNER, both estimated by the same satellite methods — "like a triangulation technique." Estimates: building corner (110.8, 12.4) as a point landmark (30 m range, sigma 0.5; 23.1 m from the gap point); outer arc centre (137.5, 37.1), R 3.7 (a first fit through a southern boundary point was rejected — it cut across the path; refit on corner-zone points). The corner also raised pair fixes 69 -> 73: it pairs with the arc-side witnesses, which is the triangulation working as designed.
- RESULT: THE BEST CONFIGURATION NUMBERS YET. S7T max 1.33 (S5: 1.42), mean 0.29 (0.30), heading 5.3 deg (7.4). AT THE GAP ITSELF (tick 82, worst across seeds): 1.42 -> 0.47 m — under the bar at the very spot that started the search. By thirds: bottom 0.59, endgame 0.94 — both under the bar; only the climb remains over, its peak now at tick 75, (119.5, 27.2), just before the gap, heading error there 1.0 deg (a position gap, not a heading gap).
- Weaker on the same roll: final 0.25 (S5 0.07), hitch belief +0.41 (S5 +0.88) — the worst-seed endgame draw again. Bar (max < 1.0) still unmet.
- Standing: v5 REMAINS the adopted build (his 02:45 call) until he rules otherwise; v7t is the strongest challenger on the headline numbers, estimate-based like v7; v8 (taped curve) still named. Displacing v5 is his word, not the build's.
