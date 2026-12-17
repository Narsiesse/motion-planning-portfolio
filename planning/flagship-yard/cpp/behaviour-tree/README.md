Family: Gate decision tree — the behaviour layer · Relatives: Python `python/behaviour-layer-run2-tree.py`; C++ this folder; the behaviour-tree and state-machine versions live in the working folders; Questions in the tree build's own README, in the working folders · Map: ../../MAP.md

---
# FROBI behaviour decision tree — C++ port

`behaviour-tree.cpp` ports the Run 2 decision-tree build:
the entering rig versus the exiting rig at a known yard's
gate, judged at 25 timings under three behaviours — the
courteous gate wait, the city horn, and the full ladder
(highway horn, last-safe-point stop, walk-over). Wave 2,
item #7 of `../BUILD-PLAN-nov14.md`.

## Python twin

- `../../layers/behaviour-layer-run2-tree/behaviour-layer-run2-tree.py`
  — the build being ported. Its ground truth governs:
  *"Entry driver sees a exit driver already part way
  through exit — [entry] waits for exit vehicles to go
  passed gate. If exit driver sees entry driver entering:
  exit driver honks with city horn, and if entry driver
  does not stop, exit driver uses highway horn and stops
  and gets out to calmly communicate with entry driver.
  It is in both drivers' best interest to avoid a
  collision."*

Machinery ported line by line from the twin's own chain:

- `behaviour-layer-run2.py` — the rectangle geometry
  judges (`pose_rects`, `rect_poly`, `poses_dist`,
  `point_rect_dist`), the behaviour tree (`decide`,
  `run_behaviour`), the driven cost, and the independent
  checker (`check_behaviour`).
- `behaviour-layer-run2-coop.py` — the gate hold (the
  entering rig's pose with its trailer placed on the
  driveway behind it, fence-parallel).
- `frobi-map-run2.py` — `rect_corners` and the yard
  constants; `run2-tuned-preset-nov13.py` — the
  fence-line frame (`line_along`) behind the release
  rule: **the entering rig is released when the exiting
  combo has PASSED THE GATE — every corner of both
  rectangles west of the gate foot's line (step 161)**,
  not at the cooperative build's target-reach (step 173).

## Target vs actual

Targets recorded from the Python build; "actual" is
this port's own run, captured in `cpp-output.txt` and
diffed line by line against a fresh run of the Python
original, captured in `python-output.txt`.

| Measure | Python target | C++ actual | Match |
|---|---|---|---|
| Variant A — Courteous | 25/25 PASS | 25/25 PASS | exact |
| A worst separation | 0.67 m | 0.67 m | exact |
| Variant B — City horn | 25/25 PASS | 25/25 PASS | exact |
| B worst separation | 0.61 m | 0.61 m | exact |
| B pass at offset 151 (stopped pose) | 0.61 m | 0.61 m | exact |
| Variant C — Full ladder | 25/25 PASS | 25/25 PASS | exact |
| C worst separation | 0.61 m (offset 151) | 0.61 m (offset 151) | exact |
| **Total** | **75 of 75 PASS** | **75 of 75 PASS** | **exact** |
| Gate-pass release step | 161 (centres 152) | 161 (centres 152) | exact |
| Last safe point (every ladder timing) | the target, step 173 | the target, step 173 | exact |
| Static touch window on the wide line | poses 132–167 | poses 132–167 | exact |
| Post finding (entering trailer) | −0.94 m at step 20 | −0.94 m at step 20 | exact |
| Robustness — drive-on contact offsets | 111, 121, 131, 141, 151 | 111, 121, 131, 141, 151 | exact |
| Regression A / B / C waits | 0 / 5 / 5 (person 0.58 m) | 0 / 5 / 5 (person 0.58 m) | exact |
| Fakes — doctored total | FAIL, reported 1717 vs measured 1707 | FAIL, reported 1717 vs measured 1707 | exact |
| Fakes — recorded D replay / fresh no-tree D | FAIL at t=165 | FAIL at t=165 | exact |

The full stdout diff (155 C++ lines against the
Python build's 165) shows **no numeric or verdict
difference anywhere**. The only missing lines are the
ten listed under "Not ported" below.

## What is computed vs what is baked

Computed in C++ from the same functions as the twin:
the gate-pass step, the static margins, the post
finding, the joint checker and trace discipline, the
port's own `check_behaviour` on both rigs' timelines
(it stands inside every variant's verdict, as in the
Python), all three variant sweeps, the last-safe-point
search, the robustness test, the regression, and the
fakes.

Baked as data: the pose sequences themselves — the
tuned entry line, the standing F7-6 exit, the wide
line, the hold poses, the gate hold, the post, and
Scenario C's person track, exported at full double
precision by `export_data.py` into `frobi_data.h`.
The path *generation* upstream (the map build and its
raster, the tuned preset/exit knob searches, the
wide-line build) is not re-run in C++; that is the
data-driven split Wave 2 item #8 of the build plan
prescribes. The exporter cross-checks nothing
silently: if the Python originals change, re-run it
and the header — and this port's numbers — move with
them.

## Not ported (stated plainly)

- **The driven-judge lines** — six at offset 151
  ("Offset 151, variant … driven judge: …") and one
  inside each regression scenario. They need the
  tuned exit build's corner scan, the post run's post
  scan and seam scan, and the map's continuous route
  checker (`judge_driven` in the port build). They are
  print-only: no variant verdict, separation, or
  target number in this build depends on them. The
  portable remainder of that section — variant C's
  final entry port-checked against our rig parked at
  the target (PASS, total 897) — **is** ported and
  matches.
- **The picture** (`behaviour-layer-run2-tree.png`).
  Matplotlib stays with the Python twin.

## Build and run

Linux (verified here, g++ 13, clean under `-Wall`,
runs in ~0.4 s):

```sh
g++ -std=c++17 -O2 -Wall -o behaviour-tree behaviour-tree.cpp
./behaviour-tree
```

Mac:

```sh
clang++ -std=c++17 -O2 -o behaviour-tree behaviour-tree.cpp
./behaviour-tree
```

Re-export the data after any change to the Python
originals:

```sh
python3 export_data.py   # writes frobi_data.h + python-output.txt
```
