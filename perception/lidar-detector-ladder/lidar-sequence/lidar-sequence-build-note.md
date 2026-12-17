Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — LiDAR sequence evaluation notebook

Built Nov 25, 2026. Deliverables, in this folder (new files
only; the sibling `lidar-3d-detection/` folder was read,
never modified):

- `lidar-sequence.ipynb` — 21 cells: 11 markdown, 10 code;
  no stored outputs
- `lidar-sequence-build-note.md` — this file
- No explainer — written later, by design.

The follow-up to the LiDAR 3D build. That build ran the
repaired CUDA-PointPillars ONNX model on **one** KITTI
frame (000008.bin) and reported 11 detections kept at
≥ 0.30. This build runs the **same model and the same
pillarization / decode / NMS code** over a **sequence**:
200 consecutive frames of KITTI odometry sequence 00,
with per-frame counts by class, per-frame inference
timing, a stability summary, and BEV plots spread across
the run.

## How the model and code carry over — stated plainly

- **Model:** not copied from the sibling folder and not
  referenced from it at run time — a Colab notebook must
  stand alone. The notebook re-fetches the **identical
  pinned artifact** from the publisher's address
  (`model/pointpillar.onnx` via Git LFS, 19,342,067 bytes,
  SHA-256
  `b48eada794191301b1255a327542b772152fd9a9364b2c7c184e11e58bcbf517`)
  and holds it to the same size + SHA-256 gate as the
  sibling build. The repair cell then re-proves all 60
  original weight tensors byte-identical before anything
  runs, exactly as in the sibling build.
- **Code:** the repair, pillarization, decode and NMS
  functions are carried over verbatim from the sibling
  build's pipeline (the desk script both builds share).
  **One deliberate change, named:** the pillarization's
  pillar-cap assert becomes a named exception
  (`PillarCapError`). In a 200-frame loop a dead notebook
  helps nobody, so a frame that fills more than the
  graph's 10,000 pillar slots is recorded in the per-frame
  table as `skipped_pillar_cap` and the loop continues —
  in the open, never silently dropped. The limit itself
  is unchanged.
- **Wheels:** the sibling build's pins, unchanged —
  `onnxruntime==1.32.0`, `onnx==1.23.2` — plus
  `remotezip==0.12.6` for the data fetch (below). CPU is
  the planned path; if a runtime offers a CUDA provider
  the session uses it, but nothing depends on a GPU.

## The frame source — and its size, honestly

KITTI distributes the odometry Velodyne data as a single
archive on its S3 mirror (`avg-kitti`):
**84,786,535,790 bytes (~85 GB)** for all 21 sequences.
No account is needed, and the archive answers HTTP range
requests. Its entries are stored **uncompressed**, so the
notebook uses `remotezip` to read the archive's table of
contents and fetch **only the byte ranges of the frames
it runs**:

- sequence `00`, frames `000000`–`000199` (configurable
  at the top of the data cell: `START_FRAME`, `N_FRAMES`),
- ~1.9–2.0 MB per frame → **~0.4 GB for the full run**,
  plus a few MB of table of contents — not 85 GB.

Each fetched frame is cached on disk and checked against
the size the archive's own directory records for it
before use; a mismatch forces a re-fetch. That check
earns its place: during this build's desk pass, a
zero-byte cached frame (a casualty of a full disk on the
first fetch attempt) sat in the cache and produced a
plausible-looking "0 points, 0 detections" row — a
phantom empty scene. Caught because the numbers were
read, not just collected; the notebook's size check makes
that failure mode impossible to miss next time.

**Cross-check design.** Odometry frame numbers and
object-detection frame numbers are independent schemes:
the archive's own `000008.bin` is 1,953,968 bytes, a
different sweep from a different drive than the demo
frame's 275,808 bytes. So the notebook does not pretend
the archive's frame 8 is the sibling's frame. Instead the
loop machinery first runs the sibling build's **pinned
demo frame itself** through the identical `run_frame`
function and asserts the sibling's recorded result
exactly — 17,238 points → 3,947 pillars → 262 candidates
→ 24 after NMS → **11 kept (10 Car, 1 Pedestrian,
0 Cyclist)** — before a single sequence frame is touched.
If that assert fires, the notebook stops: sequence
numbers from an unverified pipeline would be evidence
about nothing.

**Licence:** KITTI data is CC BY-NC-SA 3.0 —
non-commercial learning use, which is what this is.

## Desk verification — Nov 25, 2026

Environment: desk venv, Python 3.12.3, numpy 2.5.5,
onnx 1.23.2, onnxruntime 1.32.0 (the pinned wheels),
remotezip 0.12.6, CPU only. Two independent passes:

**Pass 1 — standalone proof script** (the shared pipeline
code, run over the cross-check frame + sequence frames
000000–000019 fetched from the archive):

- Repair: 1 attribute fixed, 21 nodes added, 60/60
  weights verified unchanged.
- Cross-check frame: 17,238 points → 3,947 pillars →
  262 candidates → 24 after NMS → **11 kept
  (10 Car, 1 Pedestrian, 0 Cyclist)** — the sibling
  build's result, reproduced exactly.
- Sequence frames (full 360° sweeps, 120,295–124,668
  points each, 8,014–9,680 occupied pillars): kept at
  ≥ 0.30 per frame, in order —
  6, 10, 11, 7, 9, 10, 11, 10, 10, 11, 9, 10, 10, 10,
  11, 10, 9, 10, 9, 10. Mean 9.65, median 10, range
  6–11, **no zero-detection frames**. Totals: 177 Car,
  8 Pedestrian, 8 Cyclist (Car share 0.917).
- Inference timing on this pass: median **2.15 s**,
  p95 **2.73 s**, max 3.51 s per frame; all-in wall
  60.2 s for 21 frames including pillarization, decode
  and NMS.
- BEV plots for the cross-check frame and sequence
  frames 000000 / 000010 / 000019 were eyeballed: every
  kept box sits on a real point cluster; no box floats
  on empty ground.

**Pass 2 — the notebook's own cells, executed end-to-end**
(nbconvert, fresh `/content/lidar_sequence`, downloads
re-fetched and re-hashed; the single change from the
delivered file is `N_FRAMES` 200 → 20, so the executed
cells are the delivered cells):

- All 10 code cells ran, zero errors. Pins verified
  (model and cross-check frame); the data cell fetched
  39,244,944 bytes for the 20 frames.
- Cross-check cell: **CROSS-CHECK PASSED**, with the
  exact numbers above.
- Per-frame counts and per-class counts in the
  notebook's `per_frame.csv` are **identical to Pass 1
  on all 20 frames** — two independent executions of the
  pipeline agree digit-for-digit on every count.
- The summary cell reproduced the Pass 1 statistics
  exactly (mean 9.65, median 10, range 6–11, totals
  177 / 8 / 8, zero frames: none), wrote `metrics.json`,
  and packed `lidar_sequence_outputs.zip` with exactly
  the promised contents: metrics JSON, per-frame CSV,
  and the four BEV plots (cross-check + frames 000000,
  000010, 000019). The notebook-produced frame-000019
  plot was eyeballed: 9 Car + 1 Pedestrian, all on real
  clusters, matching its table row.
- **Timing did not reproduce — and the notebook's own
  grading cell said so.** On this pass, inference ran
  slower (median **4.08 s**, p95 **5.11 s**, max 5.20 s;
  cross-check frame 5.3 s vs 2.79 s in Pass 1) on a
  shared-vCPU desk box that was doing other work at the
  time. Prediction P5 (median 1.5–4.0 s) was graded
  **MISSED** by the notebook itself, by 0.08 s at the
  median; the p95 half of P5 held. The prediction was
  not widened after the fact — the miss stands in the
  run's own grading, and the honest summary is that
  per-frame timing on a shared CPU is
  environment-sensitive in a way the counts are not.
  Colab's run will grade P5 against Colab's CPU.

**Prediction grades on the desk execution** (the
notebook's P1–P6, graded by its own final cell):
P1 cross-check exact — HELD. P2 no zero frames — HELD.
P3 median in 7–14, max ≤ 25 — HELD. P4 Car ≥ 85%,
Pedestrian and Cyclist present but < 10% each — HELD.
P5 timing band — MISSED (above). P6 skipped frames
≤ 5% — HELD (0 skipped). These grades describe the
20-frame desk sample; the delivered notebook grades the
same predictions again on its own 200-frame run.

Desk scratch (scripts, executed notebook, plots, logs)
is retained in the goal's `hidden_files/lidar-sequence-scratch/`.

## Gaps / open seams — stated without varnish

- **The 200-frame run has not happened.** Everything
  above is frames 000000–000019 plus the cross-check.
  Frames 20–199 are unexamined: the count band, the
  zero-frame question, and P2–P6 all remain open at
  full length until the Colab Run-all.
- **The pillar cap is a live risk, not a theoretical
  one.** Occupied pillars climbed steadily across the
  desk sample (8,014 → 9,680 of 10,000) as the drive
  entered a denser stretch. A frame past #19 may well
  trip the cap; the notebook records it as skipped
  rather than dying, but a run with many skips would
  itself be a finding that weakens the stability claim.
- **Fetch time at full scale is unmeasured.** 20 frames
  took ~1 minute of range-request fetching at the desk;
  200 frames (~0.4 GB) will take what Colab's pipe to
  that S3 region gives it. No promise is made.
- **No labels, no accuracy** — unchanged from the
  sibling build. Sequence frames ship without ground
  truth; stability of counts is the claim, correctness
  of boxes is not. **No tracking** is performed or
  implied: boxes are counted per frame, never stitched
  across frames.
- Timing is the softest number in the build (see the
  P5 miss above): treat the median/p95 from any single
  run as a property of that run's machine as much as of
  the model.

## Grade

**(b) — pieces checked, seam untested.** The pipeline is
verified as hard as it can be short of the full run: the
model pin and repair re-proven, the cross-check exact,
the notebook's own cells executed end-to-end at the desk
on a 20-frame sample whose every count matches an
independent proof run, and the outputs zip produced and
inspected. The seam is the delivered configuration
itself — the 200-frame Colab Run-all, with its full
slice download and 180 frames nobody has run yet. It
becomes (a) when that run completes and this note is
updated with what it actually printed, prediction grades
included, misses included.

## Addendum — Nov 25, 2026: the 200-frame run, the plot bug, the fix

The seam named above is now closed — and closing it
caught a real bug. The delivered notebook was executed
at the desk at its **full 200-frame configuration**,
its own cells end-to-end, in the same pinned venv
pattern as Pass 2, twice:

**First execution (the delivered file, unpatched).**
The sequence loop completed: **178 frames run,
22 skipped_pillar_cap** — one contiguous denser
stretch, frames 000088–000109, whose occupied pillars
(10,015–12,461) exceed the graph's 10,000 slots. The
cap risk flagged in the gaps section was real, and
the skip mechanism did exactly its designed job:
recorded in the open, loop continued. Sequence stats:
kept mean **10.28**, median **10**, range **4–15**,
**no zero-detection frames**; totals **1,625 Car /
113 Pedestrian / 91 Cyclist** (Car share 0.888);
inference median 1.54 s. Then the notebook **died in
the BEV plot cell** — `FileNotFoundError:
points_000100.npy` — before grading or packing.
No outputs zip.

**Root cause, one line:** the plot cell loaded saved
points/boxes for frame indices fixed in advance
(0, 100, 199), but the loop only saved those files
when the named frame ran OK — frame 000100 was one
of the skipped frames, so its file never existed.

**The fix (notebook patched the same day, three
cells touched, nothing else).** The plot cell now
chooses its samples from the rows that actually ran —
first / middle / last of the ok rows — and re-runs
those frames through the identical `run_frame` to get
their points and boxes, asserting the re-run's kept
count equals the loop's recorded count for that frame
(the pipeline is deterministic; a mismatch stops the
notebook rather than plotting unverified evidence).
The loop's now-unneeded fixed-index `.npy` saves were
removed, and the section-8 text says plainly that the
samples come from the ok rows. Model, pipeline, skip
mechanism, thresholds, predictions P1–P6 and their
grading: unchanged.

**Second execution (the patched file, clean
`/content/lidar_sequence`, full configuration).**
Completed end-to-end. **CROSS-CHECK PASSED.** 178
frames run, 22 skipped — the identical skip set and
**identical counts** to the first execution (mean
10.28, median 10, range 4–15, totals 1625 / 113 / 91,
Car share 0.888). Inference on this pass: median
**1.751 s**, p95 **2.399 s**, max 2.564 s (desk
timing; environment-sensitive, as noted in Pass 2).
Sample plots: frames **000000, 000111, 000199** —
the middle sample is 000111, not 000100, because
000100 was skipped; the determinism assert held on
all three. The frame-000111 plot was eyeballed:
15 boxes (14 Car, 1 Cyclist), all on real point
clusters at an intersection; none floating on empty
ground. The zip packed with exactly the promised
contents: `metrics.json`, `per_frame.csv`, and four
BEV plots (cross-check + 000000 / 000111 / 000199).

**Prediction grades on the full run, as printed by
the notebook's own grading cell:** P1 cross-check
exact — HELD. P2 no zero frames — HELD. P3 median
in 7–14, max ≤ 25 — HELD. P4 Car ≥ 85%, Pedestrian
and Cyclist present but < 10% each — HELD. P5
timing band — HELD (this run's machine). **P6
skipped frames ≤ 5% — MISSED:** 22 of 200 is 11%.
The miss stands, unedited. What it does to the
claim: the count band is stable on the 89% of frames
the graph's pillar budget admits, and one contiguous
denser stretch exceeds that budget entirely — a
property of the model's fixed 10,000-pillar input,
measured here for the first time at sequence length.

Desk scratch for both executions (runner, logs, the
patched run's zip and metrics) is retained in the
goal's `hidden_files/lidar-sequence-fix-scratch/`.

**Grade, updated: (a) — ran it here, output in
hand.** The delivered (patched) notebook has run
end-to-end at its full configuration, unmodified in
configuration, and its outputs are inspected above.
The Colab Run-all remains Narsiesse's own run of
record to make, but it is no longer carrying an
untested seam — and any future run re-grades P5
against its own machine and P6 against its own
skip count, in the open.
