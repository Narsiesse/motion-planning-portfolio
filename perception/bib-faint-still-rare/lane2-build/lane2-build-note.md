# BIB Fence-Break — Lane 2 BUILD NOTE: camera flags → LiDAR pseudo-labels → detector movement (the §R12.4 headline lane)

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN.** Built under his Dec 1, 2026, 17:22 EST ruling ("NOT PAUSE — DO. No pause."): every stopped/shelved status is deleted, including the shelving this lane's own design imposed. The lane queues behind Lane 1B's run as a **data dependency** (it consumes Lane 1B's teacher outputs), stated in the open in the notebook's change-record cell — not as a stop.
**Governing design:** `lane2-design-note.md` in this folder — followed; where any wording below and the note disagree, the note wins, except the §5 disposition, which the ruling replaced (recorded below).
**Deliverable:** `lidar-fencebreak-lane2.ipynb` (30 cells, 19 code) + the package it runs against (below).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cells before any stage runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\fencebreak-lane2\`), containing:
  - `lidar-fencebreak-lane2.ipynb` (this build)
  - `code\pp_model.py` · `code\run_transfer_lane2.py` · `code\train_transfer_lane2.py`
  - `weights\model.safetensors` (Run 0 base, 24,404,688 B, SHA-256 `01bf65c4bfca1fb0…4800275b`)
  - `anchors-cadc.json` (Run 6 CADC-median anchors)
  - `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`)
- **Lane 1B has run its Stage 1 (TEACH)** and its package folder is on the PC at `C:\content\fencebreak-lane1b\`, holding the 47 per-drive teach checkpoints (`teach_detections_*.jsonl`, each with its completion marker, + `teach_geometry_*.json`). This is Lane 2's input — a *verify-at-runtime* prerequisite, **not** a download step and not a teacher re-run. If Lane 1B's folder moves, edit the one `LANE1B_DIR` line in the setup cell.
- **CADC is already on the PC** at `C:\content\cadc` (extracted for Lane 1) — verify-at-runtime, not a download. The setup cell checks a sample train drive's `calib.zip`, `labeled.zip` (camera + LiDAR members), and `3d_ann.json`, and stops with a named stop if anything is missing. If CADC moves, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python** (the Lane 1 pattern): from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10, torch 2.7.1+cu126). Do not use any other python/kernel.
- **No teacher weights are needed in this lane** — the teacher ran inside Lane 1B. The machinery cell carries Lane 1's `Teacher` class verbatim for provenance; it is never instantiated here.
- **GPU free / PC plugged in** for the stages that use it (the lift and prep are CPU; val inference runs CPU in the Arm 8 pattern).
- **Time:** machine ~2–6 h total across stages (consume ~minutes · lift ~1–2 h · prep ~1 h CPU · LP legs tens of minutes on cached features · val infer ~1–2 h CPU · grade + sweep ~15 min) — Lane 1B's ~2–5 h teach stage is **not** re-paid; its outputs are consumed. **His time ~30–45 min:** launch each stage, eyeball the lift drawcheck PNG, send back the printed tails + `lane2_summary.json`. Stage 5 (test) is a separate, later act — see step 11.

**Steps (notebook route only — run the cells top to bottom, one at a time):**

1. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `FREEZE OK` and the CADC spot checks all `OK`.
2. Run the **environment check** cell — torch 2.7.1, CUDA available, 3050 named; run the **install cell only if** it reports a MISSING module (then Kernel → Restart, re-run from the top).
3. Run the **machinery cell**, then **Stage 1 CONSUME** — it verifies all 47 drives' Lane 1B teach files and stages them into this folder. If it stops `LANE1B_TEACH_NOT_FOUND`, Lane 1B's teach stage has not run yet — that is the queue position, not a failure. Send back the printed tail.
4. Run the **teacher 2D recall** cell — records the consumed teacher's train recalls as context in `lane2_summary.json`.
5. Run **Stage 2 LIFT** — writes `pseudo_labels.jsonl` (accepted pool) and prints the pool census (FB2-P6 readout).
6. Run the **lift drawcheck** cell and **eyeball the PNG**: + marker on the flagged object, cyan box wrapping it. If it looks wrong, stop and report — do not train.
7. Run the **lift grade** cell — prints FB2-P1/P2 verdicts. **If K3 or K4 fires, the lane is closed**: a `lane2_KILLED.json` lock is written, the training cells will refuse, and the firing is the finding.
8. Run the **train guard**, **prep**, **leg 1**, **leg 2** cells in order (Run 6 recipe; the pool is the only dial).
9. Run **Stage 4**: infer → grade → **final grade** cell — prints FB2-P3/P4/P5 with the K5/K6 verdicts, completes `lane2_summary.json`, and writes `frozen_selection.json` (the configuration, hashed). Send `lane2_summary.json` back.
10. The **LP-FT section stays guarded off** unless the LP grade earns it and he orders it.
11. **Stage 5 (TEST) stays guarded off** until he orders the headline touch after reading the val grade: he creates `DIRECTOR_TEST_AUTHORIZED.txt` in the folder, `BASELINE_TEST` is filled from the Arm 8 headline record, and only then is `RUN_TEST` flipped. The cell writes `TEST_TOUCHED.json` **before** any test frame is read.

**Named stops** (notebook raises `STOP: <NAME>`; the packaged scripts exit non-zero and the runner cell reports it): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `PARTITION_FENCE` · `CADC_INCOMPLETE` · `CALIB_NOT_FOUND` · `ANNOTATION_NOT_FOUND` · `DRIVE_ZIP_NOT_FOUND` · `LANE1B_TEACH_NOT_FOUND` · `LANE1B_TEACH_INCOMPLETE` · `LANE_KILLED` · `POOL_TOO_THIN` · `LPFT_GUARDED` · `TEST_GUARDED` · `FROZEN_SELECTION_MISSING` · `TEST_NOT_AUTHORIZED` · `TEST_BASELINE_MISSING` · `FROZEN_WEIGHTS_MISSING` · `FROZEN_WEIGHTS_CHANGED` · `SUBPROCESS_FAILED`.

---

## What was built

**The notebook** (`lidar-fencebreak-lane2.ipynb`, 30 cells / 19 code), staged per the design note:

- **Change-record cell first** — the disposition change, stated in the open: Lane 1's FAIL stands untouched; design §5's dependency gate (Lane 1 PASS + FB-P1 PASS) is replaced under the Dec 1, 17:22 ruling by a **data dependency** on Lane 1B's teacher outputs; the design's K1/K2 (Lane-1-grade kills) are retired as spent; K3–K6 are this build's operative kills. Then the **pre-registered predictions verbatim from the design**: FB2-P1 ≥ 0.50 · FB2-P2 within 0.05 of Lane 1 Step 0's val figure 0.1424 · FB2-P6 animal ≥ 25 · FB2-P3 val Ped dist ≥ 0.268 vs Run 6 baseline 0.2483 · FB2-P4 Car IoU delta within ±0.02 · FB2-P5 Car precision drop ≤ 0.05 at matched recall — plus the carried headline set **FB-P2 / FB-P3 (the fence-break criterion) / FB-P4 / FB-P5** for Stage 5.
- **Setup cell** — package/CADC verification, freeze-manifest SHA check, and a **partition guard**: drive enumeration accepts only `train`/`val`. Test enumeration exists in exactly one place — inside Stage 5's guarded cell, after its touch marker (audited below).
- **Stage 1 CONSUME (new, replaces any teach stage)** — verifies Lane 1B's per-drive teach checkpoints (completion marker asserted per file), copies them into this package, counts the teacher images, and records the dependency + Lane 1B summary provenance in `lane2_summary.json`. The `vehicle` stream rides in the checkpoints for audit and is never read by the lift (code-level filter to `animal`/`person`, carried verbatim).
- **Lift stage** — Lane 1B's lift, carried verbatim (it is Lane 2 note §1's machinery): Arm 1 `ground_heights`/`blind_clusters` (band 0.15–1.2 m, cells 0.8/0.4 m, min 3 pts); box-first association (cluster centroid projected into the flagging camera, inside the box); one instance per cluster (highest-confidence flag wins); fitted box from cluster extents (yaw 0, extent floors 0.2/0.2/0.3 m); ST3D gate ≥ 0.5 accept / ≤ 0.2 reject / middle ignored, counts reported; drawcheck cell renders the first accepted instance for the by-eye re-verification the design's §2 requires.
- **Lift grade** — FB2-P1: one-to-one greedy centroid match (≤ 2.0 m) of accepted person-stream instances vs real GT Pedestrian cuboids (points_count > 0). FB2-P2: lift recall on the shared visible denominator, graded against the **registered reference** (Lane 1 Step 0 val per-pair 0.1424), with the denominator difference (per-cuboid on train vs per-pair on val) printed beside the grade and the same-frames train figure printed as context. Kill wiring writes `lane2_KILLED.json` on K3 (P1 < 0.25) or K4 (pool < 100); the train guard re-asserts both.
- **Train stage** — subprocesses into the packaged Arm 8 code with `CADC_ROOT` + `PP_ANCHOR_JSON` in the environment. Recipe = **Run 6 replicated** (same as Lane 1B): stride-10 diet (437 frames), frozen-feature prep from the Run 0 base, CADC-median anchors, LP leg 1 (LR 0.0003, 10 epochs, balance ×3) then leg 2 (init leg-1 epoch-3 checkpoint, LR 0.00024, 7 epochs, balance ×3) — so the val delta attributes to the single dial: **the accepted pool merged as Pedestrian (det 8) positives before anchor assignment**.
- **Val eval** — Arm 8 infer + grade on the 14 frozen-val drives (0.30 reporting threshold); FB2-P3/P4 read from the grade summary; **FB2-P5 by the matched-recall sweep** (per-frame Car IoU matrices computed once, greedy matching re-run per threshold — exact under score-descending greedy). K5 (control break → run invalid) and K6 (P3 miss + P5 break → FENCE REAL) print with the grade. The final grade cell also writes **`frozen_selection.json`**: leg-2 weights path + SHA-256, pool file + SHA-256, val verdicts — the exact configuration Stage 5 may grade, frozen before any test read.
- **Stage 5 TEST (guarded)** — `RUN_TEST = False` assert; then, in order: frozen-selection presence → director authorization file → `BASELINE_TEST` filled from the Arm 8 headline record → frozen weights SHA re-verified → **`TEST_TOUCHED.json` written before any test frame is read** → infer + grade on test → FB-P2 (Car/Ped/Truck deltas ±0.02), FB-P4 (Ped delta −0.01…+0.03), FB-P3 (the runner summary's `animal_det_hits` ≥ 1 over the graded visible frames of 0079 — a count, never a rate), FB-P5 (the Stage 4 sweep machinery re-pointed at the test output). The design's §7 residual-stream control is recorded as a fence in the stage's markdown (Arm 1's 12 of 19 was measured untouched; this cell does not re-measure it).
- **LP-FT section** — built, guarded off (`RUN_LPFT = False` assert), Run 4's dose/depth discipline stated; runs only on his word after the LP grade.

**The package** (in this folder, so the run is one folder on the PC):

- `code/pp_model.py` — **byte-identical** copy of Lane 1B's / Arm 8's (diff-verified).
- `code/run_transfer_lane2.py` — Lane 1B's runner with **only** marker/name renames (14 diff lines, every one a LANE1B→LANE2 / lane1b→lane2 / Lane 1B→Lane 2 string; verified by filtered diff — no grading/matching/threshold code differs).
- `code/train_transfer_lane2.py` — Lane 1B's trainer, same treatment (22 diff lines, renames only, including the runner import and the `--pseudo` help text). Loss, assignment, and training code unchanged.
- `weights/model.safetensors` — Run 0 base copy (SHA-256 `01bf65c4bfca1fb00bc91522ad370a196665ea6a4c28e9437f308c504800275b`). `anchors-cadc.json` — Run 6's file. `edge-case-freeze-manifest-nov27.csv` — hash-verified copy (SHA `ebcf5ccb…a6a1` = pin, re-verified at build time).

**Stated interpretation choices** (each also stated in the notebook where it applies): FB2-P2's registered reference is Lane 1 Step 0's **val per-pair** figure (0.1424) exactly as the design registers it, while the lift recall it grades is computed per-cuboid on train (the Lane 1B computation) — the denominator difference is printed with the grade, not hidden; the same-frames train teacher recall is printed as context. Run 6 recipe replication including its leg-2 chain (the design grades deltas against Run 6's *recorded* val numbers). Pseudo-box yaw fixed at 0 (a fitted extent, per the design §2's named limit). Stage 5's `BASELINE_TEST` is filled at authorization time from the Arm 8 headline record rather than baked in at build time — the build does not invent test baselines.

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (30 cells, ids normalized); all **19 code cells py-compile clean**.
- **Carried-code provenance:** the machinery, lift, lift-grade, train, and val-eval cells are Lane 1B's notebook cells carried with only the registered-ID transforms (FB1B→FB2 with Lane 2's own bars), name renames, and the three stated adaptations (consume stage replacing teach, FB2-P2's registered reference, K3–K6 wiring). Lane 1B's cells are themselves grade-(b) desk-verified and carry grade-(a) components (Lane 1 teacher/projection, Arm 1 clusters, Arm 8 training/grading).
- **CLI cross-check:** every argument the notebook passes to the packaged scripts was programmatically verified present in those scripts' argparse (runner: `--partition/--weights/--out-dir/--tag`, modes check/infer/grade; trainer: `--cache/--stride/--pseudo/--train-mode/--lr/--epochs/--batch/--threads/--balance-rare/--out/--init`, modes prep/train).
- **Guard audit:** Stage 5's cell refuses in order — `RUN_TEST` assert first (before any file check that could touch data), frozen selection, authorization file, baseline — and writes `TEST_TOUCHED.json` ahead of the infer subprocess; the frozen-weights SHA is re-verified against the selection before the touch. Setup's partition guard refuses any partition but train/val; the only test enumeration in the notebook is inside Stage 5, after the marker write.
- **Fence audit:** no cell in Stages 1–4 references the test partition's data; pseudo-labels are graded only against real train cuboids; the lift reads only `animal`/`person` streams.
- **Pins:** freeze manifest SHA-256 re-verified on the packaged copy (`ebcf5ccb…a6a1` = pin); Run 0 base SHA matches Lane 1B's package pin; packaged scripts py-compile clean.

**Not desk-run** (the seam, stated plainly): the full pipeline end-to-end — consume on real Lane 1B outputs, the lift on real point clouds, prep/training, val infer/grade — runs first on his 3050/PC, behind Lane 1B's own run. That is exactly the grade boundary below.

## Grade

**(b) — pieces checked, the seam between them untested.** Every carried component is verbatim from the Lane 1B build (itself grade (b), components grade (a)); every new joint (the consume stage, the FB2-P2 registered-reference grade, the frozen-selection write, Stage 5's guard chain) is desk-verified as itemised above. The end-to-end seam is his run. It becomes (a) when the run's summaries land and are graded against FB2-P1…P6 / FB2-P3…P5.

## Limits

- Lane 2's lift pool is **the same pool Lane 1B produces** (same teach outputs, same lift machinery): Lane 2 is not an independent replication of Lane 1B — it is the §R12.4 lane that carries the headline registrations and the test stage Lane 1B deliberately does not have. If Lane 1B's lift grade fires its K1/K2, expect Lane 2's K3/K4 to read the same pool the same way; the lanes differ in what they may grade, not in the pool.
- The lift's association inherits the design §2's stated soft spot: a centroid near a box edge is a containment coin-flip, and lens distortion is ignored (mild coefficients; the gate, not silent inclusion, absorbs edge cases).
- Pseudo-boxes are axis-aligned fitted extents (yaw 0) — box noise the LP step must tolerate; FB2-P5's price bound is where it shows if it can't.
- Stage 5 grades against `BASELINE_TEST` filled by hand from the Arm 8 headline record at authorization time — a transcription step, fenced by the cell's refusal to run while it is `None`, and the filled values land in `lane2_summary.json`'s test record for checking.
- The animal stream's contribution is a pool count (FB2-P6) and, at the headline, a candidate count (FB-P3) — never a detection rate; the n = 1 fence stands.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
