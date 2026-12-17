# Wiser footprint-aware planning — BUILD NOTE

**Source/design on file:** `wiser-run4/` in this folder — its build note
(`wiser-run4-note.md`) is the governing reference: the point planner's
A* dogleg (92 steps, cost 1188, corners (75,150) → (109,116) → (116,116)
→ (116,99) → (117,99) → (150,66)), sweep peak articulation **51.7°**
over the 50° line, minimum trailer-corner clearance **0.11 m**, on the
measured yard (13 reefers, pitch 3.9 m, entry row as recorded). Run 4's
note ends: "The next dial — making the planner respect the truck's
footprint — is his call." **His ruling, Dec 3, 2026:** a point planner
is useless for a real truck; the full-size footprint version should
never have been a question — it is a build. This package is that build,
a sibling of Runs 2–4 in the same folder. Predictions/bars from the
Run 4 record are untouched: same yard, same scenario (gate point
(75, 150) → stop point (150, 66)), same 50° articulation line.

**Inputs — no fake inputs; every number's source:**
- Yard geometry and the reefer row: copied fill-for-fill from
  `wiser-run4.py` (the 13-count, 2–4 ft gaps, and the 25-pace average
  are his Dec 2, 2026 night-shift measurements, recorded in the Run 4
  note; pitch 3.9 m = 3 m unit + 0.9 m gap, the middle of his band;
  east-end anchor x 117..119, row extended west to x 70).
- Combo dimensions: tractor 6.0 × 2.6 m, trailer 16.15 × 2.6 m — the
  yard line's house numbers (`planner-finds-the-turn.py`:
  TRACTOR_LEN/TRACTOR_WID/TRAILER_LEN/TRAILER_WID).
- Trailer model: the Run 4 sweep's own chase model, hitch-to-axle
  12.0 m, heading by the ±3-step path tangent.
- Cost: the house octile 10/14 + grade +5, identical to Runs 2–4.

**Run instructions:** the whole package folder; python3 + numpy.
`python3 run_all.py` — one command, headless, log in
`run-output/run_log.txt`, resumable via stage markers, summaries
`run-output/wiser_footprint_summary.json` +
`run-output/run_all_summary.json`, map
`run-output/wiser-footprint-map.svg`.

## Completion — Dec 3, 2026 (build wave)

**What was built:** `code/wiser_footprint.py` —
1. The Run 4 world, the point A*, and the Run 4 trailer sweep carried
   over **verbatim** and re-run first, so the record is reproduced in
   this package, not quoted.
2. A **footprint A*** over (cell, travel direction, trailer-heading
   bucket): each node carries its trailer axle position from the chase
   model; heading change ≤45° per step, forward only, no corner
   cutting (the point A*'s own move rules); every candidate pose
   checked with **both real rectangles** sampled on a 0.75 m grid in
   32 heading bins (tractor oriented by the step's travel direction,
   trailer by the chased axle line), grown by a stated **0.4 m planner
   safety margin**, and rejected if the articulation (backward-chord
   heading vs trailer heading) exceeds a **45° planning margin** —
   5° under the 50° bar.
3. A **swept-footprint grader**: poses every ≤0.25 m along a path,
   axle chase per sub-pose, tractor heading by the Run 4 ±3-step
   tangent; at every pose both rectangles are tested **exactly**
   against the blocked cells as unit squares (cell (x, y) = square
   centred at (x, y), half-side 0.5 m; SAT overlap + vertex distances)
   — peak articulation, minimum clearance, contact poses. One
   instrument, all three entry paths.

**Change record (desk, Dec 3, 2026):** the first desk run's planner
path graded with **1 contact pose** (tractor at hitch (119.0, 117.0)
vs the row's east-end cell (119, 115)): the planner's backward-chord
heading lagged the turn and the sampled check missed the tractor nose
swinging over the row's corner. Fix, two parts: the planning check
orients the tractor by the step's own travel direction, and both
rectangles carry the 0.4 m planner safety margin above. Re-run:
0 contact poses. The un-margined run's numbers are not used anywhere
in the results below.

**Head-to-head — the Run 4 point-planner record vs this build:**

| | Point A* (Run 4 record, reproduced) | Footprint A* (this build) |
|---|---|---|
| Steps / cost | 92 / 1188 | 102 / 1248 |
| Route | dogleg: north edge of the row, threads the 1-cell slot at x=116 (16 cells inside the row band) | diagonal to the row's north side, then a wide swing around its **east end** (through (135, 107)), south on x=135, diagonal into the stop point |
| Run 4 sweep instrument | **51.7° / 0.11 m** | 45.3° / 0.41 m |
| Swept footprint (this build's grader) | **51.8° / 0.00 m — 195 contact poses of 503** | **44.8° / 0.20 m — 0 contact poses of 523** |
| vs the 50° line | over | under |

His preset road, same swept instrument, for scale: 137 steps / cost
1458; swept **30.8° / 4.20 m, 0 contacts of 593** (Run 4 sweep:
31.1° / 4.78 m — the two instruments agree closely on a clean path).

**The honest difference, stated plainly:** the point planner's 1188
was never a real price. Under the swept footprint its dogleg does not
squeeze past the row with 0.11 m to spare — its rectangles **overlap
the row for 195 of 503 poses** (first contact: tractor at hitch
(105.5, 119.5) against the row cell (109, 115), the nose already over
the row before the slot is even reached), and its peak articulation
is 51.8°, still over the line. The footprint planner's route costs
**60 more** than the dogleg's fiction (1248 vs 1188) and **210 less**
than his road (1458) — and it is dearer than the dogleg in exactly
the place the dogleg was cheating: it swings around the east end of
the row instead of through it. Its swept numbers are tighter than
his road's (44.8° vs 30.8°; 0.20 m vs 4.20 m — minimum clearance at
the trailer, hitch (133.0, 109.0), mid-swing) — legal under every bar
on the record, with no contact, but his road remains the comfortable
drive; the footprint planner is the cheapest drive the full-size
combo can actually make.

**Smoke/run evidence (desk, Dec 3, 2026 — `run_all.py` end-to-end;
exact lines from `run-output/run_log.txt`):**
- `GetDistance check (FROBI house numbers): 34 28 (expect 34 28)`
- `ENTRY preset (his line): 137 steps, cost 1458`
- `ENTRY point A* cheapest: 92 steps, cost 1188`
- `COMBO SWEEP (entry point A*, Run 4 instrument): peak articulation 51.7 deg, min trailer-corner clearance 0.11 m`
- `FOOTPRINT A*: 102 steps, cost 1248 (5794 expansions, 3.0 s)` (wall time varies by run; steps/cost/expansions are stable)
- `COMBO SWEEP (footprint path, Run 4 instrument): peak articulation 45.3 deg, min trailer-corner clearance 0.41 m`
- `SWEPT FOOTPRINT (point A* dogleg): peak articulation 51.8 deg, min clearance 0.00 m, contact poses 195 of 503`
- `SWEPT FOOTPRINT (his preset road): peak articulation 30.8 deg, min clearance 4.20 m, contact poses 0 of 593`
- `SWEPT FOOTPRINT (footprint planner): peak articulation 44.8 deg, min clearance 0.20 m, contact poses 0 of 523`
- `SMOKE PASS`; run_all end state: all stages done.

The smoke is not a rubber stamp: it passes only if the point record
reproduces (cost 1188, sweep 51.7°) **and** the footprint path exists
with 0 swept contact poses and swept peak articulation ≤ 50°.

**Grade: (a)** — ran here end-to-end at this desk (`run_all.py`,
output in hand, log and summaries in `run-output/`); the build is
complete in itself (pure python3 + numpy, no external seat, data, or
simulator seam). Stated limits: the planner plans on the same 1 m
grid and chase-model trailer as Runs 2–4 (no steering-rate or
turn-radius model — a 45° heading change per step is the grid's own
coarseness, and the planning articulation margin + safety margin are
the stated compensation); the planning check samples the rectangles
at 0.75 m in 32 heading bins — the exact swept grader, not the
planner, is the contact authority, and it graded the shipped path
clean. Entry leg only: the back-in / pull-out / exit legs stand as
Runs 2–4 recorded them and are not re-planned here.

**Named gates:** none.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse
