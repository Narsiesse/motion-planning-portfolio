# BIB Sequence — BUILD NOTE: frame stacking over the residual stream (time as data)

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN.** The run is his to launch from the notebook (queue discipline is his call; the design's own cost shape is hours of unattended machine time, ~15 minutes of his).
**Governing design:** `bib-sequence-design-note.md` in this folder — followed exactly; where any wording below and the note disagree, the note wins.
**Deliverable:** `bib-sequence.ipynb` (19 cells, 10 code) + the package it runs against (below).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cells before any stage runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\bib-sequence\`), containing:
  - `bib-sequence.ipynb` (this build)
  - `code\bib_sequence.py` · `code\edge-case-gap.py` (Arm 1's build, byte-identical copy — SHA-256 verified in-notebook against the pin `1b92c7a1…c215`)
  - `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`)
  - `bib-sequence-design-note.md` + this build note (reference; the run does not read them)
- **CADC is already on the PC** at `C:\content\cadc` (extracted for Lane 1) — a *verify-at-runtime* prerequisite, **not** a download step. The setup cell spot-checks a sample val drive's `3d_ann.json` and lidar data (extracted tree or `labeled.zip`) and stops with a named stop if anything is missing. If CADC ever moves, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python** (the Lane 1 pattern): from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10). Do not use any other python/kernel.
- **Dependencies:** numpy (present in prep-env) and scipy — scipy is needed *only* for the ICP pose fallback's KD-tree; the notebook's install cell covers it if missing. **No GPU, no model weights, no downloads.**
- **Time:** machine ~2–6 h total across stages, nearly all unattended and checkpointed per drive (Stage 0 census carries the residual extraction — Arm 1's full pass including detector inference ran 4,857 s for 1,353 frames, and this build runs no detector; the ICP fallback, if the census ever needs it, is the long pole). **His time ~15 min:** launch each stage, read the printed verdicts, send back the tails + the `run-output` JSONs. The SQ-3 test touch is a separate decision, not part of a default run.

**Steps (notebook route only — run the cells top to bottom, one at a time):**

1. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `FREEZE OK`, `ARM 1 COPY OK`, `CADC OK`, `SETUP OK`.
2. Run the **environment check** cell; run the **install cell only if** it reports scipy MISSING (then Kernel → Restart, re-run from the top).
3. Run the **machinery cell** — it prints the pre-registered grid and bars; check them against the design note §3/§4.
4. Run **Stage 0 — census**. Per-drive checkpoints; safe to stop and re-run. Send back the printed tail.
5. Run the **census verdict cell** — it prints each source's median static-cluster drift, the ST-4 verdict, and the chosen pose source (or the FAIL that arms the pose-free variant).
6. Run **Stage 1 — select**. It grades the pooled grid on val and prints the SQ-1/SQ-2/SQ-4 verdicts and the three kill verdicts, and freezes `sequence-selection.json` if a configuration met the SQ-1 bar.
7. Run the **verdicts cell** and send back its output + the `run-output` JSONs. **This is the default end of the run.**
8. **Stage 2 (SQ-3 test touch) stays unrun** unless a selection froze, the kills did not fire, and he separately authorizes the single touch by creating `DIRECTOR_TEST_AUTHORIZED.txt` in the `run-output` folder. The stage enforces all three fences itself and touches test exactly once.

**Named stops** (notebook raises `STOP: <NAME>`; the companion exits non-zero with `STOP <NAME>` and the runner cell reports it): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `GAP_COPY_SHA_MISMATCH` · `CADC_INCOMPLETE` · `DATA_ROOT_NOT_FOUND` · `GAP_MODULE_NOT_FOUND` · `DRIVE_DATA_NOT_FOUND` · `CENSUS_NOT_FOUND` · `POSES_CACHE_MISSING` · `SELECTION_NOT_FOUND` · `SELECTION_MANIFEST_MISMATCH` · `TEST_NOT_AUTHORIZED` · `TEST_ALREADY_TOUCHED` · `TEST_POSES_UNAVAILABLE`.

---

## What was built

**The notebook** (`bib-sequence.ipynb`, 19 cells / 10 code), staged in the Lane 1B pattern:

- **Change-record cell first** — the design's job and mechanism quoted (the discard step; accumulate first, decide second), then the **pre-registered predictions SQ-1…SQ-4 verbatim** (bars: SQ-1 FP/frame ≤ 20 AND precision ≥ 0.10 at Car+Ped recall sum ≥ 1.20, named headline = W = 5 compensated · SQ-2 aggregate-only Pedestrian share ≥ 10% · SQ-3 animal stacked hits ≥ 5/19 with ≥ 1 in frames 27–39, conditional · SQ-4 median frames-to-first-detection ≤ 3) and **kills K-SQ-1…K-SQ-3**.
- **Setup cell** — package/freeze/CADC verification and the partition statement: census/select read **val only**; train is never read by any stage; test exists only behind the guarded Stage 2 cell.
- **Stage cells** drive `code/bib_sequence.py` as a subprocess (Stage 3's stage pattern), so stage outputs and printed verdicts are the record and every stage is checkpoint-resumable.

**The companion** (`code/bib_sequence.py`, stages `smoke / census / select / test`):

- **Residual extraction** — Arm 1's `ground_heights` + band selection + `blind_clusters`, imported unmodified from the carried byte-identical copy; per-drive checkpointed pickles of residual points + single-frame clusters (Arm 2 CR-P3 pattern). The pooled stream and the single-frame stream are the same points by construction (the band mask is `blind_clusters`' own mask).
- **Pose census (step 0, shared with Stationarity §3)** — source (a) **NovAtel**: CADC ships INSPVAX logs inside each drive's `labeled.zip` (`labeled/novatel/data/*.txt`; column layout read from the shipped `dataformat.txt` — lat/lon/alt + azimuth, position std ~3–8 mm, azimuth std ~0.013° in the sampled drive). Poses = ENU position about the drive's first frame + azimuth→yaw. Source (b) **ICP scan-matching** on the downsampled full cloud (cKDTree + Kabsch, staged correspondence caps), run only if (a) fails. Both graded by **ST-4**: median world-frame drift of long-dwell static cluster tracks (≥ 5 observations spanning ≥ 4 frame gaps, chained at the Arm 2 5.0 m gate) ≤ **0.30 m**, pooled across val. The winning source's poses are cached; a FAIL arms the pose-free variant and K-SQ-1.
- **The pooling pass (the new machinery)** — for each window ending at frame *t*: the window frames' residual points are transformed into frame *t*'s coordinates (compensated) and pooled into one cloud, clustered **once** at Arm 1's 0.4 m cell / ≥ 3 points (a vectorised-cell implementation, desk-verified identical to `blind_clusters` — see checks). The **pose-free variant** pools raw points (each in its own sensor frame) at a 3.0 m smear-tolerant cell (between the measured per-frame displacement p50 2.74 m and p90 4.55 m). Windows at a drive's start are partial.
- **Grading — Stage 3's protocol unchanged** (`greedy_claims` carried verbatim): emissions sorted by support, 2.0 m centroid claims against LiDAR-visible in-range cuboids for per-class distance recall (raw CADC labels, exactly as Stage 3 graded), precision against any-cuboid matching, FP/frame over all val frames.
- **SQ-2 counter** — cuboid identity by annotation **`uuid`** (verified desk-side: 240 uuids in a sampled drive, every one multi-frame). A pooled Pedestrian match is *aggregate-only* if no single-frame cluster in any window frame sits within 2.0 m of that cuboid's own position in that frame.
- **SQ-4 counter** — per Pedestrian uuid: first pooled-matched frame minus first graded (visible, in-range) frame; median over matched uuids.
- **Kills, wired as printed verdicts** — K-SQ-1 (census FAIL *and* no variant configuration meets the SQ-1 bar), K-SQ-2 (dominance test against Stage 3's full recorded 8-config val grid, embedded as cited constants), K-SQ-3 (a configuration froze but its SQ-2 share < 10% — pass by the wrong mechanism). The freeze rule mirrors Stage 3's selection: max recall sum among bar-meeting configurations, tie-break FP/frame then W.
- **Guarded test stage (SQ-3)** — Stage 3's guard pattern (selection file + manifest match + `TEST_TOUCHED.json` written before any test frame is read + already-touched refusal) **plus** the design's separate director authorization file. Grades the full frozen test partition under the frozen configuration and reports the animal as **counts** (graded frames, hits, dense-window hits) with the SQ-3 verdict.

**Stated interpretation choices** (each also stated where it applies in the code/notebook): SQ-1's *verdict* is read on the design's named configuration (W = 5 compensated; on the variant path, on the variant under the same bar, named), while *freeze eligibility* extends to any grid configuration meeting the same numeric bar — the Stage 3 selection pattern; NovAtel roll/pitch are read but not applied (BEV grading; ~1 cm effect at window scale; the ST-4 bar grades the outcome empirically, and the unshipped antenna-to-LiDAR lever arm is priced by the same bar); windows at drive starts are partial rather than skipped (helps SQ-4 honesty neither way — stated, not hidden); SQ-2/SQ-4 read the headline (frozen, else best) configuration and say so in the verdicts file.

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (19 cells); all **10 code cells py-compile clean**; stage invocations audited (census ×1, select ×1, test ×1 — the test call exists only in the guarded cell).
- **Companion syntax:** `bib_sequence.py` and the carried `edge-case-gap.py` py-compile clean.
- **Pins:** packaged manifest SHA-256 = freeze pin `ebcf5ccb…a6a1`; carried Arm 1 copy SHA-256 = `1b92c7a1…c215`, identical to the graded original in `files/edge-case-gap/` (byte-copy, hash-verified at build time and re-verified by the notebook's setup cell at run time).
- **Grounding inspections (files read, no runs):** the desk CADC tree confirms the drive layout the loaders assume (extracted `labeled/lidar_points/data` + `labeled.zip` per drive); `labeled.zip` contains `labeled/novatel/data/` with one INSPVAX text per frame (100 texts ↔ 100 frames ↔ 100 annotations on the sampled drive) plus the shipped `dataformat.txt` that fixes the column semantics; cuboid `uuid`s are stable track identities (240/240 multi-frame on the sampled drive).
- **Synthetic smoke (`--stage smoke`, PASS, ~1 s):**
  - *Guards:* tampered manifest → `MANIFEST_SHA_MISMATCH`; test guard sequence fires `SELECTION_NOT_FOUND` → `TEST_NOT_AUTHORIZED` → (authorized) pass → `TEST_ALREADY_TOUCHED`, in order.
  - *Clustering equivalence:* `cluster_pooled` at the 0.4 m cell reproduces `gap.blind_clusters` **exactly** on 3,000 seeded random points (328 clusters, same centroids and sizes) — the vectorised pooled clustering is the Arm 1 clustering, not a re-imagining.
  - *ICP recovery:* a known rigid transform (yaw 2°, translation (1.8, −0.7, 0.03)) applied to a structured synthetic scene (jittered ground grid + pole clusters) is recovered with **median BEV residual 0.0000 m**.
  - *NovAtel parse:* three hand-built INSPVAX rows reproduce the expected ENU translations (8.07 m east for +0.0001° lon; 11.12 m north for +0.0001° lat) and the azimuth→yaw convention (azimuth 0 → sensor x maps to world north).
  - *Zip fallback:* `frame_bins` / `load_points` / `novatel_texts` round-trip through a synthetic `labeled.zip`-only drive.
  - *Pooling (the mechanism):* a world-static blob depositing exactly 2 points/frame (never a per-frame cluster) under known ego translation — compensated pooling at W = 5 concentrates **support 10 at the true final-frame position (within 0.4 m)**; pose-free pooling smears the centroid **> 2 m off** the object (outside the grading gate).
  - *ST-4 gate:* exact poses → median static drift **0.000 m** (pass); poses corrupted by a cumulative 2°/frame yaw error → **3.50 m** (fail) — the gate discriminates in both directions.
  - *Grading fixture (end-to-end `grade_config`):* a 12-frame synthetic drive (faint Pedestrian at 2 pts/frame, fat Car at 8 pts/frame, one static noise blob) under known poses, W = 5 compensated, reproduces the hand-computed record **exactly**: Pedestrian 11/12 (first pooled hit at frame 1), Car 12/12, SQ-2 aggregate share **1.0**, SQ-4 median latency **1**, FP/frame **1.0** (the noise blob), precision **0.657** (23/35).
  - *Dominance:* K-SQ-2's test accepts genuinely dominating synthetic points (lower FP at ≥ recall; higher recall at ≤ FP) and fires on a dominated one.
- **Setup/machinery cells executed against the real package** (desk adaptation: `DATA_ROOT` pointed at this VM's CADC tree, same layout): `FREEZE OK`, `ARM 1 COPY OK`, partition counts {train 47, val 14, test 14}, `CADC OK` on val drive 2018_03_06/0001, grid/bars print matches the design note.

**Not desk-run** (the seam, stated plainly): everything on real CADC data — the census on real val drives (NovAtel drift on real static tracks; ICP if it is ever needed), the extraction pass, the pooled grading, and the guarded test stage. The machinery is synthetic-verified piece by piece and the fixture end-to-end; the seam to real data is his run.

## Grade

**(b) — pieces checked, the seam between them untested.** Every carried component is verbatim from grade-(a) runs (Arm 1 residual extraction, Stage 3 grading/guard pattern); every new joint (NovAtel pose construction, ICP chaining, ego-compensated pooling, the SQ-2/SQ-4 counters, the dominance test) is desk-verified on synthetic inputs as itemised above, including a fixture that reproduces the mechanism's reason to exist (sub-threshold points concentrating into a detection) with hand-computed numbers. The end-to-end seam on the frozen corpus is his run. It becomes (a) when the run's summaries land and are graded against SQ-1…SQ-4 and K-SQ-1…K-SQ-3.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
