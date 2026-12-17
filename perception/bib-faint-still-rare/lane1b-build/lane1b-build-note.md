# BIB Fence-Break — Lane 1B BUILD NOTE: pedestrian-only teacher → LiDAR pseudo-labels → detector movement

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN.** The run is his to launch (queue discipline, design §5/K5: behind the twin and the capstone chain; packaging Dec 2–4 untouchable).
**Governing design:** `lane1b-design-note.md` in this folder — followed exactly; where any wording below and the note disagree, the note wins.
**Deliverable:** `lidar-fencebreak-lane1b.ipynb` (30 cells, 19 code) + the package it runs against (below).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cells before any stage runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\fencebreak-lane1b\`), containing:
  - `lidar-fencebreak-lane1b.ipynb` (this build)
  - `code\pp_model.py` · `code\run_transfer_lane1b.py` · `code\train_transfer_lane1b.py`
  - `weights\model.safetensors` (Run 0 base, 24,404,688 B, SHA-256 `01bf65c4bfca1fb0…4800275b`)
  - `anchors-cadc.json` (Run 6 CADC-median anchors)
  - `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`)
- **CADC is already on the PC** at `C:\content\cadc` (extracted for Lane 1) — this is a *verify-at-runtime* prerequisite, **not** a download step. The setup cell checks a sample train drive's `calib.zip`, `labeled.zip` (camera + LiDAR members), and `3d_ann.json`, and stops with a named stop if anything is missing. If CADC ever moves, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python** (the Lane 1 pattern): from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10, torch 2.7.1+cu126). Do not use any other python/kernel.
- **Teacher weights:** `MDV6-yolov9-c.pt` is already in the PC's torch hub cache from Lane 1, under the name the library checks for (`MDV6b-yolov9-c.pt`); the weights cell verifies size (51,572,347 B) **and** SHA-256 (`daa6cd5d…e0667543e4`) before anything runs. Only if the cache was cleared does it download once (~52 MB, Zenodo) and re-verify.
- **GPU free:** no other GPU job on the 3050 while the teach stage runs; PC plugged in (multi-hour stages).
- **Time:** machine ~4–10 h total across stages (teach ~2–5 h GPU · lift ~1–2 h · prep ~1 h CPU · LP legs tens of minutes on cached features · val infer ~1–2 h CPU · grade + sweep ~15 min), nearly all unattended and checkpointed per drive. **His time ~30–45 min:** launch each stage, eyeball the lift drawcheck PNG, send back the printed tails + `lane1b_summary.json`.

**Steps (notebook route only — run the cells top to bottom, one at a time):**

1. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `FREEZE OK` and the CADC spot checks all `OK`.
2. Run the **environment check** cell — torch 2.7.1, CUDA available, 3050 named; run the **install cell only if** it reports a MISSING module (then Kernel → Restart, re-run from the top).
3. Run the **weights cell** — it must print `WEIGHTS OK`.
4. Run the **machinery cell**, then **Stage 1 TEACH** — per-drive checkpoints; safe to stop and re-run, finished drives are skipped. Send back the printed tail.
5. Run the **teacher 2D recall** cell — records the FB1B-P2 reference in `lane1b_summary.json`.
6. Run **Stage 2 LIFT** — writes `pseudo_labels.jsonl` (accepted pool) and prints the pool census (FB1B-P3 readout).
7. Run the **lift drawcheck** cell and **eyeball the PNG**: red + on the flagged object, cyan box wrapping it. If it looks wrong, stop and report — do not train.
8. Run the **lift grade** cell — prints FB1B-P1/P2 verdicts. **If FB1B-K1 or K2 fires, the lane is closed**: a `lane1b_KILLED.json` lock is written, the training cells will refuse, and the firing is the finding. If the pool lands in the 100–499 band, continuation needs his recorded word (`POOL_HIS_CALL_OK` in the guard cell).
9. Run the **train guard**, **prep**, **leg 1**, **leg 2** cells in order (Run 6 recipe; the pool is the only dial).
10. Run **Stage 4**: infer → grade → **final grade** cell — prints FB1B-P4/P5/P6 with the K3/K4 verdicts and completes `lane1b_summary.json`. Send that file back.
11. The **LP-FT section stays guarded off** unless the LP grade earns it and he orders it.

**Named stops** (notebook raises `STOP: <NAME>`; the packaged scripts exit non-zero and the runner cell reports it): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `PARTITION_FENCE` · `CADC_INCOMPLETE` · `CALIB_NOT_FOUND` · `ANNOTATION_NOT_FOUND` · `DRIVE_ZIP_NOT_FOUND` · `WEIGHTS_SHA_MISMATCH` · `WEIGHTS_NOT_FOUND` · `TEACHER_LOAD_FAILED` · `LANE_KILLED` · `POOL_BAND` · `LPFT_GUARDED` · `SUBPROCESS_FAILED`.

---

## What was built

**The notebook** (`lidar-fencebreak-lane1b.ipynb`, 30 cells / 19 code), staged exactly as the brief ordered:

- **Change-record cell first** — design §0 quoted (the Car requirement DELETED as a requirement correction in a new design; Lane 1's FAIL stands untouched), then the **pre-registered predictions FB1B-P1…P6 verbatim** (bars: P1 ≥ 0.50 · P2 within 0.05 of the teacher's own train 2D recall · P3 pool ≥ 500 with animal ≥ 25 · P4 val Ped dist ≥ 0.268 vs Run 6 baseline 0.2483 · P5 Car IoU delta within ±0.02 · P6 Car precision drop ≤ 0.05 at matched recall) and **kills K1…K5** (K1/K2 wired at the lift grade; K3/K4 wired at the val grade; K5 stated as queue discipline).
- **Setup cell** — package/CADC verification, freeze-manifest SHA check, and a **partition guard**: drive enumeration accepts only `train`/`val`. There is no test stage anywhere in the notebook (audited: zero test-partition references in code cells).
- **Teach stage** — Lane 1's teacher code carried verbatim (calib/projection/`Teacher`, CUDA), train cameras only, per-drive checkpoint JSONLs; the `vehicle` stream is recorded for audit and never read by the lift (code-level: the lift filters to `animal`/`person`). The same pass stores Pedestrian grading geometry per drive.
- **Lift stage** — Arm 1's `ground_heights`/`blind_clusters` carried verbatim (band 0.15–1.2 m, cells 0.8/0.4 m, min 3 pts); box-first association (cluster centroid projected into the flagging camera, inside the box); one instance per cluster (highest-confidence flag wins — no multi-camera double-count); fitted box from cluster extents (yaw 0, extent floors 0.2/0.2/0.3 m); ST3D gate ≥ 0.5 accept / ≤ 0.2 reject / middle ignored, counts reported; a drawcheck cell renders the first accepted instance (teacher box + centroid + fitted box) for the by-eye re-verification Lane 2 §2 requires.
- **Lift grade** — P1: one-to-one greedy centroid match (≤ 2.0 m) of accepted person-stream instances vs real GT Pedestrian cuboids (points_count > 0). P2: lift recall vs the teacher's per-cuboid 2D recall, both on the shared visible denominator (GT cuboids projected-visible in ≥ 1 camera, points_count > 0); the full-denominator figure is the same computation's context in the summary flow. Kill wiring writes `lane1b_KILLED.json` on K1 (P1 < 0.25) or K2 (pool < 100); the 100–499 band prints P3 MISSED and blocks training behind his explicit override.
- **Train stage** — subprocesses into the packaged Arm 8 code with `CADC_ROOT` + `PP_ANCHOR_JSON` in the environment. Recipe = **Run 6 replicated**: stride-10 diet (437 frames), frozen-feature prep from the Run 0 base, CADC-median anchors, LP leg 1 (LR 0.0003, 10 epochs, balance ×3) then leg 2 (init leg-1 epoch-3 checkpoint, LR 0.00024, 7 epochs, balance ×3) — Run 6's own chain, so the val delta attributes to the single dial: **the accepted pool merged as Pedestrian (det 8) positives before anchor assignment**.
- **Val eval** — Arm 8 infer + grade on the 14 frozen-val drives (0.30 reporting threshold), then P4/P5 read directly from the grade summary (same per-class entries the Run 6 baselines were read from) and **P6 by a matched-recall sweep**: per-frame Car IoU matrices computed once, greedy matching re-run per threshold (exact under score-descending greedy), precision read at the threshold where Car IoU recall matches 0.5083. K3 (control break → run invalid) and K4 (P4 miss + P6 break → FENCE REAL) print with the grade. Final record accumulates in `lane1b_summary.json` beside the notebook.
- **LP-FT section** — built, guarded off (`RUN_LPFT = False` assert), Run 4's dose/depth discipline stated; runs only on his word after the LP grade.

**The package** (in this folder, so the run is one folder on the PC):

- `code/pp_model.py` — **byte-identical** copy of Arm 8's (diff-verified).
- `code/run_transfer_lane1b.py` — Arm 8's runner with only marked changes (52 diff lines): paths package-relative, `DATA_ROOT` from `CADC_ROOT`, LiDAR reads fall back to `labeled.zip`. No grading/matching/threshold code changed.
- `code/train_transfer_lane1b.py` — Arm 8's trainer with only marked changes (47 diff lines): package paths, runner import, and `--pseudo` — accepted pseudo-labels merged into `frame_gt` as det-8 boxes under the same range fence as real GT. Loss, assignment, and training code unchanged.
- `weights/model.safetensors` — Run 0 base copy (SHA-256 `01bf65c4bfca1fb00bc91522ad370a196665ea6a4c28e9437f308c504800275b`).
- `anchors-cadc.json` — Run 6's file (`sizes` + `bottoms`, 10 each). `edge-case-freeze-manifest-nov27.csv` — hash-verified copy.

**Stated interpretation choices** (each also stated in the notebook where it applies): P2's shared visible denominator (above); Run 6 recipe replication including its leg-2 chain (the design grades the delta against Run 6's *recorded* val numbers, so the training configuration reproduces Run 6's, chain included); pseudo-box yaw fixed at 0 (a fitted extent, per Lane 2 §2's named limit); val inference runs on CPU in the Arm 8 pattern (desk anchor ≈ 460 s/100 frames → ~1–2 h for val, inside the design's 4–10 h envelope).

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (30 cells); all **19 code cells py-compile clean**.
- **Machinery exec + synthetic inputs:** the machinery cell executes standalone; a synthetic pedestrian-sized blob (60 pts at 20 m/5 m over a synthetic ground plane) is recovered by the carried Arm 1 stream with centroid within 0.05 m and a sane fitted box; `project_point` reproduces a hand-computed projection exactly ((890, 472) on a toy K/T) and returns None behind the camera.
- **Gate / matching / sweep logic:** ST3D partition boundaries (0.5 accept, 0.2 reject, middle ignore) asserted; `greedy_centroid_match` verified one-to-one under contention and gated at 2.0 m; the P6 sweep core verified on a synthetic frame (recall/precision move correctly with threshold: 1.0 / 0.667 at 0.30 → 0.5 / 1.0 at 0.50).
- **Pseudo-merge (the one new training seam):** `train_transfer_lane1b.frame_gt` executed against a synthetic annotation frame — real GT classes [Car→0, Pedestrian→8] preserved, a pseudo box appended as det 8 with its 7-vector intact, an out-of-fence pseudo dropped by the same fence as real GT; PSEUDO keying (date, drive, frame) matches the notebook's `pseudo_labels.jsonl` fields; the runner resolves `CADC_ROOT` and the package manifest.
- **CLI cross-check:** every argument the notebook passes to the packaged scripts was programmatically verified present in those scripts' argparse; stage modes (prep/train/infer/grade) all present.
- **Fence audit:** zero test-partition references in notebook code cells; partition guard present; the packaged grade mode is only ever invoked with `--partition val`.
- **Pins:** freeze manifest SHA-256 re-verified on the packaged copy (`ebcf5ccb…a6a1` = pin); teacher pin (51,572,347 B, `daa6cd5d…e0667543e4`) taken from the Lane 1 build note and enforced in two notebook cells (weights placement + teacher load assert); anchors file structure verified.

**Not desk-run** (the seam, stated plainly): the full pipeline end-to-end — teacher over real CADC frames, the lift on real point clouds, prep/training, val infer/grade — runs first on his 3050/PC. That is exactly the grade boundary below.

## Grade

**(b) — pieces checked, the seam between them untested.** Every carried component is verbatim from grade-(a) runs (Lane 1 teacher/projection, Arm 1 clusters, Arm 8 training/grading); every new joint (teach→lift association, lift→prep pseudo-merge, notebook→subprocess wiring, P6 sweep) is desk-verified on synthetic inputs as itemised above. The end-to-end seam is his run. It becomes (a) when the run's summaries land and are graded against FB1B-P1…P6.

## Limits

- The lift's association inherits Lane 2 §2's stated soft spot: a centroid near a box edge is a containment coin-flip, and lens distortion is ignored (mild coefficients; the gate, not silent inclusion, absorbs edge cases).
- Pseudo-boxes are axis-aligned fitted extents (yaw 0) — box noise the LP step must tolerate; FB1B-P6's price bound is where it shows if it can't.
- Leg-2 replication reproduces Run 6's chain (init from leg-1 epoch 3 at LR 0.00024); if his run's leg 1 diverges (e.g. a stopped epoch count), leg 2's premise must be re-read before it runs — the checkpoints make the state visible, and the summary records what actually ran.
- The animal stream's contribution is a pool count (FB1B-P3), never a detection rate; the n = 1 fence stands.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
