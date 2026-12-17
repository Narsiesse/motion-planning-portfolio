# BIB Arm 5 — NEGATIVE SPACE verification stage — BUILD NOTE

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN.** Built under Narsiesse's Dec 1, 17:22 EST ruling (NOT PAUSE — DO; every parked/frozen status deleted; build now).
**Governing spec:** `files/edge-case-research-plan-nov27.md` Arm 5 — "NEGATIVE SPACE — model the road, flag whatever isn't road" + its candidate-features paragraph — followed exactly; where any wording below and the plan disagree, the plan wins.
**Deliverable:** `bib-negativespace-verify.ipynb` (19 cells, 10 code) + `code/bib_negativespace.py` + the carried Arm 1 copy + the freeze-manifest copy in this folder.

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cell before any stage runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\bib-negativespace\`), containing:
  - `bib-negativespace-verify.ipynb` (this build)
  - `code\bib_negativespace.py` · `code\edge-case-gap.py` (Arm 1's build, byte-identical copy — SHA-256 verified in-notebook against the pin `1b92c7a1…c215`)
  - `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`)
  - This build note (reference; the run does not read it)
- **CADC is already on the PC** at `C:\content\cadc` (extracted for Lane 1) — a *verify-at-runtime* prerequisite, **not** a download step. The setup cell spot-checks a sample val drive's `3d_ann.json`, lidar data (extracted tree or `labeled.zip`), and that date's `calib.zip`, and stops with a named stop if anything is missing. If CADC ever moves, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python** (the Lane 1 pattern): from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10). Do not use any other python/kernel.
- **Dependencies:** numpy (present in prep-env) and Pillow — Pillow is needed *only* for camera PNG decode; the notebook's install cell covers it if missing. **No GPU, no model weights, no downloads.**
- **Time (estimates, labelled as estimates):** machine ~1–3 h total across census + select, nearly all unattended and checkpointed per drive (the census carries the residual-candidate extraction — Stage 3's val extraction is the comparable pass; the select stage additionally reads one camera image per candidate frame, best camera only). **His time ~15 min:** launch each stage, read the printed verdicts, send back the tails + the `run-output` JSONs. The guarded test touch is a separate decision, not part of a default run.

**Steps (notebook route only — run the cells top to bottom, one at a time):**

1. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `FREEZE OK`, `ARM 1 COPY OK`, `CADC OK`, `SETUP OK`.
2. Run the **environment check** cell; run the **install cell only if** it reports Pillow MISSING (then Kernel → Restart, re-run from the top).
3. Run the **machinery cell** — it prints the pre-registered weights, τ grid, and bars; check them against §"What was built" below.
4. Run **Stage 0 — census**. Per-drive checkpoints; safe to stop and re-run. Send back the printed tail.
5. Run the **census verdict cell** — it prints the BEFORE reproduction readout vs Stage 3's recorded row, the coverage floors, the day/night split, and the census verdict. **If it prints CENSUS FAIL (K-NS-4 FIRED): stop** — the select stage will refuse by design; the census record is the result.
6. Run **Stage 1 — select**. It grades BEFORE vs AFTER on val and prints the NS-P1…NS-P4 verdicts and the four kill verdicts, and freezes `verify-selection.json` if the freeze rule was met.
7. Run the **verdicts cell** and send back its output + the `run-output` JSONs. **This is the default end of the run.**
8. **Stage 2 (the guarded test touch) stays unrun** unless a selection froze, K-NS-2 did not fire, and he separately authorizes the single touch by creating `DIRECTOR_TEST_AUTHORIZED.txt` in the `run-output` folder. The stage enforces all three fences itself and touches test exactly once. It grades Car/Pedestrian + clutter only — **the animal is not touched** (no animal targets, no animal rows).

**Named stops** (notebook raises `STOP: <NAME>`; the companion exits non-zero with `STOP <NAME>` and the runner cell reports it): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `GAP_COPY_SHA_MISMATCH` · `CADC_INCOMPLETE` · `MANIFEST_NOT_FOUND` · `DATA_ROOT_NOT_FOUND` · `GAP_MODULE_NOT_FOUND` · `DRIVE_DATA_NOT_FOUND` · `CALIB_NOT_FOUND` · `CENSUS_NOT_FOUND` · `CENSUS_NOT_PASSED` · `SELECTION_NOT_FOUND` · `SELECTION_MANIFEST_MISMATCH` · `TEST_NOT_AUTHORIZED` · `TEST_ALREADY_TOUCHED`.

---

## What was built

**The job (spec, Arm 5 + candidate-features paragraph):** a cheap verification stage on candidates the other arms propose — here, Stage 3's promoted residual tracks at its best-recall val configuration (gate 5.0, k = 2, min pts 3; recorded val Car 0.7011 / Pedestrian 0.8136, FP/frame 89.616, precision 0.0766). Stage 3's graded negative named the enemy precisely: the FP mass is static scene structure, and persistence cannot separate it because standing clutter has the same apparent motion as a real stationary object. This stage attacks with signatures static clutter fails by construction. Each signature is weak alone; jointly they stack — one verification score per candidate, weights pre-registered, threshold grid pre-registered, BEFORE vs AFTER graded at matched protocol on **val only**.

**The notebook** (`bib-negativespace-verify.ipynb`, 19 cells / 10 code), staged in the sibling (Sequence) pattern:

- **Change-record cell first** — the spec's role and candidate-features paragraph quoted, the four signatures as built, the shadow geometry assumption stated plainly, and the conceded limit (below).
- **Pre-registration cell** — predictions **NS-P1…NS-P4** and kills **K-NS-1…K-NS-4** with numeric bars, written before any run (full text in the notebook; summary under "Predictions and kills" below).
- **Setup cell** — package/freeze/CADC verification (incl. `calib.zip`) and the partition statement: census/select read **val only**; train is never read by any stage; test exists only behind the guarded Stage 2 cell.
- **Stage cells** drive `code/bib_negativespace.py` as a subprocess (the sibling stage pattern), so stage outputs and printed verdicts are the record and every stage is checkpoint-resumable.

**The companion** (`code/bib_negativespace.py`, stages `smoke / census / select / test`):

- **Residual candidates — Arm 1, unmodified.** Imported from the carried byte-identical copy (SHA-pinned in the setup cell): ground estimate, height band [0.15, 1.2] m, `blind_clusters` — this build keeps the member indices Arm 1 returns, because the signatures need each cluster's own points.
- **Candidate tracks — Stage 3's rule, carried.** Size-ordered greedy association, k-of-n promotion in a trailing 5-frame window, death after 3 misses, at the reference configuration above; a full track registry (dead tracks included) is kept as bookkeeping for the gait signature. Desk-verified to emit identically to Stage 3's own `run_tracks` (smoke, below).
- **Grading — Stage 3's protocol unchanged** (LiDAR-visible in-range cuboids, 2.0 m centroid claims, per-class distance recall, FP/frame, precision vs any-cuboid matching), with one stated fence: **Animals cuboids are never used as targets in any partition** — the animal is not this build's to touch.
- **Camera access — Lane 1B's pattern.** Per-date `calib.zip` → `T_LIDAR_CAM00..07` + per-camera K; `project_point` / `project_box` carried verbatim from Lane 1B's machinery; images read lazily from `labeled.zip` (extracted tree first), **best camera only** (largest projected candidate box), grey decode via PIL. When no camera sees a candidate (or no image is available), the camera weights renormalise over the LiDAR-side signatures and the record says so — renormalisation never silently pretends the camera voted; coverage is graded in the census.

**The four signatures** (weights pre-registered: eyeshine 0.30 · shadow 0.20 · shape 0.25 · gait 0.25 — never tuned on grades):

- **(a) EYESHINE** — inside the candidate's projected box, search band = the box rows 15–75% of its height (the projected eye band): connected bright components ≥ max(170 grey, 1.35× the band's 75th-percentile surround), 3–60 px each. A pair scores 1.0 iff two blobs are vertically aligned within 25% of box height and their horizontal separation falls in the pixel range the pre-registered metric eye spacing (0.08–0.45 m) spans at the candidate's depth (fx from the camera's own K). A single blob scores 0 — unpaired brightness is a reflector, a sign, a plate.
- **(b) CAST SHADOW** — a ground-plane strip from the candidate's far edge to 1.2 m beyond it, at the candidate's width, projected into the best camera; score scales from the strip's mean grey vs its two flanking strips (fires fully at ≤ 0.78× flank mean, zero at ≥ 0.95×). **Geometry assumption, stated plainly: at night the dominant light is the ego vehicle's own headlights, so the shadow points away from the ego.** Computed under that assumption on every frame; the census's day/night split (cam00 sample means, night = mean grey < 60) is printed so the grade can be read with the split in hand.
- **(c) PART/SILHOUETTE** — ½ leg-band + ½ vertical profile, from the cluster's own points. *Leg-band:* in the 0.15–0.45 m band, a legged object touches ground at ≥ 2 separated column groups with empty cells between (score = empty share of the band's cell bounding box, gated on ≥ 4 band points and ≥ 2 body-band points — no visible legs, no credit, never negative evidence); a bag/box/bank fills the band solidly and scores ~0. *Profile:* a compact standing object (height extent 0.25–2.0 m, footprint ≤ 3.5 m, points in both bands) scores 1.0; the long low ramp (footprint > 3.5 m, height extent < 0.6 m — the snowbank profile) scores 0.
- **(d) GAIT** — over the candidate track's observations up to the emission frame: the share of the cluster height-extent series' oscillation power inside 1–4 Hz at CADC's 10 Hz (rFFT band share of the detrended series). Needs ≥ 6 observations, else 0. **A constant series has zero detrended power → static clutter scores exactly 0 by construction** — snowbanks and standing clutter cannot earn gait, and (having no paired retroreflectors) cannot earn eyeshine either. That asymmetry is the stage's whole point, and NS-P2 measures it instead of assuming it.

**Conceded limit (pre-registered in the notebook, verbatim in spirit):** ear/tail protrusion proxies are honestly near-impossible at CADC point counts (peak 14 points on the animal) — they are **not implemented**; what the points can actually carry (vertical profile + leg-band) is. *At smudge range the parts do not exist in the data; this stage grades the mid-range.*

**Stage 0 census → verdict:** BEFORE re-graded in-run with a **reproduction readout** against Stage 3's recorded val row (tolerance: ±0.03 recall per class, ±10% FP/frame — a miss is printed as a finding); coverage census on a stated every-5th-frame sample — camera coverage (projectable into ≥ 1 camera), image presence, gait-eligible share — against pre-registered floors (0.50 / 0.90 / 0.30); track-length and cluster-point distributions; day/night split. Floors fail → **K-NS-4** and select refuses (`CENSUS_NOT_PASSED`).

**Freeze rule (pre-registered):** among τ ∈ {0.35, 0.50, 0.65} with recall cost ≤ 0.05 per class on val, freeze the τ with maximum FP/frame cut (tie-break smaller τ) into `verify-selection.json`. If K-NS-2 fired, nothing freezes and no test touch is possible.

**Guarded test stage** — the sibling guard pattern (selection file + manifest match + `DIRECTOR_TEST_AUTHORIZED.txt` + `TEST_TOUCHED.json` written before any test frame is read + already-touched refusal). Grades the frozen τ on the full test partition, BEFORE vs AFTER, Car/Pedestrian + clutter only; Animals cuboids excluded from every target set; no animal rows emitted.

## Predictions and kills (pre-registered; full text in the notebook)

- **NS-P1** — at headline τ = 0.50 on val: FP/frame cut ≥ 30% (89.6 → ≤ 62.7) at recall cost ≤ 0.05 per class (Car ≥ 0.6511, Ped ≥ 0.7636).
- **NS-P2** — at τ = 0.50: ≥ 50% of BEFORE FP emissions rejected, **and** ≥ 90% of emissions on long pure-FP tracks (≥ 8 observations, matched no cuboid in any frame — the operational form of Stage 3's static-clutter mass) score gait == 0 AND eyeshine == 0.
- **NS-P3** — eyeshine fires on ≥ 5% of small true-positive candidates (matched Pedestrian emissions, footprint ≤ 1.0 m — the animal-adjacent proxy val can supply; val has no animal).
- **NS-P4** — gait-eligible emissions: median gait of TPs exceeds median gait of pure-FP-track emissions by ≥ 0.15.
- **K-NS-1** — NS-P3 fails → eyeshine recorded as a **dead signature**, in the open; the stack is not silently re-weighted (a re-weighting is a change record with his word).
- **K-NS-2** — no pre-registered τ meets NS-P1 → the stage adds nothing; deleted. No freeze, no test touch, no bar relaxation.
- **K-NS-3** — recall cost > 0.10 on either class at the headline τ → that operating point is dead (FP bought by deleting real objects).
- **K-NS-4** — census floors fail → stop before select.

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (19 cells); all **10 code cells py-compile clean**; stage invocations audited (census ×1, select ×1, test ×1 — the test call exists only in the guarded cell).
- **Companion syntax:** `bib_negativespace.py` and the carried `edge-case-gap.py` py-compile clean.
- **Pins:** packaged manifest SHA-256 = freeze pin `ebcf5ccb…a6a1`; carried Arm 1 copy SHA-256 = `1b92c7a1…c215`, identical to the graded original in `files/edge-case-gap/` (byte-copy, hash-verified at build time and re-verified by the notebook's setup cell at run time).
- **Synthetic smoke (`--stage smoke`, PASS):**
  - *Guards:* tampered manifest → `MANIFEST_SHA_MISMATCH`; test guard sequence fires `SELECTION_NOT_FOUND` → `TEST_NOT_AUTHORIZED` → (authorized) pass → `TEST_ALREADY_TOUCHED`, in order.
  - *Stage 3 equivalence (the load-bearing carry):* `run_tracks_full` emissions **identical, frame by frame**, to Stage 3's `run_tracks` rule (transcribed on (x, y, n) triples) on a randomized 25-frame stream (3 standing spots + flicker noise) at two configurations (5.0/2/3 and 3.0/3/6).
  - *Eyeshine:* a planted bright pair at plausible spacing for 15 m range (11 px at fx 654) inside the box's eye band → **1.0**; a single blob → **0**; a vertically misaligned pair (40 px offset) → **0**; an over-wide pair (70 px) → **0**.
  - *Cast shadow:* uniform 120-grey scene → **0.0**; the far ground strip darkened to 35 → **1.00**. (Fixture geometry note: the synthetic camera rides 1.8 m above the ground plane, as CADC's does — at ground level a cast strip projects to ~1 px and the fixture would test nothing.)
  - *Leg-band:* a synthetic four-leg cluster (legs in separated columns + body above) → **0.50**; a solid box grid → **0.00**.
  - *Gait:* a track whose height extent oscillates at 2.5 Hz over 12 observations → **1.00**; a static track (constant extent) → **exactly 0.0** (the by-construction zero NS-P2 prices); a 4-observation track → **0.0** (too short, no credit).
  - *Stack fixture (end-to-end totals):* one TP record (score 0.81) + one pure-FP record (score 0.13) → BEFORE FP/frame 1.0 → AFTER at τ = 0.50 FP/frame **0.0**, Pedestrian recall kept.
  - Three fixture defects were found by these checks and fixed during the build, machinery and predictions unchanged: the synthetic shadow camera's axis convention (transposed rotation), its ground height (camera at ground level → strip ~1 px), and the leg-band emptiness denominator (now the band's own cell bounding box) plus a cell-boundary knife-edge in the leg fixture.
- **Setup/machinery/environment cells executed against the real package** (desk adaptation: `DATA_ROOT` pointed at this VM's CADC tree, same layout): `FREEZE OK`, `ARM 1 COPY OK`, partition counts {train 47, val 14, test 14}, `CADC OK` on val drive 2018_03_06/0001 incl. `calib.zip`, weights/τ/bars print matches the pre-registration.
- **Real-data seam spot-check (one desk val drive, 2018_03_06/0001, first 30 frames — a spot-check, not a stage run):** extraction produced 77–94 residual clusters/frame (Arm 1's scale); the reference-config tracker promoted 2,258 emissions over 327 tracks in 30 frames; `load_calib` read all 8 cameras (cam00 fx 653.956, 1280×1024 — matching the shipped `calib/00.yaml`); camera images decoded (cam00 frame 0 mean grey 104.0 — a day drive); `verify_score` scored real emissions end-to-end with all four signature parts populated and `renormalised=False`. One observation recorded, not hidden: on this day drive the shadow signature fired at 1.0 on the first two sampled emissions — the ego-light geometry assumption is a night assumption, and daylight frames are exactly where it can misfire; that is why the census prints the day/night split and why NS-P1's bar must be met on the whole val partition, day drives included.

**Not desk-run** (the seam, stated plainly): the census and select stages on the full val partition, and the guarded test stage. The machinery is synthetic-verified piece by piece (including the Stage 3 emission equivalence and every signature's planted/rejected fixtures) and spot-checked on real data at every joint (extraction → tracks → calibration → image decode → stacked score); the end-to-end seam on the frozen corpus is his run.

## Grade

**(b) — pieces checked, the seam between them untested.** Every carried component is verbatim from grade-(a) runs (Arm 1 residual extraction, Stage 3's tracking rule and grading protocol, Lane 1B's calibration/projection access); every new joint (the four signature scorers, the stack, the census floors, the NS/K-NS verdict wiring, the guards) is desk-verified on synthetic fixtures as itemised above, and the full path was spot-checked once on real val data. The end-to-end seam on the frozen corpus is his run. It becomes (a) when the run's summaries land and are graded against NS-P1…NS-P4 and K-NS-1…K-NS-4.

## Limits (named on the build itself)

- **Smudge range is out of scope by the spec's own fence:** at CADC point counts the parts (ears, tail, legs as geometry) do not exist in the data; the shape signature grades the mid-range only, and its leg-band gate returns no credit — never negative evidence — when the points aren't there.
- **Eyeshine is gaze- and light-conditional:** it needs the animal facing the ego's headlights, at night, in 8-bit cooked PNGs (CADC's cameras are not RAW). A dead eyeshine on this data (K-NS-1) is a measurement about this data, not about the physics.
- **The shadow signature carries one stated geometry assumption** (ego headlights dominant; shadow away from ego). Daylight and streetlight geometry violate it; the census day/night split is part of the grade's context, and a val pass driven by day-drive shadow artefacts would be a finding to name, not a win to bank.
- **Gait needs a track:** candidates on tracks shorter than 6 observations earn no gait credit — short-lived true objects are verified on the remaining signatures alone (the stack renormalises only over *camera* absence; gait absence is scored 0 by design).
- **The animal is untouched and ungraded by this build** — val has none, test's one encounter is fenced off; nothing here is an animal rate.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.
