# Second yard — footprint-aware entry planning

**What this is:** the entry-planning build for the second yard in the
yard-planning line (Runs 2–4 are its siblings in this folder), rebuilt
so the planner respects the full-size truck-and-trailer footprint
instead of planning for a point.

**The problem it answers:** on the measured yard — a row of **13
parked reefers** at **3.9 m pitch** (3 m unit + 0.9 m gap, the middle of
the measured 2–4 ft gap band), band y 100..115, anchored on the east
end and extended west — the point A* of Runs 2–4 picks a dogleg that
runs the row's north edge and threads a 1-cell slot between two
reefers. Run 4's own trailer sweep grades that dogleg at **51.7°
peak articulation** (over the 50° line) and **0.11 m** minimum
trailer-corner clearance. A point fits through a 3 ft gap; a
truck-and-trailer does not.

**What the build does:**

- Re-runs the point A* and the Run 4 sweep verbatim — the record
  (92 steps / cost 1188, 51.7° / 0.11 m) is reproduced in-package.
- Plans the same entry (gate point (75, 150) → stop point (150, 66))
  with a footprint A*: state (cell, travel direction, trailer-heading
  bucket) carrying the trailer axle position (chase model, 12.0 m
  hitch-to-axle); every candidate pose checked with both real
  rectangles — tractor 6.0 × 2.6 m, trailer 16.15 × 2.6 m — grown by a
  stated 0.4 m planner safety margin, and rejected over a 45°
  planning articulation margin (5° under the 50° bar).
- Grades all three entry paths (point dogleg, the driver's preset
  road, the footprint path) with one swept-footprint grader: poses
  every ≤0.25 m, both rectangles tested exactly against the blocked
  cells as unit squares — peak articulation, minimum clearance,
  contact poses.

**Headline result (desk run, Dec 3, 2026):** the footprint planner
finds a path the point planner never priced — 102 steps, cost 1248
(vs the dogleg's 1188 and the preset road's 1458) — swinging wide
around the row's east end instead of threading it. Swept footprint:
**44.8° peak articulation, 0.20 m minimum clearance, 0 contact poses
of 523.** The dogleg under the same instrument: **51.8°, 0.00 m,
195 contact poses of 503** — it does not merely come close to the
row, it drives through it. The preset road: 30.8°, 4.20 m, 0 contacts.

**Run it:** `python3 run_all.py` — headless, log in
`run-output/run_log.txt`, resumable, summaries in
`run-output/wiser_footprint_summary.json` and
`run-output/run_all_summary.json`, map in
`run-output/wiser-footprint-map.svg`. Needs python3 + numpy only.

Full record: `wiser-footprint-build-note.md`.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse
