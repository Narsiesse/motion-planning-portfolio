# Can It Fit? — Yard Planning and Validation

New here? Start with MAP.md — every build and its relatives, one table.

Build-out status: STAGE-LADDER.md — the 11-stage ladder, stage by stage.

## What this is

A simulation motion-planning project built on one real, known yard
("Yard A" — a site the driver knows from work; site details are
anonymized in this repo). Ground truth is the driver's own experience:
a hand-set preset of a manoeuvre he has watched real tractor-trailer
combinations make in that yard. Planners (A*, Hybrid A*) are measured against that preset,
and every result is graded by an **independent checker**: the planner
proposes, the checker verifies, and where the model disagrees with the
measured yard, the model is fixed and the correction kept in the
record. The stack follows SEE → KNOW WHERE YOU ARE → DECIDE → DO; this
repo covers DECIDE (the planner), its checker, the follower (DO), a
behaviour layer, and a first localization layer (KNOW).

The project is built to answer one question: *Can I take a bounded
planning problem, understand the existing code, make a useful change,
test it, and explain the result well enough for an engineer to
review?*

## Why this yard, in my words

I know this yard from work. I have watched trucks do this manoeuvre,
and I know it fits, because it gets done. The question was never
whether it can be done. The question was whether a planner could find
the same line I would find — and whether a checker, one that does not
take the planner's word for anything, could prove the line was good.
That is why this yard. It is not a puzzle I invented. It is a place
I work.

## The layers

- **Map** — `python/frobi-map-run2.py`: the corrected yard map
  (226 × 95 m frame, one open paved lot, a 20 × 10 m island, the gate,
  start and stop points, the target bay). The map was resurveyed after
  the first version's geometry was found wrong; the correction is part
  of the record, not hidden.
- **Planner (DECIDE)** — `python/run2-comparison-nov13.py` and the
  tuned builds: preset 99 steps; A* finds a cheaper line that clips
  the island; a tuned preset (91 steps, cost 897) stands as the yard's
  preset; the standard exit line runs 180 steps, cost 1741, clearing
  the gate post by centimetres on the true road line.
- **Checker** — an independent evaluator (footprint, articulation,
  grass, curb) that grades every line the planner or the driver
  proposes. Planner and checker never share a verdict path.
- **Follower (DO)** — look-ahead tracking of the plan: biggest error
  3.77 m on the exit loop, final error 0.21 m.
- **Behaviour** — `python/behaviour-layer-run2-tree.py`: a decision
  tree written from driver practice for the one-in-one-out gate
  encounter (hold, horns, stop, walk over and talk). 75 of 75
  simulated encounters PASS. The standing rule is hard no-hit + wait:
  conflicts resolve by waiting, never by pricing a closer pass.
- **Localization (KNOW)** — `python/localization-run2-v5.py`: dead
  reckoning corrected by position fixes, landmarks, a fence line, and
  a two-line corridor. Adopted estimate (v5): max error 1.42 m, mean
  0.30 m, final 0.07 m against ground truth.

## Layout

- `python/` — the Python builds (planner set, behaviour tree,
  localization v5, the Days 19–23 cost-change notebook and its script
  twin).
- `cpp/` — C++ ports of the same builds, each verified against its
  Python twin (see the status table below).
- `ros/` — a ROS 2 package housing the planner and checker as
  separate nodes.
- `docs/` — the working review questions, a plain-words definitions
  list, and the method statement.

## C++ / ROS status (honest, as of Nov 14, 2026)

Builds exist **before** their teaching sessions, by design: each port
was built and verified first; the explainer and accuracy review with
the author come after.
An independent pass on Nov 14, 2026 recompiled and re-ran the C++
builds from scratch: **8 of 8 CONFIRMED** against the Python targets.

| # | Build | Verified against Python | Status |
|---|-------|------------------------|--------|
| 0 | `cpp/cpp-first-step/` — toy-yard A* cost change | Exact (costs 178 / 208 / 214) | Built, verified. |
| 1 | `cpp/run2-astar/` — yard A*, preset, back-up, exit | Exact (99/979, 27/342, 44/442, 142/1520, 74/832) | Built, verified. |
| 2 | `cpp/checker-evaluator/` — footprint/articulation/grass/curb judge | Match to 6 decimals | Built, verified. |
| 3 | `cpp/follower/` — look-ahead tracker | Match (biggest 3.77 m, final 0.21 m) | Built, verified. |
| 4 | `cpp/localization-v5/` — adopted estimator | Exact (max 1.42, mean 0.30, final 0.07) | Built, verified. |
| 5 | `cpp/hybrid-astar/` — Hybrid A*, both variants | Output byte-for-byte identical | Built, verified. |
| 6 | `ros/ros2-frobi/` — ROS 2 planner + checker nodes | Compiled and running on a VM (ROS 2 Jazzy); plan-check loop verified in Gazebo | Built, verified. Nav2 integration in progress. |
| 7 | `cpp/behaviour-tree/` — decision-tree decider | Exact (75/75 PASS) | Built, verified. |
| 8 | `cpp/standing-lines/` — both standing exit lines, graded | Exact match, both lines | Built, verified. |

## Running it

- **Python:** each file in `python/` runs standalone
  (`python3 run2-comparison-nov13.py`); the notebook opens in Colab
  (File → Upload notebook → Run all). Each build's own README in the
  working archive carries its full record.
- **C++:** each folder in `cpp/` has a README with the exact build
  and run commands (`g++`/`clang++ -std=c++17 -O2`) and the target
  numbers its output must reproduce.
- **ROS 2:** `ros/ros2-frobi/README.md` carries the build commands
  for a clean Ubuntu 24.04 machine (colcon workspace; planner and
  checker nodes; launch file included).

## How I work

I work as the guide: I state the point — the yard, the rule, the
scenario — and the AI implements. Then everything gets verified,
reproduced, and graded: a prediction before the run, the grade after,
the misses standing. The method runs in a fixed order: question the
requirement, delete what does not earn its place, simplify,
accelerate, automate last. The assistance is
labelled openly on every change. The result is the argument.

And it does not end at the grade. When the results come back, the
questioning starts again: was that good or bad, why did it happen,
how can we improve it, what gets tweaked next. The next version
starts from what the grade exposed — the yard planner is on its
ninth version for exactly that reason. A grade is not a finish
line here. It is the input to the next question. That statement lives at
`docs/bio-ai-method-statement-nov13.md`.

## Limitations

- **Simulation only.** No real vehicle, no sensor data; every number
  is a model number graded against the model's own ground truth and,
  where stated, against measurements taken in the real yard.
- **ROS 2 / Gazebo / Nav2 status (Dec 14, 2026).** The ROS 2 package
  compiles and runs on a VM, and the plan-check loop is verified in
  Gazebo (Job 1 closed). Nav2's Smac Hybrid A* has been benchmarked on
  the yard map; broader Nav2 integration is in progress, not complete.
- **Localization v5 is an adopted estimate, not a solved problem.**
  It stands as the best estimate until a physical measurement is done
  in situ. The project's own 1.0 m max-error bar is **unmet**
  (v5 max: 1.42 m) and that failure stays on the record.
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

## Verification & Testing

The flagship builds were verified in **SITL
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
- **Unit tests.** `tests/` holds a pytest suite that runs
  the included planner scripts themselves and grades the numbers
  they print (planner costs at three grass prices, the
  checker's pass/catch lines, the Day 8 inflation cases) —
  16 tests, one command (`python3 -m pytest tests/`), and
  CI re-runs them on every push once the repo is live.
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
