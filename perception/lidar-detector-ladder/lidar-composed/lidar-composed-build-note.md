Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR composed perception run (weld, piece 1)

Built Nov 26, 2026. Deliverables, in this folder (new
files only; the sibling build folders were read, never
modified):

- `lidar-composed.ipynb` — the composed run
- `lidar-composed-build-note.md` — this file
- `lidar_composed_outputs.zip` — the run's outputs,
  packed by the notebook itself
- No explainer — written later, by design.

Every layer of the pillars stack was graded **alone**:
the sweep chose per-class thresholds on the object
slice, the tracking fix repaired the matcher on the
cap-skip record, the persistence build priced the
K = 3 filter on the plain tracker — each on its own
record, each with its own baseline. This build is the
composition the stack's own review named as the
missing piece: **the three chosen improvements,
assembled on one record, graded against the isolated
effects as reference expectations.** It is piece 1 of
the weld.

## The design — stated before the run

- **The record: the cap-fix record, regenerated.**
  KITTI odometry sequence 00, frames 000000–000199,
  through the cap-fix pipeline exactly as that build
  shipped it — same pinned model and repair, same
  seeded pillar sampling at the cap, same ≥ 0.30
  reporting threshold. The kept boxes (with scores)
  are stored per frame as the run's detection record.
  The record must **reproduce the cap-fix run of
  record**: all 200 frames, per-frame kept counts
  identical to the cap-fix record (its desk and Colab
  runs agree on all 200 frames; verified again at
  this build's census), totals **1,941 Car /
  124 Pedestrian / 99 Cyclist**. That is gate C1
  below, not a hope.
- **Arm A — composition off.** The swept per-class
  thresholds (Car 0.40, Pedestrian 0.35, Cyclist
  0.40 — the sweep build's picks, its rule, its
  floors) applied to the record, then the plain
  greedy matcher (the tracking build's `associate()`,
  carried verbatim): gate 2.0 m, death after 3
  consecutive misses. No persistence filter. This is
  the honest baseline **on this record**.
- **Arm B — composition on.** The same thresholds,
  then the ego-motion-compensated matcher (the
  tracking-fix build's arm B: `associate_world`,
  carried verbatim — centres carried into frame
  000000's Velodyne frame by the ground-truth poses),
  then the persistence filter at **K = 3** (a
  detection is reported only if its track's observed
  length reaches 3), accounted exactly as the
  persistence build accounted it — bite, removed by
  track length, persistent share of the reported
  stream, delay bill. K = 1 and K = 2 are accounted
  beside it, as in that build.
- **Grading, per arm:** unique tracks, observed-length
  median / p90 / max, deaths by reason (`lost` /
  `gap` / `end_of_run`), the share of detections in
  tracks of length ≥ 5, and — for arm B — the
  filter's surgery table and the reported stream's
  persistent-core share.
- **Timing, per the standing rule:** every stage —
  data acquisition (load), detect, threshold, match
  (per arm), persist, score — is wrapped in a
  wall-clock timer and reported as ms per frame with
  the machine named. Acquisition time is reported
  separately from compute. Live progress prints
  (flushed) throughout the detection loop.

## The record difference — named, not buried

The isolated tracking numbers this build is compared
against were measured on the **cap-skip record**: 178
frames, 1,829 detections at ≥ 0.30, a 22-frame hole
at frames 88–109 that closed every open track (17
`gap` deaths) and split objects seen on both sides
into two tracks. This run's record has **no hole**:
all 200 frames, 2,164 detections, `gap` deaths zero
by construction, and chains may run through the
dense stretch. Every comparison below is therefore a
**reference expectation, not a reproduction
target** — the arms here are not expected to
reproduce 320 tracks or 152 `lost` deaths, and any
reading that treats them as the same population is
wrong. The direction and rough size of each isolated
effect is what transfers; the census above is what
changed underneath it.

## Accuracy — where the scorer applies, and where it does not

Sequence 00 ships **without labels**, so the accuracy
build's BEV-IoU scorer does not apply to this record
and **no precision or recall is computed or claimed
for the composed stream** — the same fence the
sequence, tracking and persistence builds stated for
themselves. What the thresholds bought in labelled
terms is already measured, on the object slice, by
the sweep build, and stands here as the reference:
at the picks, Car P/R 0.701 / 0.962, Pedestrian
0.274 / 0.708, Cyclist 0.500 / 0.917 (vs 0.629 /
0.979, 0.211 / 0.719, 0.275 / 0.917 at 0.30) — a
different population (object training frames, the
cap-admitted 115), named as such. The labelled
composition measurement that does exist in the
family is the persistence-labelled build's (the
filter at 0.30 with the plain tracker, tracking
sequence 0015); grading the full composition —
swept thresholds + ego-comp + filter — against
labels is named future work, not silently implied
by anything here.

## How everything carries over — stated plainly

- **Pipeline:** the cap-fix notebook's install,
  fetch, spec/repair, voxelize (with the sampling
  branch), decode/NMS, session/`run_frame` and
  cross-check cells are carried over **byte-for-byte**
  (verified programmatically at build time); the only
  edits are in the fetch cell: this build's
  output-folder name, a wall-clock timer wrapped
  around the fetch (so acquisition time is reported
  as its own stage, per the timing rule), and the
  poses/calibration block appended there (the
  tracking-fix build's, same mirror).
- **Matchers:** the tracking-fix notebook's tracker
  cells — `Track`/`associate()`/`close_all` and
  `WorldTrack`/`associate_world`/`close_all_world` —
  carried over **byte-for-byte**, as are its pose
  parsing and world-frame conversion
  (`P_velo = Tr⁻¹ · P_cam · Tr`). The poses remain
  ground truth — an oracle, named as in that build.
- **Filter accounting:** the persistence build's
  surgery accounting (its definitions, its K levels,
  its persistent-core length of 5, its delay bill),
  re-implemented over arm B's assignments with the
  definitions unchanged.
- **New code in this build, and only this:** the
  threshold stage (a per-class score filter over the
  stored record), the two arm runners (no skip set
  exists on this record), the stage timers, and the
  summary/grading/pack cell.
- **Wheels:** the sibling pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2`,
  `remotezip==0.12.6`. CPU is the planned path.

## Predictions — written before the run

The isolated effects on record, for reference:
thresholds on the object slice cut the ≥ 0.30 stream
by Car −11.9%, Pedestrian −24.1%, Cyclist −45.0%
(TP+FP at the picks vs at 0.30); ego-comp on the
cap-skip record cut Car `lost` deaths 152 → 102
(−33%), total tracks 320 → 266 (−17%), and raised
Car's share in tracks ≥ 5 by +0.045 (0.887 → 0.932);
the K = 3 filter at 0.30 on the plain tracker bit
Car 0.082 / Pedestrian 0.646 / Cyclist 0.791 of the
stream, leaving a reported stream whose persistent
share was Car 0.967 / Pedestrian 0.450 / Cyclist
0.474, at a delay bill of 8.3% of persistent-core
sightings.

- **C1 — the gate.** Cross-check exact (262 → 24 →
  11 kept: 10 Car, 1 Pedestrian, 0 Cyclist), and the
  regenerated record reproduces the cap-fix record
  on all 200 frames — per-frame kept counts at
  ≥ 0.30 identical, totals 1,941 / 124 / 99. A gate,
  not a forecast: if it fires, nothing after it
  means anything.
- **C2 — the threshold stage's bite on this record.**
  The swept thresholds remove **8–16%** of the Car
  stream, **18–32%** of Pedestrian, **35–52%** of
  Cyclist, relative to the ≥ 0.30 record. (The
  object-slice cuts, discounted both ways: this
  record is a continuous drive, not snapshots, but
  its small-class streams are flicker-heavy by the
  persistence build's own accounting.)
- **C3 — arm A against the cap-skip reference.** Arm
  A's total track count lands at **230–300** and its
  Car `lost` deaths at **95–145** — both **below**
  the isolated baseline's 320 / 152, despite this
  record carrying 335 more detections: thresholding
  removes flicker births before the matcher sees
  them, and the missing gap no longer splits tracks
  at frame 88. Median Car track length in arm A:
  **2** (the flicker floor the tracking fix named).
- **C4 — ego-comp inside the composition.** Arm B
  (before the filter) vs arm A: Car `lost` deaths
  fall **20–40%** in relative terms; total tracks
  fall **8–18%**. The isolated effect was −33% /
  −17% on a noisier stream; thresholds have already
  removed some of what ego-comp used to rescue, so
  the band sits slightly under it.
- **C5 — the persistent tail fattens.** Arm B's Car
  share of detections in tracks ≥ 5 exceeds arm A's
  by **+0.02 to +0.06** (isolated: +0.045).
- **C6 — the interaction: the filter bites less
  after composition.** At K = 3 on arm B, the bite
  is **smaller for every class** than the isolated
  filter measured at 0.30 on the plain tracker —
  Car **0.02–0.07** (vs 0.082), Pedestrian
  **0.30–0.55** (vs 0.646), Cyclist **0.40–0.65**
  (vs 0.791). Mechanism, stated in advance:
  thresholding already removed much of the
  low-score length-1 population the filter used to
  eat, and ego-comp lengthens the chains that
  remain, so less of the stream sits in tracks of
  length 1–2 when the filter arrives.
- **C7 — the reported stream is the persistent
  core.** Arm B at K = 3: persistent share of the
  reported stream **≥ 0.93** for Car, **≥ 0.45**
  for Pedestrian, **≥ 0.45** for Cyclist (isolated:
  0.967 / 0.450 / 0.474), and the delay bill stays
  **≤ 12%** of persistent-core sightings (isolated:
  8.3%).
- **C8 — the median still does not move.** Arm B's
  median Car track length lands in **2–4** and does
  **not** reach 5: the tracking fix's lesson was
  that the median track is the flicker population,
  and composition shrinks that population without
  abolishing it.

## Desk verification — Nov 26, 2026 (run at the desk, outputs in hand)

The notebook was executed end to end at the desk
(nbconvert, exit 0, no cell errors) on this VM:
4 vCPU, CPU execution provider, Python 3.12.3,
numpy 2.5.5, onnx 1.23.2, onnxruntime 1.32.0.
The delivered `lidar-composed.ipynb` was verified
after the run: all 25 cell sources are identical to
the executed copy's. The outputs zip the notebook
packed is filed beside the notebook in this folder
(`metrics.json`, `per_frame.csv`, `detections.json`,
`tracks_arm_a.csv`, `tracks_arm_b.csv`,
`track_lengths_by_arm.png`).

**The gate held.** Cross-check exact (262 candidates
→ 24 after NMS → 11 kept: 10 Car, 1 Pedestrian,
0 Cyclist). The regenerated record reproduced the
cap-fix record on **all 200 frames — 0 frames
differing** — totals **1,941 Car / 124 Pedestrian /
99 Cyclist** at ≥ 0.30, 22 frames sampled at the cap,
0 skipped. Detection loop: 245.3 s wall.

**The composed stream at the picks:** Car 1,941 →
1,725; Pedestrian 124 → 70; Cyclist 99 → 47.

**Arm A (thresholds + plain matcher, no filter):**
262 tracks total (Car 181, Pedestrian 47, Cyclist 34).
Car: lost deaths 168, median length 1, p90 38,
share of detections in tracks ≥ 5 = 0.899.
Gap deaths 0 for every class — by construction,
as designed (no hole in this record).

**Arm B (thresholds + ego-comp matcher), before the
filter:** 181 tracks total (Car 99, Pedestrian 46,
Cyclist 36). Car: lost deaths 87, median length 5,
p90 53, share ≥ 5 = 0.966.

**Arm B at K = 3 (the reported stream):** bite —
Car 0.029 (50 of 1,725 removed), Pedestrian 0.614
(43 of 70), Cyclist 0.808 (38 of 47). Persistent
share of the reported stream — Car 0.995,
Pedestrian 0.444, Cyclist **0.000**. Delay bill at
K = 3: 6.3% of persistent-core sightings.

**Timing (machine named above; acquisition kept
separate from compute, per the standing rule):**
acquisition/load 457.0 s wall (model, cross-check
frame, the 200-frame slice — 387,659,104 bytes
fetched by range request — poses, calibration).
Compute, ms per frame: detect 1,226.25 (median
single-frame inference 0.743 s inside it),
threshold 0.01, match arm A 0.37, match arm B 0.33,
persist 0.03, score 0.0 — score is zero because it
does not run here: sequence 00 has no labels, so no
precision or recall is computed or claimed for the
composed stream (the fence stated in the design
above; the picks' labelled P/R stands in the sweep
build's table on its own population).

## Prediction grades — misses standing, predictions above unedited

- **C1 — HELD.** The gate: cross-check exact, record
  reproduced on all 200 frames, totals exact.
- **C2 — MISSED.** Car removal 11.1% landed in the
  8–16% band; Pedestrian removed 43.5% against an
  18–32% band, and Cyclist 52.5% against a 35–52%
  band. On a continuous drive the small-class streams
  are far more low-score-heavy than the object-slice
  cuts suggested.
- **C3 — MISSED.** Total tracks 262 landed in the
  230–300 band, but Car lost deaths came in at 168 —
  above the 95–145 band and above the cap-skip
  reference's 152, despite the missing gap and 335
  extra detections — and median Car length was 1,
  not 2. Thresholding did not calm the plain matcher
  on this record; the flicker population is bigger
  than the isolated baseline implied.
- **C4 — MISSED (on the good side).** Ego-comp paid
  MORE in composition, not less: Car lost deaths
  −48.2% (168 → 87) against a −20…−40% band; total
  tracks −30.9% (262 → 181) against an −8…−18% band.
  The stated mechanism — thresholds removing some of
  what ego-comp used to rescue — was wrong on this
  record; with the dense stretch restored, the
  chains ego-comp can save are longer.
- **C5 — MISSED (narrow, on the good side).** Car
  share in tracks ≥ 5 rose by +0.067 (0.899 → 0.966)
  against a +0.02…+0.06 band.
- **C6 — MISSED (the interaction split by class).**
  Car's K = 3 bite, 0.029, landed in the 0.02–0.07
  band — after composition the filter is nearly free
  for Car. But Pedestrian bit 0.614 against a
  0.30–0.55 band (barely under the isolated 0.646),
  and Cyclist bit 0.808 — slightly ABOVE the isolated
  0.791. Thresholding and ego-comp did not shrink the
  small classes' short-track population: what survives
  the thresholds still almost never chains.
- **C7 — MISSED.** Car's reported persistent share
  0.995 cleared 0.93 and the delay bill, 6.3%,
  stayed under 12%; Pedestrian's 0.444 fell just
  short of 0.45; Cyclist's was 0.000 against ≥ 0.45 —
  no Cyclist detection in arm B sits in a track of
  length ≥ 5 at all (longest Cyclist track: 3), so
  the reported Cyclist stream is persistent-core-free
  by the filter's own definition.
- **C8 — MISSED (on the good side).** Arm B's median
  Car track length reached **5**, not the predicted
  2–4. The flicker floor the tracking fix named was
  a property of the plain matcher on the cap-skip
  record, not of the composed stack: with ego-comp
  on the full record, the median Car track IS a
  persistent track.

**The finding the composition exists to produce:**
the three improvements do not add up independently —
they interact, by class. For Car, composition
compounds: thresholds clean the stream, ego-comp
then cuts lost deaths nearly in half (beyond its
isolated effect), the median track becomes
persistent, and the K = 3 filter's price collapses
from 8.2% of the stream to 2.9%. For Pedestrian and
Cyclist, composition changes almost nothing that
matters: ego-comp barely moves their track counts
(47 → 46; 34 → 36), their detections still live in
length 1–2 tracks, and the filter still eats most
of their stream. The stack's small-class weakness
is upstream — detector stream quality — exactly
where the tracking fix's decomposition pointed.

**Verification grade: (a) at the desk** — ran it
here end to end, output in hand, record assert and
cross-check passed, delivered notebook verified
identical to the executed copy. Per the close-out
rule, the build is complete when Narsiesse's own
run of the same notebook returns a zip that matches
these numbers; until then the Colab side is owed,
not claimed.

**Named limits, on the build itself:** structural
grading only (no labels on sequence 00 — no P/R
computed or claimed); the matcher arms use
ground-truth poses, an oracle; the dense stretch
(frames 88–109) is read through the cap fix's seeded
sampling, so its detections are unbiased estimates,
not full-pillar readings; track counts are counts of
the stated mechanisms, not ground-truth object
counts; ID switches are possible and uncounted.
