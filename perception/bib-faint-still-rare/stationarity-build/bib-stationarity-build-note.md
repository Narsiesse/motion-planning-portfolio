# BIB STATIONARITY — BUILD NOTE: the world frame as a discriminator (pose census → ST-1 → ST-2)

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN.** The run is his to launch.
**Governing design:** `bib-stationarity-design-note.md` in this folder — followed exactly; where any wording below and the note disagree, the note wins.
**Deliverable:** `bib-stationarity.ipynb` (21 cells, 12 code) + `edge-case-freeze-manifest-nov27.csv` (package copy, SHA-256 verified below).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cells before any stage runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\bib-stationarity\`), containing:
  - `bib-stationarity.ipynb` (this build)
  - `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`)
- **CADC is already on the PC** at `C:\content\cadc` (extracted for Lane 1) — this is a *verify-at-runtime* prerequisite, **not** a download step. The setup cell spot-checks the first val drive's `calib.zip`, `labeled.zip`, and `3d_ann.json`, and stops with a named stop if anything is missing. If CADC ever moves, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python** (the Lane 1 pattern): from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10). This build needs **numpy**; **scipy is optional** (it only speeds up the scan-matcher's nearest neighbours — a numpy fallback is built in and the environment cell reports which path is live). No GPU is used by any stage.
- **Time:** machine — the GPS/IMU path of the census is minutes if the shipped logs parse. The scan-match fallback is the long pole (ICP over ~1,324 val frames; per-drive checkpointed, so a stopped run resumes from its own pickles). Cluster extraction is likewise checkpointed per drive. **His time ~15 min** (the design §3 shape): launch the stages, read three verdict tails, send back the summary.

**Steps (notebook route only — run the cells top to bottom, one at a time):**

1. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `FREEZE OK` and the CADC spot checks all `OK`.
2. Run the **environment check** cell — numpy present; note whether scipy's fast path is live.
3. Run **Machinery A, B, C** cells in order (no output expected beyond imports).
4. Run **Stage 0 — the pose census**. It inventories each val drive's pose-bearing material, tries the shipped GPS/IMU logs first, builds the scan-match fallback only if needed, and prints the **CENSUS VERDICT**. Send back the printed tail.
5. **If the verdict is K-ST-1 FIRED: stop.** The design is deleted at step 0; `stationarity_KILLED.json` is the record and the finding. Nothing downstream will run — that refusal is by design.
6. If the verdict is PASS, run the **downstream guard** cell — it must print the chosen source and the ST-4 median.
7. Run **ST-1** — it prints the stationary share of the FP mass and its verdict. Send back the printed tail.
8. **If ST-1 lands HALF-TRUE (50–80%): stop before ST-2.** ST-2's FP bar must be re-derived from the measured share by change record with his word; only then are `ST2_BAR_HIS_CALL` / `ST2_FP_BAR_OVERRIDE` set in the control cell. If ST-1 fires **K-ST-2**, the design is closed — send back the lock file.
9. Run the **ST-2 bar-control** cell (untouched on the HELD path), then **ST-2** — it prints the reproduction readout against Stage 3's recorded numbers, the per-margin table, and the ST-2 verdict (K-ST-3 fires in-cell if no margin passes). Send back the printed tail.
10. Run the **send-back** cell and return `stationarity_summary.json` (plus `stationarity_KILLED.json` if present).
11. The **ST-3 cell stays guarded off** — it is a separately authorized single test touch behind the frozen rule, not part of this run.

**Named stops** (notebook raises `STOP: <NAME>`): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `PARTITION_FENCE` · `CADC_INCOMPLETE` · `ANNOTATION_NOT_FOUND` · `DRIVE_ZIP_NOT_FOUND` · `K_ST_1` · `POSE_CENSUS_NOT_PASSED` · `STATIONARITY_KILLED` · `ST1_UNDEFINED` · `K_ST_2` · `ST2_BAR_REDERIVE_REQUIRED` · `K_ST_3` · `ST3_NOT_AUTHORIZED`.

---

## What was built

**The notebook** (`bib-stationarity.ipynb`, 21 cells / 12 code), staged exactly as the design orders:

- **Pre-registration cell** — ST-1 / ST-2 / ST-4 bars and K-ST-1…K-ST-3 verbatim from the design §§4–5; the design §6 conceded limit printed in full (stationarity alone separates nothing; the separator is corridor position + residual provenance, **a plausibility ranking, not a proof**); the fences (val only, closed arms untouched, animal never a rate). **Corridor margins registered in the notebook before any measurement** — 2.0 / 3.5 / 5.0 m from the ego path centreline, headline at the primary 3.5 m (the design §2 fixes "a pre-registered margin" and §5 grades "across the pre-registered corridor margins" without naming numbers; registering the set in-notebook, pre-measurement, is the faithful reading). Operationalisations stated in the same cell: FP track = promoted track no observation of which lies within 2.0 m of any annotated cuboid centre (Stage 3's any-cuboid precision convention at track level); long-dwell = ≥ 8 observations under the census configuration; a pose source must cover all 14 val drives.
- **Setup cell** — package/freeze verification (manifest SHA vs the pin `ebcf5ccb…a6a1`) and a **partition guard that accepts `val` only** — there is no code path in this notebook that enumerates the test partition (audited, below).
- **Machinery A** — Lane 1B's data access (`read_points`: extracted tree else `labeled.zip`) plus Arm 1's residual stream **verbatim** from `edge-case-gap.py` (`ground_heights`, `blind_clusters`, `cuboid_box`, `in_range`; band 0.15–1.2 m, cells 0.8/0.4 m, min 3 pts), and Stage 3's `frame_clusters` with per-drive checkpointed extraction.
- **Machinery B** — Stage 3's persistence machinery (association order, gate, k-of-n promotion in a 5-frame window, death after 3 misses) and grading conventions (2.0 m centroid match; recall vs LiDAR-visible in-range cuboids; precision vs any cuboid), with **one stated adaptation**: emissions are tagged with their track id and a registry keeps every promoted track's full history (Stage 3 prunes dead tracks from its live list; the association sees the identical live list, so the emissions are Stage 3's — equivalence desk-verified, below). `grade_emissions` grades any tagged emission stream, optionally with a suppressed-track set dropped — that drop is ST-2's only mechanism.
- **Machinery C — new code, this build's core.** (i) **Census inventory**: per drive, recursive file listing + every zip's member list, pattern-scanned for navigation material (`gps / imu / novatel / ins / pose / odom / egomotion`). (ii) **GPS/IMU parser**: header-driven (lat/lon → local ENU anchored at the first fix, or UTM easting/northing relative); heading column read as degrees clockwise from north, a yaw column taken as-is, no heading → derived from successive positions; row count == frames maps directly, more rows are uniformly resampled (stated approximation), fewer is a parse failure. Poses place the log position at the LiDAR origin (antenna offset unmodelled) — **ST-4 is the arbiter** of whether that is good enough. (iii) **Scan-matching fallback**: point-to-point ICP (voxel 0.5 m downsample, cap 8,000 pts, pair rejection 2.0 m, Kabsch updates, constant-velocity initial guess) chained frame-to-frame into poses anchored at frame 0, checkpointed per drive. (iv) **World-frame statistics**: per-track drift (first↔last observed centroid in world coordinates), dwell (observations + metres of ego travel), corridor distance (point-to-polyline against the ego path), and the ST-4 window-drift measurement.
- **Stage 0 — the pose census (the gate).** Extracts val clusters (checkpointed), builds long-dwell tracks under the census configuration, tries the GPS/IMU source then the scan-match source, gates each against **ST-4 (median 5-frame window drift of long-dwell tracks ≤ 0.30 m)** and records both measurements. A pass writes `stationarity_POSE_OK.json`; if neither source passes, **K-ST-1 fires** — `stationarity_KILLED.json` is written, the verdict prints, and the cell raises its named stop. The census verdict prints before anything downstream exists.
- **Downstream guard** — the lock-file pattern, Lane 1B's shape: kill lock present → refuse; no pass token → refuse; token present → print source + ST-4 median and unlock.
- **ST-1** — at Stage 3's best-FP configuration (gate 3.0, k = 3, min pts 6), the share of promoted FP tracks with world drift ≤ 0.5 m, graded against the registered bands: ≥ 0.80 HELD · 0.50–0.80 HALF-TRUE (sets `st2_bar_rederive_required` in the summary; ST-2 then refuses until the re-derived bar is recorded with his word) · < 0.50 **K-ST-2** (kill lock written; the correction goes to Stage 3's interpretation, its numbers untouched).
- **ST-2** — at Stage 3's best-recall configuration (gate 5.0, k = 2, min pts 3): a no-rule **reproduction readout** against Stage 3's recorded FP/frame 89.6 / Car 0.7011 / Ped 0.8136 (a mismatch is printed as a finding, not a stop), then per registered margin the kept stream is re-graded with world-stationary ∧ outside-corridor tracks suppressed. Headline at 3.5 m vs FP/frame ≤ 45 and ≤ 0.03 recall cost per class; **K-ST-3** fires only if no margin passes.
- **ST-3 — built as a guarded cell only** (`RUN_ST3 = False` assert, no data access in the cell): the animal case study is a separately authorized single test touch behind the frozen rule (0079 dense window, frames 27–39; KEEP = drift ≤ 0.5 m ∧ corridor-member; counts, never a rate).

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (21 cells); all **12 code cells py-compile clean**; cell ids present.
- **Stage 3 equivalence (the load-bearing carry):** `run_tracks_tagged` vs Stage 3's own `run_tracks` on a randomized cluster stream (25 frames, 4 standing spots + flicker noise) at three configurations (3.0/3/6, 5.0/2/3, 5.0/3/3) — **emissions identical, frame by frame**, at every configuration.
- **World-frame drift:** synthetic drive, exact poses — a world-static cluster measures drift **0.00 m** over 30 frames; a world-moving cluster measures **29.0 m** (its true displacement); dwell = 30 observations and ego travel = 58.0 m, both exact.
- **Corridor rule:** point-to-polyline distances exact on a straight path (3.0 m and 12.0 m test points land on the correct sides of the 2.0 / 3.5 / 5.0 m margins).
- **ST-4 measurement:** window drifts are exactly 0 under exact poses; under 5 cm per-frame translation noise the static track's median window drift measures **0.070 m** — inside the 0.30 m bar, so the gate passes good poses and (by the bar's construction) fails mush.
- **GPS parser:** synthetic 100-row log (header `time,latitude,longitude,heading`, 0.0001°/row northward, heading 0) — ENU conversion lands row 50 at **556.6 m** north (true 556.6 m), yaw = π/2 from the heading convention; the 100→50 row resample path maps and lands within 2 m; a junk file is rejected with its reason (`no recognisable header`).
- **Scan-match fallback:** synthetic 15-frame drive (4,800 world points, 2.0 m + 0.4 m/frame translation, 0.5°/frame yaw, 2 cm point noise, range-fenced per frame) through the notebook's real `scan_match_poses` — recovered ego path **median position error 0.103 m, max 0.148 m, max yaw error 0.02°**. The fallback is a real pose source at ST-4's scale, not a formality.
- **Lock wiring:** the guard cell executed against a temp folder in all three states — refuses with `POSE_CENSUS_NOT_PASSED` (no token), opens and prints the source with a token present, refuses with `STATIONARITY_KILLED` under a kill lock.
- **ST-2 seam:** synthetic grading — baseline FP/frame 1.0 with Car recall 1.0; suppressing the FP track gives FP/frame 0.0 at **zero** recall cost; `track_is_fp` returns the correct verdict both ways.
- **Fence audit:** zero test-partition enumerations in code cells — the only `test` strings in code are the partition-fence comment and ST-3's refusal text; the partition guard accepts `val` only; the ST-3 cell contains no data access.
- **Pins:** the packaged manifest copy's SHA-256 re-verified (`ebcf5ccb…a6a1` = pin).

**Not desk-run** (the seam, stated plainly): everything that touches real CADC — what pose material his tree actually ships (that is the census's own question, and it can only be answered on the PC), real cluster extraction, the ST-4 measurement on real tracks, and the ST-1 / ST-2 grades. That is exactly the grade boundary below.

## Grade

**(b) — pieces checked, the seam between them untested.** Every carried component is verbatim from grade-(a) runs (Arm 1's stream, Stage 3's tracks and grading — emissions equivalence proven, not assumed); every new joint (census inventory, GPS parsing, ICP chaining, world-frame statistics, lock wiring, the suppression seam) is desk-verified on synthetic inputs as itemised above. The end-to-end seam — real poses over real val drives — is his run. It becomes (a) when the run's summary lands and is graded against ST-1 / ST-2 / ST-4.

## Limits

- GPS/IMU poses carry two stated approximations (antenna position ≈ LiDAR origin; heading convention as registered, uniform resampling if the log's rows outnumber frames). ST-4 exists precisely to fail them if they are too coarse — but a source that passes ST-4 on median window drift can still be locally worse on individual drives; the census records per-drive medians so that stays visible.
- Scan-matching chains relative poses, so its error accumulates along a drive rather than resetting per frame; ST-4's 5-frame window measures the local rate of that accumulation, which is the scale the design's quantities are graded at — long-life track drift (ST-1) inherits whatever slow wander remains, in the conservative direction (real statics may measure slightly *more* drift, never less).
- Corridor membership is judged on a track's mean world centroid; a long track that straddles the corridor edge is one judgement, not a per-frame one (registered in the pre-registration cell).
- The design's own conceded limit stands, printed in the notebook: stationarity separates nothing by itself — corridor position + residual provenance is a plausibility ranking, not a proof; a snowbank in the corridor is kept, a still animal at the corridor's edge may be suppressed, and ST-2's recall-cost bar is what prices those errors.
- The animal appears in this build only as ST-3's guarded, separately-authorized case study — counts within the single 0079 encounter, never a rate, never a nines claim.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
