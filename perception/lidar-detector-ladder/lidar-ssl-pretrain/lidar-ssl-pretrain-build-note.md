# Build note — SSL pretraining (Arm 8 TRANSFER, §1.5): build the base

*Nov 29, 2026. The build: `lidar-ssl-pretrain.ipynb` beside this note (10 cells). Predictions in §4 were written before the desk smoke ran; the smoke's grades land in §6 and misses stand.*
*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

## 1. What the plan specifies (the spec this build was built to)

Arm 8's first-principles pass, §1.5 ("Self-supervised pretraining on unlabelled winter frames (CADC / Boreas)"):

- **The goal, in the pass's words:** "if no borrowed base matches our weather, *build the base* — masked-reconstruction pretraining (the BEV-MAE pattern) on unlabelled winter LiDAR, then cut the head and fine-tune on the frozen train split."
- **The method family:** BEV-MAE (AAAI 2024) — "BEV-guided masking + density prediction" — with published gains that "shrink as the labelled fraction grows" (+7.22 mAP at 5% labelled data on Waymo). Recipes §R14 #24 grades the family **HAVE-PARTIAL** ("masked modelling — BEV-MAE family; contrastive learning… the contrastive sub-family has never been separated out"). **This build is the masked-modelling family only; no contrastive component is built or claimed.**
- **Position in the arm's order:** last. "§3, dial order puts this candidate *last* — it is the most expensive dial in the arm and the one whose published effect size least matches our label regime" (§1.5); the pass §6 opens §1.5 "only after the first line's headline grade lands." **This build is therefore prepared now and its full run stays gated on that sequence — building the notebook is the desk's assigned part (§2 below); firing the full run is sequenced by the arm, not by this note.**
- **What it feeds:** the arm's own fine-tune machinery — LP first, LP-FT second (saddle S2's remedy), at the arm's frozen LR **0.0003** (Stage 2 Run 3's finding, frozen for Runs 4–6), decisions on val per class, headline on the frozen test once. The comparison that grades it is against the arm's non-SSL configurations (Run 0's control and the dial sequence's LP-FT), per class, never headline alone (S3).

## 2. Data — the freeze governs the corpus

Pretraining is fitting, and the freeze (`hidden_files/edge-case-freeze-nov27.md` §7) assigns fitting to the train partition: "train is for any fitting… An arm that touches test for anything but final grading has spent the freeze and must say so." §1.5 names the corpus knob as "**CADC train frames' raw clouds — labels unused** — vs + Boreas."

**Shipped corpus: CADC train partition only, labels unused.** The notebook enforces it structurally:

- The freeze manifest's SHA-256 is verified in-notebook against the frozen record (`ebcf5ccb…a1`); a mismatch stops the run by name (`FREEZE_MANIFEST_MISMATCH`).
- The corpus is built from manifest rows with partition = train, and the notebook asserts no val/test drive enters it.
- **No annotation file is opened anywhere in the notebook** — the loader only ever opens `lidar_points` bins. Val frames are also excluded: val is the tuning set, and §1.5's named corpus is train frames.

**Corpus census (measured at build time, from the manifest + one drive's zip):**

| | |
|---|---|
| Train drives | 47 (2019_02_27: 35 · 2018_03_06: 8 · 2018_03_07: 4) |
| Train frames | 4,323 |
| LiDAR-only staging size | ≈ 3.2 GB (measured mean bin 0.744 MB × 4,323) |
| Labels opened | none |

**Boreas extension: NOT built in, on purpose.** §1.5 lists "+ Boreas" as the corpus knob's other position; Boreas is a multi-GB download (at most a sequence or two stages on current disk) and a corpus change is a dial decision — the notebook's corpus is train-only, and adding Boreas is one of the decisions in §7, not a default.

## 3. The build

- **Encoder:** the arm's vendored instrument itself — PillarFeatureNet (`vfe`) + BEVBackbone (`backbone`) copied semantically from `pp_model.py` (the implementation verified 420/420 tensors against the base checkpoint), instrument geometry unchanged (0.2 m pillars, ±51.2 m range, 512×512 BEV, stride-4 output). Input convention = the arm's S8 primary: 5 features, intensity ×255, timestamp 0.
- **Pretext:** from the full cloud, per target-map cell (4×4 pillars at the backbone's output resolution): point count → **log-density** and **occupancy** targets. **BEV-guided block masking** (blocks of 4×4 target cells): occupied cells masked at 0.70, empty cells at 0.20; masked cells' pillars are removed from the encoder input entirely. A pretraining-only decoder reconstructs both targets; loss = density MSE (weight 1.0) + occupancy BCE (weight 0.25) over masked cells. The decoder is discarded at export. (§1.5's knob list offers "occupancy reconstruction vs density prediction vs both" — the shipped setting is **both, density primary**, matching BEV-MAE's named pairing; changing it is a one-dial run decision, §7.)
- **Export:** the deliverable artefact is a full detector checkpoint — base `model.safetensors` with `vfe.*` + `backbone.*` replaced by the pretrained tensors and **`head.*` byte-identical** — verified against the base file's own tensor table (420 keys). That file is what the arm's `train_transfer.py --init` consumes.
- **Checkpointing:** per epoch (the arm's CR-T7 rule).
- **Smoke mode:** `SSL_MODE=smoke` shrinks channels/depth and the frame count only — the tiny-encoder machinery miniature Stage 1 §1.5 prescribes ("a reduced smoke (tiny encoder, hundreds of frames) whose only claim is that the machinery runs"). Geometry, voxelisation, masking and export code paths are identical.

**Dials (shipped starting values; one moves per run):** mask ratio 0.70 · empty-cell mask ratio 0.20 · mask block 4 · pretext weights 1.0 / 0.25 · epochs 30 · pretraining LR 1e-3 cosine (a pretraining dial — the fine-tune LR stays the arm's frozen 0.0003) · batch 8 · seed 20261127 (the freeze seed).

**Seat + runtime bracket (estimate, basis stated):** intended seat = the **RunPod A100**, batched with the capstone in the compute plan's Phase 2 window ("capstone + SSL + big retrains in a single rental"); the 3050 or Colab T4 can also run it (Stage 1 §1.5: "runs on the user's GPU (his 3050 / Colab)"). Full run = 4,323 frames × 30 epochs ≈ 130k frame-passes. Basis: BEV-MAE's efficient variant cost ~5 GPU-hours on a P40 for a far larger Waymo programme; our desk smoke measured the machinery at miniature scale only. **Bracket: A100 ≈ 1–3 h · 3050 ≈ 4–10 h · T4 ≈ 3–8 h — an estimate, not a measurement.** Staging to any seat: the notebook + the base weights (24 MB) + ≈ 3.2 GB of train-partition LiDAR bins (or the drives' zips — the reader is zip-aware).

## 4. Predictions (written before the desk smoke)

- **M1 (machinery):** the smoke configuration runs end-to-end; mean total loss of the last epoch is below the first epoch's; a checkpoint is written per epoch; the export merge reproduces the base tensor table exactly (420 keys, head identical, vfe+backbone replaced).
- **M2 (representation, full run):** on held-out *train* frames, the model's masked-cell loss is ≤ 0.80 × the corpus-mean baseline's masked-cell loss. If this fails, the pretraining learned nothing measurable and M3 is expected to fail with it.
- **M3 (the arm question, graded later on val after LP-FT at 0.0003, vs the arm's non-SSL LP-FT configuration):** Car IoU recall delta lands in [−0.02, +0.03]; Pedestrian distance-recall delta lands in [0.00, +0.05]. Basis: saddle S9 — we hold 4,323 labelled train frames, far past the 5% regime where the published +7.22 lives; the honest prior is the small end of the curve. Both deltas ≤ 0 is a named, reportable outcome: "SSL does not pay at 4,323 labels."
- **M4 (the animal fence, S5):** no animal recovery is expected or claimed from this line; any frozen-test animal hit is reported as a surprise, never as a success criterion.

## 5. Run instructions (audited against the notebook's cells, §6)

**Prerequisites:** Python 3.12 + PyTorch (CUDA build on the pod/3050; the desk smoke ran on torch 2.15.0+cpu) + `safetensors` + `numpy`. Files: this notebook; the base weights `model.safetensors` (the conversion's checkpoint, staged from Arm 8's weights folder); the freeze manifest CSV; the CADC tree (train drives' `labeled.zip` or extracted `labeled/lidar_points/data/`).

1. Stage the files; point the environment at them if they are not at the desk defaults: `SSL_CADC_ROOT`, `SSL_FREEZE_MANIFEST`, `SSL_BASE_WEIGHTS`, `SSL_OUT_DIR`.
2. Set `SSL_MODE=full` (it is the default) and, on a shared machine, `SSL_THREADS` as needed.
3. Open `lidar-ssl-pretrain.ipynb` (kernel: Python 3) and **Run All**. The freeze gate prints the verified manifest digest before any data is touched; a wrong split stops the notebook by name.
4. Watch the per-epoch lines: loss + checkpoint written each epoch. A silent notebook is a stopped notebook; an interrupted run loses at most one epoch of checkpoints (resume = re-run with the epoch count reduced is *not* automatic — re-running from scratch is the honest default at this scale).
5. On completion, `lidar-ssl-pretrain-summary.json` in `SSL_OUT_DIR` carries the gates; `ssl-detector-init.safetensors` beside it is the fine-tune artefact.
6. Fine-tune (the arm's step, after the §6 sequence gate): `train_transfer.py --init <ssl-detector-init.safetensors>` — LP, then LP-FT at LR 0.0003, val grades per class; M3 grades there. The frozen-test headline is the arm's final step, once.

## 6. Checks (house three, grades as defined)

- **Desk smoke — grade (a) for the machinery claim it makes.** The delivered notebook executed end-to-end at the desk in smoke mode (nbconvert, torch 2.15.0+cpu, 1 thread, Stage 2 training concurrently on the same box): freeze gate verified the manifest digest; corpus census printed 47 / 4,323 with train-only asserted; loss fell **1.082 → 0.905 → 0.854** over 3 epochs with a checkpoint per epoch; export merge reproduced the base table exactly (420 tensors, 120 vfe+backbone replaced, 300 head identical — dry-run stand-in for the backbone, as designed at smoke geometry). **M1 HELD.** **M2 graded at smoke scale: MISSED, standing** — model 1.168 vs corpus-mean baseline 0.886 (ratio 1.317 vs the 0.80 bar) on 6 held-out frames of the same drive the miniature trained on; the prediction is written for the full run (4,123 training frames × 30 epochs, held-out frames from other drives) and stays open for it — the smoke-scale miss is recorded here so it is never mistaken for a pass. Per Stage 1 §1.5, the smoke supports **no detection or representation claim**; the build's full-geometry pretraining seam is grade **(b)** until the GPU run closes it.
- **Fresh-environment seam test — grade (a).** The delivered notebook was copied into a fresh folder with only the declared sidecars (manifest, base weights, one train drive's `labeled.zip`) and executed there via environment overrides: it ran end-to-end and reproduced the desk smoke **digit-for-digit** (epoch losses 1.082 / 0.905 / 0.854, M1 held). Negative test: a one-word tamper in a copy of the manifest stopped the notebook at the freeze gate with `FREEZE_MANIFEST_MISMATCH`, by name, before any data was touched.
- **Instruction audit — done.** §5 was checked line-by-line against the notebook's cells: the imports are exactly PyTorch + `safetensors` + `numpy` + stdlib; every environment variable named in §5 is read in the config cell (`SSL_MODE`, `SSL_CADC_ROOT`, `SSL_FREEZE_MANIFEST`, `SSL_BASE_WEIGHTS`, `SSL_OUT_DIR`, `SSL_THREADS`); the kernel is Python 3; the per-epoch progress lines, the summary filename (`lidar-ssl-pretrain-summary.json`) and the artefact name (`ssl-detector-init.safetensors`) match the cells that write them; the §5 step-6 handoff matches the arm's recorded `train_transfer.py --init` usage.

## 7. Decisions that remain Narsiesse's

1. **The run gate.** The arm's §6 sequence opens §1.5 only after the dial sequence's headline grade lands (Stage 2 is still in flight). Fire the full SSL run in the A100 batch as planned, or move it earlier — his word.
2. **Corpus extension.** Add Boreas (one sequence, CC BY 4.0, multi-GB download, staged beside the CADC train corpus) or keep the corpus CADC-train-only as shipped.
3. **Pretext variant.** Shipped: density + occupancy, density primary (BEV-MAE's pairing). Density-only or occupancy-only are one-dial variants if he wants them probed.
4. **Dial moves.** Mask ratio (0.70) and epochs (30) are the shipped starting settings; his tuning protocol moves one per run from there.
