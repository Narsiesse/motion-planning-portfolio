Family: Run 2 yard comparison — preset, A*, back-up, exit loop · Relatives: Python `python/run2-comparison-nov13.py` on `python/frobi-map-run2.py`; C++ this folder; Questions `docs/questions-list-nov13.md` §4 · Map: ../../MAP.md

---
# Run 2 yard A* — C++ port

## What this ports

A faithful C++17 port of the FROBI Run 2 comparison build — same map,
same logic, same costs, not a redesign.

Python twins (in `../../layers/`):

- `frobi-map-run2.py` — the Run 2 map module (the corrected yard:
  lot polygon, road band, grass island, car-park patch, building with
  the B7 bay notch, docked/staging/dropped trailers, parked combo,
  fence and jog, the blocked set, and Run 1's judges — footprint,
  turn, fold, combo/trailer, checkers, edge distance).
- `run2-comparison-nov13.py` — the comparison build (the preset, the
  back-up STOP → B7, A* START → STOP, the exit loop, A* B7 → gate,
  and the Days 17–18 follower on the loop).

Ported: all of the computation above, including the map raster, the
A* planner, the route builders, the judges and checkers, and the
follower. Not ported: the matplotlib pictures (`frobi-map-run2.png`,
`run2-routes-nov13.png`) — drawing only, no numbers in them.

Python semantics mirrored on purpose:

- The A* open list pops `(f, counter, cell)` exactly like `heapq`,
  counter tie-break included, so the C++ finds the same *path*, not
  just the same cost.
- Route cost uses Python's round-half-even (`py_round`), as do the
  point counts in the straight/arc builders.

## Build and run (Mac)

```sh
clang++ -std=c++17 -O2 run2-astar.cpp -o run2-astar
./run2-astar
```

Also verified with `g++ -std=c++17 -O2 -Wall` — compiles clean, no
warnings. Output of the verification run is saved as `cpp-output.txt`.

## Verification — target vs produced

Targets are the numbers recorded from the Python build (re-run and
confirmed against the current Python files on the day of the port).

| Measure | Python target | C++ produced | Match |
|---|---|---|---|
| Preset path | 99 steps, 97.95 m, cost 979 | 99 steps, 97.95 m, cost 979 | ✅ exact |
| A* START → STOP | 27 steps, cost 342 | 27 steps, cost 342 | ✅ exact |
| A* articulation peak | 71.2° (at step 13) | 71.2° (at step 13) | ✅ exact |
| Back-up STOP → B7 | 44 steps, 44.18 m, cost 442 | 44 steps, 44.18 m, cost 442 | ✅ exact |
| Exit loop | 142 steps, cost 1520 | 142 steps, cost 1520 | ✅ exact |
| Exit A* B7 → gate | 74 steps, cost 832 | 74 steps, cost 832 | ✅ exact |

Beyond the required numbers, every other printed verdict also
matches the Python run: the preset's peak articulation (34.9°),
grass/curb corner counts for every route, all checker PASS/FAIL
lines, the back-up grid rendering (44 steps, cost 456), the exit
loop's leg spans, and the follower on the loop (150 steps, biggest
error 3.77 m at step 26, final error 0.21 m, reached the gate).

### Three naming differences, all below the printed precision

These are step *labels* on tied values, not number differences:

1. **Preset, per-part bend peak.** Both builds put the bend peak at
   34.9°. Python's per-part readout names step 28; the C++ names
   step 18. In Python's arithmetic the articulation at steps 18 and
   28 ties exactly, and its tuple-`max` picks the later index; in
   the C++ the step-28 value lands a hair (≤1 ulp) below step 18's,
   so the first reaching wins. Both builds' main combo judge —
   which uses a strict comparison — names step 18 in *both*
   languages.
2. **Exit loop, combo peak.** Both builds put the peak at 79.0° and
   agree it is first reached at step 25 (the over-50 readout is
   step 25 in both). Python's strict argmax names step 87, whose
   value prints the same 79.0°; in the C++ arithmetic step 87's
   value lands a hair below step 25's instead. Same tie story as 1.
3. **One trailer corner coordinate** in a diagnostic line prints as
   `62.266216480935746` (C++) vs `62.26621648093574` (Python) — a
   1-ulp difference (~10⁻¹⁴ m) in an intermediate of the
   trailer-follow chain. No judged count or verdict is affected.

Root cause of 1–3: the two languages' `hypot`/`atan2` chains round
the last bit differently on a handful of intermediate values. The
logic, the map, the paths and every cost are identical; forcing the
labels to agree would mean fudging, so they are recorded instead.

