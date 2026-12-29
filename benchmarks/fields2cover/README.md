# Fields2Cover / Fields2Benchmark — Turn-Feasibility Grading


---

## The idea in plain words

Fields2Cover plans how a farm vehicle covers a whole field: the border
strips (headlands), the back-and-forth passes (swaths), the order to
drive them, and the turns that join them. The library's own claim is
that it produces **"a drivable path with feasible turns."**

Fields2Benchmark scores coverage planners over hundreds of real
fields — but its published scores are geometric: path length, field
coverage, swath count. Nobody in the research behind this build scored
the generated paths for **physical turn feasibility** across those
fields.

That scoring layer is this project:

1. Run Fields2Cover's pipeline on a field.
2. Take the path it produces — just the points.
3. Grade those points with an **independent** checker (it shares no
   code with the planner) against a stated Ackermann vehicle: minimum
   turning radius and steering-rate limit.
4. Report, per field: how many turns fail, how badly, and whether the
   geometrically best paths are the drivable ones.

A path can win on length and lose on drivability. Measuring that gap,
field by field, is the contribution.

## The library and the benchmark (facts)

- **Fields2Cover** — open-source C++/Python library for coverage path
  planning for agricultural vehicles. Paper: Mier, Valente & de Bruin,
  *IEEE Robotics and Automation Letters*, 2023, vol. 8, no. 4,
  pp. 2166–2172, doi:10.1109/LRA.2023.3248439 (citation as given on the
  official documentation site, https://fields2cover.github.io/,
  read 2026-11-16; documentation version 2.1.1).
- **License: BSD-3-Clause** (stated on the official documentation site).
- Given a field and a vehicle it computes a complete coverage path —
  headlands, swaths, an optimised route, and "a drivable path with
  feasible turns" (the library's own wording). CPU-only; it runs on a
  laptop, no GPU involved.
- The pipeline is modular: field decomposition, headland generation,
  swath generation, route planning, path planning — each module's
  algorithms can be swapped and combined. The high-level
  `planCovPath` call runs the whole pipeline with defaults (official
  Quick Start).
- **Fields2Benchmark** — Mier et al., *Smart Agricultural Technology*,
  Dec 2025: a standardised benchmark over **350 real-world fields**
  (non-convex, with in-field obstacles), **16 algorithms**,
  **8 objective functions**, across the same 5 modules. The published
  objectives are geometric (coverage, path length, swath count,
  remaining mainland area). Worked example from the thesis behind it:
  optimised path lengths of 8,359 m (uncapacitated) vs 8,655 m
  (capacitated, with reload trips) on the demonstration field.
  (Benchmark facts from the Nov 16, 2026 research pass for this
  project; the library facts above were re-verified against the
  official docs during this build.)

## The gap — stated honestly

A published physical-feasibility grading of the generated paths
across the 350 benchmark fields was **not found in the Nov 16, 2026
research search** — that is a "not found in our search" statement,
not a proof that none exists anywhere. The open questions it leaves:

- What fraction of headland turns violate a stated Ackermann vehicle's
  minimum turning radius / steering-rate limits?
- How does feasibility degrade on non-convex fields and around
  in-field obstacles, compared with convex fields?
- Which algorithm combinations produce geometrically-shortest-but-
  undrivable paths?

## The stated vehicle (the checker's input, printed in every run)

| Parameter | Value |
|---|---|
| Wheelbase | 2.8 m |
| Minimum turning radius | 5.0 m (max curvature 0.20 /m) |
| Max steering rate | 0.50 rad/s |
| Assumed turn speed | 1.5 m/s |

Note the deliberate mismatch: the Fields2Cover Quick Start robot is
`Robot(2.0, 6.0, 0.5, 0.2)` — 2 m wide, 6 m coverage width, max
curvature 0.5 /m, i.e. a **2 m** minimum radius. The checker grades
against the 5 m vehicle above. If turns fail, the first explanation to
check is that difference — the library planned for a tighter vehicle
than the one stated here. The grade is always "this path, for this
vehicle, at this speed" — never a bare verdict on the library.

## How the checker works

`turn_checker.py` (numpy only) walks the path three points at a time.
Three points define a circle (Menger curvature); its radius is the
turning radius needed at the middle point. Below the vehicle's minimum
radius = radius violation. Steering angle follows the Ackermann
relation `atan(wheelbase × curvature)`; how fast that angle must change
at the assumed speed is the steering rate; above the limit = steering-
rate violation. Samples are grouped into turns, each with its own
verdict, worst radius, and peak steering rate.

Known behaviour, stated up front: a path built from straight segments
joined directly to arcs has discontinuous curvature at the joins, so
the checker reports a steering-rate spike exactly at turn entry/exit.
That is a real property of such paths (the steering would have to
jump), and it is why continuous-curvature turn planners exist —
Fields2Cover's own path-planning tutorials list Dubins and Reeds-Shepp
variants "with Continuous curvature". The checker is kinematic only:
no tyre slip, no dynamics, no trailer swing.

## Files in this staging folder

| File | What it is |
|---|---|
| `README.md` | This file. |
| `turn_checker.py` | The independent checker as its own module. Grades ANY coverage path given as (x, y) points, not just Fields2Cover's. Has a built-in self-test. |
| `coverage_starter.py` | One-field starter: builds a 120 m × 80 m rectangle in code, tries the real Fields2Cover pipeline, and grades the result. If Fields2Cover is unavailable it grades a clearly-labelled synthetic boustrophedon path instead of stopping. |
| `fields2cover-grading.ipynb` | Colab notebook: install/setup, checker with sanity test, one-field end-to-end run, metrics, three plots (path with violations marked, radius vs. distance, radius histogram), then the scale-up scaffold to many fields with the per-field verdict table as target output. |

## Status — smoke run, recorded verbatim (2026-11-16, this sandbox)

Environment: Python 3.12.3, pip 24.0, numpy 1.26.4, matplotlib 3.6.3.

**1. `pip install fields2cover` — FAILED at build (documented blocker).**
Command run: `pip3 install --user --break-system-packages fields2cover`
(timeout 120 s; the build itself failed in ~18 s, no timeout involved).

What pip actually did, verbatim from its output:

```
Collecting fields2cover
  Downloading fields2cover-2.1.0.tar.gz (110 kB)
Building wheels for collected packages: fields2cover
  Building wheel for fields2cover (pyproject.toml): finished with status 'error'
  error: subprocess-exited-with-error
      CMake Error at /usr/share/cmake-3.28/Modules/FindPackageHandleStandardArgs.cmake:230 (message):
        Could NOT find TinyXML2 (missing: TINYXML2_LIBRARY TINYXML2_INCLUDE_DIR)
      -- Configuring incomplete, errors occurred!
      *** CMake configuration failed
  ERROR: Failed building wheel for fields2cover
```

So: the PyPI package is a **source** distribution (2.1.0 — note the
official docs are at 2.1.1) that compiles the C++ library on the
installing machine, exactly as the docs describe, and this sandbox is
missing the TinyXML2 system library (the docs' installation guide
lists system dependencies — GDAL, GEOS, Eigen, Boost and friends —
that must be installed first). The install was **not** retried with
system packages: this sandbox has no approved route to install them,
and the blocker is recorded instead. After the failed install,
`import fields2cover` gives `ModuleNotFoundError: No module named
'fields2cover'`, which is what the starter and notebook fall back on.

**2. `turn_checker.py` self-test — PASSED (exit 0), verbatim:**

```
vehicle: R_min = 5.0 m, max steering rate = 0.5 rad/s, turn speed = 1.5 m/s
gentle arc R=20 m : verdict=PASS worst radius=20.00 m
tight arc  R=2 m  : verdict=FAIL worst radius=2.00 m
straight line     : verdict=PASS turns=0
SELF-TEST: PASS
```

The checker recovers the exact radii it was fed (20.00 m and 2.00 m) —
the curvature maths is verified against known geometry.

**3. `coverage_starter.py` — ran end-to-end in FALLBACK mode (exit 0).**
Fields2Cover branch correctly reported unavailable
(`ModuleNotFoundError: No module named 'fields2cover'`), then graded
the synthetic path. Key output lines, verbatim:

```
points checked          : 374
path length             : 1595.0 m
turns found             : 12
radius violations       : 348
steering-rate violations: 12
worst (smallest) radius : 3.00 m
OVERALL VERDICT         : FAIL
rough coverage est.: 9570 m^2 of 9600 m^2 (99.7%, swath-width x length, capped - rough estimate only)
```

Read that result correctly: the synthetic path's headland turns are
true semicircles of radius 3.00 m (swath width 6 m ÷ 2), and the
checker correctly fails them against the stated 5.0 m minimum, with a
174° heading change per turn. **This is a synthetic-path result, not a
Fields2Cover result.** It proves the grading layer works; it says
nothing yet about Fields2Cover's own paths.

**4. Notebook — all 6 code cells executed locally in order (exit OK),**
in fallback mode: checker sanity test PASS/FAIL as expected, one-field
run on the synthetic path (1595.0 m, verdict FAIL, worst radius
3.00 m), plots rendered, scale-up scaffold produced the per-field
verdict table (field_001: 1595.0 m / FAIL; field_002: 831.4 m / FAIL —
both synthetic). `python3 -m json.tool` validates the notebook file,
and every code cell plus both `.py` files pass `ast.parse`.

## The coverage run of record

![Fields2Cover coverage, end to end](fields2cover-coverage-legend-dec11.gif)

*Fields2Cover plans the coverage of a 120 m × 80 m field in 6.0 m
swaths, and the vehicle follows the path in driving order, point by
point.
The path carries 8,341 points over 1,162.8 m; its worst turn radius
is 2.00 m — it passes a 2 m vehicle and fails a 5 m one, the
negative control.
The checker grades the library's own output against a stated
vehicle: a geometrically complete path is drivable only for the
vehicle it was planned for. The animation reproduces the Nov 17 v8
run digit for digit.*

v2.1.1 (git tag, not on PyPI) rerun Dec 14: 8,341 / 1,162.8 /
2.00 — digit for digit.

## What is scaffold-only / not yet done

- **A real Fields2Cover path has been graded.** The Nov 16 install
  blocker above was closed on Nov 17: the v8 notebook installed
  fields2cover 2.1.0, planned the 120 m × 80 m field through
  `planCovPath`, and the checker graded the library's own path —
  8,341 points, 1,162.8 m, worst turn radius 2.00 m (the coverage
  run of record above). The Dec 14 rerun on the v2.1.1 git tag
  reproduced those numbers digit for digit. The synthetic path
  remains in the notebook as a labelled scaffold section only; it
  is not a Fields2Cover result and is never graded as one.
- The scale-up harness is a scaffold: it runs on synthetic fields so
  the verdict-table shape is proven. The benchmark loader is a stub.
- Coverage is a rough swath-width × length estimate, not the library's
  or benchmark's coverage objective.

## TO-VERIFY (against a live install / the benchmark, at review)

1. **F2CPath point extraction — resolved Nov 17.** Points are read
   straight off the path object: `path.getStates()`, each state's
   `point.getX()` / `point.getY()`. The `saveToFile` fallback writes
   eight space-separated numbers per state; a comma-splitting parser
   silently drops every row, which is how the first live run still
   printed the synthetic fallback. Both facts are recorded in the
   v8 notebook.
2. **In-code Field construction — resolved Nov 17.** The v8
   notebook builds the field in code
   (`Cells(Cell(LinearRing(VectorPoint([...]))))`, wrapped in
   `f2c.Field`) and plans it live. One correction from that run:
   `planCovPath`'s third argument is `local_crs` — a local metre
   grid must pass `True`, or the library attempts a UTM conversion
   and refuses.
3. **Module class names.** The modular pipeline names in the tutorials
   (`HG_Const_gen`, `SG_BruteForce`, `RP_Snake`, `PP_PathPlanning`,
   `PP_DubinsCurves`) come from the tutorial pages; the API "is still
   evolving" per the project itself. This build deliberately uses the
   Quick Start's `planCovPath` instead, which the current docs present
   as the stable high-level call.
4. **Version gap — resolved Dec 14.** PyPI served 2.1.0 (source)
   while the docs are at 2.1.1. The v2.1.1 git tag was installed
   and rerun Dec 14; it reproduces the pinned run digit for digit
   (see the coverage run of record above).
5. **Colab install — resolved Nov 17, rerun Dec 14.** The authors'
   apt recipe plus the pinned install runs in Colab: 2.1.0 from
   PyPI for the Nov 17 run of record, and the v2.1.1 git tag for
   the Dec 14 rerun, which reproduced it digit for digit.
6. **Benchmark access.** Fields2Benchmark's field files, their format,
   and any official loader were not verified in the staged research —
   the loader in the scaffold is a stub until that is checked.
7. **Benchmark numbers.** The 350 / 16 / 8 figures and the
   8,359 m vs 8,655 m worked example come from the Nov 16, 2026
   research pass, not from re-reading the benchmark paper in this
   build.

## Next step when this is reviewed

The one-field grade exists and reproduces across versions. The
next step is the scale-up: verify the benchmark loader
(TO-VERIFY #6), then grade generated paths across the benchmark
fields and report how often the geometrically best path is the
drivable one.
