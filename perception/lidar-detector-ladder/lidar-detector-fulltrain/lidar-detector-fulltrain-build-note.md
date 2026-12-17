Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — Layer 7, notebook 3: full train + Layer 3 grade

Built Nov 26, 2026. Deliverables, in this folder (new files
only; the sibling builds were read, never modified):

- `lidar-detector-fulltrain-colab.ipynb` — the Colab edition
- `lidar-detector-fulltrain-local.ipynb` — the local edition:
  kernelspec **pinned to `prep-env`** (notebook 1's F6 lesson),
  root `C:\content\lidar_detector_fulltrain`, idempotent setup
  cell extending the shared `prep-env` with pinned torch
  2.7.1 (cu126, so the RTX 3050 is used)
- `lidar-detector-fulltrain-run.py` — the script vehicle:
  the core cells verbatim plus an interpreter banner (the
  route notebook 1's PC run of record took)
- `lidar-detector-fulltrain-build-note.md` — this file
- `desk-run/` — the desk run's area (artifact, logs, summary,
  checkpoints, outputs zip)

**The twin rule:** the two editions share **12 core cells
byte-identical** (intro, data, load/gate, feature build,
model + changes, IoU + grading machinery, model + decoder,
augmentation + proof, predictions, training, grading,
summary) — diffed programmatically at build time. Only the
environment wrapper cells differ. The script vehicle carries
every core code cell verbatim (verified at build time).

## What this notebook is

Notebook 2 smoke-trained our small centre-based detector
(122,187 parameters, no anchors, no borrowed weights) for
6 epochs and sanity-graded it at loose bars. **This
notebook trains the same model properly — 40 epochs, a
cosine learning-rate schedule, light augmentation — and
then grades it with the Layer 3 accuracy machinery**: the
accuracy build's greedy score-order matching and BEV
polygon IoU, per-class precision / recall at IoU 0.5 and
0.7, on the prep artifact's 60 validation frames, at the
stack's 0.30 reference threshold, plus our own threshold
sweep whose operating points are picked by the sweep
build's pre-stated rule (highest swept threshold whose
recall is still at or above the class floor — Car 0.95,
Pedestrian 0.70, Cyclist 0.90; if no threshold above 0.30
meets the floor, keep 0.30).

**What did not change from notebook 2** — stated plainly,
because this build is about training and grading, not
redesign: the model architecture is notebook 2's, cell for
cell; the feature build (32-point cap, 9 features) is
notebook 2's, verbatim; the pillarization, targets and
split are notebook 1's artifact, gated on load by its
member digest (`736e4ce9…77d`, verified at the desk before
anything was built on it); and the loss keeps the
**balanced focal normalization** — notebook 2's finding F1
measured the textbook CenterNet normalization pinning the
heatmap at p ≈ 0.03 (nothing ever decodes), and isolated
the normalization as the brake with a one-frame overfit
test. The balanced form stays, and the loss's own comment
in the notebook says why. Unchanging it silently would
have re-armed the brake.

## What notebook 3 changes — the change records

- **CR1 — the decoder flood, fixed in decode (the smoke
  run's named limitation).** Notebook 2's decoder produced
  8,966 boxes on 60 val frames at threshold 0.25: the 3×3
  local-max test admits every surviving peak, and one
  object grows several near-duplicate peaks around its
  centre. Change: `decode_boxes` gains per-class BEV-IoU
  non-maximum suppression — candidates are taken in score
  order and a candidate is suppressed if its footprint
  overlaps an already-kept same-class box at IoU ≥ 0.5.
  Nothing else in decode changes (same peaks, same top-k,
  same box assembly). The grading decode runs at a 0.05
  floor with top-k 150 per class so the sweep has room;
  the suppression is what keeps that flood readable.
- **CR2 — augmentation: seeded y-flip.** Each training
  frame, each epoch, is mirrored across the x axis
  (y → −y) with probability 0.5, drawn from a generator
  seeded per (epoch, frame) so the draw is identical on
  every machine. The transform mirrors the pillar rows,
  negates the point y and the two y-offsets in the
  features, flips the heatmap target's rows, and at each
  object cell negates the sub-cell y offset and the yaw's
  sine (cosine unchanged, yaw negated). The notebook
  **proves the transform before training**: on a real
  frame, boxes decoded from the flipped regression rows
  must match the geometric flip of the frame's label
  boxes (centre < 1e-5 m, IoU > 0.999999), and the flipped
  dense heatmap must equal the scatter of the flipped
  sparse cells exactly. If the proof fails, the notebook
  stops — augmentation off a wrong transform would teach
  mirrored geometry as truth.
- **CR3 — schedule and length.** 40 epochs (smoke: 6);
  Adam at LR 3e-3 with cosine decay to 3e-4 over the 40
  epochs (smoke: constant 3e-3). Seed 7 throughout, as
  everywhere in this stack.
- **CR4 — checkpoint per epoch, resumable.** After every
  epoch the training cell writes
  `lidar_detector_fulltrain_last.pt` (model + optimizer +
  scheduler + epoch losses + torch RNG state). A re-run
  in the same work root resumes from the next epoch
  instead of starting over; `FT_NO_RESUME=1` forces a
  fresh start. On the 3050 this run is the long pole —
  hours — and an interruption (sleep, a closed lid, a
  Windows update) must cost an epoch, not the run. The
  notebook says so in its training section.

## The grading — machinery, population, and the fence

- **Machinery.** The accuracy build's `score_frame`,
  transcribed: greedy matching in detection-score order,
  each box claims the still-unclaimed same-class label
  with the highest BEV polygon IoU; at or above the bar
  it is a TP; a detection excused by an out-of-subset
  label is *ignored*, not a false alarm; unclaimed labels
  are FN. IoU is the sibling polygon IoU (the prep
  notebook's clipper, already unit-checked against the
  pipeline's `bev_iou` in the accuracy build). Both
  difficulty scorings run: headline **all** labels, and
  the KITTI **moderate** subset as the secondary table.
- **Population — ours.** The 60 validation frames of the
  prep split: **Car 189, Pedestrian 28, Cyclist 16 labels**
  (233 total). Every val frame is graded — our pipeline
  has no pillar-cap skip (prep's seeded sampling is
  upstream of the artifact), so there is no skipped-frame
  hole in this population.
- **Ground truth.** The labels are the artifact's own
  encoded rows, decoded with prep's centre formula — the
  decode notebook 1's checker proved exact against the
  label files (worst centre error 0.000000 m, worst IoU
  1.000000 on its 31-frame sample). One honest difference
  from the accuracy build's grading: the artifact encodes
  only the three scored classes, so there is **no
  unscored-class ignore pool** (a box landing on a Van
  cannot be excused here, because prep never encoded
  Vans). That makes our false-positive counts *harsher*
  than the borrowed record's, not softer.
- **The comparison fence.** The borrowed PointPillars
  record — sweep picks Car P 0.701 / R 0.962 at threshold
  0.40, Pedestrian P 0.274 / R 0.708 at 0.35, Cyclist
  P 0.500 / R 0.917 at 0.40 — was measured on **its**
  population: the 115 cap-surviving frames of the same
  300-frame slice, at IoU 0.5, headline all-labels. Ours
  is 60 different frames (the val split), a different
  label count, no ignore pool. The borrowed numbers are
  quoted in the notebook and in this note as a
  **different-population reference only — never a
  head-to-head claim**, in either direction.

## Predictions — written before any run of this notebook

Stated for the delivered configuration (40 epochs, cosine
3e-3 → 3e-4, y-flip augmentation at p = 0.5, NMS decoder,
seed 7), graded at the 0.30 reference, headline
all-labels, unless a prediction says otherwise:

- **F1 — the curve.** The final epoch's mean total loss
  is ≤ 45% of epoch 1's. (The smoke run fell 32% in 6
  epochs at constant LR; 40 epochs with a decaying tail
  should buy more, and augmentation taxes some of it
  back.)
- **F2 — the flood is fixed.** Total decoded boxes on the
  60 val frames at the 0.30 reference ≤ 1,500 (the smoke
  decoder, no NMS, threshold 0.25: 8,966).
- **F3 — Car, the honest middle.** At IoU 0.5: recall in
  0.55–0.85 and precision in 0.25–0.60. (The smoke run
  matched 0.698 of Car labels at loose bars — centre
  ≤ 2.0 m, IoU ≥ 0.25. The Layer 3 bars are stricter and
  the matching greedier, but 40 epochs is not 6.)
- **F4 — the strict bar bites.** Car recall at IoU 0.7
  ≤ 0.45: a 122k-parameter model trained on 240 frames
  does not place boxes tightly enough for the official
  car bar to be kind.
- **F5 — the sweep rule fires its fallback.** The floors
  (Car R 0.95, Pedestrian R 0.70, Cyclist R 0.90) were
  priced for the borrowed detector's recall level. For
  our model, no swept threshold meets any class's floor,
  so the rule keeps 0.30 for all three classes. The rule
  is the deliverable; if it picks 0.30 everywhere, it did
  its job — it refused to buy precision with recall the
  floors say we cannot spend.
- **F6 — Pedestrian stays the wound.** The smoke run
  matched 3 of 28 Pedestrian labels, with 113 train
  labels to learn from. Expectation set from that, not
  from hope: at IoU 0.5, Pedestrian TP ≤ 8 of 28
  (recall ≤ 0.29) and precision ≤ 0.20. More epochs on
  the same 113 labels do not manufacture a class the
  features barely see; if this misses on the high side,
  that is a finding worth having.
- **F7 — Cyclist, small numbers.** At IoU 0.5: recall in
  0.19–0.50 (3–8 of 16 labels). The smoke run's 6/16 at
  loose bars is the anchor; the band is wide because 16
  labels make every box worth 6 points of recall.
- **F8 — the ordering survives.** At IoU 0.5, recall
  orders Car > Cyclist > Pedestrian — the smoke run's
  ordering, and the train-label counts' ordering
  (888 / 55 / 113 would order Cyclist last; the smoke
  run says the features, not the counts, decide).

<!-- RESULTS: appended after the desk run, below this line. -->

## Desk verification — Nov 26, 2026 (PARTIAL PREFIX, labelled)

Environment: desk VM (Linux, x86_64, shared CPU), the
train build's scratch venv — torch **2.7.1+cpu**, numpy
1.26.4, 4 threads. Vehicle: the delivered script
`lidar-detector-fulltrain-run.py`, run against the
extracted prep artifact (member digest re-verified at
the gate: `736e4ce9…77d`).

**What the desk executed, stated plainly: epochs 1–8 of
the 40** (via the notebook's own `FT_EPOCH_CAP`
mechanism), then the full grading path end to end. The
8 epochs are a true prefix of the delivered run — same
seed, same per-epoch frame order, same per-(epoch,
frame) augmentation draws — not a shortened
configuration. **The full 40-epoch run is the 3050's**
(run of record), with the Colab twin as its reproduction
arm; neither has run yet. Every grade below that the
summary prints is the **8-epoch prefix model's**, and
the summary JSON says so in its own fields
(`epochs_trained: 8`, `full_run: false`,
`predictions_graded_on: a PARTIAL 8-epoch prefix`).

**The interruption — CR4's real-world test.** The first
desk process was killed by a runtime restart after
epoch 7 (log preserved as
`desk-run/fulltrain-run1-interrupted.log`). The
per-epoch checkpoint held all 7 epochs; the relaunch
printed `RESUMED …: 7 epochs already done` and ran
epoch 8. The resumable design was not written for this
desk — it was written for a Windows update on his PC —
but it has now survived the exact failure it exists
for. Epochs 1–7 in the final summary match the
interrupted run's log digit-for-digit (they are carried
in the checkpoint); epoch 8's value has no second run
to cross-check, and that is stated here rather than
smoothed over.

### The curve (prefix)

| Epoch | Total | Heat | Reg L1 |
|---|---|---|---|
| 1 | 0.5587 | 0.1946 | 0.3641 |
| 2 | 0.4525 | 0.1288 | 0.3236 |
| 3 | 0.4309 | 0.1151 | 0.3158 |
| 4 | 0.4149 | 0.1069 | 0.3081 |
| 5 | 0.3926 | 0.0903 | 0.3023 |
| 6 | 0.3710 | 0.0843 | 0.2867 |
| 7 | 0.3706 | 0.0842 | 0.2864 |
| 8 | 0.3500 | 0.0771 | 0.2728 |

Epoch 1 (0.5587) sits beside the smoke run's epoch 1
(0.5563) — the small gap is the augmentation draws.
Eight epochs bought −37.3%; F1's bar (≤ 0.2514) is an
epoch-40 bar and is not met yet, nor claimed.

### The grade (prefix model, 0.30 reference, all labels)

| IoU | Class | TP | FP | FN | P | R |
|---|---|---|---|---|---|---|
| 0.5 | Car | 38 | 6,312 | 151 | 0.006 | 0.201 |
| 0.5 | Pedestrian | 0 | 4,523 | 28 | 0.000 | 0.000 |
| 0.5 | Cyclist | 3 | 3,563 | 13 | 0.001 | 0.188 |
| 0.7 | Car | 3 | 6,347 | 186 | 0.000 | 0.016 |
| 0.7 | Pedestrian | 0 | 4,523 | 28 | 0.000 | 0.000 |
| 0.7 | Cyclist | 0 | 3,566 | 16 | 0.000 | 0.000 |

Moderate subset, IoU 0.5: Car P 0.004 / R 0.231 (24 TP,
14 detections excused by out-of-subset labels — the
ignore machinery firing as transcribed), Pedestrian
0 / 0, Cyclist P 0.001 / R 0.222.

**Machinery sanity, checked before the numbers were
believed:** the sweep curves are monotone and
well-formed (Car TP constant at 38 from threshold 0.05
to 0.65 — every true positive carries a score ≥ 0.65 —
while FP falls smoothly 7,019 → 3,777 over the same
range); the moderate-subset ignore counts are nonzero
exactly where out-of-subset labels exist; the final
checkpoint's file SHA-256 (`d62db0d8…`) and member
digest (`5d1a594e…`) were recomputed independently of
the notebook's code and match its record.

### The flood — the honest headline of the prefix run

**14,439 boxes decoded at the 0.30 reference.** CR1's
NMS did not fix the flood, and the reason is now
measured, not guessed: NMS suppresses *duplicate peaks
of one object*; the flood is *distinct background
peaks* — the balanced loss's weak negative pressure
leaves thousands of unrelated cells above threshold at
8 epochs, and no suppression rule removes boxes that
do not overlap anything. Two fences on the comparison:
the smoke run's 8,966 was itself capped by its
top-k of 50 per class (the uncapped smoke flood was
larger, unmeasured), and this decode allows 150 per
class — so "worse than smoke" is not a clean sentence
either. What is clean: at 8 epochs the heatmap's
background is noisy, precision is near zero, and
whether 32 more epochs with a decaying LR clean the
background enough for F2's ≤ 1,500 bar is an open
question the 3050 run will answer. It is not answered
here, and F2 is graded **missed on the prefix** with
the mechanism named.

### Prediction grades — on the prefix, as the summary prints them

Formal grades land on the full run; the prefix grades
are recorded because the desk ran, and they say:

- **F1 — not yet** (0.3500 vs the 0.2514 epoch-40 bar;
  8 of 40 epochs executed).
- **F2 — MISSED on the prefix** (14,439 vs ≤ 1,500;
  mechanism above).
- **F3 — MISSED on the prefix** (Car R 0.201 below the
  0.55–0.85 band; the prefix model is young — the band
  was written for epoch 40).
- **F4 — HELD** (Car R at IoU 0.7 = 0.016 ≤ 0.45).
- **F5 — HELD** (no class met its floor at any swept
  threshold; the rule kept 0.30 for all three — the
  fallback fired exactly as predicted).
- **F6 — HELD, grimly** (Pedestrian TP 0 ≤ 8, P 0.000
  ≤ 0.20: the wound is exactly where the smoke run
  said it would be).
- **F7 — MISSED by one box** (Cyclist R 0.188 = 3/16
  vs the band's 0.19 floor).
- **F8 — HELD** (R orders Car 0.201 > Cyclist 0.188 >
  Pedestrian 0.000).

### Timing (desk CPU)

Run 1 (interrupted): 2,517 s elapsed to epoch 7,
including load 9.6 s, feature build 106.7 s and the
augmentation proof. Resumed process: epoch 8 in
306 s, val decode 179.7 s, grading (reference + 19-
threshold sweep + picks) 226.9 s. Total desk wall
across both processes ≈ 56 minutes for the 8-epoch
prefix plus the full grading path. The 40-epoch run
at this pace would be ~3.5 hours of desk CPU — which
is why the run of record is the 3050's.

### Seams hit at the desk

1. **Load-cell assert placement (builder's, fixed
   before training).** The first launch died with
   `NameError: objects` — the moderate-column assert
   had been inserted before the array it names is
   assigned. Moved below the assignments; gates
   re-run. Notebook 2's F2 lesson, second verse: a
   name check must respect *order*, not just existence.
   The build gate's AST check now runs per-cell in
   order for exactly this reason.
2. **The runtime restart** (above) — the interruption
   CR4 was designed for; resume verified working.
3. **Builder-side:** the AST gate initially flagged
   function parameters as undefined names; the checker
   was fixed to count `ast.arg` definitions. The gate
   itself is scaffolding, not a deliverable — recorded
   here because it fired.

## Grade

**(a) at the desk for the machinery and the prefix:**
the artifact gate, feature build, augmentation proof,
8 epochs of the delivered configuration, the complete
Layer 3 grading path (reference grade at both IoU
bars and both subsets, the 19-threshold sweep, the
rule's picks), the summary and both checkpoint hashes
all executed end to end here, with the interruption
and resume in the record. **Not (a) — not anything
yet — for the full train itself:** the 40-epoch run
has not happened on any machine. It runs on his 3050
(the long pole; per-epoch checkpoints make it
interrupt-safe) with the Colab twin as the
reproduction arm, and this note's predictions grade
formally on that run.

## Running it

- **Local (PC, the run of record):** run the setup
  cell once, relaunch Jupyter from `C:\content\prep-env`,
  reopen, Run All — or run the script vehicle directly
  with the venv's Python (`python -u`), the route that
  needs no Jupyter at all. The prep artifact is copied
  in from `C:\content\lidar_detector_prep\`
  automatically if present. Expect hours; the
  per-epoch checkpoint means an interruption costs an
  epoch, not the run — just re-run the same command.
- **Colab (the twin):** download the notebook without
  opening it → Colab → File → Upload notebook → Run
  all. Place notebook 1's `lidar_detector_prep.npz` in
  `/content/lidar_detector_fulltrain/` (or run notebook
  1 in the same runtime first); the notebook stops with
  that instruction if the artifact is missing.

## F7 — augmentation proof tolerance, cross-platform (Nov 27, 2026)
- What broke: on Narsiesse's Windows PC (RTX 3050 run of record), augmentation proof 2/2 fired its assert: worst centre 3.32e-06 m (bar 1e-5, PASSED), worst IoU 0.99998843 vs bar 0.999999 (FAILED by ~1.2e-05). Desk (Linux) run of the same proof: centre 0.00e+00, IoU 1.000000 exactly.
- Root: the proof's bar was written for the desk's arithmetic; the decode chain (exp / arctan2 / polygon IoU) rounds differently in the last bits on Windows. A real flip-transform error would be off by metres and IoU near zero; the observed deviation is float noise, ~1e-5.
- Change (approved by Narsiesse, applied identically to run.py + local + Colab notebooks): IoU leg of the proof assert 0.999999 -> 0.9999. ~10x above the measured noise, still ~1000x tighter than any genuine transform error. Centre leg unchanged.
- Result: patched run on his 3050 passed the proof and trained (epoch 11/40 in progress at first photo, loss 0.34-0.35, checkpoints saving per epoch).
- Assistance: Beulah (diagnosis, patch, this record); directed, run, and reviewed by Narsiesse.
