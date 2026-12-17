Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR accuracy notebook (detector vs the answer key)

Built Nov 25, 2026. Deliverables, in this folder (new files
only; the sibling `lidar-3d-detection/` and `lidar-sequence/`
folders were read, never modified):

- `lidar-accuracy.ipynb` — 23 cells: 12 markdown, 11 code;
  no stored outputs
- `lidar-accuracy-build-note.md` — this file
- No explainer — written later, by design.

Layer 3 of the pillars stack. The two builds below it proved
the detector is **steady**: the LiDAR 3D build put 11 boxes
on one frame, and the sequence build showed the counts
barely move over 200 frames. Neither could say the boxes
were **right** — their frames ship without ground truth, and
both notes said so in writing. This build runs the **same**
repaired PointPillars model, the **same** pillarization /
decode / NMS code, and the **same** ≥ 0.30 reporting
threshold over **300 frames of the KITTI object training
set** — the slice of KITTI that ships with human labels —
and grades every box against the answer key: precision and
recall per class, at stated IoU bars, under stated taxonomy
rules.

## How the model and code carry over — stated plainly

- **Model:** re-fetched from the publisher's address and
  held to the same gate as the siblings — `pointpillar.onnx`
  via Git LFS, 19,342,067 bytes, SHA-256
  `b48eada794191301b1255a327542b772152fd9a9364b2c7c184e11e58bcbf517`.
  The repair cell re-proves all 60 original weight tensors
  byte-identical before anything runs.
- **Pipeline code:** the install, spec/repair, voxelize/
  decode/NMS, session/`run_frame`, and cross-check cells are
  copied **byte-identical** from the sequence notebook
  (verified programmatically at build time). The pillar-cap
  behaviour is the sequence build's named `PillarCapError`:
  a frame over the graph's 10,000 pillar slots is recorded
  as `skipped_pillar_cap` — never sampled down to fit. (A
  sampling cap fix is the separate cap-study build; changing
  what the detector saw would change what the accuracy
  numbers mean.)
- **Cross-check:** before any scoring, the pinned demo
  frame goes through the identical `run_frame` and the
  sibling result is asserted exactly — 17,238 points →
  3,947 pillars → 262 candidates → 24 after NMS → **11 kept
  (10 Car, 1 Pedestrian, 0 Cyclist)**.
- **Wheels:** the siblings' pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2` — plus
  `remotezip==0.12.6`. CPU is the planned path.

## The data — and its size, honestly

All from the `avg-kitti` S3 mirror the sequence build used,
no account needed:

- **Velodyne:** one archive of **28,750,710,812 bytes**.
  Entries are stored uncompressed, so `remotezip` fetched
  only frames **000000–000299**: **573,214,320 bytes** for
  the 300 frames (~1.9 MB each) — not 28.8 GB.
- **Labels:** `data_object_label_2.zip` fetched whole —
  5,601,213 bytes, held to a size + SHA-256 gate
  (`4efc7622…ed880`, recorded from the publisher's mirror
  object at build time) — and the slice's 300 label files
  extracted from it.
- **Calibration:** 300 per-frame files fetched from the
  calibration archive (26,854,811 bytes whole; 484,025
  bytes fetched), because the labels live in the camera
  frame and need the transform (below).

**The frame-000008 caution, stated plainly:** the object
archive's 000008 is the **full 122,555-point sweep**
(1,960,880 bytes); the demo frame the family cross-check
uses is a 17,238-point reduction of the same scene
(275,808 bytes). Same street corner, not the same file —
so the cross-check runs the demo frame itself, and
object-frame 000008 is scored as a normal slice frame.

**Licence:** KITTI data is CC BY-NC-SA 3.0 — non-commercial
learning use, which is what this is.

## The judgment calls — all made in the notebook's section 6, before the run

- **Transform:** label boxes are stored in the rectified
  camera frame. The build transforms each box's four
  **bottom corners** through the inverse calibration
  (`R0_rect`, `Tr_velo_to_cam`) into the velodyne frame
  and grades on the ground-plane footprint — corners, not
  just centres, so yaw comes along exactly.
- **Ruler: BEV IoU, named as a simplification.** Official
  KITTI uses 3D IoU, which also divides by height overlap.
  BEV IoU is blind to height error, so these numbers read
  slightly *generous* next to an official 3D evaluation of
  the same boxes. Bars: **0.5 for all classes, 0.7 for
  Car** (the official car bar).
- **Taxonomy:** only **Car / Pedestrian / Cyclist** labels
  are scored — the detector's three classes. A detection
  landing (≥ the bar) on a **Van, Truck, Tram, Misc or
  Person_sitting** label is recorded as **ignored** —
  neither TP nor FP. Grading a Car box on a van as a false
  alarm would grade the label set's vocabulary, not the
  detector; grading it as a hit would invent a class.
- **DontCare plays no part:** the slice carries 610
  DontCare rows whose 3D fields are literally −1 / −1000
  in the file — a 2D-image annotation with no box to
  overlap. It cannot excuse or accuse anything in a BEV
  evaluation, so it is excluded, in the open.
- **Range fence:** a scored label centred outside the
  model's point-cloud range (x 0…69.12 m, y ±39.68 m) is
  excluded (17 Car labels in this slice); a detection
  matching one is ignored, not an FP.
- **Difficulty:** the headline scores **all** scored
  labels. A secondary pass scores the **KITTI moderate
  subset** (2D height ≥ 25 px, occluded ≤ 1, truncated
  ≤ 0.30) — the subset the publisher's AP table is quoted
  on. In that pass, detections landing on scored-class
  labels outside the subset are ignored, per KITTI
  convention.
- **Matching:** greedy in detection-score order, same
  class only, one label per detection; a duplicate box on
  an already-claimed label is an FP.

The slice's answer key, counted before scoring: Car 1,094
labels (621 moderate & in range, 17 out of range),
Pedestrian 141 (116 moderate & in range), Cyclist 71 (49),
plus the unscored Van 100 / Truck 42 / Misc 38 / Tram 32 /
Person_sitting 14 and 610 DontCare rows.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5, onnx
1.23.2, onnxruntime 1.32.0 (the pinned wheels), remotezip
0.12.6, CPU only. Two passes:

**Pass 1 — independent prototype** (the scorer written
standalone before the notebook existed), frame 000008
only: 122,555 points → 7,262 pillars → 303 candidates →
33 after NMS → 12 kept; scored **6 TP / 4 FP / 0 FN** Car
and **2 FP** Pedestrian, with matched-car IoUs of
0.82–0.97 — the camera→velodyne transform landing the
labels on the detections, not near them.

**Pass 2 — the notebook's own cells, executed end-to-end**
(nbconvert, fresh `/content/lidar_accuracy`, downloads
re-fetched and re-hashed, delivered configuration
unchanged): all 11 code cells ran, **zero errors**. Pins
verified (model, cross-check frame, labels zip). The
polygon-IoU unit checks passed (the scorer agrees with the
pipeline's own `bev_iou` to <1e-9; identical boxes 1.0,
disjoint 0.0). The transform sanity gate passed (frame
000008's 6 Car labels land in range). **Cross-check
passed exactly.** Frame 000008's scored row in the
notebook's own output — 6 TP / 4 FP / 0 FN Car, 2 FP
Pedestrian, 12 kept — **matches the independent prototype
digit-for-digit**. The delivered `.ipynb`'s cell sources
were verified identical to the executed copy's, and the
delivered file carries no stored outputs.

### What the run measured

**115 frames scored, 185 skipped by the pillar cap** —
the build's biggest finding, and it is about the model,
not the scorer (below). Scoring-loop wall 314 s; inference
median 2.03 s per scored frame.

| Class | IoU | Subset | TP | FP | FN | Ignored | Precision | Recall |
|---|---|---|---|---|---|---|---|---|
| Car | 0.5 | all | 382 | 225 | 8 | 13 | **0.629** | **0.979** |
| Car | 0.7 | all | 366 | 243 | 24 | 11 | **0.601** | **0.938** |
| Pedestrian | 0.5 | all | 64 | 239 | 25 | 0 | **0.211** | **0.719** |
| Cyclist | 0.5 | all | 22 | 58 | 2 | 0 | **0.275** | **0.917** |
| Car | 0.5 | moderate | 216 | 225 | 1 | 179 | 0.490 | 0.995 |
| Car | 0.7 | moderate | 210 | 243 | 7 | 167 | 0.464 | 0.968 |
| Pedestrian | 0.5 | moderate | 58 | 239 | 16 | 6 | 0.195 | 0.784 |
| Cyclist | 0.5 | moderate | 19 | 58 | 0 | 3 | 0.247 | 1.000 |

Read it straight:

- **The detector finds nearly everything it is allowed
  to look at.** On the frames that ran, Car recall is
  0.98 at IoU 0.5 and still 0.94 at the strict 0.7 bar;
  Cyclist recall 0.92; Pedestrian 0.72. Only 8 of 390
  scored Car labels on those frames were missed outright.
- **It also cries wolf, worst on the small classes.** At
  the family's fixed 0.30 reporting threshold, precision
  is 0.63 (Car), 0.21 (Pedestrian — 239 false alarms
  against 64 hits) and 0.28 (Cyclist). The 0.30 threshold
  was inherited for cross-build comparability, never
  tuned; this table is what that choice costs, measured.
- **The moderate-pass precision dip is arithmetic, not
  behaviour.** In the moderate pass, detections that hit
  harder-than-moderate labels move from TP to *ignored*
  (Car: 179 of them) while the FP count is unchanged, so
  the precision denominator shrinks and the rate drops
  even though recall rises. The table prints the counts
  beside the rates so this can be seen, not wondered at.
- **Frame 000008's plot** (in the outputs zip) shows the
  shape of the whole result in one frame: 6 green TPs
  tight on their labels, 6 orange FPs — several sitting on
  real point clusters outside the camera's labelled set —
  and 0 missed labels. The other two plots are rule-chosen:
  frame 000015 (most FPs: 19, with 0 FN) and frame 000142
  (most FNs: 4, with 4 FP). All eyeballed: boxes sit on
  real clusters; nothing floats on empty ground.

### The pillar cap on this slice — 185 of 300 frames

The sequence build lost 22 of 200 odometry frames (11%)
to the graph's fixed 10,000-pillar input. On the object
slice the same limit admits only **115 of 300 frames
(38%)**. This was verified, not assumed: skipped frames
spot-recomputed with the notebook's own voxelize overflow
at 13,661–15,130 occupied pillars, and the frames that
*did* run top out at 9,960 — the scored set is pressed
against the fence. The object scenes are simply denser
inside the model's range than the odometry drive was.

Two consequences, stated plainly:

- **Every rate above describes the sparser 38% of the
  slice.** The skipped frames are not zeros — they are
  excluded, labels and all — but the scored frames are
  density-selected, so the rates are the detector's
  accuracy on the scenes its input budget admits, not on
  the slice as a whole. Any future cap fix changes the
  population, not just the count, and its numbers will
  not be directly comparable to these.
- This is a property of the **published graph** (a fixed
  10,000-pillar input tensor), measured here at dataset
  scale for the first time in this build family.

### Prediction grades — as printed by the notebook's own grading cell

- **P1 cross-check exact — HELD.**
- **P2 Car @0.5 (P 0.70–0.92, R 0.50–0.72) — MISSED** on
  both halves, in opposite directions: precision 0.629
  below the band, recall 0.979 above it.
- **P3 Car @0.7 (P 0.62–0.90, R 0.38–0.62) — MISSED:**
  precision 0.601 just below, recall 0.938 far above.
- **P4 Pedestrian @0.5 (P 0.40–0.75, R 0.28–0.55) —
  MISSED** the same way: precision 0.211 below, recall
  0.719 above.
- **P5 Cyclist @0.5 (P 0.45–0.80, R 0.30–0.60) — MISSED**
  the same way: precision 0.275 below, recall 0.917 above.
- **P6 — MISSED as written.** Its direction half **held
  for all three classes** (moderate recall ≥ all-labels
  recall: Car 0.995 ≥ 0.979, Pedestrian 0.784 ≥ 0.719,
  Cyclist 1.000 ≥ 0.917); its cap half missed by a wide
  margin (185 skips vs ≤ 30 predicted).

The pattern in P2–P5 is one calibration error, named: the
bands were anchored on the publisher's **AP** table. AP
integrates precision over the whole score range on the
moderate subset under 3D IoU; it is not a prediction of
precision/recall at one low fixed threshold under BEV
IoU. At 0.30 with a footprint ruler, the detector is far
more *willing* than the bands assumed — it finds almost
everything (recall up) and reports a great deal besides
(precision down). The misses stand in the run's own
grading, unedited; the lesson is recorded here rather
than the bands being widened after the fact.

Desk scratch (builder script, prototype, executed
notebook, outputs zip, metrics, plots) is retained in the
goal's `hidden_files/lidar-accuracy-scratch/`.

## Gaps / open seams — stated without varnish

- **The scored population is density-selected** (above):
  115 of 300 frames, chosen by the model's pillar budget,
  not by us. The rates are exact for those frames and
  ungeneralisable past them without the cap fix.
- **Small denominators on the small classes:** on scored
  frames, Pedestrian recall rests on 89 scored labels and
  Cyclist on 24. Cyclist recall of 0.917 is 22 of 24 —
  two boxes either way move it by ~8 points. The counts
  are printed beside every rate for exactly this reason.
- **BEV IoU, one operating point, 300 frames** — not
  official KITTI AP (which needs 3D IoU, all 7,481 frames
  and an interpolated PR curve). Nothing here is an AP
  number and none is dressed as one.
- **Recall is graded against labels, not the world.** An
  object the camera never showed the annotators is in
  nobody's denominator; some "false positives" sit on
  real clusters that are plausibly exactly that (visible
  in frame 000008's plot). The count stands as FP under
  the stated rules; the caveat stands beside it.
- **The Colab Run-all is still Narsiesse's to make.** The
  desk run closes the code seam; Colab's environment is
  the same untested remainder the sibling builds carried
  at this point, and the notebook's first Colab run
  re-grades every prediction against its own machine and
  its own fetch.

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook executed end-to-end at its full delivered
configuration (300-frame slice, both IoU bars, both
difficulty subsets), on its own cells, with zero errors:
pins and gates passed, cross-check exact, the scorer
unit-checked against the pipeline's own IoU, frame
000008's scored row reproduced by an independent
prototype digit-for-digit, the outputs zip produced and
its plots eyeballed. The prediction misses (P2–P6) are
part of the result, not a bar to the grade — the run is
the evidence, and what it measured is recorded above,
misses included.
