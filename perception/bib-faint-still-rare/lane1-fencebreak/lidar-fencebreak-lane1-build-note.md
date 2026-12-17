# BIB Fence-Break — Lane 1: camera-trap teacher, zero-shot on CADC cameras

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

**Date:** Nov 30, 2026. **Design source:** `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` §R12.4 (the fence-break experiment), Lane 1 only. This build follows the design as written; nothing in it is redesigned. Lane 2 (pseudo-labels → LiDAR lift → LP/LP-FT) is a separate build and is **not** part of this one.

**The question Lane 1 answers.** Does trap appearance cross at all — can a posted camera-trap teacher, run zero-shot, see CADC road objects through CADC's own cameras, and does it flag the one animal the LiDAR detector of record has never seen?

**The two steps (design order, no reordering):**

- **Step 0 — mechanics check (not a prediction).** The teacher runs on CADC **val** camera frames. The pipeline must find the projected Car/Pedestrian cuboids at a sane rate; a teacher that finds nothing on val is a broken pipeline, not a fence.
- **Step 1 — the gate.** The same teacher, untouched (same weights, same threshold, no tuning of any kind between steps), runs on the frozen **test** frames of drive **2019_02_27/0079 only** — its 2D presence score on the 26 LiDAR-visible animal frames, against the projected cuboid. The frozen test split is touched **exactly once** by this lane, at the end, after val is graded. No other test drive's cameras are read by this build, ever — the test stage hardcodes the single-drive whitelist and refuses anything else.

**Freeze facts (from `hidden_files/edge-case-bib-status-nov27.md` + the freeze manifest):** train 47 drives / 4,323 frames · val 14 / 1,324 · test 14 / 1,353. Manifest SHA-256 `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1` (the script verifies this hash before any run and stops on mismatch). The animal lives in test drive 2019_02_27/0079 (84 frames); it is LiDAR-visible (points_count ≥ 1) in **26** of them — the Step 1 denominator, recomputed from the drive's own `3d_ann.json` by this build and cross-checked against the CADC-trip record (26 visible / 19 in-range graded).

---

## Predictions — transcribed from §R12.4 BEFORE any run (Nov 30, 2026)

Anchors as written in the design: published transfer scale (Wang et al. size-statistics and few-shot results, §R2; Kumar LP-FT, §R3; Run 0's own base-swap Pedestrian +0.144 as the local borrowed-representation anchor, a different mechanism, labelled as such; SpeciesNet's published 99.4% in-domain animal-image detection, discounted hard for viewpoint + modality distance).

- **FB-P1 (Lane 1 gate).** The trap teacher flags animal presence in **≥ 8 of the 26** visible animal frames at its standard operating point. Floor: the detector of record is 0 of 26 at every threshold tried (Arms 1–2, Run 0). If FB-P1 fails, Lane 2's animal route is dead before it starts and the experiment stops at Lane 1 — cheaply.
- **FB-P2 (control).** Car / Pedestrian / Truck per-class recall deltas vs the LP baseline land **within ±0.02**. A move beyond the band = leakage or noise, and the run is invalid regardless of the animal result. *(Lane 2 prediction — carried for the record; this Lane 1 build cannot grade it.)*
- **FB-P3 (the fence-break criterion).** Lane 2 produces **≥ 1 candidate within 2.0 m of the animal in the 26 visible frames**, from the standing 0. One candidate breaks the "empty stream" fact of Arms 1–2; it is an existence proof, fenced as such — not a detection rate, not a nine. *(Lane 2 prediction — carried for the record; this Lane 1 build cannot grade it.)*
- **FB-P4.** Pedestrian recall delta lands in **−0.01 … +0.03**. A move above +0.05 would say the mechanism is generic night-data volume rather than class geometry — a named interpretation fork, decided by FB-P2/FB-P3's pattern, not by enthusiasm. *(Lane 2 prediction — carried for the record.)*
- **FB-P5 (price bound).** At matched Car recall, Car precision drops **≤ 0.05** vs the LP baseline. Anchor: Arm 2 paid 0.450 → 0.232 precision for its recall lift; the fence-break must not pay persistence-scale prices — if it does, the pseudo-labels are noise-shaped and the lane fails on price even if FB-P3 holds. *(Lane 2 prediction — carried for the record.)*

**What this build grades:** the Step 0 mechanics check and **FB-P1**. Outcomes named in the design that Lane 1 can speak to: FB-P1 holding is the *appearance-crosses* half of the PARTIAL outcome (Lane 1 holds, Lane 2 untested); FB-P1 failing stops the experiment at Lane 1, cheaply, per the design.

---

## Operational rules — registered before any run

- **Teacher.** MegaDetector-family detector via PyTorch-Wildlife (MegaDetector V6; V5 as fallback if V6 cannot be obtained — whichever runs is recorded by name + weights SHA-256 in every output). Classes: `animal` / `person` / `vehicle`. **Standard operating point: confidence threshold 0.2** (MegaDetector's published review-threshold guidance), fixed for both steps. SpeciesNet is the design's classifier second stage; it is run, if it installs cleanly, only to *name* crops the detector already flagged — it plays no part in the FB-P1 grade.
- **Zero-shot means zero-shot.** No CADC image, label, or statistic tunes the teacher, the threshold, or the matching rules. Val is a dress rehearsal for mechanics only; nothing learned from val changes Step 1.
- **Projection.** CADC cuboids → 3D corners under the programme's pinned convention (extent along the yaw direction is `dimensions.y` — the Gap/trip grader's `cuboid_box`), corners transformed LiDAR→camera by the inverse of the per-date `calib.zip` `T_LIDAR_CAMxx` pose, projected with the per-camera pinhole matrix `K`. Lens distortion is ignored for box projection (stated as a limit). A cuboid is **projected-visible** in a camera if ≥ 4 of its 8 corners have camera-frame depth > 0.5 m and the projected corner box intersects the 1280×1024 image with width and height ≥ 4 px.
- **Frame alignment.** Annotation frame *i* ↔ image file *i* in every camera of the same drive (CADC's synchronised layout). Spot-verified visually at the desk on one val frame (projected boxes drawn and read against the image) before any teacher run.
- **Step 0 matching.** A projected cuboid is **found** if a teacher detection of the mapped class (Car→`vehicle`, Pedestrian / Pedestrian_With_Object→`person`) has 2D IoU ≥ 0.3 with the projected box. Reported per class over projected-visible cuboids, per drive and pooled. **Mechanics PASS (pre-stated): pooled Car recall ≥ 0.30 AND pooled Pedestrian recall ≥ 0.10.** Below that, the mechanics check fails, Step 1 does not run, and the numbers stand as the finding (a broken-or-blind pipeline is a result, not an error to tune around).
- **Step 1 flag rule.** For each of the 26 visible frames, the teacher runs on every camera image in which the animal cuboid is projected-visible. A frame is **FLAGGED** if an `animal`-class detection (≥ 0.2) has IoU ≥ 0.1 with the projected animal box, **or** its centre falls inside the projected box dilated ×1.5 about its centre. FB-P1 grades flagged frames against the ≥ 8 of 26 bar.
- **Inference scope.** Val: every camera image containing ≥ 1 projected-visible Car/Pedestrian cuboid (the mechanics check scores exactly those images; empty-view images carry no cuboid to find). 0079: only the 26 frames, only cameras where the animal projects visibly.
- **Test-touch guard.** The test stage (a) refuses to run unless the val summary file exists and records mechanics PASS, (b) writes a `TEST_TOUCHED.json` marker *before* reading any test image and refuses to run if the marker already exists — the touch happens exactly once, (c) accepts no drive argument: 2019_02_27/0079 is hardcoded.

## Limits

- The teacher is a **camera** model trained overwhelmingly on camera-trap imagery: flash-lit, ground-level, cooperative subjects. A miss on the road is evidence about transfer, not about the animal's visibility in principle.
- CADC cameras are **cooked 8-bit PNGs** — the photon census's fence stands; nothing in this lane un-cooks them.
- **Zero-shot** means no CADC training, fine-tuning, or threshold adaptation anywhere in the lane.
- The animal is **n = 1 encounter**. FB-P1's count is a presence count over one encounter's frames — an existence measure, never a rate, never a nine (the nines file's fence stands).
- Projection ignores lens distortion and assumes annotation-order ↔ image-order alignment; both are stated, the second spot-checked, the first bounded (distortion coefficients are mild; boxes are graded at IoU 0.3 / 0.1 tolerances, not pixel-exact).
- MegaDetector's `vehicle` class cannot separate Car from Truck; the val mechanics grade is Car/Pedestrian as designed, with Truck-cuboid recall reported as context only.

## Run instructions

Environment: the build's own venv (torch CPU + PyTorch-Wildlife), created at
`hidden_files/lidar-fencebreak-lane1-scratch/venv`. All commands from the goal root
(`~/workspace/goals/motion-planning-learning-portfolio`):

```
# Geometry spot-check (no teacher): projected cuboids drawn on one val frame
hidden_files/lidar-fencebreak-lane1-scratch/venv/bin/python \
  files/showpiece-staging/map-builds/lidar-fencebreak-lane1/fencebreak_lane1.py \
  --stage drawcheck

# Step 0a — smoke (5 frames of val drive 2018_03_06/0001, end-to-end)
hidden_files/lidar-fencebreak-lane1-scratch/venv/bin/python \
  files/showpiece-staging/map-builds/lidar-fencebreak-lane1/fencebreak_lane1.py \
  --stage smoke

# Step 0b — full val mechanics run (per-drive checkpoints; safe to re-run, finished drives are skipped)
hidden_files/lidar-fencebreak-lane1-scratch/venv/bin/python \
  files/showpiece-staging/map-builds/lidar-fencebreak-lane1/fencebreak_lane1.py \
  --stage val

# Step 1 — the single test touch (refuses unless val graded PASS; refuses if already touched)
hidden_files/lidar-fencebreak-lane1-scratch/venv/bin/python \
  files/showpiece-staging/map-builds/lidar-fencebreak-lane1/fencebreak_lane1.py \
  --stage test0079
```

Outputs land in this folder: `val_detections_<date>_<drive>.jsonl` per drive,
`val_summary.json` (Step 0 grade), `test0079_detections.jsonl`,
`test0079_summary.json` (FB-P1 grade), `TEST_TOUCHED.json` (the once-only marker).

**Named stops** (the script exits non-zero with `STOP: <NAME>` — no obscure crashes):
`DATA_ROOT_NOT_FOUND` · `MANIFEST_NOT_FOUND` · `MANIFEST_SHA_MISMATCH` ·
`CALIB_NOT_FOUND` · `DRIVE_ZIP_NOT_FOUND` · `ANNOTATION_NOT_FOUND` ·
`ANIMAL_NOT_FOUND` ·
`WEIGHTS_NOT_FOUND` · `TEACHER_LOAD_FAILED` · `VAL_SUMMARY_NOT_FOUND` ·
`VAL_MECHANICS_FAILED` · `TEST_ALREADY_TOUCHED` · `ANIMAL_FRAMES_MISMATCH`
(the last fires if 0079's recomputed visible-animal frame count ≠ 26).

**Environment recipe (as built, Nov 30, 2026 — reproduce exactly):** Python 3.12
venv; `pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1
--index-url https://download.pytorch.org/whl/cpu` (the matched CPU stack —
torch 2.15 has no matching torchaudio and PytorchWildlife's import chain
breaks on it); `pip install PytorchWildlife` (the PyPI name is
`PytorchWildlife`, **not** `pytorch-wildlife`); `pip install soundfile
librosa` (incidental deps of PytorchWildlife's bioacoustics modules, imported
eagerly). Teacher weights: `MDV6-yolov9-c.pt`, 51,572,347 B, SHA-256
`daa6cd5d2e3fd52754889cd9c702f73c0349a8388318952e6eaf83e0667543e4`
(Zenodo record 15398270, via PytorchWildlife); the script records this hash
in every summary it writes. SpeciesNet was not installed: FB-P1's gate is
the detector's animal flag, and SpeciesNet's role in the design is a naming
second stage only — recorded as not-run, not silently dropped.

## Checks (standing triple-check) — run Nov 30, 2026

- (1) **Desk smoke, end-to-end on a handful of val frames — grade (a), ran
  here, output in hand.** Geometry first: the drawcheck frame
  (`drawcheck_2018_03_06_0001_f37.png`) shows projected boxes sitting on the
  actual vehicles — frame↔image alignment and the projection chain verified
  visually before any teacher run. Smoke proper (`smoke_summary.json`):
  MegaDetectorV6 (MDV6-yolov9-c) over 40 val images, 385 s → **9.63 s/image**
  on this box; 38 detections ≥ 0.2; vehicles found in the near field at
  sane rates. On those 5 frames — the densest parking-lot frames of the
  cuboid-swamp drive 0001 — the registered denominator is 1,852 projected
  Car/Pedestrian cuboid-camera pairs and 34 matched at IoU ≥ 0.3: the
  denominator is dominated by distant parked cars (drive 0001 carries
  22,823 annotated cuboids), stated plainly, not dressed up.
- (2) **Fresh-folder seam test — grade (a).** Script copied to an empty
  folder; six cases, all fired their named stops with no obscure crashes:
  `DATA_ROOT_NOT_FOUND` · `MANIFEST_NOT_FOUND` · `MANIFEST_SHA_MISMATCH`
  (one appended byte) · `VAL_SUMMARY_NOT_FOUND` · `VAL_MECHANICS_FAILED` ·
  `TEST_ALREADY_TOUCHED`. Critically, the refused test runs wrote **no**
  `TEST_TOUCHED.json` — the once-only marker is written only after every
  guard passes.
- (3) **Instruction audit against the artifact — grade (a).** Note vs
  script re-read line by line: stages, venv path, output names, guard
  order, and the predictions (FB-P1…FB-P5 re-checked against §R12.4's
  text — numbers, bands, and anchors match) all agree. Two documentation
  gaps found and fixed in this note: the `drawcheck` command and the
  `ANIMAL_NOT_FOUND` stop were in the code but not the note. The
  assistance line above is byte-identical to the standing line (verified
  by exact-match grep).

## Results — Nov 30, 2026

- **Step 0 (val mechanics): NOT RUN to completion at the desk — blocked on
  CPU time, reported, not shrunk.** The geometry census (no teacher) sizes
  the registered job exactly: **9,929 camera images** carry ≥ 1
  projected-visible Car/Pedestrian cuboid across the 14 val drives, with
  **234,162 projected Car / 25,605 Pedestrian / 17,883 Truck**
  cuboid-camera pairs as the denominator. At the measured 9.63 s/image
  (a batched benchmark gave 10.5 s/image — the cost is FLOPs, not call
  overhead) the val stage is **≈ 26.6 hours** of wall time on this
  1.5-shared-CPU box — a box whose long runs this programme has repeatedly
  lost to unannounced VM replacements. The design's "CPU inference over
  ≤ a few thousand frames" assumption does not survive contact with
  8 cameras × every cuboid-bearing image. Per-drive checkpointing is
  built in, so the hours are resumable, but 26.6 h is not a desk session.
  The mechanics verdict is therefore **OPEN — neither PASS nor FAIL** —
  and the script's guard correctly keeps Step 1 locked.
- **Step 1 (0079, FB-P1): NOT RUN.** Gated behind Step 0's PASS by the
  script's own guard (seam-verified). **The frozen test split was not
  touched by this build in any way** — no test image was read, and no
  `TEST_TOUCHED.json` exists in this folder.
- **Smallest next steps (director's pick):** (1) run `--stage val` then
  `--stage test0079` on the RTX 3050/3060 with the CUDA build of the same
  recipe — at GPU rates the val stage is tens of minutes; script,
  protocol, and predictions unchanged. (2) Or a recorded design amendment
  fencing the Step 0 denominator (e.g. cuboids inside the LiDAR scored
  range) — a director decision, never a silent shrink. (3) Or a multi-day
  checkpointed desk campaign (~26.6 h of compute, resumable per drive).

## VAL GRADE — Dec 1, 2026 (grade (a): summary in hand, filed byte-exact as val_summary-dec1.json)
Teacher MegaDetectorV6 (weights SHA daa6cd5d…e0667543e4, matches the pin) over the 14 frozen-val drives, threshold 0.2, IoU rule 0.3.
- **Car: 7,291 found / 234,162 projected → recall 0.0311 vs bar ≥ 0.30 — MISSED (~10× under), uniformly across drives (best single drive 0.2048).**
- **Pedestrian: 3,646 / 25,605 → recall 0.1424 vs bar ≥ 0.10 — HELD.**
- Truck: 0 / 17,883 → 0.0 (no bar pre-registered; recorded).
- **mechanics_verdict: FAIL** (the notebook's own verdict). Consequence per the pre-registered design: the frozen-test touch (Step 1, drive 0079) does NOT fire — the notebook refuses; the frozen test remains untouched. FB-P1 therefore never runs, and per Lane 2's kill criterion K1, Lane 2 is shelved unrun.
- Finding (the result inside the fail): a camera-trap teacher does not know driving scenes — its Car and Truck channels are dead from a car's viewpoint; its Pedestrian channel is weak but alive (0.1424, above the floor set for it). Any pedestrian-only salvage is a new design decision for Narsiesse, not a bar change: the gate fired, and a fired gate is a finding, never a bypass (VRG).
