Family: The follower — look-ahead tracking (the DO layer) · Relatives: Python twin inside `python/run2-comparison-nov13.py`; C++ this folder; Questions `docs/questions-list-nov13.md` §3 (Days 17–18 follower items) · Map: ../../MAP.md

---
# FROBI follower — C++ port

`follower.cpp` ports the Days 17–18 look-ahead follower
used on the Run 2 comparison exit loop.

## Python twin

The direct Python source is:

- `../../layers/run2-comparison-nov13.py` — builds
  the 142-step exit-loop plan from the same seven
  waypoints, converts each cell to its centre point, and
  runs `follow(PLAN_PTS, 2)`.
- `../../layers/frobi-map-run2.py` — supplies the
  pose convention: x east, y north, and cell centres at
  `(x + 0.5, y + 0.5)`.

The related tuned-exit Python build,
`run2-tuned-exit-nov13.py`, uses the same follower
function with a different, smoothed continuous plan.
This delivery ports the comparison-exit follower first,
as specified; the tuned plan is not substituted for
the comparison plan here.

## What was ported

- The greedy eight-direction plan builder and the exact
  Run 2 loop waypoints.
- `nearest_waypoint`, `dist_to_plan`, `plan_heading`,
  `turn_toward`, and `follow`.
- The tracking checker, including its teleport test and
  repeated worst/average calculation.
- The Python constants and behaviour, unchanged:
  speed 1.0, steer limit 0.3 rad per step, maximum 500
  steps, stop within 0.6 m, push 0.2 m north per motion
  step, initial heading north, and look-ahead 2.
- The follower's Python error definition, unchanged:
  each mark's error is the distance to the look-ahead
  target point selected by `dist_to_plan`.

## Target vs actual

The Python comparison build was run again during this
port, and the C++ program was compiled and run against
the same plan.

| Measure | Python target | C++ actual | Status |
|---|---:|---:|---|
| Exit-loop plan | 142 steps, cost 1520 | 142 steps, cost 1520 | Match |
| Follower steps | 150 | 150 | Match |
| Biggest error | 3.77 m at step 26 | 3.77 m at step 26 | Match |
| Biggest-error leg | north-east up the apron | north-east up the apron | Match |
| Reached gate | YES | YES | Match |
| Final error | 0.21 m | 0.21 m | Match |
| Average error | 2.24 m | 2.24 m | Match |
| Tracking checker | PASS | PASS | Match |

**Match status: MATCH** at the precision reported by
both programs.

For reference, the tuned-exit's separate Python target
is biggest error 2.56 m and final error 0.24 m over its
149-step plan. Those numbers belong to that different
plan and are not claimed for this comparison-exit port.

## Build and run

Verified here with:

```sh
g++ -std=c++17 -O2 -Wall follower.cpp -o follower
./follower
```

On the Mac, from this folder:

```sh
clang++ -std=c++17 -O2 -Wall follower.cpp -o follower
./follower
```

Expected output:

```text
PLAN (his exit loop): 142 steps, cost 1520
FOLLOWER on the exit loop, look-ahead 2: took 150 steps
  biggest error 3.77 m at step 26, on the north-east up the apron
  reached the gate: YES; final error 0.21 m
  tracking checker: PASS - worst error 3.77 m and average 2.24 m re-measure the same
```
