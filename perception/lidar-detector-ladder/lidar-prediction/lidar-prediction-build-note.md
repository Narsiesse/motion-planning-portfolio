Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — Motion prediction from detections notebook

Built Nov 25, 2026. Deliverables, in this folder (new files
only; the sibling `lidar-sequence/` and
`lidar-3d-detection/` folders were read, never modified):

- `lidar-prediction.ipynb` — 24 cells: 12 markdown,
  12 code; no stored outputs
- `lidar-prediction-build-note.md` — this file
- No explainer — written later, by design.

Layer 6 of the PointPillars stack, and the first layer
that asks a planner's question instead of a perception
one. The sequence build established that the repaired
CUDA-PointPillars ONNX detector produces a stable count
band over 200 consecutive KITTI odometry frames. This
build takes the same run's per-frame boxes and asks:
given the last two sightings of an object, where will it
be in 0.1 s, 0.3 s, 0.5 s — and how wrong is the guess,
measured against where it actually was?

## How the detector carries over — stated plainly

- **Model and pipeline: unchanged.** The notebook
  re-fetches the identical pinned artifact (19,342,067
  bytes, SHA-256 `b48eada7…517`), re-applies the same
  repair (60/60 weight tensors re-verified
  byte-identical), and carries the pillarization /
  decode / NMS code over verbatim from the sequence
  build — verified cell-for-cell against the sibling
  notebook when this file was assembled. The cross-check
  runs before anything else, as in both siblings: the
  pinned demo frame must reproduce 262 → 24 → 11 kept
  (10 Car, 1 Pedestrian, 0 Cyclist) or the notebook
  stops.
- **Skip mechanism: unchanged, and not sampled.** The
  pillar-cap exception and the recorded
  `skipped_pillar_cap` row are the sequence build's,
  exactly. The cap-fix build beside this one studies
  sampling as its own question; this build does not
  borrow it.
- **One bookkeeping change, named:** the run loop keeps
  each frame's kept boxes in memory (the sequence build
  counted and discarded them). Nothing about how the
  boxes are produced changes.
- **Wheels:** the sibling pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2`,
  `remotezip==0.12.6`. CPU is the planned path.
- **Frame source:** the same range-request slice of the
  KITTI odometry archive — sequence 00, frames
  000000–000199, ~0.4 GB of the ~85 GB archive. Licence:
  CC BY-NC-SA 3.0, non-commercial learning use.

## The method — and its stated limits

- **Association, not tracking.** Between consecutive
  frames that both ran, detections of the same class are
  paired greedy nearest-neighbour on BEV centre distance,
  each detection used once, pairs accepted only within a
  stated gate of **3.0 m** per frame step. No motion
  model inside the matching, no smoothing, no identity
  claimed past a chain.
- **Chains never cross the skip gap.** Chains are built
  only from consecutive frame indices; the 22
  pillar-cap-skipped frames (000088–000109) end every
  chain that reaches them. The notebook asserts every
  chain's frames are consecutive integers rather than
  assuming the property.
- **Prediction.** For every chain of ≥ 3 frames, at every
  position with two sightings behind it: constant
  velocity from the last two sightings, predicted centre
  at +1 / +3 / +5 frames graded against the chain's
  actual sighting at that frame (Euclidean BEV centre
  distance). KITTI odometry runs at 10 Hz, so the
  horizons are 0.1 s / 0.3 s / 0.5 s.
- **Baseline discipline.** A zero-velocity predictor —
  the centre stays where it was — is graded on exactly
  the same samples. The velocity model claims something
  only where it beats the parked guess.
- **The frame of reference is the moving sensor.**
  Positions are BEV centres as the detector reports them,
  so "velocity" is relative velocity (object motion plus
  ego motion). That is the frame a planner riding on this
  sensor predicts in over sub-second horizons, and it is
  stated on the notebook and in the metrics so no number
  travels without its scope.
- **Thin cells are labelled, not hidden.** Per-class,
  per-predictor, per-horizon medians ride on their sample
  counts; cells with n < 10 are counted, not graded.

## Predictions — written before the run

P1 cross-check exact. P2 the detection record reproduces
the sequence build's full run exactly (178 run /
22 skipped, totals 1,625 / 113 / 91). P3 a gradeable Car
sample (≥ 200 at +1, ≥ 100 at +5). P4 constant velocity
beats the parked baseline at +3 (≤ 0.85× median) and +5
(≤ 0.75×). P5 at +1 the two medians within ±25% of each
other. P6 Car constant-velocity median under 0.50 m at
+1 and under 1.50 m at +5. The reasoning (parked rows
seen from a moving sensor; two-point velocity inherits
both sightings' jitter, so it should barely help at
0.1 s and earn its keep by 0.5 s) is printed in the
notebook's predictions cell.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5,
onnx 1.23.2, onnxruntime 1.32.0 (the pinned wheels),
remotezip 0.12.6, CPU only. The notebook's own cells
were executed end-to-end (nbconvert, fresh kernel) in a
clean `/content/lidar_prediction`, at the delivered
configuration — 200 frames, no configuration change.
Two executions, reported whole:

**First execution — died in the data cell; network, not
code.** The range-request fetch broke at frame 000093
of 200 (`ProtocolError: IncompleteRead` — 191,028 of
1,945,618 bytes of one frame arrived). The 93 frames
already fetched sat in the cache, each size-checked.
No notebook code was changed in response: the fetch
cell's design — a per-frame cache, every entry
size-checked against the archive's own directory before
use — is exactly what makes this failure recoverable,
since a re-run resumes from the cache instead of
starting over. A retry wrapper was considered and
deliberately **not** added after the fact: the
delivered file is the file that ran, and hardening the
fetch is a named possible change for a future pass,
not a silent one.

**Second execution — completed end-to-end, zero
errors.** The data cell validated the 93 cached frames
against the archive directory and fetched the remaining
107 (207,214,784 bytes this execution; ~0.4 GB across
both). Repair: 1 attribute fixed, 21 nodes added, 60/60
weights verified byte-identical. **Cross-check PASSED**
exactly (17,238 → 3,947 → 262 → 24 → 11 kept,
10 / 1 / 0). The loop: **178 frames run, 22 skipped** —
the identical skip set (000088–000109) with identical
occupied-pillar counts to the sequence build's full
run; loop wall 468 s; kept totals **1,625 Car /
113 Pedestrian / 91 Cyclist**, exact. Prediction P2 —
the detection record reproduces the sequence build's
full run digit-for-digit — held on every term.

**Association.** 343 chains; 82 of length ≥ 3. Car: 187
chains, 71 of length ≥ 3, longest 71 frames. Pedestrian:
84 chains, 7 of length ≥ 3, longest 6. Cyclist: 72
chains, 4 of length ≥ 3, longest 4. 214 chains are
single-frame sightings — the flicker floor of the raw
detector output, in the open. The consecutiveness
assert held for every chain: none crosses the skip gap.

**The error table (Car; n = 1,339 / 1,208 / 1,102 at
+1 / +3 / +5).** Constant-velocity medians: **0.162 m**
at +1, **0.376 m** at +3, **0.612 m** at +5 (p90:
0.464 / 0.948 / 1.612; mean: 0.261 / 0.557 / 0.903).
Zero-velocity medians: 0.854 m, 2.528 m, 4.197 m —
growing linearly, because in the sensor frame the
parked baseline is wrong by the ego vehicle's own
travel (~0.85 m per frame step on this drive).
Median ratios CV/ZV: **0.149 at +3, 0.146 at +5** —
the velocity model does not edge the baseline, it laps
it: the two-point velocity captures the dominant
ego-motion term, and what remains is detector centre
jitter plus ego yaw and acceleration. Pedestrian rows
are thin (n = 12 at +1, 2 at +3, 0 at +5) and Cyclist
thinner (6 at +1, none beyond) — printed with their
counts and read as counts, not medians.

**Prediction grades, as printed by the notebook's own
final cell:** P1 HELD. P2 HELD. P3 HELD (1,339 ≥ 200;
1,102 ≥ 100). P4 HELD (ratios 0.149 / 0.146 against the
0.85 / 0.75 lines). **P5 MISSED.** P6 HELD (0.162 <
0.50; 0.612 < 1.50).

**The P5 miss, graded honestly.** P5 predicted the two
predictors would be close at +1 (medians within ±25%),
reasoning that in 0.1 s the world barely moves. In the
*sensor frame* the world moves ~0.85 m in that 0.1 s —
the ego vehicle's own travel — so the parked baseline
is already wrong by 0.854 m at +1, while constant
velocity sits at 0.162 m (ratio 0.19, far outside the
predicted band). The prediction imported a world-frame
intuition into a sensor-frame measurement; the error
is in the prediction's reasoning, not in the run, and
the miss stands in the notebook's grading unedited.
What it teaches is the build's own framing point from
the other side: in this frame, apparent motion is
mostly ego motion, and even the shortest horizon is
long enough for velocity to matter.

The outputs zip packed with exactly the promised
contents: `metrics.json`, `per_horizon_errors.csv`,
`per_frame.csv`, `error_vs_horizon.png`. The plot was
eyeballed: two clean, separating curves — the baseline
climbing linearly with horizon, constant velocity low
and gently rising — matching the table digit for digit.
Desk scratch (executed notebook, both run logs, the
outputs zip and metrics) is retained in the goal's
`hidden_files/lidar-prediction-scratch/`.

## Gaps / open seams — stated without varnish

- **Half a second is not a planning horizon.** The
  graded horizons (0.1–0.5 s) are what a two-point
  velocity on raw detections can fairly be graded on.
  Nothing here speaks to the seconds-ahead prediction a
  planner ultimately needs; the build measures the size
  of the problem at the shortest range, and says so.
- **Sensor frame, not world frame.** Ego rotation bends
  every apparent trajectory at once; the p90 column
  carries that. A world-frame rep would need the
  sequence's poses (they exist, in the odometry
  ground-truth files) fused with the ego-motion
  compensation — a named next step, not a silent
  omission.
- **Association is the weakest joint.** Greedy
  nearest-neighbour under a 3.0 m gate will mis-stitch
  neighbours and break chains on detector flicker. The
  graded sample is the chains that association could
  build; objects it failed to chain contribute nothing,
  in either direction. A real tracker (motion model in
  the matching, birth/death management) is the layer
  this build deliberately is not.
- **Pedestrian and Cyclist rows are thin.** Their chains
  are short and few next to Car's; the table prints the
  counts beside the medians so the thinness is part of
  the record.
- **One sequence, one drive.** Same scope limit as the
  sequence build: behaviour past these streets is not
  claimed.

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook executed end-to-end at the desk at its full
200-frame configuration — its own cells, one kernel
session, clean output directory — and its outputs are
inspected above, prediction grades included, the P5
miss included. The first execution's death was an
external network break in the data fetch, disclosed
above; no code changed between attempts. The only edit
after the run is the grade line in the opening markdown
cell; every code cell in the delivered file is
byte-identical to the executed copy (verified
programmatically). The Colab Run-all remains
Narsiesse's own run of record, but it is no longer
carrying an untested seam.
