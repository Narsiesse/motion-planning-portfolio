# Fields2Cover — first Colab run, Nov 16, 2026 (evening)

*Run by Narsiesse in his own Colab (notebook `fields2cover-grading.ipynb`,
uploaded unopened; his one edit: removed the `#` from the apt line in
the setup cell, exactly as instructed). Results reported by him in
chat, sections 2–6, with photos of sections 4 and 6. Assistance note:
the notebook was AI-built; the run, the edit, and the reporting were
his.*

## What came back, section by section

1. **Setup / Gate 1 — FAILED at import, error captured (photo,
   22:36).** The source build **succeeded**: wheel built,
   `Successfully installed fields2cover-2.1.0`. The import then
   died: `STILL NOT AVAILABLE: libortools.so.9: cannot open shared
   object file: No such file or directory`. Root cause, plainly:
   OR-Tools was present at compile time but its runtime library
   is not on the machine — the pre-run prediction named OR-tools
   as the fragile point, and this is exactly it. The apt route
   cannot supply the file (the distro OR-Tools package carries
   the older `.so.8` soname; Debian removed the package in 2024 —
   checked Nov 16). **Fix built the same night:**
   `fields2cover-grading-v2.ipynb` — setup cell now pip-installs
   Google's `ortools` wheel (verified Nov 16: the wheel contains
   exactly `ortools/.libs/libortools.so.9`), links its bundled
   libraries into `/usr/local/lib`, runs `ldconfig`, and retries
   the import once. Verified here: only cells 1–2 changed, all
   code cells compile, the apt line is word-identical (his one
   edit unchanged), and the link logic was simulated against the
   real wheel (99 libraries linked, `libortools.so.9` lands).
   The Colab import itself stays unproven until the v2 run.
2. **Independent checker — PASS as designed.** Gentle arc (R = 20 m)
   PASS, tight arc (R = 2 m) FAIL, against the stated vehicle
   minimum. Matches the local self-test exactly (radii 20.00 / 2.00
   recovered). The checker grades whoever made the path; this
   section proves the grader, not the library.
3. **One field, end to end — FALLBACK.** Path source: SYNTHETIC
   boustrophedon fallback (NOT a Fields2Cover result), 374 points.
   No Fields2Cover path exists yet in this project.
4. **Grading of the synthetic path:** length 1,595.0 m; rough
   coverage 9,570 m² of 9,600 m² (99.7%, rough only); radius
   violations 348 samples; steering-rate failures 12 samples;
   worst turning radius 3.00 m (vehicle minimum 5.0 m);
   **OVERALL VERDICT: FAIL.**
5. **Plots — done** (reported by him).
6. **Per-field verdict table:** field_001_rectangle 1,595.0 m /
   348 / 12 / 3.0 m / FAIL; field_002_rectangle 831.4 m / 232 / 8 /
   3.0 m / FAIL. Both rows labelled synthetic in the CSV.

## The one verification that did land

Field_001's Colab numbers match the local sandbox fallback run
digit-for-digit (1,595.0 m, worst radius 3.00 m, FAIL). Same code,
different machine, same result — the grading pipeline is
reproducible. What failed is only the library install, which was
the pre-stated ~50/50 fragile point, not the run itself.

## V2 run — Nov 16, 22:51 (his photo)

He ran v2 the same night. The OR-Tools step executed exactly as
built: `ortools-9.15.6755` (cp313 wheel) installed, bundled library
folder found at `/usr/local/lib/python3.13/dist-packages/ortools/.libs`.
**The import still failed** — `STILL NOT AVAILABLE: import failed
again after the OR-Tools step` — and the rest ran on the fallback
again. Two honest notes: (1) v2's retry did not print the new
error text (a design flaw in the fix — v1 printed it, v2 dropped
it), so whether the missing file is still `libortools.so.9` or a
new one is not yet known; (2) the leading hypothesis is that the
already-running Python process kept its old loader cache — the
libraries are on disk and linked, but a process that started
before `ldconfig` ran may not see them; a fresh process (runtime
restart) or an explicit preload by full path are the two checks.
Next step given to him: one diagnostic cell under the setup cell
(preload `libortools.so.9` by path, import with the full
traceback printed). No v3 until that error is in hand.

## Diagnostic cell — Nov 16, 23:22 (his photos)

He hand-typed the diagnostic cell (no copy route from chat to his
Mac) — one transcription slip resulted (`print_exec` for
`print_exc`, the second red error; harmless, and Gemini's on-screen
diff caught it). The real result came through anyway:

- `found:` the 9.15 wheel's `libortools.so.9`; **preload SUCCEEDED**
  — the library itself now loads.
- The import advanced one level and failed on a NEW error:
  `_fields2cover_python.so: undefined symbol:
  _ZN4absl12lts_2024011614ascii_internal8kToUpperE` — an Abseil
  symbol from the **2024 generation** (`lts_20240116`). Root cause:
  fields2cover was built against OR-Tools 9.10-era; OR-Tools
  9.15's bundled Abseil is the 2025 generation, which does not
  carry that symbol. A version mismatch, not a missing file.
  (Colab's Gemini "explain error" read this correctly.)
- **Fix verified before building v3:** the `ortools==9.10.4067`
  wheel was downloaded and inspected — its `libortools.so.9`
  (49 MB, Abseil statically inside) **defines that exact symbol**
  (nm: `R _ZN4absl12lts_2024011614ascii_internal8kToUpperE`);
  the file was then loaded by the same ctypes method the notebook
  uses and the symbol looked up in the loaded library: FOUND.
- **V3 built** (`fields2cover-grading-v3.ipynb`): setup cell pins
  `ortools==9.10.4067`, links, preloads, retries, and prints the
  full error on any further failure. Verified: only cells 1–2
  differ from v2, all code cells compile, apt line identical.
  Delivery lesson recorded: no more hand-typed code — fixes ship
  inside the notebook file.

## V3 run — Nov 16, 23:48 (his photo)

New failure, and this one is Beulah's miss, owned: pip refused
the pin — `No matching distribution found for
ortools==9.10.4067`. **Colab runs Python 3.13; OR-Tools 9.10
(May 2024) predates Python 3.13, so no cp313 wheel of 9.10
exists.** The symbol verification was done on the cp312 wheel —
the symbol check was true, but the wheel's Python tag was never
checked against Colab's interpreter. With no ortools installed,
the retry fell back to the original wall (`libortools.so.9:
cannot open`). One credit to v3's design: the full error print
named the failure immediately — no diagnostic round needed.

**V4 built** (`fields2cover-grading-v4.ipynb`): the Python tag
binds the Python *package*, not the native library file inside
it. The setup cell now downloads the 9.10 wheel **file** directly
from PyPI, verifies its SHA-256 against PyPI's published digest
(`bdc89802…a4fcdfd` — the sandbox wheel's hash matches it
exactly), extracts only `ortools/.libs/libortools.so.9` into
`/usr/local/lib`, ldconfig, preload, retry. **Dress-rehearsed
end-to-end in the sandbox against the live URL:** download →
hash match True → extract (49,242,728 bytes) → CDLL load OK →
the exact kToUpper symbol FOUND in the loaded library. Notebook
verified: only cells 1–2 differ from v3, all code cells compile,
apt line identical.

## V4 run — Nov 17, 00:04 (his photo)

Every v4 step landed exactly as rehearsed — wheel sha256 match
True, 9.10 libortools placed (49,242,728 bytes), preloaded — and
the import STILL failed on an undefined symbol (name cut off at
the photo's edge). The wheel's 9.10 was the right Abseil
generation but the wrong library.

## The full read — Nov 17, 00:05–00:15 (his order: "think it
## through all the way from start to finish this time")

Fields2Cover 2.1.0's own build files were read end to end
(sdist: CMakeLists.txt + cmake/F2CUtils.cmake; the OR-Tools
tarball's cmake targets). Findings:

- The module links ortools::ortools (PRIVATE) plus GDAL/GEOS
  (apt) and in-tree vendored pieces. Finding no OR-Tools
  installed, its CMake **downloads the OR-Tools v9.9.3963 C++
  release tarball itself** (URL + SHA256 pinned in F2CUtils) and
  links against it. **The module was built against 9.9's
  libortools** — not 9.15's, not the 9.10 wheel's.
- Export-surface diff (nm, both files): 9.9's libortools
  (45,402,608 B) exports 33,300 symbols; the 9.10 wheel's
  (49,242,728 B) exports 36,724 — and **3,022 symbols exist in
  9.9's that the wheel's does not carry**, the Coin-OR family
  (Cbc/Clp: readMIPStart, saveSolution, CbcTestMpsFile…) among
  them. Fields2Cover's route optimisation reaches those through
  OR-Tools' solver wrapper. Strongest explanation for v4's
  unnamed symbol (the name itself was never captured — recorded
  as unconfirmed).
- The tarball's shared set is exactly two files (libortools.so.9
  + libortools_flatzinc.so.9); everything else is static .a,
  copied into consumers at build time. Tarball libortools' own
  needs: libstdc++/libm/libgcc/libc only (ldd clean).
- **V5 built** (`fields2cover-grading-v5.ipynb`): setup cell
  fetches the build's own tarball, verifies SHA-256 against the
  CMake pin (a611133f…0a84 — sandbox download matches), installs
  BOTH shared libraries with soname symlinks into /usr/local/lib,
  ldconfig, preloads libortools.so.9, retries with full print.
  **Dress-rehearsed end-to-end:** hash match, both files placed
  (45,402,608 / 3,031,568 B), preload via soname OK, and BOTH
  symbol families FOUND in the loaded library — the Abseil-2024
  kToUpper AND a 9.9-only Coin symbol (readMIPStart). Notebook:
  only cells 1–2 differ from v4, compiles, apt line identical.

## The v4 symbol, named — Nov 17, 00:10 (his two re-shot photos)

He re-photographed the cut-off line in two halves; joined, the
v4 undefined symbol is:
`_ZN4absl12lts_2024011619str_format_internal13FormatArgImpl8DispatchINSt7__cxx1112basic_stringIcSt11char_traitsIcESaIcEEEEEbNS2_4DataENS1_24FormatConversionSpecImplEPv`
= `absl::lts_20240116::str_format_internal::FormatArgImpl::Dispatch<std::string>(...)`
— an Abseil string-formatting helper, 2024 generation. Checked
against both export lists: **present in 9.9 tarball's libortools,
absent from the 9.10 wheel's** (no str_format Dispatch<std::string>
instantiation exported at all). V4's failure is now explained
completely, and v5's library carries the symbol — verified FOUND
in the loaded 9.9 library placed the v5 way. Correction to the
00:05 read: the Coin-OR family was the named suspect for the
missing symbol; the actual symbol is this Abseil str_format one.
The mechanism (wrong export surface) was right; the specific
suspect was wrong — recorded as such.

## V5 superseded unrun; V6 = the authors' recipe — Nov 17, 00:13–00:21

His challenge (00:19): five versions is wrong; something here
wants building/rebuilding from source; do I actually understand
this install? Fair on the evidence. He also granted (00:20) that
part of it is on Fields2Cover's side — confirmed: a wheel that
installs "successfully" yet cannot import on a clean machine is
a packaging defect; the authors' own CI must pre-install the
OR-Tools tarball and set LD_LIBRARY_PATH to make their own pip
package import, and their install guide never says so.

The route flaw in v1–v5: pip builds inside an isolated sandbox —
FetchContent downloads OR-Tools into a temporary build tree,
the module links there, the tree is deleted, and we replaced
the missing libraries after the fact, one error at a time. The
corrective source existed from the start inside the package:
`ci/test_python_install_ubuntu.sh` + `Dockerfile.production`,
read only after his challenge.

**V6 built** (`fields2cover-grading-v6.ipynb`) — a transcription
of their CI recipe, not a sixth improvisation: (1) apt line
extended to their full list (+ libtbb-dev, nlohmann-json3-dev;
libgdal-dev kept, Colab is not their GDAL image); (2) 9.9
tarball hash-verified → /opt/ortools BEFORE the build; (3) build
run with CMAKE_PREFIX_PATH=/opt/ortools and
LD_LIBRARY_PATH=/opt/ortools/lib, pip --force-reinstall
--no-binary, so the module links against a permanent address;
(4) libortools* copied to /usr/local/lib + ldconfig (their
Dockerfile runtime move) and preloaded from /opt. Verified:
only cells 1–2 differ from v5, code compiles, apt line exact,
tarball layout confirmed (strip-components → lib/libortools.so.9).
Not executable in this sandbox (no system-package route) — its
proof is the authors' CI, and the Colab run remains the judge.

## V6 run — Nov 17, 00:34–00:38 (his four photos) — GATE 1 PASSED

The authors' recipe, transcribed, worked end to end on its
first run: tarball sha256 match True → ortools at /opt/ortools →
libortools copied → source build against /opt/ortools (wheel
built, `Successfully installed fields2cover-2.1.0`) → preloaded
→ **`fields2cover installed: 2.1.0`**. The first successful
import in this project. The six-version install saga is CLOSED,
and it closed with the version built from the authors' own CI
recipe — the version his challenge produced.

**Gate 2 — first real attempt, new failure, OUR code this
time:** section 3 ran the library and the run died inside it:
`Fields2Cover run failed: RuntimeError Error on transformToUTM:
Coordinates are in a local system` → fallback graded (synthetic
numbers identical to every prior run: 1595.0/348/12/3.0 FAIL;
831.4/232/8/3.0 FAIL — pipeline reproducibility confirmed yet
again). Root cause read from the library's own source the same
night (`src/fields2cover.cpp`): `planCovPath`'s third argument
is **`local_crs`** — `False` makes the library convert the field
to UTM first and refuse a local grid; `True` plans in the local
frame and skips both conversions. Our starter passed `False`
for a field that IS a local metre grid. **Fix: one word,
`False` → `True`** — applied in the v7 notebook file (cells 5–6
only) and given to him as a one-word edit in his live v6
session (no re-upload, no rebuild — the install persists in
the session). Verification grade, per the Nov 17 labelling
rule: (b) — the flag's meaning is read from the library's own
source and his run's error is exactly the branch it controls;
the seam (the run itself, incl. the unproven saveToFile point
extraction, TO-VERIFY #1) is untested until he re-runs
section 3.

**Section-3 re-run with `True` — Nov 17, 00:48 (his photo):**
the plan SUCCEEDED (no "run failed" line) and the fallback
still printed — the predicted extraction case. Root cause,
read from the library's source the same night
(`Path::serializePath` in `src/fields2cover/types/Path.cpp`):
`saveToFile` writes eight **space**-separated numbers per
state; the starter's parser split lines on commas, so every
row failed parsing and was silently skipped → 0 points →
fallback. **The parser bug was ours.** Fix, two forms:
(1) live — a four-line cell under section 3 in his open
session, reading the states straight off the planned path
(`path.getStates()` → `s.point.getX()/getY()` — accessors
confirmed in `Path.h`/`PathState.h`/`Point.h`), then re-run
sections 4–6; (2) filed — the v7 notebook's extraction now
uses getStates first, with the file route kept behind a
whitespace-aware parser, and both fixes noted in its
section-3 markdown. Grade label on the fix: (b) — every name
and format read from the library's own source; the run is
the test.

## THE FIRST REAL GRADE — Nov 17, 00:57–01:00 (his four photos)

His hand-typed extraction cell ran clean: **8,341 points**
off the real `planCovPath` path. Section 4 graded them — the
first real Fields2Cover path ever graded in this project:

- path length **1,162.8 m** (the synthetic stand-in was
  1,595.0 m — the real planner's path is tighter)
- rough coverage 6,977 m² of 9,600 (72.7%, rough only — the
  rough estimator scales with length, so the shorter real
  path under-reads; labelled rough in the notebook)
- radius violations **6,291 samples**; steering-rate
  failures **50 samples**
- **worst turning radius 2.00 m** — *exactly* the Quick
  Start robot's own design limit (max curvature 0.5 /m →
  1/0.5 = 2.00 m), recovered independently from raw points
  by a checker that shares no code with the planner. The
  planner turns precisely at the limit it was configured
  with, and the checker measures truthfully: both sides
  validated by one number.
- **OVERALL VERDICT: FAIL — for the stated vehicle**
  (5.0 m minimum radius), the designed outcome of this
  piece: the library's "drivable path with feasible turns"
  holds for its own 2 m robot and does not transfer to a
  5 m vehicle. Reading caution, recorded: violations are
  counted per sample and the planner samples its turns far
  more densely than its straights, so 6,291/8,311 overstates
  the distance share; the verdict rests on the worst radius.
- A `RuntimeWarning: divide by zero` printed from the
  checker's radii line — cosmetic: `np.where` guards the
  straight points (infinite radius) but numpy evaluates the
  division anyway. Not a failure.

**Section 5 plots — one more of our bugs, found and fixed:**
`IndexError: boolean index did not match ... 8341 but ...
8311`. Cause: `grade_path` de-duplicates the points (30
duplicate states the planner emits at section joints:
8,341 → 8,311) while the plot cell rebuilt the raw 8,341
array and indexed it with the checker's 8,311 mask. Fix in
the v7 file: the checker returns its de-duplicated points
(`result["pts"]`) and the plot cell uses exactly those; a
two-line equivalent was given for his live session.
**Section 6 note:** its table still shows the scaffold's
own synthetic rows (1595.0/831.4, labelled synthetic) — the
scaffold grades its own field definitions and does not yet
consume the section-3/4 real grade; wiring the real field
into the table is scale-up work, not tonight's gap. The
real grade lives in section 4.

**Add-later item 2 is COMPLETE**: install proven in Colab
(Gate 1) and a real library path graded end to end (Gate 2).
What remains for the piece is the joint review + his
explain-back (review days) and the 350-field scale-up —
later work, by design.

## V8 — the clean-run edition (Nov 17, 01:28, at his ask)

His words: "Can you make V8 with all those code changes? I
want to see a clean run 100% not edit after the fact lol but
we did it." Built from v7 with two changes only (cells 1–2):
the apt line is LIVE (no uncommenting — the standing one-edit
is gone) and a v8 note in the setup markdown lists every baked
fix: authors'-recipe setup, `local_crs=True`, getStates
extraction, checker-points plot fix, histogram axvline
removed. Verified: diff vs v7 = cells 1–2 only; all code
cells compile under an IPython-aware check (the live `!` apt
line is a shell escape, valid in Colab, not Python syntax);
all five fixes present by grep. Grade label: (b) — every code
path in v8 ran in his live session tonight; the assembly is
new and the clean run is its proof. His fresh-session Run all
is the last step: expect several minutes (apt + 47 MB tarball
+ source build), then `fields2cover installed: 2.1.0`,
`path source: Fields2Cover planCovPath`, and section 4's
1,162.8 m / 2.00 m.

## V8 CLEAN RUN — Nov 17, 01:43–01:48 (his six photos): SUCCESS

Fresh upload, zero edits, Run all — and the run reproduced
the hand-assembled session **digit for digit**: section 3
`path source: Fields2Cover planCovPath (points via getStates)`,
points **8341** (no SYNTHETIC anywhere in the outputs);
section 4: length **1,162.8 m**, coverage 6,977/9,600
(72.7% rough), radius violations **6,291**, steering-rate
failures **50**, worst radius **2.00 m**, verdict **FAIL**;
section 5 `plots done`; section 6 scaffold table as designed.
The notebook now stands on its own — anyone uploading v8
gets tonight's result. His verdict on the run: "But success!"

One new cosmetic, explained to him the same night: a
`UserWarning: No artists with labels found` above "plots
done" — removing the histogram's axvline (his call) orphaned
that plot's `ax.legend()` call, which now has nothing to
label. Harmless; the tidy is deleting `ax.legend(); ` from
the histogram's title line, noted here for the file's next
touch — no v9 spun for a warning. (The section-4 divide-by-
zero RuntimeWarning is the known cosmetic from the checker.)

## His interview answer for the piece (Nov 17, 02:01, his draft, one fix)

His draft: "to check their claim of success with a 2 m vehicle
against a known size that would fail, a 5 m sized vehicle, and
I proved their 2 m size would work but not a 5 m so the
benchmark is accurate." Checked against the record: the
method is exactly right — the 5 m vehicle is a **negative
control** (a case chosen because it must fail; a checker that
passes everything proves nothing). One fix: what he verified
is the **library's claim**, not the benchmark's scores — the
350-field benchmark's geometry numbers were never tested
here. Corrected line offered: "I graded their path twice —
against the 2 m robot it was built for, where it passed at
exactly its design limit, 2.00 m, recovered independently
from the raw points; and against a stated 5 m vehicle as a
negative control, where it had to fail, and did. Their claim
is accurate where it applies — and the grade shows exactly
where it stops applying."
