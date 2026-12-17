# Smac benchmark — Nav2's planner on his yard, his judges

## What this is

The benchmark the portfolio research prescribed — *implement
A\* and Hybrid A\* yourself, benchmark them, then compare with
an off-the-shelf planner* — run on his own ground: the Run 2
yard (Yard A, a known site), the problem **START (92.5, 65.7) →
STOP (67, 45)**, every path graded by **his own checker
conventions** (the map module's judges: tractor footprint,
trailer follow, grass as the hard fail, curb contacts,
articulation against the 50° working line).

The off-the-shelf planner is Nav2's **Smac Hybrid A\*** — the
production descendant of the same algorithm as his Hybrid A\*.

## The two lanes — read this first

This package is honest about what ran and what did not:

- **Ran today (Nov 14), verified below:** his Grid A\* and his
  Hybrid A\* on the Run 2 map, graded by his judges
  (`benchmark.py`, exit 0).
- **Ran Dec 7, 2026:** the Smac lane, on an Ubuntu 24.04 VM
  with ROS 2 Jazzy and Nav2 installed (a machine where the
  libzstd conflict does not apply). The runner asked Nav2
  for the path, `benchmark.py` graded it with the same
  judges, and its row is filled in below from
  `smac_path.csv`.

## Results — the local lanes (actuals, Nov 14) and the Smac lane (Dec 7, 2026)

| Planner | Found | Steps | Length | Cost | Time | Grass | Curb | Peak artic |
|---|---|---|---|---|---|---|---|---|
| His Grid A\* | path | 27 | 34.46 m | 342 | 0.0006 s | 27 | 3 | 71.2° @ step 13 |
| His Hybrid A\* (bare goal) | path | 62 | 76.50 m | 644 | 0.0027 s | 11 | 0 | 47.5° @ step 36 |
| Nav2 Smac Hybrid A\* | path | 41 | 68.85 m | n/a (continuous) | 0.0298 s | 1 | 1 | 33.9° @ step 35 |

Grass/curb = tractor footprint + trailer corner counts.
Times are this machine's Python wall-times — a fair
comparison between his two lanes only, **not** comparable to
Nav2's C++ planning time — the 0.0298 s in the Smac row is
Nav2's own recorded planning time, from `smac_path.csv`.

![FrobiHybrid against Smac, pose by pose](cpp-vs-smac-legend-dec10.gif)

*The same yard, the same START to STOP, judged by the same checker:
the C++ FrobiHybrid plugin (left) against the Nav2 Smac Hybrid A*
reference (right), each path drawn pose by pose from its recorded
output.
FrobiHybrid: 77 poses, 91.88 m, endpoint PASS. Smac: 41 steps,
68.85 m, endpoint FAIL — it stops 0.43 m short of STOP.
Both paths are plotted as recorded, on the same grid at the same
scale; nothing is re-drawn or smoothed.*

**Grid A\* — reproduction check.** The lane reproduces the
recorded Run 2 comparison exactly (run2-results-nov13.md):
27 steps, cost 342, route checker PASS — and the combo judge
FAILs it the same way the record does: tractor clips the
island from step 0 (18 grass corners), trailer swings over
the island (9 grass, 3 curb), articulation peaks at 71.2°,
past the 50° line and the 45–60° coupling range. A cell-legal
path that is not a drivable combo route — the standing
lesson, re-measured.

**Hybrid A\* — no recorded target for this problem.** Its
recorded 54 steps / cost 556 belongs to a different problem
(the turn, on the old map) and is *not* a target here; the
numbers above are this problem's actuals, reported as-is.
The route checker (adapted from the build's own
`check_hybrid`) PASSes: legal steps, radius rule respected,
Hybrid-priced total re-adds to 644. (The same cells priced
at grid prices cost 760 — Hybrid prices a same-heading
diagonal at 10, the grid at 14; both figures shown.) Judged
as a combo route it also FAILs: the tractor footprint's
first fail is a hard contact — a corner on the fence raster
at cell (90, 64) at step 1, just outside the gate mouth —
with 8 further grass corners counted along the route, and
the trailer puts 3 corners over the island. Its
peak articulation, 47.5°, stays **under** the 50° working
line — the steering model does its job on the angle; the
1-m raster and the gate-mouth fence are where its corners
pay. It arrives at STOP facing west (bare goal — any heading
counts, the same question the comparison asked its A\*).

**Smac Hybrid A\* — ran Dec 7, 2026.** Nav2's planner
found its path in 0.0298 s: 41 poses, 68.85 m, ending at
(67.43, 45.008) facing north — **0.43 m short of STOP**.
Judged as a combo route it is the cleanest of the three on
the tractor (0 grass corners, 0 curb contacts), with 1
trailer grass corner and 1 curb contact, and the lowest
peak articulation, 33.9°. The route checker FAILs it: the
path does not end at the goal. Nav2 stops inside its goal
tolerance; the checker holds the endpoint rule. Both
statements are the record. Nav2 also plans a single rigid
footprint where the judge articulates a trailer — the row
is a benchmark comparison, not an equivalence claim.

Reading of the two lanes, stated plainly: on the bare
cell goal, both of his planners produce a legal path and
neither produces a drivable combo route — which is the
result his preset (the driver's manoeuvre, judged PASS in
the comparison) has been demonstrating since Run 1. The
Smac lane exists to ask whether the production planner
does any better under the same judge.

## The rigid-vs-articulated caveat

Nav2 plans for **one rigid footprint** — the configuration
here gives it the tractor's 6.0 × 2.6 m. His combo is
**articulated**: a 16.15 m trailer follows and swings, and
no Smac parameter changes that. So the benchmark never
grades Smac by Nav2's own success flag: the returned path
is fed to his combo judge (trailer follow, articulation,
grass, curb) — the same judge, the same lines, as his own
planners. If Smac's path swings the trailer over the
island, the judge will say so, exactly as it said so for
A\* today.

## The map export

`yard_map.pgm` + `yard_map.yaml` — the Run 2 raster
exported as a Nav2 occupancy grid:

- **Resolution 1.0 m**, chosen to match the model exactly,
  so Smac plans on the identical raster his planners use.
  (Production Nav2 usually runs finer; stated, not hidden.)
- **Origin [0, 0, 0]**: the image's top row is the model's
  highest y, so a ROS map cell (x, y) *is* the model cell
  (x, y) — no offset, no rotation, no frame conversion
  anywhere in the benchmark.
- **Occupied = his BLOCKED set** — everything not pavement,
  plus the measured grass (island, car-park patch), plus
  every hard obstacle (building, parked trailers, PC,
  fence). Free = pavement. There are no unknown cells.
- **Verified:** the PGM reads back at 226 × 95, and its
  occupied count (12,944) matches the model's BLOCKED set
  exactly; START, STOP and B7 read free, the island, PC and
  building read occupied.

## The Smac configuration

`smac_params.yaml` — a planner_server configuration for
`nav2_smac_planner/SmacPlannerHybrid`, plus the minimum
global costmap (static layer on the exported map, tractor
footprint, no inflation — inflation would plan a different
problem than the one his planners face on this raster).
Choices tied to his builds, commented in the file:

- **minimum_turning_radius 10.0 m** — his Hybrid A\*'s
  radius rule (≈10 m) given to Smac, like-for-like.
- **motion_model_for_search DUBIN** — forward only, his
  planner's move set. (REEDS_SHEPP is the reverse-capable
  alternative, for a later benchmark if he wants it.)
- **angle_quantization_bins 72** — 5° bins, finer than his
  planner's 8 headings; an honest difference, on the record.

## Completing the Smac row after the install

During the ROS block (Nov 20–22), on the install machine,
from this folder:

1. Install Nav2 (the distribution matching the ROS
   install, e.g. `ros-jazzy-nav2-bringup` /
   `nav2_smac_planner` on a clean Ubuntu 24.04).
2. Serve the map:
   `ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=<abs path>/yard_map.yaml`
   then activate it:
   `ros2 lifecycle set /map_server configure` and
   `ros2 lifecycle set /map_server activate`.
3. Start the planner server:
   `ros2 run nav2_planner planner_server --ros-args --params-file <abs path>/smac_params.yaml`
   then `ros2 lifecycle set /planner_server configure`
   and `ros2 lifecycle set /planner_server activate`.
4. Run the runner: `python3 run_smac_benchmark.py` —
   it requests START → STOP from the planner server and
   writes `smac_path.csv` (x, y, heading per pose, model
   frame; Nav2's own planning time recorded in the file's
   first line). One stated difference rides along: Nav2
   plans to a *pose*, so the runner asks for goal heading
   **north** — the facing his job needs at STOP — where
   the local lanes were asked the bare cell question.
5. Re-run `python3 benchmark.py` — it detects the CSV,
   grades the Smac path with the same combo judge, and
   the third row fills in with measured numbers.

## Files

- `benchmark.py` — the local lanes + the table + the
  Smac grading hook. His Hybrid A\* is loaded *verbatim*
  from `planner-finds-the-turn` (function extracted by
  ast, not retyped); the only substitution is the frame
  bounds it reads (Run 2's 226 × 95 for its home 226 ×
  83), documented in the loader.
- `yard_map.pgm` / `yard_map.yaml` — the exported yard.
- `smac_params.yaml` — the Smac configuration (not run).
- `run_smac_benchmark.py` — the ROS-side runner (not
  run; without rclpy it says so and exits, it does not
  pretend).

