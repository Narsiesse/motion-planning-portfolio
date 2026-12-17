Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR persistence, labelled notebook (graded on sampled town frames)

Built Nov 25, 2026. Deliverables, in this folder (new
files only; the sibling `lidar-persistence/`,
`lidar-cap-fix/` and `lidar-accuracy/` folders were
read, never modified):

- `lidar-persistence-labelled.ipynb` — 23 cells:
  12 markdown, 11 code; no stored outputs
- `lidar-persistence-labelled-build-note.md` — this file
- No explainer — written later, by design.

The sequel the persistence build pointed at. That
build ordered a labels-graded persistence test —
report a detection only once its track has been seen
**K frames running**, grade precision/recall at
K = 1, 2, 3 against the KITTI tracking labels — built
it in full, and watched the published PointPillars
graph refuse every frame it was offered: sequence
0015's 250 town frames occupy 11,750–16,337 pillars
against the graph's fixed 10,000 slots, so the
unsampled pipeline admitted **0 of 250** and the build
shipped a structural fallback that graded the filter's
surgery and claimed no precision or recall anywhere.

This build finishes the order with the one mechanism
the cap-fix build verified in between: **seeded
sampling at the cap**. The over-cap frame's occupied
pillars are drawn down to exactly 10,000 (uniform,
without replacement, `default_rng(SAMPLE_SEED = 7)`
fresh per frame) instead of the frame being refused.
Every frame is admitted, no track is cut by a gap, and
the filter is graded against the answer key for real.
The population every rate describes is stated wherever
a rate appears: **sampled dense town frames** — no
frame skipped, every frame thinned, the dropped count
on every row of the table.

## How it was assembled — a merge, not new research

- **From the persistence build's preserved
  labelled-route notebook** (`labelled_route_v1.ipynb`,
  in that build's scratch): the install cell, the
  tracking-data fetch (labels + calib pins, the
  range-request velodyne slice), the tracker and the
  answer-key scorer (tracking label format, `R_rect` /
  `Tr_velo_cam` calib keys, the census and transform
  gates), the grading loop's scoring machinery, the
  results/delay/CSV cell and the P/R-vs-K plot —
  carried over verbatim or with the named adaptations
  below.
- **From the cap-fix build:** the pipeline cells —
  spec constants (including `SAMPLE_SEED`), the
  sampled `voxelize`, decode/NMS, the repair and
  `run_frame` with its `occupied_pillars` /
  `pillars_dropped` record fields — **byte-identical**
  (verified programmatically at build time). The
  `PillarCapError` path does not exist in this
  notebook; there is no skip branch to take.
- **Adapted, and the adaptations named:** the fetch
  cell's `BASE` (this build's folder); the cross-check
  cell gains two asserts (`occupied_pillars == 3947`,
  `pillars_dropped == 0` — the sampled pipeline must be
  the unsampled pipeline wherever the unsampled one
  could run); the run loop drops its skip branch,
  flags thinned frames `ok_sampled`, and ends in an
  **admission assert** (250 of 250 ran, 0 skipped)
  that gates all grading; the delay table gains the
  shipped persistence build's own reading (share of
  persistent-core sightings delivered late) beside the
  labelled design's true-sighting reading; the
  predictions are a new set (P1–P8), anchored on the
  structural bite and the accuracy build's rates, with
  the two precision-multiple bars set at 1.5× — below
  the first attempt's doubling, for reasons stated in
  the notebook before the run.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.4.6,
onnx 1.23.2, onnxruntime 1.32.0 (the pinned wheels),
remotezip 0.12.6, CPU only. A desk-only socket-timeout
guard (an environment `sitecustomize`, no notebook
change) wrapped the kernel, as in the persistence
build's later executions.

**The delivered notebook's own cells, executed
end-to-end** (nbconvert, clean
`/content/lidar_persistence_labelled`, delivered
configuration unchanged): all 11 code cells ran,
**zero errors**. The delivered file's cell sources
were verified **identical to the executed copy's**,
and the delivered file carries no stored outputs.

- **All pins and gates passed.** Model, cross-check
  frame, tracking labels and calib zips verified by
  size + SHA-256. Repair re-proven (60/60 weights).
  Cross-check exact: 17,238 → 3,947 pillars → 262 →
  24 → **11 kept (10 Car, 1 Pedestrian, 0 Cyclist)**,
  `pillars_dropped = 0`. Answer-key gate reproduced
  the census exactly (Car 597, Pedestrian 752,
  Cyclist 411, DontCare 972; transform sanity 0.998).
- **Admission: 250 of 250 frames ran, 250 sampled,
  0 skipped.** Occupied pillars 11,750 / median
  13,416 / 16,337 — the persistence build's census
  range and median, reproduced frame by frame by a
  different pipeline. 901,160 pillars dropped in
  total, median 3,416 per frame: each frame was read
  from about three quarters of its pillars.
- Detect + track + grade wall 599 s; 3,802 detections
  in 758 tracks.

### What the run measured (IoU 0.5 unless noted)

| class | K | TP | FP | FN | precision | recall |
|---|---|---|---|---|---|---|
| Car | 1 | 523 | 691 | 68 | 0.431 | 0.885 |
| Car | 2 | 520 | 577 | 71 | 0.474 | 0.880 |
| Car | 3 | 518 | 515 | 73 | 0.501 | 0.876 |
| Car @0.7 | 1 | 462 | 752 | 129 | 0.381 | 0.782 |
| Car @0.7 | 3 | 458 | 575 | 133 | 0.443 | 0.775 |
| Pedestrian | 1 | 378 | 1,465 | 371 | 0.205 | 0.505 |
| Pedestrian | 2 | 375 | 1,264 | 374 | 0.229 | 0.501 |
| Pedestrian | 3 | 368 | 1,155 | 381 | 0.242 | 0.491 |
| Cyclist | 1 | 173 | 572 | 238 | 0.232 | 0.421 |
| Cyclist | 2 | 171 | 432 | 240 | 0.284 | 0.416 |
| Cyclist | 3 | 169 | 378 | 242 | 0.309 | 0.411 |

**The delay bill:** at K = 2, reports land 0.1 s late
and 4.0% of K = 1 true sightings are delivered late;
at K = 3, 0.2 s late and **7.1%** (Car 2.9%,
Pedestrian 11.9%, Cyclist 9.3%). The shipped
persistence build's reading agrees: 7.0% of
persistent-core sightings (tracks ≥ 5; 2,839
detections) delivered late at K = 3.

Read it straight:

- **The filter works, and buys less here than the
  structural forecast promised.** Precision rises for
  every class at nearly no recall cost (the dearest
  cost in the table is Pedestrian recall's 1.4
  points): Car 0.431 → 0.501, Pedestrian 0.205 →
  0.242 (1.18×), Cyclist 0.232 → 0.309 (1.33×). But
  the 1.5× bars set for the two flicker classes
  missed (below), and the reason is in the FP counts:
  at K = 3, Pedestrian false positives fell only
  1,465 → 1,155 (−21%) and Cyclist 572 → 378 (−34%),
  where the odometry surgery had removed 65% and 79%
  of those classes' *detections*. On this data most
  extras are **not** one-frame ghosts. A slow town
  drive keeps the same posts, signs and wall edges in
  view sweep after sweep, so a false box chains into
  a track of length ≥ 3 and walks straight through
  the filter; the tracker compares centres in the
  sensor frame, and at crawl speed fixed clutter
  barely moves in it. The ghost theory was calibrated
  on a moving drive where clutter sweeps past; in
  town, the wolf stands still. What survives K = 3 is
  a stream that is somewhat cleaner at almost no
  recall price — a cheap, small trade, honestly
  measured, not the cure the odometry numbers
  advertised.
- **The K = 1 row is the family's first accuracy
  measurement on sampled frames — read it against the
  object slice with both differences named.** Car
  recall 0.885 against the object slice's 0.979: the
  combined cost of denser, more occluded scenes *and*
  reading three quarters of the pillars is 9.4
  points, inside the 10-point bound prediction P7
  set (held, narrowly — the floor was 0.879).
  Pedestrian precision is nearly unchanged (0.205 vs
  0.211) while its recall drops 0.719 → 0.505, and
  Cyclist recall drops hardest (0.917 → 0.421): the
  small classes pay for density and thinning in
  recall, not in precision. None of these gaps can be
  billed to the sampling alone — the scenes differ
  too — and the notebook's section 8 fences the
  comparison as a bound, not an equivalence.
- **The cap's cost moved, and stayed visible.** The
  sibling builds printed a hole beside their rates
  (frames never seen). Here there is no hole; there
  are 901,160 dropped pillars, counted per frame.
  Admission went from 0 of 250 to 250 of 250 by
  thinning, and every rate in the table is the rate
  of the thinned configuration — which is the only
  configuration in which this graph can run in a town
  at all.

### Prediction grades — as printed by the notebook's own grading cell

- **P1 cross-check exact — HELD.**
- **P2 admission 250/250, 0 skipped, every frame
  sampled — HELD.**
- **P3 Pedestrian precision at K = 3 ≥ 1.5× K = 1 —
  MISSED** (0.242 vs 0.205, 1.18×).
- **P4 Pedestrian recall cost ≤ 20 points — HELD**
  (1.4 points).
- **P5 Car precision gain ≤ +0.10 — HELD** (+0.070).
- **P6 Car recall cost ≤ 5 points — HELD**
  (0.9 points).
- **P7 sampling cost: Car recall ≥ 0.879 — HELD**
  (0.885, by 0.6 of a point).
- **P8 Cyclist precision at K = 3 ≥ 1.5× K = 1 —
  MISSED** (0.309 vs 0.232, 1.33×).

The two misses are the build's calibration lesson,
and they are one lesson: P3 and P8 priced the filter
from the odometry drive's track-length distribution,
where the extra population flickers. On consecutive
town frames the extras persist — the mechanism the
predictions assumed (length separates signal from
ghost) is weaker exactly where the labelled data
lives. The recall-side predictions, which depended on
real objects persisting, all held; the precision-side
multiples, which depended on ghosts *not* persisting,
both missed. That asymmetry is a finding about the
filter, not a defect of the run, and it stands
unedited in the notebook's grading.

Desk scratch (builder, executed notebook, outputs
zip, metrics, per-frame CSV, the plot) is retained in
the goal's `hidden_files/lidar-persistence-labelled-scratch/`.

## Gaps / open seams — stated without varnish

- **The offline ceiling, as in every family build.**
  The P/R table credits a qualifying track in its
  first frames too; the delay table is the causal
  correction, printed beside it in both readings, but
  a deployed system's per-frame recall would sit
  between the two and is not measured here.
- **Every rate is a sampled-frame rate.** The K = 1
  row does not rehabilitate the unsampled detector's
  town accuracy — that quantity remains unmeasurable
  on this graph, because the unsampled detector cannot
  run there. What is measured is the deployable
  configuration's accuracy, which is arguably the
  number that matters, and it is labelled as what it
  is.
- **The tracker is still the minimal one** — greedy,
  sensor-frame, no motion model, no ego-motion
  compensation. On a slow drive that choice flatters
  static clutter (it chains) and is part of why the
  filter's measured gain is small; a world-frame
  tracker is a different build, and this one's job
  was to grade the filter on the family's tracker,
  not to improve the tracker.
- **One sequence, one drive.** Sequence 0015 is the
  only slice in the tracking set rich enough in all
  three classes to grade; its rates are a slow town
  centre's rates, and the census says no second slice
  exists to confirm them against.
- **The Colab Run-all is still Narsiesse's to make.**
  The desk run closes the code seam; Colab's
  environment is the same untested remainder the
  sibling builds carried at this point, and the
  notebook's first Colab run re-grades every
  prediction against its own machine and its own
  fetch.

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook executed end-to-end at its full delivered
configuration (250 consecutive labelled frames,
sampled pipeline, tracker, filter grading at
K = 1/2/3, both delay readings), on its own cells,
with zero errors: pins and gates passed, cross-check
exact with zero pillars dropped, the label census
reproduced exactly, admission asserted and measured
at 250 of 250 with the occupied range matching the
persistence build's census to the pillar, the outputs
zip produced and its plot eyeballed against the
table, and the delivered file's sources verified
identical to the executed copy's. The two missed
predictions are part of the result, not a bar to the
grade: the measurement the persistence build ordered
is now in hand, and its headline is that the filter
buys less in town than the drive promised — measured,
not assumed.
