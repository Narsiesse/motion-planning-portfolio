Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR Kalman tracking (rung 3: a filtered velocity inside the matcher)

Built Nov 26, 2026. Deliverables, in this folder (new
files only; the sibling `lidar-composed/`,
`lidar-tracking-fix/` and `ekf/` folders were read, never
modified):

- `lidar-kalman-tracking.ipynb` — 29 cells: 14 markdown,
  15 code; no stored outputs
- `lidar-kalman-tracking-build-note.md` — this file
- No explainer — written later, by design.

**Why this build exists.** Rung 3 of the stacking order,
and the tracking-fix build's named next step. The
tracking fix separated the tracking build's
fragmentation into chain breaks (the matcher's fault)
and a flicker floor (the detector's), and its arm C —
ego-comp plus predict-then-match on a **raw two-point
velocity** — came back worse than ego-comp alone (Car
`lost` deaths 102 → 114 on the cap-skip record): the
two-point difference roughly doubles the per-sighting
centre jitter (~0.1–0.3 m, measured by the prediction
build), and extrapolating it across a dropout multiplies
it. That note named the repair in its own text: *"A
smoothed velocity (a Kalman filter, or a fit over more
sightings) is the named next step."* This build is that
step, run on the composed run's record, tested the
family way — everything frozen, one variable per arm.

**The arms** — they differ *only* in the motion model a
track uses to present itself for matching:

- **Arm A — control.** The composed run's arm A: swept
  thresholds + the plain greedy matcher, sensor frame.
  Must reproduce the composed run **exactly**.
- **Arm B — control.** The composed run's arm B: swept
  thresholds + the ego-comp matcher (world frame, last
  sighting). Must reproduce the composed run **exactly**.
- **Arm C — the variable.** Swept thresholds + ego-comp
  + a per-track **constant-velocity Kalman filter**:
  matching gates on the Kalman-predicted position, a
  match updates the filter, an unmatched track coasts
  on its prediction for the same 3-miss death window.

**The scientific question, stated before the run:** does
a filtered velocity fix what raw two-point velocity
broke — does arm C beat arm B on `lost` deaths without
paying it back in false links?

## How everything carries over — stated plainly

- **Record, pipeline, thresholds: unchanged, verbatim.**
  The notebook stands alone like its siblings: same
  pinned artifact (19,342,067 bytes, SHA-256
  `b48eada7…517`), same repair, the cap-fix pipeline
  cells carried byte-for-byte from the composed
  notebook (which carried them from cap-fix), same
  remotezip slice of sequence 00 frames 000000–000199,
  same cross-check (262 → 24 → **11 kept: 10 Car,
  1 Pedestrian, 0 Cyclist**) gating the run. The
  regenerated record is asserted in the open against
  the cap-fix record of record — all 200 frames,
  totals **1,941 / 124 / 99** at ≥ 0.30 — before any
  arm runs. The threshold stage is the composed build's
  (Car 0.40, Pedestrian 0.35, Cyclist 0.40), carried
  verbatim; the stream it produces is **1,725 / 70 /
  47**.
- **Matchers A and B: the tracking-fix cells, verbatim**
  (via the composed notebook): `Track`/`associate()` and
  `WorldTrack`/`associate_world()`, same 2.0 m gate,
  same greedy nearest-first association (ties by track
  id, then detection order), same birth/death
  bookkeeping. The arm A/B runners are the composed
  build's, verbatim. Poses: the scan-matching build's
  parsing, `P_velo = Tr⁻¹ · P_cam · Tr`, world frame =
  frame 000000's Velodyne frame — **ground truth, an
  oracle**, named as in every build of this family.
- **Arm C's skeleton mirrors arm B's line for line.**
  `associate_kalman` differs from `associate_world` in
  exactly two places: the position a track presents
  (the Kalman prediction for this frame, instead of the
  last sighting or a two-point extrapolation) and what a
  match does (a Kalman update, instead of a centre
  copy). Pair construction, sort, greedy assignment,
  miss counting, death rule, birth order: identical.
- **The filter is the EKF build's formulation, reused
  and cited.** State `[x, y, vx, vy]`, constant-velocity
  predict, discrete white-noise-acceleration `Q` with
  `sigma_a = 1.0 m/s²` (the EKF rep's tuning knob,
  unchanged), a linear position update — the EKF's
  lidar update, `H` picking position from the state —
  and its initialisation (position from the first
  sighting, velocity 0, velocity variance 25 in `P`).
  Two adaptations, named: the state lives in the fixed
  world frame (ego-motion is applied to the detections
  by the ground-truth poses before the filter sees them
  — the task's "prediction steps the state forward with
  ego-motion applied" is discharged exactly there, as
  arm B discharges it), and `R` takes `sigma_R =
  0.30 m` per axis — detector centre noise, where the
  prediction build measured the jitter — in place of
  the EKF rep's synthetic-lidar 0.40 m. `dt = 0.1 s`
  (the odometry stream runs at 10 Hz). Because the
  measurement is a linear position, the filter is a
  plain Kalman filter; no Jacobian is needed or used.
- **One edition, platform-neutral.** The notebook runs
  on the detection record it regenerates, so this
  single file serves Colab and a local machine alike —
  no twin editions, no OS plumbing anywhere in it.
- **Wheels:** the sibling pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2`,
  `remotezip==0.12.6`. CPU is the planned path.

## Predictions — written before the run

The numbers on record arm C is judged against: on the
cap-skip record, tracking-fix arm C (raw two-point
velocity) vs its arm B — Car `lost` 102 → **114**, total
tracks 266 → **275**, Car tracks 129 → **142**. On this
record, composed arm B stands at: 181 tracks total (Car
99, Pedestrian 46, Cyclist 36); Car `lost` **87**, median
Car length **5**, Car share in tracks ≥ 5 **0.966**;
Pedestrian `lost` 45, Cyclist `lost` 36.

- **K1 — the gate.** Cross-check exact, and the
  regenerated record reproduces the cap-fix record on
  all 200 frames, totals 1,941 / 124 / 99.
- **K2 — the controls.** Arms A and B reproduce the
  composed run of record **exactly** — every class,
  every statistic (A: 262 tracks, Car `lost` 168,
  median 1, share ≥ 5 = 0.899; B: 181 tracks, Car
  `lost` 87, median 5, share ≥ 5 = 0.966). Also a
  gate: a control that misses voids the comparison,
  and the summary cell prints the diff instead of
  burying it.
- **K3 — the headline.** Arm C Car `lost` deaths land
  **below arm B's 87, in the band 70–86** (a cut of
  roughly 1–20%). Mechanism: the Kalman velocity is an
  average over the track's sightings weighted by their
  uncertainties — none of the two-point differencing
  noise — and it predicts the one thing ego-comp
  cannot: the object's own world-frame motion. The
  band is deliberately modest: most of sequence 00's
  cars are parked or slow in the world frame, where
  the prediction is arm B's last position and no gain
  exists; the win concentrates in the moving minority
  and in coasting across one-frame dropouts.
- **K4 — no payback in false links.** Arm C's total
  track count lands in **160–185** (arm B: 181) and
  its Car track count at **≤ 99**. A count far below
  the band would be its own warning — tracks merging
  that should not — and is graded as a miss too.
- **K5 — the tail holds.** Arm C's Car share of
  detections in tracks ≥ 5 stays **≥ 0.966** and its
  median Car track length stays **≥ 5** — the
  persistent core arm B built must survive being gated
  on predictions instead of last sightings.
- **K6 — the small classes stay unmoved.** Arm C
  Pedestrian `lost` deaths within **±3 of 45** and
  Cyclist within **±3 of 36**: their tracks are
  overwhelmingly length 1–2, dead before the filter
  has seen enough to predict with. Arm C should be a
  near-no-op there, in either direction.

## Desk verification — Nov 26, 2026

Environment: desk VM, 4 vCPU, CPU execution provider,
Python 3.12.3, numpy 2.5.5, onnx 1.23.2, onnxruntime
1.32.0 (the pinned wheels), remotezip 0.12.6. One
execution, completed end-to-end (nbconvert, exit 0, no
cell errors). The delivered notebook is byte-identical
in every cell source to the executed copy (verified
programmatically) and carries no stored outputs. The
outputs zip is filed beside the notebook in this folder
(`metrics.json`, `per_frame.csv`, `detections.json`,
`tracks_arm_a.csv`, `tracks_arm_b.csv`,
`tracks_arm_c.csv`, `track_lengths_by_arm.png`); the
three track CSVs' row counts match the graded tables
(262 / 181 / 182).

**The gates held.** Cross-check PASSED exactly
(262 candidates → 24 after NMS → 11 kept: 10 Car,
1 Pedestrian, 0 Cyclist). The regenerated record
reproduced the cap-fix record on **all 200 frames —
0 frames differing** — totals **1,941 Car / 124
Pedestrian / 99 Cyclist** at ≥ 0.30, 22 frames sampled
at the cap, 0 skipped. **And both controls reproduced
the composed run of record exactly** — the summary
cell's field-by-field comparison of arms A and B
against the composed desk run (every class, every
statistic, deaths by reason included) printed **zero
differences**. The arm C comparison below therefore
stands on verified controls, not on hope.

**The three-arm result, as printed by the notebook**
(Car headline; totals and the other classes below):

| arm | Car tracks | median | p90 | max | lost | gap | end | detections in tracks ≥ 5 |
|---|---|---|---|---|---|---|---|---|
| A thresholds + plain | 181 | 1 | 38 | 74 | 168 | 0 | 13 | 0.899 |
| B thresholds + ego-comp | 99 | 5 | 53 | 75 | 87 | 0 | 12 | 0.966 |
| C thresholds + ego-comp + Kalman | 100 | 5 | 52 | 75 | 88 | 0 | 12 | 0.965 |

Total tracks: **A 262 → B 181 → C 182**. Pedestrian is
**identical in arms B and C on every field** (46 tracks,
median 1, p90 3, max 7, `lost` 45, share ≥ 5 = 0.171) —
and Cyclist is identical too (36 tracks, median 1,
`lost` 36, share ≥ 5 = 0.000; no Cyclist detection on
this record sits in a track of length ≥ 5 under either
matcher, as the composed run already found). Gap deaths
are 0 in every arm, as they must be: this record has no
hole.

**Prediction grades, as printed by the notebook's own
grading cell:** K1 HELD (gate). K2 HELD (controls
exact). **K3 MISSED** — arm C Car `lost` 88, not
70–86: one death *above* arm B's 87, not below it.
**K4 MISSED, narrowly** — total tracks 182 landed in
the 160–185 band, but Car tracks came in at 100
against the ≤ 99 bar: one track over. **K5 MISSED,
narrowly** — median Car length held at 5, but the Car
share in tracks ≥ 5 printed 0.965 against the ≥ 0.966
bar: one detection's worth. **K6 HELD, exactly** —
Pedestrian `lost` 45 and Cyclist `lost` 36, arm C
identical to arm B, dead centre of the ±3 bands. The
misses stand, unedited, and — read together — they
*are* the result:

- **The filtered velocity removed the harm, and that
  half of the hypothesis is proven by the controls.**
  Raw two-point prediction on the cap-skip record cost
  +12 Car `lost` deaths and +13 Car tracks against its
  ego-comp control. The Kalman version, on a harder
  record (335 more detections, the dense stretch
  restored), costs **+1 and +1**. The jitter mechanism
  the tracking fix diagnosed is real, and filtering
  the velocity is what removes it: arm C's presented
  positions are arm B's positions plus a *smoothed*
  motion term, and the matcher behaves accordingly —
  like arm B.
- **But the predicted gain did not exist to collect.**
  K3's band assumed the moving minority's chains were
  being lost by margins a prediction could repay.
  On this record they evidently are not: after
  ego-comp, the residual world-frame motion of the
  cars that chain is small next to the 2.0 m gate, and
  the chains arm B loses are lost to the detector —
  dropouts the coast cannot bridge and flicker that
  was never a chain — not to a sub-gate prediction
  margin. A better motion model cannot repay a debt
  the motion model did not incur. This is the composed
  run's class-split lesson from the other side: what
  remains broken in this stack lives upstream, in the
  detection stream (rung 2's territory — the detector
  itself), not in the matcher's motion model.
- **The small classes are exactly as predicted: a
  no-op.** Identical tables, field for field. A
  length-1 track is born with zero velocity and dies
  before the filter learns anything; there is nothing
  for a motion model to say about it. K6 holding
  *exactly* is the flicker-floor diagnosis confirming
  itself a third time.
- **What rung 3 actually crosses off.** The "simplest
  tracking" weakness is closed with evidence in both
  directions: the stack now carries a per-track Kalman
  motion model, graded against exact controls, and the
  graded answer is that on this record the matcher's
  motion model is **not** the binding constraint —
  ego-comp (arm B) already collects everything a
  motion model can collect here, and the fragmentation
  that remains is the detector's flicker and dropout
  population. That is a finding a reviewer can use: it
  prices rung 4 (our detector feeding this stack)
  as the rung where tracking numbers can still move.

**Timing (machine named above; acquisition kept
separate from compute, per the standing rule):**
acquisition/load 503.1 s wall (cold fetch: model,
cross-check frame, the 200-frame slice, poses,
calibration). Compute, ms per frame: detect 5,054.46
(detection loop wall 1,010.9 s; median single-frame
inference 3.405 s), threshold 0.02, match arm A 1.71,
match arm B 1.94, match arm C 3.00, score 0.02. Two
readings, both stated plainly: the Kalman matcher
costs ~55% more matcher time than ego-comp alone
(3.00 vs 1.94 ms/frame) — real, and irrelevant next to
detection. And the detect stage ran ~4× slower than
the composed run's desk pass (1,226 ms/frame) on the
same VM: shared-CPU weather, the family's softest
number — the record asserting itself exact on all 200
frames is the proof the pipeline, not the clock, is
what the arms were graded on.

## Gaps / open seams — stated without varnish

- **The poses are ground truth — an oracle, named as
  such in the notebook and in the metrics.** Arm C
  measures the matcher's ceiling with ego-motion known
  exactly; the filter's state is never contaminated by
  pose error. A deployed stack estimates its poses, and
  a Kalman filter fed noisy ego-motion would carry
  that noise in every track's covariance — unmeasured
  here.
- **No labels, no correctness — inherited, unchanged.**
  Fewer or equal `lost` deaths is evidence about
  chaining, not about any chain being a real object.
  The accuracy build beside this one is where
  correctness lives in this stack.
- **ID switches remain possible and uncounted in every
  arm.** A Kalman track that swaps targets extrapolates
  along the wrong object's line with growing
  confidence; nothing here detects or scores a switch.
- **The filter's parameters are the EKF build's, not
  tuned to this record** — deliberately: `sigma_a =
  1.0`, `sigma_R = 0.30`, velocity variance 25 at birth
  were fixed before the run from the family's
  conventions and the prediction build's jitter
  measurement. A record-specific tuning pass might
  move arm C by a death or two in either direction;
  it would also change the build from a test of the
  family's filter into a fit to this record, and was
  not done.
- **One run, one record.** Arm C vs arm B differences
  of ±1–2 deaths are at the resolution limit of a
  single 200-frame record; the identical small-class
  tables and the +1/+1 Car deltas are reported as
  "no measurable difference", not as a ranking.

## Grade

**(a) at the desk — ran it here, output in hand.** The
delivered notebook executed end-to-end at its full
200-frame configuration; the record gate and both
control reproductions are asserted *inside* the run;
the three-arm table and the K1–K6 grades are as
printed by the notebook's own cells; the delivered
file's cell sources are identical to the executed
copy's. Per the close-out rule, the build is complete
when Narsiesse's own run of the same notebook returns
a zip that matches these numbers; until then his side
(Colab or local — the single edition serves both) is
owed, not claimed.
