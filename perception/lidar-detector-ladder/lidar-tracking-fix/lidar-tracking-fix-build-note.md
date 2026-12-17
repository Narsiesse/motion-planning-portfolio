Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR tracking-fix notebook (the tracking build's matcher, repaired and re-graded)

Built Nov 25, 2026. Deliverables, in this folder (new files
only; the sibling `lidar-tracking/`, `lidar-prediction/`
and `scan-matching-kitti/` folders were read, never
modified):

- `lidar-tracking-fix.ipynb` — 25 cells: 12 markdown,
  13 code; no stored outputs
- `lidar-tracking-fix-build-note.md` — this file
- No explainer — written later, by design.

The tracking build's headline was double: the detector's
output is dominated by persistent objects (88.7% of Car
detections in tracks of length ≥ 5), **and** its minimal
centre-distance tracker fragments badly while measuring
them — 1,829 detections → 320 tracks, median Car track
**2 frames**, **152** Car tracks dead of `lost`. That
build named the diagnosis itself: association in the
sensor frame with no ego-motion compensation, so the
ego-vehicle's own travel eats the 2.0 m gate and chains
break. This build tests the diagnosis the only honest
way: **everything frozen, only the matcher changes** —
same 200 frames, same detector, same gate, same death
rule — and three matcher arms over one identical,
asserted detection set:

- **Arm A — baseline.** The tracking build's tracker,
  code carried over verbatim, sensor frame. It must
  reproduce the recorded baseline **exactly** or the
  notebook stops.
- **Arm B — ego-motion compensation.** Centres carried
  into one fixed world frame by the ground-truth poses;
  matching on last world position.
- **Arm C — ego-comp + predict-then-match.** As B, but a
  track presents its constant-velocity predicted
  position (two-point velocity, world frame) — the
  prediction build's model moved into the matcher.

## How everything carries over — stated plainly

- **Model, pipeline, frames, skip mechanism: unchanged,
  verbatim.** The notebook stands alone like its
  siblings: same pinned artifact (19,342,067 bytes,
  SHA-256 `b48eada7…517`), same repair (60/60 weights
  re-proven byte-identical), pillarization / decode /
  NMS carried over byte-for-byte from the tracking
  notebook (verified programmatically at build time),
  same remotezip slice of sequence 00 frames
  000000–000199, same `PillarCapError` skip recorded in
  the open. The cross-check gates the run as always:
  262 → 24 → **11 kept (10 Car, 1 Pedestrian,
  0 Cyclist)** or the notebook stops.
- **Detections are produced once and asserted.** The
  loop stores each frame's kept boxes (the prediction
  build's bookkeeping change), then asserts the table
  against the sequence build's verified record —
  178 run / 22 skipped (frames 88–109), totals
  **1,625 / 113 / 91** — before any arm runs. All three
  arms consume that one stored set.
- **Poses: the scan-matching build's parsing, carried
  over.** The two small archives (poses 1.3 MB, calib
  0.6 MB) come from the same mirror; published poses are
  camera-frame and are converted by conjugation,
  `P_velo = Tr⁻¹ · P_cam · Tr`. **Frame bookkeeping,
  stated once:** the world frame is frame 000000's
  Velodyne frame; a detection centre (x, y, z) at frame
  *i* is carried there by `P_velo(i)`; matching uses
  (x, y) — the matcher stays a bird's-eye matcher, only
  the frame changes. Measured scale of what arm A works
  under: ego travel per frame step, **median 0.79 m,
  max 1.06 m** — about 40% of the gate, spent before any
  object moves.
- **The arms' shared skeleton is frozen.** Per-class
  greedy nearest-first association inside the same
  **2.0 m** gate (ties by track id, then detection
  order), birth on unmatched detection, death after
  **3 consecutive misses** (`lost`), the gap closing
  every open track in **all three arms** (`gap`),
  `end_of_run` at frame 199, length counted in observed
  frames. `associate_world` mirrors the baseline
  `associate()` line for line; the only differences are
  the coordinates detections arrive in and the position
  a track presents. Arm C's velocity is the raw
  two-point difference — jitter and all, knowingly (the
  prediction build measured that jitter); no Kalman
  filter, no uncertainty gate, no death-rule tuning.
- **Wheels:** the sibling pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2`,
  `remotezip==0.12.6`. CPU is the planned path.

## Predictions — written before the run

F1 cross-check exact. F2 detections reproduce **and arm
A reproduces the baseline exactly** (320 total; Car 181,
median 2, 152 lost — every class, every statistic).
F3 arm B cuts Car `lost` deaths ≥ 30% (152 → ≤ 106).
F4 arm C median Car track length ≥ 5. F5 arm C total
tracks ≤ 240. F6 arm C Car `lost` deaths ≤ arm B's. The
reasoning is printed in the notebook's predictions
section.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5,
onnx 1.23.2, onnxruntime 1.32.0 (the pinned wheels),
remotezip 0.12.6, CPU only. Three executions, reported
whole — the first two are part of this build's record:

**Execution 1 — stopped at the baseline gate, and the
gate was wrong, not the tracker.** The notebook ran
through detection (table asserted exact) and the arms,
then stopped on its own F2 assert: arm A "did not
reproduce the baseline." A diagnostic pass over the same
cached data, diffing arm A against the recorded baseline
field by field, showed **every field exact** — all three
classes, every statistic, 320 total. The defect was in
this notebook's new comparison helper: its first check
read `len(got)` on a per-class dictionary — the number
of *classes* (3) — where it meant the total track count,
so the gate failed unconditionally. **The fix** was
confined to that helper (sum the per-class track counts)
plus two wording tightenings where this build's text had
quoted the prediction build's ~0.85 m ego-step figure
and the poses cell then measured 0.79 m (now ~0.8 m).
Tracker, pipeline, arms, predictions: untouched. This
episode is recorded rather than smoothed over because
it is the F2 gate working as designed in reverse: a
comparison that cannot pass proves nothing either, and
the field-by-field diff is what separated "tracker
wrong" from "ruler wrong."

**Execution 2 — interrupted by a runtime restart** a few
minutes in; nothing was written and the scratch data
directory was wiped with the environment. No code
changed in response.

**Execution 3 — the delivered file, completed
end-to-end, zero errors.** Cross-check PASSED exactly.
Detection loop: 178 run / 22 skipped, wall 450 s,
totals asserted identical to the sequence build's
record. The three arms ran in 0.7 s over the stored set.
**Arm A: EXACT MATCH** against the recorded baseline —
every class, every statistic. The outputs zip packed
with exactly the promised contents (`metrics.json`,
`per_frame.csv`, `tracks_arm_a.csv`, `tracks_arm_b.csv`,
`tracks_arm_c.csv`, cross-check BEV, and the
length-by-arm histogram — eyeballed: arm A's length-1
spike stands ~84 tracks high, arm B's drops to ~49 with
the tail fattening out to 71, arm C between them,
matching the table).

**The three-arm result, as printed by the notebook**
(Car headline; totals and the other classes below):

| arm | Car tracks | median | p90 | max | lost | gap | end | detections in tracks ≥ 5 |
|---|---|---|---|---|---|---|---|---|
| A baseline (sensor) | 181 | 2 | 33 | 66 | 152 | 14 | 15 | 88.7% |
| B ego-comp | **129** | 2 | **42** | **71** | **102** | 14 | 13 | **93.2%** |
| C ego-comp + predict | 142 | 2 | 40 | 71 | 114 | 15 | 13 | 91.4% |

Total tracks: **A 320 → B 266 → C 275**. Pedestrian
tracks: 74 → 70 → 70 (median 1 throughout; share in
tracks ≥ 5: 15.9% → 18.6% → 18.6%). Cyclist: 65 → 67 →
63 (median 1; share 9.9% → 5.5% → 15.4% — small counts,
read as counts). Gap deaths are 17 in every arm, as
they must be: the gap is a frozen rule, not a matcher
choice.

**Prediction grades, as printed by the notebook's own
grading cell:** F1 HELD. F2 HELD (exact). **F3 HELD**
(arm B Car `lost` 102 ≤ 106 — a 33% cut). **F4 MISSED**
(arm C median Car length 2.0, not ≥ 5). **F5 MISSED**
(arm C total 275, not ≤ 240). **F6 MISSED** (arm C Car
`lost` 114 > arm B's 102). The misses stand, unedited,
and they carry the build's actual finding, which is
sharper than the prediction was:

- **Ego-motion compensation is the win, and it is
  measurable everywhere except the median.** Taking the
  observer's own 0.79 m-per-frame travel out of the
  matching cut Car chain-breaks by a third, removed 52
  phantom "objects" (181 → 129 Car tracks), lengthened
  the persistent tail (p90 33 → 42, max 66 → 71), and
  pushed the share of Car detections living in tracks
  ≥ 5 from 88.7% to 93.2%. The diagnosis the tracking
  build recorded is confirmed by its own control arm.
- **The median cannot move, and now we know why.**
  Median Car track length is 2 in all three arms
  because the median track is not a broken chain — it
  is the one-frame flicker population: detections that
  fire once and never recur. **No association rule can
  chain a sighting that has no second frame.** The
  fragmentation the tracking build measured is two
  problems wearing one name: chain breaks (the
  matcher's fault; ego-comp fixes a third of them) and
  a flicker floor (the detector's; only a reporting
  threshold or a persistence rule touches it — the
  persistence build's question, not this one's). F4
  priced the median as if all fragmentation were chain
  breaks; the arms separated the two, and the
  prediction's error is recorded with its mechanism.
- **Predict-then-match, as implemented, does not beat
  ego-comp alone on this data** (F6 missed; arm C is
  worse than B on lost deaths, total tracks, and share
  — while still better than the baseline on all three).
  The two-point velocity is computed from centres the
  prediction build showed carry ~0.1–0.3 m of jitter per
  sighting; differencing two sightings roughly doubles
  that noise, and extrapolating across a dropout
  multiplies it by the gap. In the world frame most of
  what the velocity term predicted was already removed
  by ego-comp — what remains for it to predict is
  smaller than its own noise. A smoothed velocity
  (a Kalman filter, or a fit over more sightings) is
  the named next step; bolting one on here would have
  changed two variables in a build whose whole design
  is one variable per arm.

## Gaps / open seams — stated without varnish

- **The poses are ground truth — an oracle, named as
  such in the notebook and in the metrics.** Arms B/C
  measure the matcher's ceiling with ego motion known
  exactly. A deployed stack estimates its poses (the
  scan-matching builds measure how well that can be
  done on this very sequence: median translation error
  ~0.03–0.07 m per pair, which would hand back only a
  small part of arm B's gain — but that arithmetic is
  an estimate across builds, not a run, and no number
  here claims it).
- **No labels, no correctness — inherited, unchanged.**
  Fewer, longer tracks is evidence the output *chains*
  better; it is not evidence any chain is a real object.
  The accuracy build beside this one is where
  correctness lives in this stack.
- **ID switches remain possible and uncounted in every
  arm.** Prediction arguably makes a switch *stickier*
  (a swapped track extrapolates along the wrong object's
  line); nothing here detects or scores a switch.
- **The gap double-counts in every arm, by design.**
  17 tracks per arm close with reason `gap`; objects on
  both sides of frames 88–109 are two tracks in A, B
  and C alike. The cap fix, not the matcher, is where
  that is addressed.
- **Arm C's cyclist improvement (share 5.5% → 15.4%
  over arm B) rests on 91 detections** and is reported
  as a count-level observation, not a result.
- **Timing is the softest number in the family** — the
  detection loop's 450 s here vs 359–468 s across the
  siblings' desk passes is shared-CPU weather. The arms
  themselves take under a second; the wall is the
  detector's.

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook executed end-to-end at the desk at its full
200-frame configuration (execution 3 above), its
outputs inspected — detection table and arm A asserted
*inside* the run against the family's verified records,
the three-arm table and grades as printed, plots
eyeballed, the zip's contents listed. Every code cell
in the delivered file is byte-identical to the executed
copy (verified programmatically); the only post-run
edit is the grade paragraph in the opening markdown
cell. The Colab Run-all remains Narsiesse's own run of
record to make; it is not carrying an untested seam,
and any future run re-grades F1–F6 against its own
numbers, in the open.
