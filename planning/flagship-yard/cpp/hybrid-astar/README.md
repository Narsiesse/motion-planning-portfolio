Family: Hybrid A* — planner finds the turn · Relatives: Python twin (planner-finds-the-turn, both variants) in the working folders only; C++ this folder; Questions `docs/questions-list-nov13.md`, the Nov 14 addendum (Hybrid explain-back) · Map: ../../MAP.md

---
# Hybrid A* — "planner finds the turn" — C++ port

## What this is

A faithful C++17 port of the FROBI (Yard A) Hybrid A* combo-planner
build — the planner that searches with steering motion primitives
(heading states, straight = cost 10, 45-degree arc = cost 14, at
least 10 straights between arcs) for a drivable route to a goal,
judged afterwards by the trailer model (articulation, trailer
corners, grass, curb) against the driver's preset.

One source file, `hybrid-astar.cpp`, carrying both Python builds,
selected by a command-line argument (see below).

## Python twins

- Base build: `../../layers/planner-finds-the-turn/planner-finds-the-turn.py`
  — goal = STOP cell; then goal = cell AND facing north; then the
  job (facing leg + line-up and back-up reverses, checked, not
  planned — this planner has no reverse move).
- Straight-trailer variant: `../../layers/planner-finds-the-turn-straight-trailer/planner-finds-the-turn-straight-trailer.py`
  — the goal additionally demands the last 10 m driven straight
  north, so the trailer arrives straight at STOP.

The two Python files share everything except the planner's goal:
the variant's state adds a fifth component, `run` (consecutive
steps in the goal heading), and its goal test adds
`run >= goal_straight`. Called without `goal_straight`, `run` stays
0 and the search is step-for-step the base build's — which is
exactly how the variant's own Stages 1 and 2 call it. The C++ port
keeps that structure: one search function, both flows.

## Target vs actual

| Build | Target (Python, recorded) | Actual (this port) | Match |
|---|---|---|---|
| Base, Stage 2 (facing north) | 54 steps, cost 556, arrives folded 47.5° | 54 steps, cost 556, arrival articulation 47.5° | YES |
| Base, Stage 1 (bare goal) | 53 steps, cost 530, ends facing E | 53 steps, cost 530, ends facing E | YES |
| Base, whole job | 88 steps, cost 896 | 88 steps, cost 896 | YES |
| Straight-trailer, Stage 3 | 63 steps, cost 646, arrival articulation 0.0° | 63 steps, cost 646, arrival articulation 0.0° | YES |
| Straight-trailer, whole job | 97 steps, cost 986 | 97 steps, cost 986 | YES |

Match status: **full match — the complete printed output of the
C++ program is byte-for-byte identical to the Python output for
both builds** (every stage, every judge verdict, the preset's
156.82 m / 1568, the baked preset's 168 / 1668 / 34.9°, all six
checker fakes failing as expected, all controls passing). Verified
by running both Python files and both C++ modes and diffing the
outputs line by line.

One catch during verification, kept for the record: the first C++
run agreed on every number except the *step* of the straight
route's worst articulation (C++ said step 32, Python step 54 —
both 47.5°). Two steps peak within a hair of each other, and the
tie turned on the last bit of the angle arithmetic: Python's
`math.radians`/`math.degrees` multiply by the precomputed
constants pi/180 and 180/pi, while the first port computed
`x * pi / 180` in two operations. The port now multiplies by the
same precomputed constants everywhere, and the outputs are
identical. Speed, for scale: each C++ mode finishes in ~10–20 ms;
the Python builds take ~20 s wall-clock (most of it plotting setup).

## Not ported

- The matplotlib drawing at the end of each Python file
  (`draw_three` / `draw_four`). Under the Agg backend it produces
  no output and no printed number depends on it, so nothing in the
  results changes. Everything else — map, preset, planner,
  footprint/turn/fold/flow judges, trailer model, route checkers,
  the six fakes and the controls — is ported.

## Build and run (Mac)

```sh
clang++ -std=c++17 -O2 -Wall hybrid-astar.cpp -o hybrid-astar
./hybrid-astar            # base build: bare goal, facing goal, job
./hybrid-astar straight   # straight-trailer variant
```

(On the Linux box it was built and verified with
`g++ -std=c++17 -O2 -Wall`, zero warnings.)

## Standing limits (from the Python, unchanged)

The planner plans the tractor only, forward only; the trailer is
a judge, not planned. Grass is no-drive by design. The checker
checks the model, not the real yard — the north turn, the fence
line, PC's spot and the parking lot at STOP are model guesses.
The 50° articulation figure is a working line to judge against,
not a wall; the measured peaks are reported as measured.
