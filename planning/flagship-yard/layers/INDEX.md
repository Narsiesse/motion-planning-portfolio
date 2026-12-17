# FROBI — Build Index

The working record of the "Can It Fit? Yard Planning and Validation"
flagship. Every build: code (.py), a Colab notebook (.ipynb), a picture
(.png), and a README with the defence questions for that scenario.
Errors are kept and labelled, never deleted — the corrections are the
portfolio.

Runs: **Run 1** = the original build, on the first map (kept as-is).
**Run 2** = the same yard after the resurvey corrected the map.
Master record: `resurvey/run2-results-nov13.md`.

## The yard and its maps

- `resurvey/` — the resurvey: proposal v1→v6 (v6 is the template map),
  the questions file (superseded), and `run2-results-nov13.md`, the
  master record every later build appends to.
- `frobi-map-run2.py` / `.png` — the corrected Run 2 yard map
  (226 × 95 m frame; one open paved lot; island 20 × 10 m at (91, 57.8);
  gate (96, 67); START (92.5, 65.7); STOP (67, 45); B7 the middle bay).

## Run 1 builds (original map — kept, numbers stand)

- `layer-1-moving-pc` … `layer-10-about-to-enter-b7` — the ten layers:
  moving parked combo, grass penalties, tracking error, back-up
  tracking, exit loop, people and combos, Bay 7 dock, one-in-one-out,
  night/rain visibility, about to enter B7.
- `planner-comparison-tractor` / `planner-comparison-combo` — A*,
  Hybrid A* and RRT* measured against his preset manoeuvre.
- `tracking-error-turn`, `checker-on-turn`, `cost-on-turn`,
  `whole-stack-frobi` — the turn under the follower, the checker, and
  the cost function; then the whole stack end to end.
- `planner-finds-the-turn`, `planner-finds-the-turn-straight-trailer`
  — Hybrid A* finds a turn but arrives folded 47.5°; the fix arrives
  straight (0.0°).
- `best-margin-combo`, `north-turn-sweep`, `rrt-star-turn`,
  `live-replan` — margin search, turn-radius sweep, RRT* on the turn,
  replanning live from where the truck is.
- `exit-driver-loop`, `exit-optimizer` — his exit loop vs the
  optimizer's answer (Hybrid A* finds no drivable exit; A* goes
  straight west).
- `behaviour-layer-frobi` — the first behaviour layer (Run 1 map).
- `wiser-one-quadrant` — the second yard's first quadrant. The
  between-site drive is `frobi-wiser-drive-v2/` (below); the
  v1 Maps-route build is held in the in-house archive.
- `../python/frobi-feasibility.py` — the 20 × 12 feasibility package:
  Scenario A no path, Scenario B 20 steps / cost 208, back-up into B7.
  Holds the reefer-motor ground-truth note (Nov 14).

## Shelved under the Nov 12 freeze (built, sampled, future work)

- `yard-b-bay24-shunt`, `yard-c-entry-blocked`, `yard-c-office-stop`,
  `yard-c-washroom-walk` — the other yards, one line each in the main
  README's future-work section at packaging.

## Run 2 core builds (corrected map, dated files)

- `run2-comparison-nov13.py` — Run 2's comparison: preset 99 steps,
  A* clips the island, back-up 44 steps to B7, exit loop.
- `run2-tuned-preset-nov13.py` — the bend fix he authorized: trial 217
  of 308 — fence-parallel entry, R20 arc, tail clear of the fence by
  2.88 m; 91 steps, cost 897. Stands as Run 2's preset.
- `run2-tuned-gate-variants-nov13.py` — the gate moved back (retracted
  open, his ruling) and his straight-out variant tested: +2 m and
  +4 m clean, +6 m and +8 m not.
- `run2-tuned-exit-nov13.py` — the exit loop fine-tuned: 149 steps,
  cost 1452, follower biggest error 2.56 m.
- `run2-exit-post-nov13.py` — the FOB/intercom post added and the exit
  target moved 100 ft past the gate: F7 line, post missed by inches.
- `run2-exit-post-fixed-nov13.py` — the 7.0 m road finding: **F7-6**,
  180 steps, cost 1741, post trailer +0.04 m, zero corners past the
  true road line. The standard exit line.
- `run2-exit-post-reversed-nov13.py` — **WITHDRAWN.** Built by
  traversing the entry backwards; his correction stands on the file:
  there is no reverse to exit, only reverse to enter.
- `smac-benchmark/` — Nav2's Smac Hybrid A* benchmarked on the
  Run 2 yard against his Grid A* and Hybrid A*, all graded by his
  combo judge. Local lanes RUN Nov 14: Grid A* reproduces the
  recorded 27 steps / cost 342 (peak 71.2°, combo FAIL on grass);
  Hybrid A* bare goal 62 steps, cost 644, peak 47.5°, also FAIL
  on grass. The Smac lane is prepared (map export verified
  226 × 95, config, runner) and **NOT RUN** — it waits on the
  ROS install (Nov 20–22).

## Behaviour layer on Run 2 (his decision trees)

- `behaviour-layer-run2/` — the port. Scenario D FAILS at t=165
  (trailer-to-trailer contact): waiting in place inside the swing
  zone. The failure is kept as data. Includes the rendered collision
  frame, `scenario-d-collision-t165.png`.
- `behaviour-layer-run2-stopfix/` — the baked beside-PC stop (exit
  step 65): the failed sync passes, 25/25 sweep.
- `behaviour-layer-run2-coop/` — his hard no-hit + wait rule: the jog
  named on F7-6, the wide encounter line built (173 steps, peak
  24.4°), the gate hold; 25/25 PASS, and the ablations prove the
  wait is what solves it.
- `behaviour-layer-run2-tree/` — his first decision tree (gate hold,
  city horn, highway horn, both stop, walk-over): 75 of 75 PASS.
  Found the modelled post disc covering the entry sweep — the
  finding his tape measure later settled.
- `behaviour-layer-run2-three-ways/` — the same gate encounter in
  the standard trio: decision tree, backward-chained behaviour
  tree, and a finite state machine, one judge (the tree build's
  own evaluate()). 75 of 75 PASS each, worst 0.67 / 0.61 / 0.61 m;
  the only fork in 225 runs is offset 161, where the BT and the
  FSM both read the release as already due (total 252) against
  the tree builder's horn-timing ladder (total 300).
- `behaviour-layer-run2-waitdriver/` — his wait-driver instalment 2:
  the already-inside driver creeps, advances and veers in stages.
  Plan PASS at 0.41 m; follower-driven PASS at 0.21 m.
- `behaviour-layer-run2-post-tape/` — the post on his tape
  (Nov 14): exit NOT affected (+1.01 / +1.02 m), no fine-tune; the
  model's gate is compressed vs the taped 10.22 m — the entry's last
  word waits on a gate rebuild, his call.
- `localization-run2-v5/` — **ADOPTED Nov 14 (his call): the
  standing localization build** — "until a physical measurement
  is done in situ, v5 is the best localization estimate." The
  two-line corridor: the driveway's
  edges as lines, plus heading from the ranges' rates of change.
  Max 1.42 m, mean 0.30 m, final 0.07 m; the endgame now runs
  under the bar and the hitch belief at the post is +0.88 m
  against the true +1.01 m. The worst peak moved to the top of
  the east climb — a coverage edge just past the staging row's
  reach, named in the record.
- The localization ladder's other versions (the original
  `localization-run2/` and v2, v3, v4, v6, v7, v7t, v8) are
  held in the in-house archive; v5 above is the adopted
  build and the only version kept here.
- `localization-real-data/` — the core's first contact with
  real sensor data (his order, Nov 14): v5's estimator core
  (dead reckoning + GPS fixes + CoG, gains untouched) fed
  the University of Michigan NCLT 2013-04-05 recording —
  wheel odometry, IMU gyro, consumer GPS — and graded
  against its ground truth over a 30 min, 1,942 m window.
  Plumbing proven first (gyro slope 1.001; wheels +7.6%,
  the sensor's own scale error; truth-feed residue 0.44%,
  its cause measured). Mode A (dead reckoning): max
  908.23 m — 30 minutes of real gyro drift. Mode B: median
  9.02 m, final 9.55 m, but max 804.08 m from one 45 s
  burst of wild fixes (no outlier rejection — never needed
  against synthetic noise), and the CoG channel, sound at
  yard scale, poisoned the heading on 5 m fix baselines
  (max 172.1°). The yard channels do not transfer and v5
  stands as the yard estimate; the warts are measured and
  left in.
  **V2 (Nov 14, his order): the three fixes** —
  `estimator_real_v2.py`: a 25 m outlier gate with
  re-acquisition (8 consistent refused fixes + a
  correction cap of gate + distance travelled; the
  troubleshooting record runs gate-alone lock-out →
  frozen-receiver fooling → cap), a 30 m CoG baseline
  gate, and wheel scale 0.9282 calibrated on the
  post-window stretch. Same window re-graded: max
  804.08 → 57.87 m, mean 33.34 → 8.97 m, median 9.02 →
  7.51 m; all 31 wild fixes refused, one re-acquisition
  at t=552 s; CoG silent (0 fires) and heading max still
  180° — a position story. **Phase 2** —
  `estimator_real_phase2.py`: the fixed estimator, gates
  unchanged, on NCLT 2013-02-23 (scale re-measured
  0.9277): median 8.77 m held, but a 93 s GPS outage plus
  a biased fix stretch met a heading drifted past 90° —
  max 430.23 m, re-acquisitions at t=1512/1532 s
  recovered position to ~9 m. Plain-words method:
  `HOW-TO-public-sensor-data.md`. **V3 (Nov 15, his order): the compass heading
  channel** — every earlier build read only the IMU's
  gyro column; v3 reads all ten columns and adds the
  tilt-compensated magnetometer heading the estimator
  never had (slow blend, gain 0.05 at the fix cadence;
  |B| calm-band gate; offset and band fit on the same
  held-out calibration stretches, IMU rows fetched by
  `data/fetch_v3_data.py`; wiring checked on held-out
  data first — offsets −8.99°/−7.81°, calm-sample
  median errors 4.27°/3.23°). Day 1: max 57.87 →
  21.84 m, heading 180 → 16.6°. Day 2: heading
  131.9 → 22.0°, max 430.23 → 156.31 m. **V3b, rung 2 —
  the freshness rule** (a GPS row is a witness once;
  the diagnosis found the loop re-blending one stale
  row ~37 times through day 2's 93 s row gap, anchoring
  the estimate while the vehicle drove on): day 2 max
  → **84.29 m**, median 3.87 m, the outage reduced to a
  ~57 m plateau with prompt re-acquisition; day 1
  unchanged in substance (max 21.84 m, heading 16.6°).
  The acceptance test stated before building passes on
  both days; the named open item carried forward is a
  ramping receiver at day 2's end (residuals 6 → 91 m
  inside the gate, recording ends mid-capture) — a
  fix-stream integrity monitor is future work.
  **V3c (Nov 15, his order on Beulah's judgement): the
  fix-stream integrity monitor** —
  `estimator_real_v3c.py`, `estimator_real_v3c_phase2.py`:
  the monitor adds up the last 10 accepted fixes'
  corrections as arrows; a net pull of 42.93 m or more
  declares the stream WALKING and GPS blending stops
  (wheels/gyro/compass carry on) until 8 offered fixes
  in a row land back inside the 25 m gate. Constants
  derived from the held-out calibration stretches only
  (`v3c-monitor-derivation.py`; stretches' GPS rows
  fetched by `data/fetch_v3c_data.py`): window 10 fix
  ticks = lowest worst honest net pull (21.46 m),
  threshold = twice that, release = REACQ_K's 8. The
  derivation found the stretches carry bad-stream
  episodes up to full capture of the estimate, so the
  constants are fit to honest-class corrections only;
  and it refuted consistency as a gate (honest
  consistency reaches 0.92–1.00 — this vehicle's dead
  reckoning drifts systematically), so net pull alone
  declares. Day 1: monitor silent, every statistic
  identical to v3b (max 21.84 m, median 3.46 m,
  heading 16.6°) — no false fire, burst not mistaken
  for a walk. Day 2: one declare, at t=1740 s, 13 s
  after the ramp's onset marker (t=1727 s), 6 fixes
  held, no release (the walk runs off the end of the
  data); max 84.29 → **57.32 m** (the new peak is the
  outage plateau, a different named event), ramp-era
  final 81.94 → 37.03 m, median 3.87 m and heading
  22.0° unchanged; chart `real-data-error-v3c.png`.
  Both rung aims pass; the acceptance test still
  passes on both days.

## Standing records (in the parent files folder)

- `questions-list-nov13.md` — the working review plan (13 sections).
- `definitions-plain-words-nov13.md` — every term in plain words.
- `frobi-repo-senior-review-and-weekend-plan-nov13.md` — the senior
  review of this repo and the packaging plan.
- `bio-ai-method-statement-nov13.md` — his AI-as-tool method
  statement (model wording, awaiting his voice).
- `ideas-bank-nov12.md` — ideas keep landing here under the freeze.

## The loop legs (Nov 17, 2026 — his order: complete the loop)

- `wiser-run1/` — Wiser Run 1, first real-scale build (206 x 157 m
  frame, his survey). Both gates, bays 23–26, Bay 24 footprint
  back-in at FROBI standard. Entry preset 140/1546, A* 116/1294,
  back-up 21 steps straight, exit A 275/6098 (61 grade steps),
  exit B gate-shut = no path, sweep peak articulation 39.7 deg,
  min clearance 4.50 m at the entrance gate post. Positions are
  v1 placements — fine-tune + measurement list in its README.
- `frobi-wiser-drive-v2/` — the between-site drive rebuilt on
  HIS route (the Yard A street -> the avenue; four lights along
  the avenue; the roundabout, 2nd exit). Straight line 3.41 km verified; road 4.60 km ESTIMATE;
  out A 351 s / B 426 s, return A 346 s / B 421 s, round trip B
  847 s. v1 (Maps route) kept unchanged on file.
- The loop build itself — FROBI out -> drive -> Wiser -> dwell ->
  return -> FROBI home, one chained run — is the next build, now
  that both legs run.

- Nov 17 (late): `wiser-run2/` — **Wiser Run 2**, the yard rebuilt on his
  own drawn line (template: `his-drawing-template-nov17.jpg`). One road,
  backwards L, east lane by the trees; past the bays (~1/2), stop ~2/3,
  back in turning right across the apron into the EMPTY bay; pull out,
  south, foot west up the grade to the pad gate. Verified grade (a):
  entry 137/1458 (A* 84/1140 across the apron), back-in 103/1150,
  pull-out 127/1334, exit 104/1363; sweeps 31.1 / 35.7 / 14.0 deg, all
  under his 50 line; gate-shut = no path; doctored total FAILs. Run 1's
  layout superseded; its machinery proof stands. Add later: painted-path
  layer, bay/gate measurements.

## The STOP fix (Nov 29, 2026 — his order, deferral lifted)

- `frobi-map-run2-stopfix-nov29.py` / `.png` — the tape-corrected map
  with ONE change: the STOP moves west 17 m, (67, 45) → (50, 45), the
  middle of his Nov 13 ground-truth band (~15–20 m further west in the
  deeper lot in front of the bays). The tape file is not overwritten.
  `stop-fix-run-nov29.py` re-runs the finish end-to-end on both maps:
  controls reproduce the record digit-for-digit (preset 91/897, exit
  142/1504); on the shifted map the preset passes (108 steps, cost
  1067, peaks unchanged), the back-up runs 45.88 m as one straight
  reverse, combo PASS, grass 0, curb 0. The whole-segment footprint
  flag on the back-up's final steps pre-exists identically on the
  unshifted build (frame-edge corners as the rig centres on the bay
  point) — decomposed in `stop-fix-change-record-nov29.md`, which is
  the record of this fix. Grade (a).