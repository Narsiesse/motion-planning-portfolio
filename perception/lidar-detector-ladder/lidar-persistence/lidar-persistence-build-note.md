Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR persistence filter notebook (trust only what stays)

Built Nov 25, 2026. Deliverables, in this folder (new
files only; the sibling `lidar-accuracy/` and
`lidar-tracking/` folders were read, never modified):

- `lidar-persistence.ipynb` — 23 cells: 12 markdown,
  11 code; no stored outputs
- `lidar-persistence-build-note.md` — this file
- No explainer — written later, by design.

The filter build the two previous layers point at. The
accuracy build measured the detector's weak side —
**precision** (Pedestrian 0.211 at the family's ≥ 0.30
threshold: most reported pedestrians are extras). The
tracking build showed where extras live in time: ghost
detections flicker for one frame (median Pedestrian
track length 1) while real objects persist. This build
tests the cure: **report a detection only once its
track has been seen K frames running**, at K = 1
(unfiltered), 2 and 3.

It ships with a route change that is part of its
result, stated here before anything else: **the
labels-graded version of this test cannot be run on
this detector.** The labelled route was designed,
built and executed in full (next section); the
published graph admits essentially none of the KITTI
tracking data, so the graded population was empty. The
shipped notebook therefore grades the filter
**structurally** on the tracking build's own ground —
odometry sequence 00 — measuring the filter's surgery
(bite, removed-by-length, persistent share of the
reported stream, delay bill) and claiming **no
precision or recall anywhere**. That limit is printed
in the notebook's opening cell, its method section,
its metrics `honest_scope`, and here.

## The labelled route — attempted in full, and what it measured

The first version of this notebook (preserved in the
goal's `hidden_files/lidar-persistence-scratch/` as
`labelled_route_v1.ipynb`) was built exactly to the
natural design: same pinned repaired model, same
≥ 0.30 threshold, same tracker, graded against the
KITTI **tracking** training set with the accuracy
build's scoring machinery adapted to the tracking
label format. The work that went into it, and what it
found:

- **Sequence choice, from the label census alone,**
  criteria fixed before any detector run: the first
  sequence of ≥ 250 frames whose first 250 carry
  ≥ 300 Car, ≥ 300 Pedestrian and ≥ 100 Cyclist label
  instances. Exactly one of the 21 qualifies —
  **sequence 0015** (597 / 752 / 411 in the window,
  plus 972 DontCare rows). The tracking label format
  differences were found and handled on the way: one
  label file per sequence with frame + annotator
  track-id row prefixes, and calib files whose keys
  are spelled `R_rect` / `Tr_velo_cam` with no colons
  (the object set writes `R0_rect` / `Tr_velo_to_cam`).
  A desk prototype of the parser reproduced the census
  exactly and put 99.8% of transformed label centres
  ahead of the car, as camera-visible objects must be.
- **The full execution:** all pins passed, the
  cross-check reproduced exactly, the answer-key gate
  passed — and **250 of 250 frames tripped the pillar
  cap**. Occupied pillars, counted afterwards with the
  pipeline's own voxelize over the fetched frames:
  **min 11,750, median 13,416, max 16,337**, against
  the graph's fixed 10,000 slots. Zero frames scored,
  zero tracks, an empty P/R table.
- **Not one bad slice:** stride-5 voxelize scans of
  the three other census-passing candidates admitted
  **0 of 47** (sequence 0002, frames 0–232), **0 of
  50** (sequence 0015, frames 126–375) and **0 of 42**
  (sequence 0016) — occupied pillars 13,267–16,676
  throughout. The remaining sequences cannot
  substitute: every other ≥ 250-frame window carries
  essentially no Pedestrian or Cyclist labels. Where
  the labelled road users are, the pillar budget
  refuses to look; where it can look, there is nobody
  labelled to grade against.
- **The original predictions, and their fate** (they
  were written before that run and are recorded, not
  dropped): F1 cross-check — **HELD**. F7 skip share
  30–70% — **MISSED**, at 100%. F2–F6 (the precision /
  recall movements) — **ungradeable**: with no admitted
  frame there was nothing to grade, and the notebook's
  own grading cell printed them against an empty table.
  The bands are not re-issued against the structural
  build; the structural predictions (S1–S6, below) are
  a separate, later set written for the shipped
  design.

This is the accuracy build's cap finding taken to its
end: on object snapshots the cap admitted 38% of
frames; on consecutive town driving it admits ~0%.
The shipped notebook carries the evidence in its
section 3 and its metrics (`labelled_route_attempt`),
and its fetch cell re-checks a stride sample of
sequence 0015 live — in the desk run below it
reproduced the dead end in-run: **0 of 10 sampled
frames admitted** (occupied 12,333–15,049).

## How the detector and tracker carry over — stated plainly

- **Model and pipeline: unchanged, verbatim.** The
  notebook stands alone like its siblings: it re-fetches
  the identical pinned artifact (`pointpillar.onnx`,
  19,342,067 bytes, SHA-256 `b48eada7…517`), re-runs the
  same repair (all 60 original weight tensors re-proven
  byte-identical), and carries the install, spec/repair,
  pillarization/decode/NMS, session/`run_frame` and
  cross-check cells over **byte-for-byte** from the
  tracking notebook (verified programmatically at build
  time). The cross-check gates the run exactly as
  before: 262 → 24 → **11 kept (10 Car, 1 Pedestrian,
  0 Cyclist)**, or the notebook stops.
- **Tracker: the tracking build's cell, verbatim** —
  per-class greedy nearest-first association on BEV
  centre distance, gate 2.0 m, death after 3
  consecutive misses, a pillar-cap skip closes every
  open track. The filter itself is bookkeeping over
  the tracker's output: no new machinery touches a
  detection.
- **Fetch cell: adapted, and the adaptation named.**
  It is the tracking build's fetch with `BASE` renamed
  to this build's folder and one block appended: the
  pinned tracking-labels zip and the ten sample frames
  of sequence 0015 that section 6's cell counts. Nothing
  else differs.
- **Frames: the identical slice.** Odometry sequence
  00, frames 000000–000199, same archive, same
  range-request route, each frame size-checked.
- **Wheels:** the sibling pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2`,
  `remotezip==0.12.6`. CPU is the planned path.

## The structural grade — what is measured instead

Defined in the notebook's section 6, before the run.
The filter is applied offline: a detection is reported
at level K iff its track's final observed length is
≥ K. Per class and K, the notebook counts: **bite**
(the share of detections removed), **removed by track
length** (the removed split by the exact length of the
track they died in), **persistent share** (of the
reported stream, the share belonging to tracks of
length ≥ 5 — the tracking build's persistent core), and
the **delay bill** (a causal K-filter reports each
object (K−1) frames = (K−1) × 0.1 s late; measured as
the share of persistent-core detections whose sighting
number inside their own track is below K).

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5,
onnx 1.23.2, onnxruntime 1.32.0 (the pinned wheels),
remotezip 0.12.6, CPU only. The labelled route's
executions are recorded in its own section above (its
first attempt wedged on a stalled network read at
frame 130 of the fetch and was killed; the second
completed from the fetch cell's own size-checked
cache — the cache design doing its job; a desk-only
socket-timeout guard, an environment variable around
the kernel and no change to any notebook, was used for
the later executions).

**The shipped notebook's own cells, executed
end-to-end** (nbconvert, clean `/content/
lidar_persistence`, delivered configuration unchanged):
all 11 code cells ran, **zero errors**. All pins
verified (model, cross-check frame, tracking labels
zip). The delivered `.ipynb`'s cell sources were
verified **identical to the executed copy's**, and the
delivered file carries no stored outputs.

- **Baseline reproduced digit-for-digit.** The
  detection + tracking pass returned the tracking
  build's own table exactly: **178 frames run, 22
  skipped, 1,829 detections in 320 tracks** (1,625 Car
  / 113 Pedestrian / 91 Cyclist), and the 22 skipped
  frames' occupied-pillar counts (10,015–12,461) match
  the sequence build's record frame for frame. The
  filter's before/after is therefore measured on a
  verified-identical baseline, not a near copy.
- **Sample check reproduced in-run:** 0 of 10 sampled
  sequence-0015 frames admitted (above).
- Loop wall 792 s on a shared desk box (the tracking
  build's quieter-box passes ran ~360–400 s; timing is
  the family's softest number, as the sibling notes
  record).

### What the run measured

| class | K | total | reported | removed | bite | removed by track length | persistent share of reported |
|---|---|---|---|---|---|---|---|
| Car | 1 | 1,625 | 1,625 | 0 | 0.000 | — | 0.887 |
| Car | 2 | 1,625 | 1,542 | 83 | 0.051 | 1: 83 | 0.935 |
| Car | 3 | 1,625 | 1,492 | 133 | 0.082 | 1: 83, 2: 50 | 0.967 |
| Pedestrian | 1 | 113 | 113 | 0 | 0.000 | — | 0.159 |
| Pedestrian | 2 | 113 | 56 | 57 | 0.504 | 1: 57 | 0.321 |
| Pedestrian | 3 | 113 | 40 | 73 | 0.646 | 1: 57, 2: 16 | 0.450 |
| Cyclist | 1 | 91 | 91 | 0 | 0.000 | — | 0.099 |
| Cyclist | 2 | 91 | 41 | 50 | 0.549 | 1: 50 | 0.220 |
| Cyclist | 3 | 91 | 19 | 72 | 0.791 | 1: 50, 2: 22 | 0.474 |

**The delay bill:** at K = 2, reports land 0.1 s late
and 4.2% of persistent-core sightings are delivered
late; at K = 3, 0.2 s late and **8.3%** (Car 8.0%;
Pedestrian and Cyclist 22.2% each — on cores of only
18 and 9 detections, so those two rates are 4/18 and
2/9 and are printed with their counts in the metrics).

Read it straight:

- **The bite lands exactly where the ghost theory
  says it should.** At K = 3 the filter removes 8% of
  the Car output but 65% of the Pedestrian output and
  79% of the Cyclist output — and everything it
  removes, at every K, comes out of tracks of length
  1–2, counted in the removed-by-length split. The
  classes the accuracy build convicted of crying wolf
  are the classes whose output is mostly flicker; the
  class it cleared is barely touched.
- **The reported stream's composition moves the right
  way.** Car's persistent share rises 0.887 → 0.967;
  Pedestrian's 0.159 → 0.450; Cyclist's 0.099 → 0.474.
  What survives the filter is increasingly the
  persistent core — the population a planner can plan
  against.
- **Internal consistency, checked independently of
  the notebook:** the K = 2 removed counts (83 + 57 +
  50 = 190) equal the tracking build's published count
  of length-1 tracks exactly — each length-1 track
  holds exactly one detection, and the filter removed
  precisely those.
- **The price is small and priced.** K = 3 costs
  0.2 s of confirmation delay and delivers 8.3% of
  persistent-core sightings late. Whether that trade
  is worth it is a planner's call; this build's job
  was to put both sides in the same table, and they
  are.

### Prediction grades — as printed by the notebook's own grading cell

- **S1 cross-check exact — HELD.**
- **S2 Pedestrian bite at K = 3 ≥ 50% — HELD**
  (0.646).
- **S3 Car bite at K = 3 ≤ 15% — HELD** (0.082).
- **S4 Cyclist bite at K = 3 ≥ 50% — HELD** (0.791).
- **S5 Car persistent share at K = 3 ≥ 93% — HELD**
  (0.967).
- **S6 delay bill at K = 3 ≤ 25% of persistent-core
  sightings late — HELD** (0.083).

All six held. The honest remark that belongs beside
that: S2–S6 were forecasts of an accounting whose
inputs — the track-length distribution — the tracking
build had published only in aggregate (≥ 5 shares and
medians, not the length ≤ 2 split the bite depends
on), so they were genuine predictions; but they were
predictions about *this* detector on *this* slice,
informed by its own verified history, and a clean
sweep here is weaker evidence than the accuracy
build's misses were. The misses in that build are
where the calibration lesson lives; this build's
contribution is the surgery table and the priced
delay, not the sweep.

Desk scratch (both notebook versions, builders,
executed notebooks, scan and census scripts, outputs
zips, metrics, the plot) is retained in the goal's
`hidden_files/lidar-persistence-scratch/`.

## Gaps / open seams — stated without varnish

- **No precision or recall — the build's defining
  limit.** The structural table cannot say the filter
  *works*; it says what the filter *removes*, what the
  surviving stream is made of, and what the rule costs
  in delay. The claim "the removed detections were
  mostly false alarms" rests on the accuracy build's
  labelled rates plus the tracking build's length
  distribution — circumstantial evidence, named as
  such in the notebook's sections 6 and 8 and in its
  metrics. A labels-graded persistence test needs a
  detector whose input budget admits labelled
  consecutive data, or labelled consecutive data from
  a sparser world than KITTI's town centres; neither
  exists in this build family today.
- **Some short tracks are the cap's manufacture, not
  the detector's flicker.** The 22-frame gap closed
  every open track, and ordinary single-frame dropouts
  break chains too; a real object whose chain broke at
  length 2 is removed at K = 3 exactly like a ghost.
  The filter cannot tell those apart, and neither can
  this table — the removed-by-length split shows
  *where* the removals live, not *what* they were.
- **The offline ceiling.** The accounting credits a
  qualifying track in its first frames too; the delay
  table is the causal correction, printed beside it,
  but a deployed system's recall-at-each-frame would
  sit between the two readings and is not measured
  here.
- **Small denominators on the small classes'
  delay rates:** Pedestrian and Cyclist persistent
  cores are 18 and 9 detections. Their 22.2% late
  shares are 4 and 2 sightings; the pooled 8.3% rests
  on 1,468 core detections and is the number to quote.
- **The Colab Run-all is still Narsiesse's to make.**
  The desk run closes the code seam; Colab's
  environment is the same untested remainder the
  sibling builds carried at this point, and the
  notebook's first Colab run re-grades every prediction
  against its own machine and its own fetch —
  including the sample check, which will re-print the
  labelled route's dead end from Colab's side of the
  network.

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook executed end-to-end at its full delivered
configuration (200-frame slice, tracker, filter
accounting at K = 1/2/3, sample check), on its own
cells, with zero errors: pins and gates passed,
cross-check exact, the detection baseline reproduced
digit-for-digit against the tracking build, the
filter's bookkeeping partition-checked against the
tracking build's published length-1 count, the outputs
zip produced and its plot eyeballed, and the delivered
file's sources verified identical to the executed
copy's. The route change is part of the grade, not a
bar to it: the labelled design was built and run in
full first, its empty result is measured and recorded
above and inside the shipped notebook, and the
structural fallback states its limit in its opening
cell rather than discovering it in review.
