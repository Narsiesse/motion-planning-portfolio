Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR pillar-cap fix notebook

Built Nov 25, 2026. Deliverables, in this folder (new
files only; the sibling `lidar-sequence/` and
`lidar-3d-detection/` folders were read, never modified):

- `lidar-cap-fix.ipynb` — 23 cells: 12 markdown, 11 code;
  no stored outputs
- `lidar-cap-fix-build-note.md` — this file
- No explainer — written later, by design.

Layer 5 of the PointPillars stack, and the direct
follow-up to the sequence build. That build ran the
repaired CUDA-PointPillars ONNX model over 200
consecutive frames of KITTI odometry sequence 00 and
measured a property of the published model for the
first time at sequence length: the graph's input holds
exactly **10,000 pillars**, and one denser stretch —
frames 000088–000109, 22 frames, 10,015–12,461 occupied
pillars — exceeded it. The sequence build recorded
those frames `skipped_pillar_cap` and never read them;
its prediction P6 (skips ≤ 5%) was graded MISSED at
11%, in the open. This build is the fix. The sequence
run — verified twice, desk and Colab, identical counts
— is the baseline it is graded against.

## The change — one, bounded

In `voxelize`, the over-cap branch changes. The
sequence build raised `PillarCapError` there and the
loop recorded the frame skipped. Here, when a frame's
occupied pillars exceed 10,000:

- a generator is created fresh for the frame,
  `numpy.random.default_rng(SAMPLE_SEED)` with
  `SAMPLE_SEED = 7` (a named constant beside
  `MAX_VOXELS`);
- exactly 10,000 of the occupied pillars are drawn
  **uniformly at random, without replacement**;
- the unselected pillars' points are dropped; selected
  pillars keep every point they had, and pillar order
  stays the sorted key order;
- the pillar tensor is then built by the identical
  code that follows the branch.

`run_frame` records two extra fields per frame —
`occupied_pillars` and `pillars_dropped` — and the
loop marks each sampled frame `ok_sampled` and prints
it as it happens (frame, occupied, dropped, kept).
The `PillarCapError` class is removed; nothing raises
it, and there is no skip path left in the notebook.

**Everything else is carried over byte-for-byte** —
verified by diff when this notebook was built: the
install cell, the fetch cell (only the output folder
name differs), the model repair, decode, NMS, the
cross-check cell and the plot cell are identical to
the sequence build's; in `voxelize`, everything from
the sampling branch onward except the return line is
unchanged, and decode/NMS below it are untouched.
Model, thresholds (0.10 decode, 0.01 NMS, ≥ 0.30
reporting), pins (`onnxruntime==1.32.0`,
`onnx==1.23.2`, `remotezip==0.12.6`): unchanged.
CPU is the planned path, as before.

Why these three properties carry the claims:

- **Under the cap, nothing changes.** The generator
  exists only inside the over-cap branch, so a frame
  with ≤ 10,000 occupied pillars builds its tensor
  through the identical instructions as the sequence
  build. That is what makes P-b — identical counts on
  all 178 baseline frames, diff count zero — a fair
  test with a sharp expected answer.
- **The draw is reproducible.** Fixed seed, fresh
  generator per frame: one frame's draw cannot shift
  another's, and re-running a sampled frame reproduces
  its sample (the plot cell asserts exactly this).
- **The thinning is unbiased.** Uniform over occupied
  pillars — each is kept with probability
  10,000 / occupied, wherever it sits. A biased choice
  (nearest first, densest first) would quietly change
  what the detector looks at; the uniform draw keeps
  the sample statistically the same scene, only
  thinner. Kept pillars' features are computed from
  all their points, untouched: sampling selects which
  pillars are read, never alters what a read pillar
  says.

## The baseline on record

The notebook embeds the per-frame kept counts (total,
Car, Pedestrian, Cyclist) from the sequence build's
Colab run of record —
`lidar-sequence/colab-outputs-nov25/lidar_sequence_outputs.zip`,
`per_frame.csv` — and asserts the embedding's shape
before use (178 ok frames; totals 1,829 kept:
1,625 Car, 113 Pedestrian, 91 Cyclist; the 22 skipped
frames 88–109). That Colab run was itself reproduced
count-for-count by the sequence build's desk run, so
the baseline is a twice-verified record. The final
cell diffs this run's table against it frame by frame
and prints any differing frame before grading.

## Predictions — as written in the notebook, before the run

- **P-a. Coverage.** All 200 frames produce a row with
  ≥ 1 kept detection; zero skipped.
- **P-b. No collateral.** The 178 baseline frames'
  kept counts are identical to the baseline, frame by
  frame. Differing frames: 0.
- **P-c. The dense frames land in or near the band.**
  Each of the 22 keeps 1–25 detections; their median
  falls in 6–14. (Baseline band: median 10, range
  4–15.) All 22 counts printed individually.
- **P-d. Cross-check exact.** 262 → 24 → 11 kept
  (10 Car, 1 Pedestrian, 0 Cyclist) on the pinned
  demo frame.
- **P-e. The sampled set is exactly the skipped set.**
  Precisely frames 88–109 take the sampled path.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5,
onnx 1.23.2, onnxruntime 1.32.0 (the pinned wheels),
remotezip 0.12.6, CPU only — the same environment as
the sequence build's desk runs. The delivered
notebook's own cells were executed end-to-end
(nbconvert, clean `/content/lidar_cap_fix`, full
200-frame configuration, no configuration changes):

- Pins verified (model and cross-check frame, size +
  SHA-256); repair as before: 1 keepdims fix, 21 nodes
  added, 60/60 original weights byte-identical.
  Sequence slice fetched fresh: 387,659,104 bytes for
  the 200 frames.
- **Cross-check: PASSED, exact** — 17,238 points →
  3,947 pillars → 262 candidates → 24 after NMS →
  11 kept (10 Car, 1 Pedestrian, 0 Cyclist), with
  `pillars_dropped = 0`: the untouched path is
  untouched.
- **The loop: 200 frames run, 22 sampled, 0 skipped**,
  497 s wall. The sampled set is exactly frames
  88–109; occupied pillars 10,015–12,461, dropped
  15–2,461 per frame, each flagged in the table and
  printed as it ran.
- **P-b, the headline: the notebook's grading cell
  compared all 178 baseline frames and found 0
  differing** — and the comparison was then recomputed
  independently from the two runs' CSV files after
  the run: again **0 differ**, on totals and per
  class, frame by frame. Where no sampling happens,
  nothing moves. That is the fix's licence.
- Whole-run summary (all 200 frames): kept mean
  **10.82**, median **11**, range **4–18**, no
  zero-detection frames; totals **1,941 Car /
  124 Pedestrian / 99 Cyclist** (Car share 0.897).
  The 22 dense frames contributed 335 of the 2,164
  kept detections. Inference on this desk pass:
  median 1.817 s, p95 2.788 s, max 3.276 s (desk
  timing; environment-sensitive, as established).
- **The 22 dense frames, individually** (kept counts,
  frames 88–109 in order): 11, 15, 14, 18, 14, 14,
  14, 16, 16, 16, 16, 15, 13, 15, 15, 15, 17, 17, 15,
  17, 16, 16 — median **15.0**, range **11–18**.
- Plots: cross-check + frames 000000 / **000100** /
  000199. The middle sample is a sampled frame — the
  frame whose absence killed the sequence build's
  first full-length desk run. Eyeballed: 13 Car boxes
  at an intersection, every box on a real point
  cluster, none floating on empty ground. The plot
  cell's determinism assert held on all three samples,
  sampled frame included: the seeded draw reproduces.
- The zip packed with exactly the promised contents:
  `metrics.json`, `per_frame.csv`, four BEV plots.

**Prediction grades on the desk run, as printed by
the notebook's own grading cell:** P-a coverage —
HELD. P-b no collateral — HELD (diff count 0). **P-c
dense frames in or near the band — MISSED.** P-d
cross-check exact — HELD. P-e sampled set = skipped
set — HELD.

The P-c miss, taken apart honestly. The prediction was
compound: each dense count in 1–25 (held — the range
is 11–18) *and* their median in 6–14 (**missed — the
median is 15.0**). The mechanism is visible in the
table and is not the sampling inflating anything:
frame 88, which dropped only 128 pillars, kept 11 —
inside the baseline band — and the frame that dropped
the most (frame 99, 2,461 pillars) kept 15, mid-pack
for the stretch. Occupied pillars and kept counts rise
and fall on the same hump across frames 88–109,
because both are measuring the same thing: that
stretch of the drive simply holds more — more returns
for the lidar, more objects for the detector. The
prediction's error was importing the whole-drive band
(median 10, dominated by the quieter residential
frames) onto the busiest stretch of the drive and
expecting the stretch to sit inside it. It doesn't;
it sits above it, consistently, frame after frame.
The miss is recorded, not edited — and it sharpens
the build's finding rather than weakening it: the 22
frames the cap silenced are the richest frames in the
sequence, which is exactly why silencing them was the
worst 11% to lose.

Desk scratch (executed notebook, logs, the run's zip,
metrics and CSV) is retained in the goal's
`hidden_files/lidar-cap-fix-scratch/`.

## Gaps / open seams — stated without varnish

- **Sampled counts are estimates, labelled as such.**
  A sampled frame is read from a uniform random 10,000
  of its ~10,000–12,461 pillars. The draw is unbiased,
  so the counts are honest estimates of the full-frame
  result — but a detection whose pillars were all
  dropped cannot appear, and no run of this notebook
  can say by how much any single dense frame's count
  differs from its (impossible) full-pillar count.
  The 178-frame identity result bounds the claim from
  the other side: where no sampling happens, nothing
  moves.
- **The seed is a choice, and it is on the table.**
  A different `SAMPLE_SEED` would draw different
  pillars and could move a dense frame's count by a
  little. The build does not shop for a flattering
  seed: 7 is the seed the sibling builds use for their
  synthetic scenes, chosen before the run, printed in
  every metrics file.
- **No labels, no accuracy; no tracking** — unchanged
  from the sequence build. Coverage with no collateral
  is the claim, nothing more.
- Timing remains the softest number in the stack: a
  property of the run's machine as much as of the
  model, as the sequence build's timing grades
  established on both sides.
- The Colab Run-all remains Narsiesse's own run of
  record to make; per the sequence build's history,
  its counts are expected to reproduce the desk's on
  the 178 untouched frames exactly, and its dense-frame
  counts to reproduce as long as the numpy generator
  stream matches (same seed, same algorithm).

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook executed end-to-end at the desk at its full
200-frame configuration, in a clean output directory,
with its outputs inspected above: cross-check exact,
200/200 frames read, the 178-frame identity against
the twice-verified baseline confirmed twice (the
notebook's own grading, then an independent CSV
diff), and one prediction miss (P-c's median) recorded
with its mechanism. The Colab Run-all remains
Narsiesse's run of record to make, but it carries no
untested seam.
