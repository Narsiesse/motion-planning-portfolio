# Wiser Run 2

**Verification grade: (a) ran it here, output in hand** — `run-output.txt`,
exit 0, Nov 17, 2026. Notebook code verified identical to the .py.

## What this is

The Wiser yard (Yard B) rebuilt on the driver's own drawn line
(`his-drawing-template-nov17.jpg`, Nov 17, 22:57 — he drew the route in
black on the satellite photo after five assistant drafts missed the lane).
One road, a backwards L: in at the north gate, ~75 m in, turn at the
trailers near the gate, long arm = the EAST lane by the trees, straight
south past the bays (bays ~1/2), stop ~2/3, back in turning right (west)
across the apron into the empty bay (the open slot in the satellite photo,
halfway down the docked row), pull out forward, south, foot west around
the small building, up the grade to the pressure-pad gate, out.

## Results (run-output.txt)

- GetDistance check: 34 / 28 ✓ (house numbers)
- Entry preset (his line): 137 steps, cost 1458 — A* cheapest 84 / 1140
  cuts diagonally across the open apron; the preset stays on the one road
- Back-in preset (reverse): 103 steps, cost 1150 — docked at the empty bay
- Pull-out preset: 127 steps, cost 1334
- Exit preset: 104 steps, cost 1363 incl. grade steps at +5 (simulation
  number); with grade omitted the total reads 1128 → FAIL as designed
- Exit Scenario B (pad gate shut): no path — correct
- Combo sweep, entry: peak articulation 31.1°, min corner clearance 4.78 m
- Combo sweep, pull-out + exit: peak 35.7°, clearance 0.18 m — the tight
  point is the pull-out past the docked neighbours; the model's bay slot
  (9 m) is wider than a real door spacing, so treat 0.18 m as "tight,
  exact figure waits on the bay-centre measurement"
- Combo sweep, back-in (travel order): peak 14.0°, clearance 0.48 m

All articulation peaks under his 50° line.

## Builder bugs caught during the build (kept, not buried)

1. Trailer initialized pointing west regardless of travel direction —
   spiked the first sweep steps. Fixed: trailer starts aligned with the
   path's initial heading.
2. Sweep run across concatenated legs teleported the hitch from the
   back-in stop to the dock — a false 174.6°. Fixed: sweeps run per
   continuous leg.
3. Sharp waypoint corners (the turn onto the lane, the rejoin, the foot)
   spiked articulation to ~70°. Fixed per his FROBI rule — replace sharp
   corners with arcs: entry and pull-out are now smooth sampled curves.

## Fine-tune notes

- Lane placement follows his field drawing — metres-level approximate.
- Bay slot width (9 m in the model) vs real door spacing: measurement
  item, on his Friday/next-week list with both gate widths.
- Add later (his list): painted pedestrian path layer (his detail to
  come); the timed dwell lives in the loop build, not this leg.

## Study answers

Q1. Why is A* cheaper, and why drive the preset anyway?
A: A* cuts diagonally across the open apron because nothing in the grid
tells it the yard has one road. The preset is the road — the lane the
yard actually runs, clear of the docked row and the stored trailers.
Cheapest on the grid is not the route on the ground.

Q2. Why is the back-in (14.0°) gentler than the entry turn (31.1°)?
A: The reverse leg is one long shallow arc spread over ~100 m of travel;
the entry turn concentrates its heading change into the bend onto the
lane. Same trailer — the geometry of the curve sets the articulation.

Q3. Where is the 0.18 m clearance, and what settles it?
A: At the pull-out, the trailer's corner passing the docked neighbour.
The bay-door centre spacing (tape) settles whether the model's slot is
too wide or too narrow — the model used a 9 m slot; real doors sit
closer, so the true clearance is a measurement away.

STOP LOGIC (his correction, Nov 18, 2026): the
back-in stop is a condition, not a surveyed point —
past the bay, where the combo is set up straight
for the reverse; it varies by stop and by driver.
The build treats it as a ballpark area and settles
the reverse leg by trial and error; no tape is owed
for it. He will draw on the Wiser aerial at some
point for clarity. (Same rule as FROBI's STOP.)
Friday tape list for this yard is fixed geometry
only: both gate clear widths, bay-centre spacing,
east lane width.
