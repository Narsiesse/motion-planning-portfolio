Family: Tuned preset and the combo checker / evaluator · Relatives: Python `python/run2-tuned-preset-nov13.py`; C++ this folder; Questions in the tuned preset build's own README, in the working folders · Map: ../../MAP.md

---
# FROBI Combo Checker / Evaluator — C++ Port

The code that takes a driven or planned combo path and grades it: full
tractor + trailer footprint rectangles at every step, the articulation
(fold) angle, grass and curb/fence contacts, and clearance margins.
Ported faithfully from Python to C++17 — same map, same constants, same
judges, same numbers. Not a redesign.

## Python twins

| C++ | Python original |
|---|---|
| `checker-evaluator.cpp` (map + checker machinery) | `../../layers/frobi-map-run2.py` |
| `checker-evaluator.cpp` (tuned preset + true-geometry judge) | `../../layers/run2-tuned-preset-nov13.py` |

Checker style follows the project's checker builds
(`../../layers/checker-on-turn/`): a second pair of eyes —
it does not trust the planner, the preset, or the report; it
re-adds everything itself and says PASS or FAIL with the reason
named.

Not ported: the matplotlib pictures (`run2-tuned-routes-nov13.png`,
`run2-tuned-bend-zoom-nov13.png`). They stay with the Python twin.

## What it grades

The input path is the **tuned preset (trial 217 winner)** on the Run 2
map, rebuilt in the port from the same knobs (alignment arc R10 to the
fence heading −12.07°, parallel run, bigger turn R20, south leg
x = 113, Run 2's tail unchanged). The port then runs:

- `check_continuous` — starts/ends at the right points, every segment
  clear of blocked cells (sampled every 0.1 m), length adds up.
- `turn_check` / `fold_check` — no heading jump over 45° in one step;
  no 90° of heading change inside any 5-step window.
- The true-geometry judge — tractor (6 × 2.6 m) and trailer
  (16.15 m, 53 ft; overlap 1.5 m; combo 20.65 m) rectangle corners at
  every step: signed distance to the **true straight jog fence line**
  (v6 template; the Nov 13, 16:47 ruling — fence-raster cell contacts
  are counted and named, not violations), grass / hard / curb counts,
  west-fence minimum, and the articulation peak from the trailer-follow
  model (lag 9.575 m).
- The raw Run 2 judges (`footprint_check`, `combo_check`) for the
  record, exactly as the Python prints them.

Standing rules carried over unchanged: articulation is judged against
the **50-degree line** (peaks reported as measured; fold alone never
fails a low-speed yard path below the line), and **grass and curb are
the HARD lines**.

## Target vs actual

Targets are the Python originals, re-run for this check
(`true_judge`, `bend_peak`, `footprint_check`, `combo_check` on the
tuned preset). Actuals are this C++ build, compiled with
`g++ -std=c++17 -O2 -Wall` (clean, no warnings) and run on the same
path.

| Measure | Python (target) | C++ (actual) | Match |
|---|---|---|---|
| Steps | 91 | 91 | ✅ |
| Length | 89.725623 m (89.73) | 89.725623 m (89.73) | ✅ exact |
| Cost | 897 | 897 | ✅ |
| Route checker / turn / fold | True / True / True | True / True / True | ✅ |
| Route articulation peak | 29.239763° @ step 88 (29.2°) | 29.239763° @ step 88 (29.2°) | ✅ exact |
| Entry+bend articulation peak | 15.056668° @ step 33 (15.1°) | 15.056668° @ step 33 (15.1°) | ✅ exact |
| Trailer-tail clearance to jog fence line | 2.877620 m (2.88 m) | 2.877620 m (2.88 m) | ✅ exact |
| Grass / hard / curb contacts (true judge) | 0 / 0 / 0 | 0 / 0 / 0 | ✅ |
| Fence-raster contacts (not violations) | 3 | 3 | ✅ |
| West fence line minimum | 0.182853 m | 0.182853 m | ✅ exact |
| True-geometry verdict (NO ISSUES) | True (PASS) | True (PASS), exit 0 | ✅ |
| Raw footprint judge | ok=False, first fail step 1 (fence-raster at the gate = Finding 2) | ok=False, first fail step 1 | ✅ |
| Raw combo judge | ok=False, worst 29.239763°, grass 0, curb 0 | ok=False, worst 29.239763°, grass 0, curb 0 | ✅ |

**Match status: FULL MATCH** — every target number reproduced,
including all floating-point measures to six decimal places. The raw
judges' `ok=False` results are the Python's own recorded behaviour
(they grade against the stepped fence raster at the gate — Finding 2);
the port reproduces them as-is rather than "fixing" them.

Porting notes (the only places the languages differ in mechanics, none
in results): Python's `round()` is half-to-even, so the port uses a
half-to-even rounding helper wherever the Python rounds a count or a
total (arc/straight point counts, the preset cost); Python set
membership becomes hashed cell ids; Python `None` trailer poses become
empty optionals.

## Build and run (Mac)

```sh
clang++ -std=c++17 -O2 -Wall checker-evaluator.cpp -o checker-evaluator
./checker-evaluator
```

(On this VM the same build was verified with
`g++ -std=c++17 -O2 -Wall`.) Exit code is 0 when the true-geometry
judge passes (NO ISSUES), 1 otherwise.
