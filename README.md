# Can It Fit? — Yard Planning and Validation

**Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt — Faint, Still, Rare: night, winter, small animals (36 of 50).** 
Release v1.0.1, archived at DOI: [10.5281/zenodo.25333962](https://doi.org/10.5281/zenodo.25333962)

**Method — VRG: Verify, Reproduce, Grade.** Predictions are registered before a run, the run is reproduced, and the result is graded against the prediction — misses stand, and a fired gate is a finding, never a bypass. Every planner here is measured by an independent checker, not by its own output.

Research note: `RESEARCH-NOTE.md` — headline intensity finding, quantified outcomes, dead ends.


Verify the checker in minutes: `python3 benchmarks/fields2cover/turn_checker.py` (self-test: gentle arc PASS, tight arc FAIL at 2.00 m, straight PASS). Flagship checker: `planning/flagship-yard/cpp/checker-evaluator/`, tests `planning/flagship-yard/tests/test_frobi_checker.py`.

New here? Start with `planning/flagship-yard/MAP.md` — every build and its relatives, one table.

## What this is

A simulation motion-planning project built on one real, known yard
("Yard A" — a site I know from work; site details are
anonymized in this repo). The ground truth is my own
experience: a hand-set preset of a manoeuvre I have watched real
tractor-trailer combinations make in that yard. Planners (A*, Hybrid A*) are measured
against that preset, and every result is graded by an **independent
checker** — the planner proposes, the checker verifies, and where the
model disagrees with the measured yard, the model is fixed and the
correction is kept in the record. The stack follows SEE → KNOW WHERE
YOU ARE → DECIDE → DO; this repo covers DECIDE (the planner), its
checker, the follower (DO), a behaviour layer, and a first
localization layer (KNOW). It was not a random yard. I chose a
bounded one on purpose — one geofenced yard — in the industry's
term, a small operational design domain (ODD) — a problem small
enough to build a planner against and check end to end.

The map used throughout this work — perceive, locate, decide, act — comes from the same lectures, which set the hand-built pipeline against end-to-end learning. This work stays on the pipeline side: every planner here can show its working.

## Why this yard, in my words

I chose a yard I already knew from the driver's seat. A manoeuvre I
have watched real tractor-trailer combinations make is ground truth
no simulation can argue with — and I was new to this process, so the
yard was my reference: the one part of the project I never had to
take on trust. I measured it myself, and every line the planner
draws answers to that measured place. The question the yard asks is
the question of the whole project: can a planner find the route an
experienced driver already knows is there — and can a checker prove
it, end to end, over a 9,987.4-metre route? When the planner
disagreed with the yard, that experience let me say with complete
conviction the planner was wrong — and the correction stayed in the
record. The points come first, from the ground. The code follows.

![The flagship yard round trip](flagship-route-gif-v25-legend-dec15.gif)

*A truck marker drives the round trip: out of the first yard from bay
seven, along the fence road and the road between the yards to the
second yard, in at its far entrance, around the yard and back into its
bay, out at the near exit, and home by the same road to the first
yard's gate.
39.5 seconds on the card. The first yard's legs are the planner's
recorded route (279.1 m of recorded yard path); the road between the
yards and the second yard's geometry are drawn from the driver's
ground truth, not surveyed.
The yards are shown without names or locations; the 9,987.4 m round
trip the checker passed is the measured route, not the drawing's
scale.*

## The layers

- **Map** — `planning/flagship-yard/python/frobi-map-run2.py`: the corrected yard map
  (226 × 95 m frame, one open paved lot, a 20 × 10 m island, the gate,
  start and stop points, the target bay). The map was resurveyed after
  the first version's geometry was found wrong; the correction is part
  of the record, not hidden.
- **Planner (DECIDE)** — `planning/flagship-yard/python/run2-comparison-nov13.py` and the
  tuned builds: preset 99 steps; A* finds a cheaper line that clips
  the island; a tuned preset (91 steps, cost 897) stands as the yard's
  preset; the standard exit line runs 180 steps, cost 1741, clearing
  the gate post by centimetres on the true road line.
- **Checker** — an independent evaluator (footprint, articulation,
  grass, curb) that grades every line the planner or the driver
  proposes. Planner and checker never share a verdict path.
- **Follower (DO)** — look-ahead tracking of the plan: biggest error
  3.77 m on the exit loop, final error 0.21 m.
- **Behaviour** — `planning/flagship-yard/python/behaviour-layer-run2-tree.py`: a decision
  tree written from driver practice for the one-in-one-out gate
  encounter (hold, horns, stop, walk over and talk). 75 of 75
  simulated encounters PASS. The standing rule is hard no-hit + wait:
  conflicts resolve by waiting, never by pricing a closer pass.
- **Localization (KNOW), labelled by test** - five separate tests, LOC-A to LOC-E (table below; full record in `localization/LOCALIZATION-LABELS.md`). LOC-A yard estimator v5 (`planning/flagship-yard/python/localization-run2-v5.py`): max error 1.42 m, mean 0.30 m, final 0.07 m against ground truth, miss vs its own 1.0 m stretch bar standing. LOC-B offset injection, LOC-C GPS-outage EKF, LOC-D synthetic EKF and LOC-E particle filter are separate tests with separate bars - never combine their numbers with LOC-A.

### Localization labels (LOC-A to LOC-E)

No bare localization numbers. Every number carries label, build,
bar, source, verdict. Five tests, five questions; combining them
is the named error this table prevents.

| Label | Test | Numbers | Bar | Verdict |
|---|---|---|---|---|
| LOC-A yard estimator v5 | Yard estimate vs taped/surveyed witnesses | max 1.42 m, mean 0.30 m, final 0.07 m | max <= 1.0 m stretch bar | MISS on max, stands |
| LOC-B offset injection | Fixed shift injected into believed position | 0.30 m passes all directions; 1.42 m north pass, east/west/south fail | registered prediction | PASS; injected offset, not estimator error |
| LOC-C GPS-outage EKF | Odometry EKF + gate vs raw GPS, scripted drift/stale/loss | 0 waits vs 22 raw, max moving error 0.62 m | max moving error <= 1.5 m, all 8 bars | PASS |
| LOC-D synthetic EKF | EKF vs dead reckoning/GPS-only, synthetic unicycle | nominal RMS 0.212 m, dropout endpoint 0.171 m, gated outlier RMS 0.207 m | RMS < 0.5 m, dropout endpoint < 1.0 m | PASS |
| LOC-E particle filter | Particle filter, synthetic landmark map | PF500 RMS 0.133 m, global PF2000 late RMS 0.111 m | registered RMS bars | PASS |

Fences: LOC-A is measured yard geometry; LOC-B/C/D/E are
simulation/model tests. No hardware claim. LOC-A miss does not
contaminate LOC-C/D/E passes; they do not erase it. Count 36/50
and graded loop 9,987.4 m unchanged. LOC-A/D source JSONs not
yet filed: record-verified grade (b). LOC-B/C/E grade (a).
Full record: `localization/LOCALIZATION-LABELS.md`.

## Areas

- **Planning** — `planning/flagship-yard/` — motion planning: the FROBI
  yard planner, the Wiser build, and the chained loop (9,987.4 m,
  checker PASS).
- **Perception** — `perception/` — the detector ladder
  (`lidar-detector-ladder/`), the Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt edge-case programme
  (`bib-faint-still-rare/`), and the detection and transfer-learning
  studies: detector arms, calibration, conformal prediction, edge-case
  evaluation.
- **Localization** — `localization/` — estimation (EKF and its noise
  study) and scan matching, on synthetic data and on KITTI.
- **Control** — `control/` — PID control and a simulated PID yard-tracking exercise (`closed-loop-yard/`; not one of the earned closed-loop claims named under Verification & Testing).
- **Validation & the checker** — carried inside the work, the way the
  field carries it: the independent checker and the test suite live
  with the planner in `planning/flagship-yard/` (checker-evaluator,
  `tests/`), every project carries its own graders, and the method
  documents live in `docs/`. Verification against the checker rules
  (trailer corners on grass or curb, articulation angle, cost
  re-addition), regression testing (CHECK 1 reproduces the earlier
  record exactly), and ground-truth validation (the tape arc — the
  model graded against the measured yard).
- **Simulation** — the simulation notebooks and the sim-first cycles
  inside `planning/`, and open-loop evaluation (recorded data replayed
  and graded offline) across `perception/`: scenario-based test suites.
- **Benchmarks & comparisons** — `benchmarks/`: Nav2/Smac,
  Fields2Cover, CommonRoad — the same validation loop run across other
  planners, plus the vendor-model evaluations.

## Layout

- `planning/flagship-yard/python/` — the Python builds (planner set, behaviour tree,
  localization v5, the Days 19–23 cost-change notebook and its script
  twin).
- `planning/flagship-yard/cpp/` — C++ ports of the same builds, each verified against its
  Python twin (see the status table below).
- `planning/flagship-yard/ros/` — a ROS 2 package housing the planner and checker as
  separate nodes.
- `docs/` — the working review questions, a plain-words definitions
  list, and the method statement.

## C++ / ROS status (honest, as of Dec 18, 2026)

Builds exist **before** their teaching sessions, by design: each port
was built and verified first; the explainer and accuracy review with
me come after.
An independent verification pass on Nov 14, 2026 recompiled and
re-ran the C++ builds from scratch: **8 of 8 CONFIRMED** against the
Python targets.

| # | Build | Verified against Python | Status |
|---|-------|------------------------|--------|
| 0 | `planning/flagship-yard/cpp/cpp-first-step/` — toy-yard A* cost change | Exact (costs 178 / 208 / 214) | Built, verified. |
| 1 | `planning/flagship-yard/cpp/run2-astar/` — yard A*, preset, back-up, exit | Exact (99/979, 27/342, 44/442, 142/1520, 74/832) | Built, verified. |
| 2 | `planning/flagship-yard/cpp/checker-evaluator/` — footprint/articulation/grass/curb judge | Match to 6 decimals | Built, verified. |
| 3 | `planning/flagship-yard/cpp/follower/` — look-ahead tracker | Match (biggest 3.77 m, final 0.21 m) | Built, verified. |
| 4 | `planning/flagship-yard/cpp/localization-v5/` — LOC-A adopted yard estimator | Exact (max 1.42, mean 0.30, final 0.07) | Built, verified. |
| 5 | `planning/flagship-yard/cpp/hybrid-astar/` — Hybrid A*, both variants | Output byte-for-byte identical | Built, verified. |
| 6 | `planning/flagship-yard/ros/ros2-frobi/` — ROS 2 planner + checker nodes | Compiled and running on a VM (ROS 2 Jazzy); plan-check loop verified in Gazebo | Built, verified. Nav2 Smac Hybrid A* benchmarked Dec 14 (FAIL 0.43 m short, same checker); broader integration in progress. |
| 7 | `planning/flagship-yard/cpp/behaviour-tree/` — decision-tree decider | Exact (75/75 PASS) | Built, verified. |
| 8 | `planning/flagship-yard/cpp/standing-lines/` — both standing exit lines, graded | Exact match, both lines | Built, verified. |

## Running it

- **Python:** each file in `planning/flagship-yard/python/` runs standalone
  (`python3 run2-comparison-nov13.py`); the notebook opens in Colab
  (File → Upload notebook → Run all). Each build's own README in
  this repository carries its full record.
- **C++:** each folder in `planning/flagship-yard/cpp/` has a README with the exact build
  and run commands (`g++`/`clang++ -std=c++17 -O2`) and the target
  numbers its output must reproduce.
- **ROS 2:** `planning/flagship-yard/ros/ros2-frobi/README.md` carries the build commands
  for a clean Ubuntu 24.04 machine (colcon workspace; planner and
  checker nodes; launch file included).

## Method — VRG

Every build runs the same loop: **VRG — Verify, Reproduce, Grade.**
Predictions are registered before a run; the run is reproduced; the
result is graded against the prediction, and misses stand. A fired gate
is a finding, never a bypass. Per-change records carry the requirement,
the prediction, the change, the result, the test, the assistance, and
the limit. Method documents
live in `docs/`.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

## How I work

AI is my tool, and I say so plainly. I set the goals and the constraints from the real yard; the AI generates the options and writes the code; I run it, check every result against an independent checker or the ground truth, and make the final decisions. Every change in this repo is recorded — what I asked, what changed, what the test showed, and where AI helped.

This is a proven way of working, not a shortcut. GM's engineers used generative design the same way and got a seat bracket 40% lighter and 20% stronger — the AI proposed, the engineers chose and validated. Wharton professor Ethan Mollick used AI the same way writing his book *Co-Intelligence*: stuck on a passage, he had the AI generate sample paragraphs for ideas, used none of them word-for-word, and decided the final text himself — and he states the AI's contribution openly in the book.

I do not apologize for working this way. It makes me more productive, and it is how I am learning to be a junior motion-planning engineer.

The lectures supplied a working maxim — tuning is an art. This programme treats it literally and fences it: every tuning change is a prediction, registered before the run and graded after it.

Every run is preceded by a smoke test: a small, fast sample that must demonstrate the pipeline is workable and productive before full compute is committed, so a defect costs minutes rather than a full run. Once a procedure has been proven by hand, it is automated end to end — build, run, and grade — rather than repeated manually. Both practices were learned from the work itself and are applied with VRG on every build in this repository.

A second discipline was learned gradually alongside it: the Algorithm — question the requirement, delete, simplify, accelerate, and automate last. It was earned piece by piece against the work, not adopted on day one.

## Stack map

Full ledger, for reviewers who want receipts.

Verification grades: (a) ran here, output in hand; (b) pieces checked, seam untested; (c) transcribed from a trusted tested source, unrun by me.

### Planning — `planning/flagship-yard/`

- Flagship yard-planning line (Run 2): A* / preset / back-up / exit-loop
  comparison, tuned preset, C++ checker-evaluator and follower, Hybrid A*
  — grade (a) at the desk; the scan-clean code, outputs, test suite
  and CI in `planning/flagship-yard/` are in this repository.
- Days 19–23 cost change (Python + C++ twin) — (a).
- Simulated PID yard-tracking exercise (`control/closed-loop-yard/`) — (a) both sides on the run of record; a simulation exercise, not counted among the earned closed-loop claims (CARLA bench, ROS plan-check).
- Fields2Cover v8 coverage build (in `benchmarks/`) —
  (a): clean run reproduced, 8,341 points, 1,162.8 m, worst radius 2.00 m.

### Behaviour — `planning/flagship-yard/`

- Behaviour-tree trio (Python + C++): all three forms 75/75 PASS — (a)
  (staged line; scan-clean code in `planning/flagship-yard/`).

### Localization — `localization/`

- EKF project + explainer — (a); EKF noise / NIS study — (b).
- Scan matching (ICP/NDT) — (a); scan matching on KITTI — desk
  verification recorded in its note.
- Localization v5 (flagship line): worst case 1.42 m — the 1.0 m bar is
  **unmet and stands on the record** — (a).

### Perception — `perception/`

- Object detection (CNN) — (a); YOLO fine-tune — (b); LiDAR 3D detection
  study — (a) at desk, one element (c) as noted in its note.
- The detector ladder, prep → train → fullscale: prep and train — (a);
  full-train machinery — (a) at desk, the full run itself not closed;
  fullscale local edition — (a); fullscale pod v2 (parallel-fetch patch)
  — (b), fetch field-proven Dec 1, run in progress.
- Levers and graders, all with predictions registered before the run:
  beam thinning — (a), B1/B3 held, **B2 missed, standing**; threshold
  sweep — (a), **misses S3/S4/S5/S7 stand in the result**; cap fix,
  accuracy grader, sequence, persistence, tracking, Kalman tracking,
  track bridging, prediction, composed system run — (a); system run
  harness and peak decode — (b) as delivered, run records filed;
  copy-paste augmentation — (b), full run unrun.
- nuScenes line (mini / union / v2 / fine-tune / lever 3 / GT-sampling)
  — (a) each, except mini: (a) seam, (b) data path, per its note.
- SSL pretraining — **(a) CLOSED Dec 1**: S1/S2 held, held-out ratio
  0.5631 vs the 0.80 bar.
- CADC frozen-test trip — (a): graded on the frozen test split, once.

### Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt — `perception/bib-faint-still-rare/`

*Faint, Still, Rare: night, winter, small animals.*

An edge-case detection research programme: can a detector be made to see
the faint, the still, and the rare — the animal at the roadside at night —
when the benchmark corpora barely contain the class?
36 of 50 graded. Headline intensity result: Paired ablation on identical actor placements: vehicle coincident share 22/480 live → 276/480 muted → 372/480 zeroed; Wilson 95% intervals non-overlapping, Cohen's h 1.29–1.72; leakage audit 75 drives, zero duplicates.
Pedestrians barely moved on mute (9/330 → 15/330). Intervals are
reported descriptively — paired cluster bootstrap by frame is the
named formal upgrade. Full statistics in
`RESEARCH-NOTE.md`.

- Arm 1 (residual presence, GAP) — (a). Arm 2 (persistence) — (a).
  Arm 3 / Stage 3 (residual persistence) — (a) **as a graded negative**,
  closed Dec 1.
- Fence-break Lane 1 (camera-trap teacher, zero-shot on CADC cameras) —
  (a) run; **mechanics FAIL stands**; the frozen test was not touched.
  Lane 2, Lane 1B, the Sequence and the Stationarity lines were each
  built, run and graded against kill criteria stated in advance;
  their records live in `perception/bib-faint-still-rare/` —
  `lane2-build/`, `lane1b-build/`, `sequence-build/`,
  `stationarity-build/`.
- FLIR census — **(a) COMPLETE Dec 1** (v2 notebook, both summaries).
  Korean wild-boar census — (a), completed Dec 1. Dataset-fix and
  harvest censuses — (b) per their records.

### Benchmarks & vendor-model evaluation — `benchmarks/`

- AutoE2E capstone: machinery — (a); both arms reproduced within
  thousandths of the published values, and the reproduction surfaced
  a checkpoint defect, documented for the upstream project: the nuPlan
  checkpoint was saved in an older format with its metrics fingerprint
  missing, so the trainer accepts a file the evaluator rejects.
- CommonRoad audit + truck re-grade — (a). NAVSIM / NAVHARD — (b),
  synthetic smoke. Alpamayo / AlpaSim and Qwen drive claim ledgers —
  desk reviews, claims fenced to what was checked.

## Why this problem, why this method

Breadth chose the problem; constraints produce the proof. My path here sampled widely before it specialized — a Four-Year General BA in English Language and Literature (University of Waterloo, 2004), construction, then years driving fuel trucks on night roads. That sampling is why this portfolio aims where it does: winter, night, and wildlife edge cases are a wicked learning environment in David Epstein's sense (*Range*, 2019) — rules shift, feedback is noisy, and narrow drilling builds certainty without skill. The faint, still, rare animal at the roadside is visible first from the driver's seat; the programme exists because the road showed the problem before the benchmarks did.

The proof side runs on constraints, deliberately (David Epstein, *Inside the Box*, 2026): predictions registered before runs, frozen tests, named gates, one variable per change. Each build precludes the familiar path and promotes a specific new rule, so the search is forced rather than habitual. Grades stand as graded; the count is whatever is finished — 36 of 50 studies graded, the programme in progress, holes named rather than hidden. Breadth never substitutes for the depth gate; it selects the problem, and VRG supplies the evidence.

## Limitations

- **The flagship yard is simulation only.** No real vehicle drives
  it; its numbers are model numbers graded against the model's own
  ground truth and, where stated, against measurements taken in the
  real yard. The perception work is separate: open-loop evaluation on
  recorded sensor data (CADC, KITTI, nuScenes), replayed and graded
  offline — no vehicle is controlled by it.
- **ROS 2 / Gazebo / Nav2 status (Dec 14, 2026).** The ROS 2 package
  compiles and runs on a VM, and the plan-check loop is verified in
  Gazebo (Job 1 closed). Nav2's Smac Hybrid A* has been benchmarked on
  the yard map; broader Nav2 integration is in progress, not complete.
- **Localization v5 is an adopted estimate, not a solved problem.**
  It stands as the best estimate until a physical measurement is done
  in situ. The project's own 1.0 m max-error bar is **unmet**
  (v5 max: 1.42 m) and that failure stays on the record.
- **C++ ports are built and verified** (see the status table);
  my study pass over them continues alongside the work.
- The yard is one known site, anonymized. Conclusions are yard-sized,
  not fleet-sized.

## Future work (one line each)

- Perception (SEE): simulation-first sensor-like reports feeding the
  localization layer, instead of truth.
- Gazebo: extend the verified plan-check scene; Nav2 integration
  (in progress) is the current lane.
- Second yard in detail: the between-site drive and the second
  site's quadrant, currently at survey stage.
- Localization v8: the adopted estimator re-graded on taped
  measurements from the yard itself.

**CMP — two-truck platooning (concept).** A platoon running a round
trip between two yards known to the driver, approached the same way as
the flagship line: ground truth first, a planner second, an
independent checker last.

![CMP platooning concept visualization](cmp-platooning-vision-v6-legend-dec11.gif)

*Concept visualization: two trucks hold even gaps on a round trip
between two sites, out and back on the same road.
The drawing is a mock-up at card scale; the sites are illustrative
and carry no measurements.
CMP is future work — a visualizer of intent, not a measured route;
the true sites await the driver's ground-truth
measurement.*

## Verification & Testing

The flagship yard builds were verified in **SITL
(software-in-the-loop)** against a simulated vehicle in a
simulated yard. The layers are not yet integrated into one
closed loop; the closed-loop claims earned so far are the
CARLA bench verification cycle and the ROS plan-check loop,
each named where it is claimed.
The rungs above SITL (hardware-in-the-loop, live deployment)
are named in `docs/verification-and-sitl.md` and are **not
claimed**.

- **Independent checker.** The planner proposes; a separate
  checker verifies — re-adding every step's cost, judging
  footprint, articulation, grass and curb. Planner and
  checker never share a verdict path, and the checker's
  catches (doctored totals, jumping routes, angled back-ups)
  are kept as **negative tests**: a failure once caught stays
  caught.
- **Unit tests.** `planning/flagship-yard/tests/` holds a pytest suite that runs
  the included planner scripts themselves and grades the numbers
  they print (planner costs at three grass prices, the draft
  checker's pass/catch lines, the Day 8 inflation cases) —
  16 tests, one command (`python3 -m pytest planning/flagship-yard/tests/`), and
  the CI workflow in `.github/workflows/tests.yml` re-runs them on
  every push and pull request.
- **Scenario matrix.** Behaviour is graded across a fixed
  set of scenarios, not one lucky run: the behaviour port's
  scenarios A–D (all-clear; parked combo on the road; person
  at the stop apron; one-in-one-out — whose original contact
  at t=165 stays on the record, with the baked-stop fix then
  sweeping **25 of 25** synchronizations, as does the
  cooperative build); the gate decision tree in its three
  forms (decision tree, behaviour tree, state machine) at
  **75 of 75** encounters; localization graded
  **worst-of-10-seeds** at every rung of its ladder.
- **Golden-output verification.** Each C++ port was verified
  against its Python twin's recorded output — exact matches,
  one to six decimal places, one byte-for-byte (see the
  status table above).
- **Seeded reproducibility.** Every randomized run (RRT,
  localization noise) runs off a named seed, so any result
  in the record can be re-run and re-graded digit for digit
  — and was: the headline builds were independently re-run
  and reproduced exactly before they were filed.

