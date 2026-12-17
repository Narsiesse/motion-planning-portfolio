Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR tracking notebook (Layer 4 of the PointPillars stack)

Built Nov 25, 2026. Deliverables, in this folder (new files
only; the sibling `lidar-sequence/` and `lidar-3d-detection/`
folders were read, never modified):

- `lidar-tracking.ipynb` — 23 cells: 12 markdown, 11 code;
  no stored outputs
- `lidar-tracking-build-note.md` — this file
- No explainer — written later, by design.

The third build on the same detector. The single-frame
build proved the pipeline; the sequence build ran it over
200 consecutive frames of KITTI odometry sequence 00 and
counted **1,829 kept detections** (1,625 Car / 113
Pedestrian / 91 Cyclist) over the 178 frames the pillar
budget admits. Detections are not objects — the same car
swept at 10 Hz is ten detections a second. This build
stitches the sequence build's own output into tracks and
answers the two questions counting cannot: **how many
distinct objects are there, and how long does each
persist?**

## How the detector carries over — stated plainly

- **Model and pipeline: unchanged, verbatim.** The
  notebook stands alone like its siblings: it re-fetches
  the identical pinned artifact (19,342,067 bytes, SHA-256
  `b48eada7…517`), re-runs the same repair (all 60 original
  weight tensors re-proven byte-identical), and carries
  the pillarization / decode / NMS code over byte-for-byte
  from the sequence notebook. The cross-check gates the
  run exactly as before: the pinned demo frame must
  reproduce 262 → 24 → **11 kept (10 Car, 1 Pedestrian,
  0 Cyclist)** or the notebook stops.
- **Frames: the identical slice.** Sequence 00, frames
  000000–000199, fetched by the same `remotezip`
  range-request route (~0.4 GB of the ~85 GB archive),
  each frame size-checked against the archive's own
  directory before use.
- **The pillar cap: the identical mechanism.** A frame
  over 10,000 occupied pillars raises `PillarCapError`,
  is recorded `skipped_pillar_cap`, and the loop
  continues. No sampling or other cap remedy — that is
  the separate cap-fix build. What changes here is only
  what the tracker *does* about the skip (below).
- **Wheels:** the sibling pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2`,
  `remotezip==0.12.6`. The tracker adds no dependency:
  plain NumPy + standard library. CPU is the planned
  path.

## The one new thing — the tracker, in full

Stated in the notebook's section 6 before it runs, and
implemented exactly as stated:

- **Association:** between consecutive frames that both
  ran, per class, by bird's-eye centre distance. All
  (track, detection) pairs within the gate are sorted
  nearest-first and assigned greedily, each track and
  detection used once; ties break by track id then
  detection order, so the result is deterministic.
  (Greedy was chosen over a Hungarian assignment
  deliberately: at 10 Hz with a 2.0 m gate the candidate
  sets are small and mostly unambiguous, and greedy needs
  no extra dependency. The choice is named, not hidden.)
- **Gate: 2.0 m.** A road-speed car moves ~1–3 m per
  0.1 s frame in the world; a stationary object's centre
  moves by the ego-vehicle's own travel (~0.5–1.5 m per
  frame at residential speeds) in the sensor frame. The
  gate covers ordinary cases of both.
- **Birth:** an unmatched detection starts a new track.
- **Death by misses:** after **3 consecutive missed
  frames** a track is closed (reason `lost`) and can
  never match again.
- **Death by the gap:** a pillar-cap skip closes **every**
  open track on the spot (reason `gap`); tracking
  restarts empty after the gap. An object visible on
  both sides of frames 88–109 is counted as **two**
  tracks — a stated consequence of the model's pillar
  budget, not bridged or smoothed over.
- **Death by the end:** tracks open at frame 199 close
  with reason `end_of_run`; their lengths are lower
  bounds.
- **Track length** is the observed length — frames
  actually matched. Span is recorded beside it; the
  difference is the misses survived.

Outputs: per-class unique track counts, track-length
distribution (median / p90 / max), the share of each
class's detections belonging to tracks of observed length
≥ 5, a per-frame table identical to the sequence build's,
a `tracks.csv` with one row per track (id, class, first /
last frame, observed length, span, death reason), a BEV
plot of one frame with boxes labelled by track id, and a
track-length histogram. The headline is printed by the
notebook itself: **1,829 detections → 320 unique
tracks**.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5,
onnx 1.23.2, onnxruntime 1.32.0 (the pinned wheels),
remotezip 0.12.6, CPU only. The notebook's own cells,
executed end-to-end (nbconvert) in a clean
`/content/lidar_tracking` at the **full delivered
200-frame configuration** — twice:

**Execution 1.** Completed, zero errors. The cross-check
passed exactly (262 → 24 → 11 kept). The detection table
reproduces the sequence build's full run **digit-for-digit**:
178 frames run, 22 skipped, kept mean 10.28 / median 10 /
range 4–15, no zero-detection frames, totals **1,625 Car /
113 Pedestrian / 91 Cyclist**. One defect found on
inspection, cosmetic only: in the track-ID BEV plot,
labels of adjacent boxes overlapped and were hard to read.

**The fix (one cell, plotting only).** Label heights in
the track-ID plot are staggered in thirds and backed with
a translucent white box. Model, pipeline, tracker,
thresholds, predictions: untouched.

**Execution 2 — the delivered file.** Completed,
zero errors, cross-check passed. **Every count identical
to Execution 1** (the pipeline and tracker are
deterministic; only timing moved, as this family of
builds expects on a shared CPU: inference median 1.494 s,
p95 1.937 s, loop wall 358.8 s, vs 1.568 / 2.785 /
401.3 s on Execution 1). The fixed plot was eyeballed:
frame 000065, every box on a real point cluster along the
road, track-ID labels legible (T14 at length 60, T80 at
44, T110 at length 1 — the flicker population wearing its
own label).

**The tracking result, as printed by the notebook:**

| class | detections | unique tracks | length median | p90 | max | detections in tracks ≥ 5 |
|---|---|---|---|---|---|---|
| Car | 1,625 | 181 | 2 | 33 | 66 | 88.7% |
| Pedestrian | 113 | 74 | 1 | 3 | 12 | 15.9% |
| Cyclist | 91 | 65 | 1 | 2 | 9 | 9.9% |
| **total** | **1,829** | **320** | | | | |

Deaths — Car: 152 `lost`, 14 `gap`, 15 `end_of_run`;
Pedestrian: 70 / 1 / 3; Cyclist: 63 / 2 / 0.

**Internal consistency, checked independently of the
notebook:** the per-class sums of `frames_observed` in
`tracks.csv` equal the detection totals exactly
(1,625 / 113 / 91) — every detection belongs to exactly
one track, none lost or double-counted by the bookkeeping.
190 of the 320 tracks are length 1; 61 tracks of length
≥ 5 carry the bulk of the detections.

**Prediction grades, as printed by the notebook's own
grading cell:** T1 cross-check exact — HELD. **T2 unique
Car tracks 20–120 — MISSED** (181). **T3 median Car track
length 8–60 — MISSED** (2). T4 ≥ 50% of Car detections in
tracks ≥ 5 — HELD (88.7%). T5 median Pedestrian shorter
than median Car — HELD (1 vs 2). **T6 total tracks
30–300 — MISSED** (320). The misses stand, unedited, and
they are the finding: the length distribution is **two
populations**, and the predictions priced in only one of
them. The persistent population is real — a Car track
runs to 66 frames, and nearly nine-tenths of all Car
detections live in tracks of length ≥ 5. But the median
track is a 2-frame fragment: 152 Car tracks died `lost`,
meaning their chains broke — a dropout longer than the
3-frame grace, or a centre step beyond the 2.0 m gate —
and each re-appearance was born again as a new "object."
The honest headline is therefore double: **the detector's
output is dominated by persistent objects (88.7% of Car
detections), and a minimal centre-distance tracker
fragments badly while measuring them (median Car track
2 frames).** Both halves are in the notebook's outputs,
not just this note.

The outputs zip packed with exactly the promised
contents: `metrics.json`, `per_frame.csv`, `tracks.csv`,
and three plots (cross-check BEV, track-ID BEV of frame
000065, track-length histogram). Desk scratch (builder,
executed notebooks, logs, plots) is retained in the
goal's `hidden_files/lidar-tracking-scratch/`.

## Gaps / open seams — stated without varnish

- **No labels, no accuracy — inherited, unchanged.** A
  track is a chain of the detector's own boxes. Tracking
  can prove the output *chains*; it cannot prove any box
  is a real object. False positives become short tracks;
  the length-1 spike in the histogram is where they
  mostly live, but "mostly" is an impression, not a
  scored result.
- **No ego-motion compensation.** Centres are compared in
  the sensor frame, so a parked car's apparent motion is
  the ego-vehicle's own speed. The 2.0 m gate absorbs it
  at this sequence's speeds; at higher ego speed the same
  gate would split parked cars into fragments. Stated in
  the notebook's section 6.
- **ID switches are possible and uncounted.** Two
  same-class objects passing within the gate can swap
  identities under greedy matching. Nothing in this build
  detects or scores a switch; the track counts are
  therefore the counts *of this stated mechanism*, not
  ground-truth object counts.
- **The gap double-counts, by design and in the open.**
  17 tracks were closed by the 22-frame gap (14 Car,
  1 Pedestrian, 2 Cyclist); objects seen on both sides
  are two tracks, not one. Any "unique objects" reading
  of the headline must carry that qualification — the
  notebook's summary JSON carries it in its
  `honest_scope` field.
- **Fragmentation is the measured weakness of the
  minimal tracker** (see the desk section): a motion
  model, ego-motion compensation, or a longer miss
  allowance would each chain more — and each is a
  different build with its own predictions, not a silent
  knob-turn on this one.
- **Knobs are knobs.** Gate 2.0 m and 3 misses are stated
  choices. A different gate or miss allowance gives
  different counts; sensitivity to either is a future
  build, not a footnote here.
- **Timing is the softest number in the family** —
  environment-sensitive on shared CPUs, as the sequence
  build's desk passes showed. The tracking pass itself is
  seconds; the wall time is the detector's.

## Grade

**(a) — ran it here, output in hand.** The delivered
notebook has run end-to-end at the desk at its full
200-frame configuration, unmodified in configuration,
and its outputs are inspected above — detection table
reproduced digit-for-digit against the sequence build,
track bookkeeping partition-checked independently, plots
eyeballed, prediction grades (3 held, 3 missed) recorded
as printed. The Colab Run-all remains Narsiesse's own
run of record to make; it is not carrying an untested
seam, and any future run re-grades T1–T6 against its own
numbers, in the open.
