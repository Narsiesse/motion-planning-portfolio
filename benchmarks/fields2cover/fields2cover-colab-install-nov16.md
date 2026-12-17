# Fields2Cover — Colab Install Sequence (working around the sandbox blocker)


Written 2026-11-16, from the staged `README.md` in this folder (the
recorded smoke run), the staged notebook
(`fields2cover-grading.ipynb`), and `turn_checker.py`.

**Read this first — the honesty label for the whole file:** the
Fields2Cover library branch of this piece is **untested against a
live install**. Nobody has yet completed a successful
`import fields2cover` anywhere in this project. The sequence below
is the planned route into Colab, assembled from the library's
official documentation and the staged notebook. Each step is marked
**[TESTED LIVE]** or **[WRITTEN FROM OFFICIAL DOCS — UNTESTED]**.
Only two things in this file are tested live: the blocker itself,
and the `turn_checker.py` self-test (which needs only numpy and does
not touch the library).

---

## The blocker this sequence works around (recorded, verbatim essence)

In this sandbox (2026-11-16, Python 3.12.3, pip 24.0):

```
pip3 install --user --break-system-packages fields2cover
→ Downloading fields2cover-2.1.0.tar.gz (110 kB)     ← a SOURCE distribution
→ Building wheel for fields2cover (pyproject.toml): finished with status 'error'
→ CMake Error: Could NOT find TinyXML2 (missing: TINYXML2_LIBRARY TINYXML2_INCLUDE_DIR)
→ ERROR: Failed building wheel for fields2cover
```

Two facts drive the whole sequence:

1. The PyPI package **compiles the C++ library on the installing
   machine** — it is not a prebuilt wheel. System geometry
   libraries must exist *before* pip runs.
2. This sandbox has no approved route to install system packages,
   so the blocker was recorded, not fought. **Colab is the venue**
   because a Colab cell can run `apt-get` — which is exactly the
   step the sandbox cannot do.

After the failed install, `import fields2cover` gives
`ModuleNotFoundError: No module named 'fields2cover'` — which is
what the starter and notebook fall back on (labelled synthetic
path), and what Step 3 below must *not* produce.

---

## The sequence

### Step 0 — Open the staged notebook in Colab — [procedure, standing practice]

Download `fields2cover-grading.ipynb` **without opening it**, then
in Colab: File > Upload notebook, pick the file, Run all — but stop
after the setup cell on the first pass through, so each step below
can be watched. (CPU runtime is fine: the library is CPU-only, no
GPU involved.)

### Step 1 — System packages FIRST, via apt — [WRITTEN FROM OFFICIAL DOCS — UNTESTED]

Run the staged notebook's setup-cell apt line, which is copied from
the Fields2Cover installation guide
(https://fields2cover.github.io/):

```python
!sudo apt-get update -qq && sudo apt-get install -y -qq build-essential libgdal-dev libgeos-dev libeigen3-dev libboost-dev libtinyxml2-dev
```

Why each name is there: GDAL, GEOS, Eigen, Boost and TinyXML2 are
the system dependencies the library's installation guide and build
name; `libtinyxml2-dev` is the direct answer to the recorded CMake
failure. The guide's dependency list also brings up **OR-tools**.

⚠ **Untested, and flagged in the README (TO-VERIFY #5):** whether
this apt set is *sufficient* in Colab for the source build is not
known until someone runs it. OR-tools in particular is a
Fields2Cover dependency per the docs and may be the slow or fragile
part of the build. If the pip step (Step 2) fails on a *different*
missing package, that failure is information: record the exact
CMake error line, add the matching `-dev` package here, and re-run —
do not improvise silently.

### Step 2 — pip install (the source build) — [WRITTEN FROM OFFICIAL DOCS — UNTESTED]

```python
import sys, subprocess
r = subprocess.run([sys.executable, "-m", "pip", "install", "fields2cover"],
                   capture_output=True, text=True)
print(r.stdout[-2000:]); print(r.stderr[-2000:])
```

(This is the staged notebook's own install cell.) Expect this to
take minutes, not seconds — it is compiling a C++ library. How long
it actually takes in Colab is **untested** (README TO-VERIFY #5).

⚠ **Version gap (README TO-VERIFY #4):** PyPI served **2.1.0**
(source) to this sandbox while the official docs are at **2.1.1**.
Note which version the Colab install actually gets and write it
into the run notes — the API details in the starter were written
against the 2.1.1 docs.

### Step 3 — Import test — [the pass/fail gate; the test itself is trivial, the OUTCOME is untested]

```python
import fields2cover as f2c
print("fields2cover installed:", getattr(f2c, "__version__", "unknown version"))
```

- If this prints a version: the blocker is beaten. Record the
  version. This is the first successful import in the project —
  say so in the run notes, plainly.
- If it raises `ModuleNotFoundError`: the install did not land.
  Read the tail of the Step 2 output for the CMake error, go back
  to Step 1, and add the missing system package. The staged
  notebook handles this case by falling back to the synthetic path
  and saying so loudly — a fallback run is **not** an install
  success and must never be written up as one.

### Step 4 — turn_checker.py self-test — [TESTED LIVE — locally, 2026-11-16]

The checker is independent of the library (numpy only), so this
step validates the grading layer in the same session, before any
library path exists.

In Colab: upload `turn_checker.py` from this staging folder into
the session (Files panel), then:

```bash
python3 turn_checker.py
```

Expected output — this is the verbatim recorded local run, and it
is what a correct session must reproduce:

```
vehicle: R_min = 5.0 m, max steering rate = 0.5 rad/s, turn speed = 1.5 m/s
gentle arc R=20 m : verdict=PASS worst radius=20.00 m
tight arc  R=2 m  : verdict=FAIL worst radius=2.00 m
straight line     : verdict=PASS turns=0
SELF-TEST: PASS
```

The checker recovers the exact radii it was fed (20.00 m, 2.00 m) —
the curvature maths is verified against known geometry. (The staged
notebook carries the same checker logic copied into its own cells,
so running the notebook's checker section is an equivalent route;
the standalone file is the cleaner test.)

### Step 5 — First real library run — [WRITTEN FROM OFFICIAL DOCS — UNTESTED]

Only after Steps 3 and 4 pass: run `coverage_starter.py` (uploaded
the same way) or the notebook's one-field section. This runs the
Quick Start pipeline — `f2c.Robot(2.0, 6.0, 0.5, 0.2)`,
`f2c.planCovPath(robot, field, False)` — on the 120 m × 80 m
rectangle, then grades the path against the stated checker vehicle
(R_min 5.0 m — deliberately *not* the library robot's 2 m).

Watch for, and record, which of these fires (README TO-VERIFY #1
and #2):

- Which point-extraction route worked (`saveToFile` CSV, or one of
  the state accessors) — the tutorials do not document reading
  (x, y) points back out of a path object, so the starter tries
  several and reports the winner.
- Which field-construction route worked (`Field(Cells)`,
  `Field()` + `setField`, or the labelled random-field last
  resort).

If the starter prints the **FALLBACK** banner instead, the library
branch failed somewhere — the banner carries the exact exception.
Record it verbatim; a fallback grade is a synthetic-path result,
never a Fields2Cover result.

---

## Honesty table — what is tested and what is not

| Item | Status |
|---|---|
| The sandbox blocker (CMake / TinyXML2 failure on `pip install fields2cover`) | **TESTED LIVE** — recorded verbatim in the README, 2026-11-16 |
| `turn_checker.py` self-test (radii recovered exactly, PASS/FAIL as designed) | **TESTED LIVE** — local run, numpy only |
| `coverage_starter.py` end-to-end in FALLBACK (synthetic) mode | **TESTED LIVE** — local run; 1,595.0 m synthetic path, verdict FAIL vs the 5.0 m vehicle, worst radius 3.00 m |
| Step 1 apt line sufficient in Colab | **WRITTEN FROM OFFICIAL DOCS — UNTESTED** |
| Step 2 source build succeeding in Colab, and its duration | **UNTESTED** |
| Step 3 import succeeding anywhere | **UNTESTED** — no successful import exists yet in this project |
| Which version Colab's pip serves (2.1.0 vs 2.1.1) | **UNTESTED** (README TO-VERIFY #4) |
| OR-tools behaviour during the build | **UNTESTED** — flagged as the likely fragile point (README TO-VERIFY #5) |
| Step 5: field construction + point extraction routes | **UNTESTED** against a live install (README TO-VERIFY #1, #2) |
| Any Fields2Cover path graded | **NOT DONE** — no real library path has ever been produced in this project |

## Next step after a successful install

The first real grade: one field, the starter's rectangle, graded
and explained back at the joint review. Only after that does the
Fields2Benchmark scale-up scaffold mean anything — and benchmark
access itself (field files, format, loader) is still a stub and a
TO-VERIFY (README #6), untouched by this install sequence.

---

## The install, as it actually happened — Nov 16, 2026 (runs v1–v3)

*Added late Nov 16, while the v3 run was in flight. This section is
the piece's proof page: it records what it took to install and run
an outside research library, from source, on a fresh machine —
which is itself one of the things this portfolio piece exists to
show. Full run-by-run detail: `colab-run-nov16.md`.*

Three walls, each invisible until the one before it fell:

1. **Build wall.** PyPI serves Fields2Cover as source; the C++
   library compiles on the installing machine. In Colab this wall
   fell to the apt line (system packages first). The build
   SUCCEEDED: `Successfully installed fields2cover-2.1.0`.
2. **Missing runtime library.** The import then failed:
   `libortools.so.9: cannot open shared object file` — OR-Tools
   was present at compile time, absent at run time. The distro
   package cannot supply that file (it carries the older `.so.8`;
   Debian dropped the package in 2024). Google's pip `ortools`
   wheel carries it; linking the wheel's libraries and then
   **preloading `libortools.so.9` by its full path** made the
   library load (proven by a diagnostic cell, run Nov 16, 23:22).
3. **Generation mismatch.** With the newest OR-Tools (9.15)
   preloaded, the import advanced and failed on one symbol:
   `_ZN4absl12lts_2024011614ascii_internal8kToUpperE` — fields2cover
   was built against the **2024 Abseil generation**; 9.15 bundles
   the **2025 generation**. Fix: pin **`ortools==9.10.4067`**, the
   build generation. Verified before the v3 run: that wheel's
   `libortools.so.9` defines the exact symbol (inspected directly),
   loads under the same preload method, and the symbol resolves in
   the loaded library.

**The pinned recipe (the deliverable of this section) — the
authors' own, from their CI script
(`ci/test_python_install_ubuntu.sh`) and production Dockerfile:**
(1) apt-install their full system list (build-essential,
libgeos-dev, libeigen3-dev, libboost-dev, libtinyxml2-dev,
**libtbb-dev**, **nlohmann-json3-dev**; add libgdal-dev anywhere
GDAL is not already present); (2) install the **OR-Tools
v9.9.3963 C++ release tarball** to a permanent prefix
(`/opt/ortools`) — SHA-256 verified against the hash pinned in
`cmake/F2CUtils.cmake`; (3) build fields2cover from source with
**`CMAKE_PREFIX_PATH=<prefix>`** and
**`LD_LIBRARY_PATH=<prefix>/lib`** so the module links against
that permanent address; (4) keep the tarball's `libortools*` in
a system lib folder (their Dockerfile copies them to /usr/lib
and runs ldconfig) and import. (Superseded drafts, kept for the
record: installing libraries after a pip-sandbox build — v1–v5 —
chased one loader error at a time, because pip's isolated build
links against a temporary tree it then deletes; a pip pin of
ortools 9.10 failed on Python-version tags; the 9.10 wheel's
library was the right generation with the wrong export surface.
The lesson the recipe embodies: install the dependency FIRST,
at a permanent address, and build against it there.)

**Verdict slot — filled Nov 17, 2026, 00:34:**
`fields2cover installed:` printed in Colab: **YES — 2.1.0**,
on the v6 run (the authors'-recipe transcription; v3 had failed
on the pip pin, v4 on an undefined symbol against the 9.10
wheel's library — later named from his photos as an Abseil
str_format helper present in 9.9's library and absent from the
wheel's — and v5 was superseded unrun at his challenge in
favour of this recipe). The install half of this piece is
CLOSED. The first real library grade (section 3 printing
`path source: Fields2Cover planCovPath`) is the next line:
the first attempt reached the library and died on our
starter's `local_crs=False` (see the run report); the one-word
fix is in the v7 file and was given to him as a live-session
edit the same night.
**Grade line — filled Nov 17, 2026, 00:57:** section 3 printed
the real path (8,341 points via `getStates`, after the
space-separated-file parser bug was replaced by the direct
accessor route) and section 4 graded it: length 1,162.8 m,
worst radius **2.00 m** — the Quick Start robot's own design
limit, recovered independently — radius violations 6,291,
steering-rate failures 50, **verdict FAIL for the stated
5.0 m vehicle**, the piece's designed outcome. Full record in
the run report. This document's work is done: the install is
proven and the first real grade exists.

**Who did what (stated openly, per the project's standing
method):** every run was directed and executed by Narsiesse in
Colab — uploads, the one-character apt edit, the hand-typed
diagnostic cell, the error photographs, and the questions that
drove each next step. Diagnosis of the loader errors, the symbol
verification, and the notebook builds (v1–v3) were done by Beulah
(AI assistant), and are labelled as such here, the same way the
per-change records carry their assistance field. The claim of this
section is not "unaided" — it is that an outside library was taken
from *does not install* to *running*, the failures were diagnosed
from their actual error text, and the working recipe is written
down where the next person can use it.
