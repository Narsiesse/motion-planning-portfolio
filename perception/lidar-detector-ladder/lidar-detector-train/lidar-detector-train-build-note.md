# Layer 7, notebook 2 — model + smoke train: build note

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

**What this is.** The second notebook of the Layer 7 LiDAR detector stack. Notebook 1 (data prep, closed grade (a) on three machines) produced the verified artifact `lidar_detector_prep.npz`. This notebook builds a small centre-based detector of our own on that artifact and runs a **smoke train**: enough training to prove the pipeline learns — loss falls, the model decodes to boxes, decoded boxes sanity-match the validation labels at loose bars stated in advance. It is not a competitive detector and makes no accuracy claim; that fence is printed in the notebook itself.

**Files in this folder**

- `lidar-detector-train-colab.ipynb` — Colab edition (12 cells).
- `lidar-detector-train-local.ipynb` — local edition (14 cells), kernelspec **pinned to `prep-env`** (notebook 1's F6 lesson), root `C:\content\lidar_detector_train`, idempotent setup cell extending the shared `prep-env` venv with pinned torch 2.7.1 (cu126 build, so the RTX 3050 is used).
- `lidar-detector-train-run.py` — script vehicle: the core cells verbatim plus an interpreter banner (the route notebook 1's PC run of record took). The desk run of record below used this vehicle.
- `desk-run/` — the desk run's area: the extracted prep artifact, both run logs, the summary JSON, the checkpoint, and the outputs zip.

**Twin check.** The 11 core cells are byte-identical between the two notebooks and appear in the same order in both (verified programmatically at build time: all present, order preserved). The script vehicle carries every core code cell verbatim (verified). Only the environment wrappers differ.

## Design

- **Input.** The prep artifact, gated on load by its member digest — the desk extraction verified at `736e4ce90d3a3273223c39895d2af25f40c2122dae6579be0bdc3468bb66677d` before training, and the notebook asserts the same gate on every run. Grid 496 rows × 432 cols, 0.16 m pillars, split 240 train / 60 val (seed 7). Train labels: Car 888, Pedestrian 113, Cyclist 55. Val labels: Car 189, Pedestrian 28, Cyclist 16.
- **Features.** The 32-points-per-pillar cap that prep deliberately deferred is applied **here**, at feature-build time (seeded uniform subsample per pillar). 9 features per kept point: x, y, z, intensity, offset to the pillar mean (3), offset to the pillar centre (2). The cap kept **12,973,514 of 14,894,942** stored points (removed 12.9%). A small per-pillar MLP (9→32→32) with a per-pillar max produces the 32-channel pseudo-image at full grid resolution.
- **Backbone.** Three stride-2 conv blocks (32→32→48→64, GroupNorm + ReLU), a 1×1 reduce to 32 channels, bilinear upsample ×8 back to full resolution. **122,187 parameters** total — genuinely small, by design.
- **Heads (1×1 convs).** Heatmap: 3 channels (Car, Pedestrian, Cyclist) against prep's Gaussian-splat targets. Regression: 8 channels (sub-cell offset, z, log l/w/h, sin/cos yaw), L1 at object centre cells only. No anchors, no borrowed weights.
- **Decode.** Per class: 3×3 local-max peaks above score 0.25, top 50 per class per frame, boxes assembled from the regression channels at peak cells.
- **Smoke grade.** Reuses the prep checker's centre-distance / BEV-IoU machinery (its BEV-IoU block is embedded verbatim) with greedy per-class matching at loose smoke bars: centre ≤ 2.0 m **and** BEV IoU ≥ 0.25. The notebook states plainly that these are not the Layer 3 accuracy bars.

## Finding F1 — the loss normalization was the brake (found in prototyping, fixed before the delivered run)

The first prototypes used the textbook CenterNet penalty-reduced focal loss (both terms averaged over the positive cells). The result, measured three ways:

- Loss fell (11.8317 → 4.3780 over 3 epochs × 120 frames) but **decode produced zero boxes on all 60 val frames** — and zero on train frames, at thresholds down to 0.10.
- Diagnosis: the heat signal was in the right places at ~30× too small a scale. Global max sigmoid p on val frames was 0.033–0.039; Car centre cells sat at 0.015–0.033, at or near each frame's max. The model had learned *where*, at a scale that could never cross a decode threshold.
- The heatmap targets were verified exact (exactly one 1.0 cell per object, at its centre cell), ruling out a target bug. A positive-term weight of ×8 with a higher LR (proto4) still decoded zero.
- The discriminating test — overfit one 16-object frame for 300 steps under both normalizations — isolated it: the textbook form needed ~240 steps to push centres to 0.31–0.68; the **balanced form** (positive term averaged over positives, negative term averaged over all cells) had centres at 0.62–0.92 by step 60. Mechanism: at ~4 positives against ~640k cells per frame, dividing the negative term by the positive count lets the negative mass drag the whole map toward zero faster than the positives can climb.

The delivered notebook uses the balanced normalization, says so in its model section and in the loss's own comment, with the reason. The textbook form is not hidden — this section is its record.

## Predictions — written before the desk run

Stated in the notebook's predictions section for the delivered configuration (6 epochs, all 240 train frames, LR 3e-3, balanced focal normalization, seed 7):

- **T1** Epoch-6 mean total loss ≤ 50% of the epoch-1 mean.
- **T2** Epoch-6 mean regression L1 ≤ 85% of the epoch-1 mean.
- **T3** At threshold 0.25, ≥ 45 of 60 val frames yield ≥ 1 decoded box, and total decoded lands between 150 and 3,000.
- **T4** ≥ 20% of the 189 val Car labels smoke-matched.
- **T5** Car matched fraction exceeds both Pedestrian and Cyclist matched fractions.
- **T6** Pedestrian + Cyclist matched labels total ≥ 3.
- **T7** Full desk run (features + training + grading) ≤ 75 minutes on the desk CPU.

## Desk run of record

- **Vehicle:** the delivered script `lidar-detector-train-run.py`, run with the scratch venv's Python (torch **2.7.1+cpu**, numpy 1.26.4, 4 threads, CUDA unavailable at the desk). Machine: the desk VM (Linux, shared CPU). The artifact gate passed on the extracted prep npz before any training.
- **Run 1** trained and graded fully, then crashed in the summary cell — **Finding F2:** the summary cell referenced names the core cells never defined (`epoch_means`, `DEV`, `N_PARAMS`, `TIMINGS`, a lowercase `grade`) where the core actually provides `EPOCH_LOSSES`, `DEVICE`, `n_params`, `TIMING`, `GRADE`. The trained weights were lost with the process. Fix: the summary cell only was rewritten against the core's actual names, and a static cross-check (every external name the summary uses is defined by an earlier cell) was added to the build gate. Run 1's log is preserved as `desk-run/train-run1-crashed-at-summary.log`; its numbers are the reproduce baseline below.
- (Process note: the very first launch of run 1 was killed ~90 s in by a runtime restart, before any output existed; it was relaunched detached. No code defect.)
- **Run 2** completed end to end: `SMOKE TRAIN DONE`.

**Reproduce check.** Run 2's epoch means and smoke-grade lines match run 1's **digit-for-digit** (seeded determinism across two full desk runs; only elapsed times differ).

### Results — epoch means

| Epoch | Total | Heat | Reg L1 |
|---|---|---|---|
| 1 | 0.5563 | 0.1956 | 0.3607 |
| 2 | 0.4460 | 0.1251 | 0.3209 |
| 3 | 0.4255 | 0.1142 | 0.3112 |
| 4 | 0.4184 | 0.1123 | 0.3061 |
| 5 | 0.3962 | 0.0977 | 0.2985 |
| 6 | 0.3778 | 0.0905 | 0.2873 |

The loss fell every epoch: total −32.1%, heat −53.7%, regression −20.3% from epoch 1 to epoch 6.

### Results — smoke grade (60 val frames, threshold 0.25)

| Class | Labels | Decoded | Matched | Matched / labels | Median centre err (matched) |
|---|---|---|---|---|---|
| Car | 189 | 3,000 | 132 | 0.698 | 0.63 m |
| Pedestrian | 28 | 2,998 | 3 | 0.107 | 0.18 m |
| Cyclist | 16 | 2,968 | 6 | 0.375 | 0.25 m |

Frames with ≥ 1 decoded box: **60 / 60**. Total decoded: **8,966**.

### Prediction grades

- **T1 — MISS.** 0.3778 vs the 0.2782 bar. The loss fell steadily but did not halve; the bar was extrapolated from the single-frame test, where the fall was faster. The miss stands.
- **T2 — PASS.** 0.2873 ≤ 0.3066.
- **T3 — MISS.** Coverage passed (60/60 frames) but the total decoded, 8,966, blew through the 3,000 upper bound: nearly every frame filled the 50-per-class decode cap. The balanced loss's weak negative pressure leaves many background cells above 0.25. The miss stands — and it names the smoke decoder's known limit: no score discipline, no NMS. Matched fractions above are recall-side only; precision at this threshold would be poor and is not claimed.
- **T4 — PASS.** Car 0.698 ≥ 0.20.
- **T5 — PASS.** 0.698 > 0.375 (Cyclist) > 0.107 (Pedestrian).
- **T6 — PASS.** 3 + 6 = 9 ≥ 3.
- **T7 — PASS.** ≈ 31.7 min total desk wall (below).

### Timing (desk CPU, run 2)

| Stage | Time |
|---|---|
| Artifact load + digest gate | 6.9 s |
| Feature build (300 frames, cap applied) | 98.2 s |
| Training (6 epochs × 240 frames) | 1,776.5 s (29.6 min) |
| Smoke grade (60 frames) | 18.4 s |
| **Total** | **≈ 1,900 s ≈ 31.7 min** |

### Checkpoint identity (prep lesson: record both)

- File: `lidar_detector_train_checkpoint.pt` (500,925 bytes, 34 tensors), in `desk-run/` and inside `lidar_detector_train_outputs.zip`.
- File SHA-256: `b34986051223efbfbab2356fec635067aa546114b6a980b723695c94652c49b4`
- Member digest: `037b56cf0364e7e93dec76f6bcfe12dbea4c0f8f0ed97d066af1a30a634888f3`
- Both were recomputed independently of the notebook's own code after the run and match its record exactly. Outputs zip SHA-256: `e793060e92801881b237f2922ff208191d2c57707a8dab43957cb938f7495479`.

## Claim fence and limitations

Smoke train: it proves the training pipeline learns — the loss falls, the model decodes, and its boxes find a real fraction of the validation objects at loose bars. It is not a competitive detector and no accuracy claim is made. Named limits: the decoder floods (T3's miss — most decoded boxes match nothing; a score threshold tuned for precision, or NMS, belongs to the full-train notebook); Pedestrian recall is weak (0.107 on 28 labels, the smallest class by count after Cyclist); regression is trained only at centre cells and only for 6 epochs; the desk run is CPU — the same core on the 3050 or Colab GPU is expected to reproduce the numbers under the same seed, and that cross-machine reproduce is still owed (this build is grade (a) at the desk; his-machine runs have not happened yet).

## Running it

- **Colab:** download the notebook without opening it → Colab → File → Upload notebook → Run all. Place notebook 1's `lidar_detector_prep.npz` in `/content/lidar_detector_train/` (or run notebook 1 in the same runtime first); the notebook stops with that instruction if the artifact is missing.
- **Local (PC):** run the setup cell once, relaunch Jupyter from `C:\content\prep-env`, reopen, Run All — or run the script vehicle directly with the venv's Python (`python -u`), the route that needs no Jupyter at all. The prep artifact is copied in from `C:\content\lidar_detector_prep\` automatically if present.
