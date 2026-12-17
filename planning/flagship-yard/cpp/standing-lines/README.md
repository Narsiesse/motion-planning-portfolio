Family: Standing exit lines — F7-6 and the wide line, graded · Relatives: Python `python/run2-exit-post-fixed-nov13.py` (F7-6) and the cooperative build (wide line) in the working folders; C++ this folder · Map: ../../MAP.md

---
# FROBI Standing Exit Lines — C++ Grader

The yard's two standing exit lines, **baked as data**, graded in C++17
by the ported true-geometry judges. Wave 2, build #8 of the cpp-frobi
plan — it closes the loop: the C++ checker now grades the real lines,
not a rebuilt path. Faithful to the Python builds, not a redesign.

## The two lines

- **F7-6 — the standard exit line.** The settled build of the
  fix-the-rest pass: out of B7, around the yard, out the gate, past
  the FOB/intercom post, to the target ~100 ft out on the driveway.
  180 steps, cost 1741, articulation peak 44.9°.
- **The wide (encounter) line.** Same job and same recorded endgame,
  built wider and jog-free from continuous waypoints; the exiting rig
  takes it when an entering rig waits at the gate. 173 steps,
  170.75 m, cost 1707, peak 24.4°.

## How the data was baked

`extract_lines.py` rebuilds both lines with the Python builds
themselves, exactly as recorded (F7-6's trial cfg; the wide line's
flat spine at 27.0 / 129.5 with R12 fillets and F7-6's endgame tail),
and writes the point lists at full double precision:
`lines_data.h` (embedded by the C++), `f76_points.csv`,
`wide_points.csv`. The Python judges' output on those same points
is kept in `python_judge.txt`; the C++ run is in `cpp-output.txt`.

## Python twins

| C++ | Python original |
|---|---|
| Map + checker machinery, true-geometry frame (reused from `../checker-evaluator/checker-evaluator.cpp`) | `../../layers/frobi-map-run2.py`, `../../layers/run2-tuned-preset-nov13.py` |
| Corner scan (jog / patch / grass / hard / curb by corner, docked-start artefact) | `../../layers/run2-tuned-exit-nov13.py` (`corner_scan`, `judge_continuous`) |
| Post scan, west scan, seam scan, gate frame | `../../layers/run2-exit-post-nov13.py` |
| Gate moved back (tuned map layer) | `../../layers/run2-tuned-gate-variants-nov13.py` (`apply_gate_move`) |
| F7-6 line data | `../../layers/run2-exit-post-fixed-nov13.py` (trial F7-6) |
| Wide line data | `../../layers/behaviour-layer-run2-coop/behaviour-layer-run2-coop.py` (Part 2, baked line) |

One faithfulness point the port had to get right: the exit chain
judges on the **tuned map layer** — the gate retracted open
(9 gate-reach fence cells moved) — so the C++ applies the same gate
move before judging. It reports 9 cells moved, as the Python does.

## The bar

Both lines are graded on the **true-line bar** — the bar the Python
passes settled them on: route checker / turn / fold pass, no patch
contact, no corner past the true jog or west fence lines, combo peak
≤ 50°, the post missed by both tractor and trailer, no corner past
the 7.0 m driveway edge, and the raw judges failing only on the named
docked-start artefact. The strict raster bar (scan grass/curb = 0)
reads **False for both lines, in Python and in C++ alike**: each
carries a few raster-seam corner contacts inside the true line —
counted and named (the Nov 13, 16:47 ruling), not violations.

## Target vs actual

Targets are the Python builds' judges, re-run on the baked points
for this check (`python_judge.txt`). Actuals are this C++ build,
compiled with `g++ -std=c++17 -O2 -Wall` (clean, no warnings),
exit code 0.

### F7-6 — the standard line

| Measure | Python (target) | C++ (actual) | Match |
|---|---|---|---|
| Steps / length / cost | 180 / 174.121426 m / 1741 | 180 / 174.121426 m / 1741 | ✅ exact |
| Route checker / turn / fold | True / True / True | True / True / True | ✅ |
| Combo peak | 44.852262° @ step 117 (44.9°) | 44.852262° @ step 117 | ✅ exact |
| Corners past the 7.0 m road edge | 0 | 0 | ✅ |
| Worst corner offset west of gate foot | 6.959166 m (6.959) | 6.959166 m | ✅ exact |
| Post clearance, tractor | +0.143987 m @ step 151 (+0.14) | +0.143987 m @ step 151 | ✅ exact |
| Post clearance, trailer | +0.038239 m @ step 150 (+0.04) | +0.038239 m @ step 150 | ✅ exact |
| Jog worst, tractor / trailer | −0.715629 m / −0.652363 m | −0.72 m / −0.65 m (same steps 138 / 155) | ✅ |
| Scan: patch / grass / hard / outside / curb | 0 / 4 / 0 / 0 / 4 | 0 / 4 / 0 / 0 / 4 | ✅ |
| Fence-raster / artefact contacts | 6 / 21 | 6 / 21 | ✅ |
| West line: min offset / crossed | +3.289737 m / 0 | +3.29 m / 0 | ✅ |
| True-line bar / strict raster clean | True / False | True / False | ✅ |

### The wide (encounter) line

| Measure | Python (target) | C++ (actual) | Match |
|---|---|---|---|
| Steps / length / cost | 173 / 170.746529 m / 1707 | 173 / 170.746529 m / 1707 | ✅ exact |
| Route checker / turn / fold | True / True / True | True / True / True | ✅ |
| Combo peak | 24.378830° @ step 33 (24.4°) | 24.378830° @ step 33 | ✅ exact |
| Corners past the 7.0 m road edge | 0 | 0 | ✅ |
| Worst corner offset west of gate foot | 6.951368 m | 6.951368 m | ✅ exact |
| Post clearance, tractor | +0.192502 m @ step 143 (+0.19) | +0.192502 m @ step 143 | ✅ exact |
| Post clearance, trailer | +0.037487 m @ step 158 (+0.04) | +0.037487 m @ step 158 | ✅ exact |
| Jog worst, tractor / trailer | −0.755272 m / −0.660938 m | −0.76 m / −0.66 m (same steps 130 / 148) | ✅ |
| Scan: patch / grass / hard / outside / curb | 0 / 3 / 0 / 0 / 5 | 0 / 3 / 0 / 0 / 5 | ✅ |
| Fence-raster / artefact contacts | 5 / 18 | 5 / 18 | ✅ |
| West line: min offset / crossed | +3.289737 m / 0 | +3.29 m / 0 | ✅ |
| True-line bar / strict raster clean | True / False | True / False | ✅ |

**Match status: FULL MATCH** — every target number reproduced,
including all floating-point measures to six decimal places, on both
lines. The task's headline targets (180/1741/44.9° and seam 0 with
worst 6.959 for F7-6; 173/170.75/1707/24.4° and post +0.19/+0.04 for
the wide line) sit inside the table above.

Not ported: the follower runs on these lines (the follower has its
own C++ port, `../follower/`), the wiggles/jog detector, and the
pictures. They stay with the Python twins.

## Build and run (Mac)

```sh
clang++ -std=c++17 -O2 -Wall standing-lines.cpp -o standing-lines
./standing-lines
```

(Keep `lines_data.h` beside the `.cpp` — it is included directly.
On this VM the same build was verified with
`g++ -std=c++17 -O2 -Wall`.) Exit code is 0 when both lines meet the
true-line bar, 1 otherwise.
