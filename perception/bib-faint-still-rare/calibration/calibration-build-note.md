# BIB Calibration BUILD NOTE — Top-50 #32: one temperature on frozen val

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN.** Built under his Dec 1, 2026, 17:22 EST ruling ("NOT PAUSE — DO. No pause.") — calibration was the queue's desk-cheap build and #32's seat was a standing proposal; the ruling turned proposals into builds.
**Governing source:** `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` §R14, entry #32 (Confidence calibration — MISSING; seat: Arm 8; cheapest test: temperature-scale the LP head on val, report the calibration error and how far the 0.30 operating point moves; gates #33 conformal). This build is that test. **Conformal (#33) is not built here** — this build produces the temperature it will consume.
**Deliverable:** `bib-calibration.ipynb` (13 cells, 7 code) + the package it runs against (below).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cells before any stage runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\bib-calibration\`), containing:
  - `bib-calibration.ipynb` (this build)
  - `code\pp_model.py` · `code\run_transfer_calib.py` · `code\calib_core.py`
  - `weights\model.safetensors` (Run 0 base, 24,404,688 B, SHA-256 `01bf65c4bfca1fb0…4800275b` — package completeness; the registered weights are Lane 1B's leg-2 file, below)
  - `anchors-cadc.json` (Run 6 CADC-median anchors)
  - `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`)
- **The weights of record exist:** `C:\content\lane1b-3050-build\lidar-fencebreak-lane1b\runs\lane1b-lp-leg2.safetensors` — the Run 6 LP configuration, produced by Lane 1B's training legs. This is a *verify-at-runtime* prerequisite, **not** a download step: if the file is absent, Stage 1 stops `WEIGHTS_NOT_FOUND` — that is this build's queue position behind Lane 1B's run, stated in the open. (To grade Arm 8's original Run 6 weights instead, edit the one `WEIGHTS` line in the setup cell; the summary records the SHA-256 of whatever ran.)
- **CADC is already on the PC** at `C:\content\cadc` (extracted for Lane 1) — verify-at-runtime, not a download. The setup cell checks a sample val drive's `calib.zip`, `labeled.zip`, and `3d_ann.json`. If CADC moves, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python**: from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10, torch 2.7.1+cu126, numpy + scipy). Do not use any other python/kernel. **No GPU is required** — inference is the Arm 8 CPU pattern.
- **Time:** machine ~1–2.5 h total (val inference ~1–2 h CPU, checkpointed per drive; extraction ~10–20 min; fit + grade are seconds). **His time ~15 min:** launch each stage, send back the printed tails + `calibration_summary.json` (+ `calibration_temperature.json` on a clean grade).

**Steps (notebook route only — run the cells top to bottom, one at a time):**

1. Run the **setup cell** — it must print `FREEZE OK`, the split (FIT 7 / CHECK 7 drives), and the CADC spot checks all `OK`.
2. Run the **environment check** cell — torch 2.7.1, numpy/scipy/safetensors present.
3. Run **Stage 1 INFER** — per-drive checkpoints; safe to stop and re-run, finished drives are skipped. Send back the printed tail.
4. Run **Stage 2 EXTRACT** — writes `calib_scores.jsonl` and prints the per-class counts. **If K-CAL-1 fires, the build closes**: the FIT half is too thin to price the scores; the firing is the finding.
5. Run **Stage 3 FIT** — prints the fitted T with CAL-P1 and CAL-P3 verdicts. **If K-CAL-2 fires** (T on a search bound), the build closes and no artefact is written.
6. Run **Stage 4 GRADE** — prints CAL-P2/P4/P5 with the per-class CHECK ECE table; on a clean grade it writes `calibration_temperature.json`. **If K-CAL-3 fires** (CHECK ECE worsens), the build closes as a graded negative and conformal inherits nothing. Send back `calibration_summary.json` either way.

**Named stops** (notebook raises `STOP: <NAME>`; the packaged runner exits non-zero and the infer cell reports it): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `PARTITION_FENCE` · `CADC_INCOMPLETE` · `WEIGHTS_NOT_FOUND` · `K_CAL_1_FIRED` · `K_CAL_2_FIRED` · `SUBPROCESS_FAILED`.

---

## What was built

**The notebook** (`bib-calibration.ipynb`, 13 cells / 7 code):

- **Predictions cell first** — CAL-P1…P5 and K-CAL-1…K-CAL-3 registered verbatim (also in §3 of this note's source design): T outside [0.80, 1.25] · CHECK ECE drop ≥ 30% relative · Pedestrian the worst per-class pre-scaling ECE · the calibrated 0.30 point's raw equivalent ≥ 0.05 from 0.30 · split-half T stability within ±25%. The split-half registration (FIT = first 7 val drives, CHECK = last 7, manifest order) is stated in the setup cell and recorded in the summary — the temperature is never fitted on the drives that grade it.
- **Setup cell** — package/CADC verification, freeze-manifest SHA check, and a **partition guard that accepts `val` only** (there is no train stage — nothing is trained — and no test stage, ever).
- **Stage 1 INFER** — subprocess into the packaged Arm 8 runner (`infer --partition val`) with `CADC_ROOT` + `PP_ANCHOR_JSON` in the environment; the weights file's SHA-256 is recorded in the summary before the run.
- **Stage 2 EXTRACT** — imports the packaged runner as a module and reuses its own `cuboid_box` / `in_range` / `greedy_match_det` / `GROUPS` / `DET_FOR_CADC` **verbatim**: per frame, per class group (Car, Pedestrian, Cyclist), every stored detection (≥ 0.10, the runner's storage floor) is labelled correct iff the greedy score-descending matcher pairs it (centroid ≤ 2.0 m) with a visible, in-range GT cuboid of its own group. K-CAL-1 (FIT < 1,000 detections or < 100 correct) writes `calibration_KILLED.json` and stops the notebook before any fitting.
- **Stage 3 FIT** — `calib_core.fit_temperature` (bounded NLL, 0.05–20) on the FIT half's pooled scores; CAL-P1 graded on T; CAL-P3 graded on pooled per-class pre-scaling ECE over all val records; K-CAL-2 (T on a bound) writes the kill file and stops — no artefact.
- **Stage 4 GRADE** — CHECK-half ECE raw vs scaled (CAL-P2), per-class CHECK ECE table (context; the temperature is pooled, by design), the raw equivalent of calibrated 0.30 (CAL-P4), a CHECK-only refit for stability (CAL-P5). K-CAL-3 (ECE worsens) closes the build as a graded negative with no artefact; otherwise **`calibration_temperature.json`** is written (T, fit/grade populations, weights SHA, ECE pair, the 0.30 equivalent, and its named consumer: conformal #33, not built here).

**The package** (in this folder, so the run is one folder on the PC):

- `code/pp_model.py` — **byte-identical** copy of Lane 1B's / Arm 8's (diff-verified).
- `code/run_transfer_calib.py` — Lane 1B's runner with **only** marker/name renames (14 diff lines, every one a LANE1B→CALIB / lane1b→calib / Lane 1B→Calibration string; verified by filtered diff — no grading/matching/threshold code differs).
- `code/calib_core.py` — **new**, the only new machinery in the build: `logit`/`sigmoid`/`apply_temperature`, NLL + bounded `fit_temperature`, 10-bin equal-width `ece`, and `raw_equivalent`. Pure functions, no data access.
- `weights/model.safetensors` — Run 0 base copy (SHA-256 `01bf65c4bfca1fb00bc91522ad370a196665ea6a4c28e9437f308c504800275b`). `anchors-cadc.json` — Run 6's file. `edge-case-freeze-manifest-nov27.csv` — hash-verified copy (SHA `ebcf5ccb…a6a1` = pin, re-verified at build time).

**Stated interpretation choices** (each also stated in the notebook where it applies): §R14's "how far the 0.30 operating point moves per class" resolves, under the single pooled temperature the same entry prescribes ("one temperature on val"), to per-class **ECE** movement plus one pooled operating-point number (CAL-P4) — three per-class temperatures would be a different, larger build and are not smuggled in. Correctness uses the runner's distance protocol for all three classes (the protocol its recall grades use); the Car IoU variant is not computed, and the summary records the protocol in words. The weights of record are Lane 1B's leg-2 (Run 6 replicated) because that is the Run 6 configuration that will exist on the PC; the SHA in the summary is the fence against silent substitution.

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (13 cells); all **7 code cells py-compile clean**.
- **`calib_core` synthetic tests (the build's only new machinery, tested directly):** with ground-truth temperatures T_true = 2.0 / 0.5 / 1.0 imposed on synthetic score populations (n = 20,000), the fit recovered **T = 1.974 / 0.501 / 1.007**; out-of-sample ECE on the T=2.0 population dropped **0.0881 → 0.0101 (−88.5%)**; `apply_temperature(·, 1.0)` is the identity and `raw_equivalent(0.30, 1.0) = 0.30` exactly. (A first synthetic construction was itself defective — it drove the fit onto the K-CAL-2 bound — and was replaced by the temperature-ground-truth construction above; the defective version is not cited anywhere.)
- **End-to-end flow test:** the notebook's fit→grade sequence was executed against synthetic split-half records (T_true = 1.8): fitted T = 1.712, CHECK ECE 0.0713 → 0.0105 — the CAL-P1/P2 verdict logic fires as registered.
- **CLI cross-check:** the infer cell's arguments (`--partition/--weights/--out-dir/--tag`, mode `infer`) verified present in the packaged runner's argparse; the runner accepts `--weights` as a direct path.
- **Fence audit:** no code cell accesses any partition but val (programmatic scan); the setup guard asserts `partition == "val"`; correctness labels come only from real val cuboids.
- **Pins:** freeze manifest SHA-256 re-verified on the packaged copy (`ebcf5ccb…a6a1` = pin); packaged scripts py-compile clean.

**Not desk-run** (the seam, stated plainly): inference over the real val drives and the extraction on real detections run first on his PC, behind Lane 1B's training legs (the weights of record). That is exactly the grade boundary below.

## Grade

**(b) — pieces checked, the seam between them untested.** The new math is synthetic-verified against ground-truth temperatures; every carried component is verbatim grade-(a) code (Arm 8 runner/matcher via Lane 1B's package); the notebook wiring compiles and its verdict logic was executed end-to-end on synthetic records. The end-to-end seam on real val detections is his run. It becomes (a) when the run's summary lands and is graded against CAL-P1…P5.

## Limits

- Calibration prices the scores of **one configuration** (the Run 6 LP weights of record, SHA-pinned in the summary). It says nothing about any other checkpoint's scores; a different detector needs its own temperature.
- ECE is computed over detections ≥ 0.10 only — the runner's storage floor. The sub-0.10 score mass does not exist in the record; calibration of that region is unmeasured, not assumed.
- The split-half is 7 drives against 7: CAL-P5's ±25% stability band is the honest price of that thinness, and a CAL-P5 miss means the temperature is a property of the drives — the artefact, if written, carries both halves' numbers so #33's design sees it.
- A pooled temperature cannot fix per-class miscalibration that runs in opposite directions; the per-class CHECK ECE table is printed precisely so that pattern, if present, is a finding rather than a surprise.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
