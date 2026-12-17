Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — Rung 4: our detector, full scale, feeding the whole stack

Built Nov 27, 2026. Deliverables, in this folder (new files
only; the sibling builds were read, never modified):

- `lidar-detector-fullscale-local.ipynb` — the 3050 edition:
  kernelspec pinned to `prep-env`, root
  `C:\content\lidar_detector_fullscale`, torch 2.7.1+cu126
  in the shared `prep-env`
- `lidar-detector-fullscale-colab.ipynb` — the Colab twin:
  `/content/lidar_detector_fullscale`, T4 GPU
- `lidar-detector-fullscale-build-note.md` — this file
- No `.py` run vehicle — notebooks only, per the standing
  delivery rule.

**The twin rule:** the two editions share every core cell
byte-identical (census/prep, checker, load/gate, feature
build, grading machinery, model + decoder, augmentation +
proof, training, Part A grade, Part B acquisition, poses,
Part B inference, trackers, arms, accounting, summary) —
diffed programmatically at build time. Only the
environment wrapper cells differ (setup + work root +
data-source plumbing).

## What rung 4 is

The stacking order's fourth rung: **our detector feeding
the whole stack.** Two parts, fused in one notebook:

- **Part A — the detector, retrained at full scale.** The
  Layer 7 full train (notebook 3 of that build) trained
  the stack's own centre-based detector on the prep
  artifact's 300-frame slice (240 train / 60 val). The
  complete KITTI object label set has since been supplied
  (7,481 label files, the pinned `data_object_label_2.zip`,
  SHA-256 `4efc7622…ed880` — the same pin the prep build
  verified). Part A scales the prep + train pipeline to
  **every frame that has label + velodyne + calib**, carves
  a **frozen split by contiguous frame blocks** (first
  ~60% train, next ~20% validation, last ~20% test — the
  test block is never touched by training or tuning, only
  decoded and graded once), and trains with the fulltrain
  recipe **as delivered**: balanced focal normalization
  (notebook 2's finding F1 — the textbook form is the
  brake; it does not come back), CR1 decoder NMS at BEV
  IoU 0.5 per class, CR2 seeded y-flip augmentation, CR3
  40 epochs with cosine LR 3e-3 → 3e-4, CR4 per-epoch
  checkpoint + resume. The augmentation proof gate keeps
  the F7-fixed IoU bar of **0.9999** (the cross-platform
  float-noise fix of Nov 27 — it does not regress to
  0.999999). Grading is the Layer 3 machinery (greedy
  score-order matching, BEV polygon IoU), per class, at
  IoU 0.5 and 0.7, on **both** the val and the frozen test
  splits, at the 0.30 reference and at the stack's sweep
  thresholds (Car 0.40 / Pedestrian 0.35 / Cyclist 0.40).
- **Part B — feed the stack.** The Part A detector runs
  over KITTI tracking (odometry) sequence 00, frames
  000000–000199 — the composed run's 200 frames — and its
  detections at ≥ 0.30 become the record the composed
  run's arms consume **unchanged**: the threshold stage
  at the sweep picks, Arm A (plain greedy matcher), Arm B
  (ego-motion-compensated matcher, ground-truth poses —
  an oracle, named as in every build of this family),
  and Arm B + the persistence filter at K = 3, accounted
  exactly as the persistence build accounted it. The
  summary grades the result **side-by-side against the
  composed run's PointPillars record** (record totals
  1,941 / 124 / 99 at 0.30; stream at picks 1,725 / 70 /
  47; Arm A 262 tracks; Arm B 181 tracks, Car `lost` 87,
  median Car length 5; K = 3 persistent shares Car
  0.9946 / Pedestrian 0.4444 / Cyclist 0.000).

**The fence, on the build itself:** sequence 00 ships
without labels, so **accuracy is NOT computed on
sequence 00** — no precision or recall is claimed for
Part B's stream, exactly as the composed run fenced
itself. Part B is a structural comparison (record size,
track counts, chain lengths, filter surgery) between two
detectors feeding identical downstream machinery.

## What carries over, and the one change scale forces

- **Prep** (pillarization, encoding, checker): notebook
  1's code, verbatim. The split is the one deliberate
  difference: the 300-frame prep used a seeded random
  permutation; at full scale the split is **contiguous
  blocks**, because a frozen test set that shares
  near-duplicate frames with training would not be a
  test set. Stated here, not buried.
- **Model, loss, decoder, augmentation, training loop,
  grading machinery:** the fulltrain notebook's cells,
  verbatim, including the balanced focal normalization
  and its comment saying why.
- **Part B arms:** the composed notebook's tracker,
  world-tracker, threshold-stage, runner, statistics and
  surgery cells, verbatim (they arrived there from the
  tracking-fix and persistence builds; the chain of
  custody is unchanged).
- **CR-S1 — the feature store streams from disk (the
  scale change).** The fulltrain feature build held
  every frame's features in a RAM dict: at 300 frames
  that is ~0.5 GB; at ~7,481 frames it is ~13 GB of
  float32 — more than the 3050 machine's RAM once the
  artifact's own arrays are counted. So the feature
  *computation* is verbatim, but each frame's features
  are written to a per-frame file under
  `features/` as they are built, and the training and
  grading cells load one frame at a time. The artifact's
  big point arrays are released after the feature build.
  This is a storage change, not a machinery change; it
  is recorded here because at this scale it is the
  difference between running and not running.
- **Data acquisition is local-first.** The census looks
  for the label zip (the user-supplied copy is accepted
  by its pinned SHA-256), velodyne `.bin` files and
  calib files already on disk under the work root
  (including the prep build's neighbouring folders, on
  the local edition) before fetching anything; what is
  missing is pulled per-frame by range request from the
  same pinned S3 mirror the sibling builds used. The
  census **reports exactly how many frames have label +
  velodyne + calib**; the split is carved from those
  frames only.

## Predictions — written before the desk smoke run

Stated for the delivered configuration (all available
frames, block split ~60/20/20, 40 epochs, cosine
3e-3 → 3e-4, y-flip p = 0.5, NMS decoder, seed 7),
graded at the 0.30 reference, headline all-labels,
unless a prediction says otherwise. The 300-frame
fulltrain run of record is the comparison anchor: it
decoded **9,812 boxes** on its 60 val frames against
**233 labels** (42.1 decoded per label) and graded Car
IoU 0.5 P **0.0156** / R **0.492**, Pedestrian R 0.0357,
Cyclist R 0.0625, Car IoU 0.7 R 0.169.

- **S1 — the census.** Of the 7,481 labelled frames,
  **≥ 7,400 (≥ 98.9%)** have label + velodyne + calib
  all present — the KITTI object release is complete,
  and any losses are single-digit archive gaps. The
  block split lands at train ≥ 4,400 / val ≥ 700 /
  test ≥ 700 frames, and encoded in-range objects
  total **25,000–45,000** (the 300-frame slice encoded
  1,289; the full set is ~25× the frames at similar
  density).
- **S2 — the flood shrinks.** The decoded-per-label
  ratio on val at 0.30 (decoded boxes ÷ val labels)
  falls to **≤ 21** — at most half the 300-frame run's
  42.1. Mechanism: ~20× more training frames means
  ~20× more empty road teaching the balanced loss's
  negative term what background is; the NMS is
  unchanged, so any shrink is the heatmap's, not the
  suppressor's.
- **S3 — Car moves up.** On val at IoU 0.5: recall in
  **0.49–0.75** (at or above the 300-frame 0.492) and
  precision **≥ 0.047** — at least 3× the 300-frame
  0.0156, band up to 0.30. More positives and more
  negatives both push the same way for the class with
  data.
- **S4 — Pedestrian narrows, does not close.** Recall
  at IoU 0.5 on val lands in **0.05–0.35** (300-frame:
  0.0357 — the full set carries roughly 30× the
  Pedestrian labels of the slice's 141), and precision
  stays **≤ 0.10**: the wound the stack has carried
  since the smoke train gets smaller; the class stays
  the weakest.
- **S5 — the strict bar still bites.** Car recall at
  IoU 0.7 on val stays **≤ 0.40** (300-frame: 0.169).
  Data improves placement; the 122k-parameter
  architecture's ceiling does not move.
- **S6 — the ordering survives.** Recall at IoU 0.5 on
  val orders **Car > Cyclist > Pedestrian** — the
  smoke run's and the fulltrain run's ordering (their
  F8), set by what the features see, not by counts.
- **S7 — the frozen split is honest.** Test-split Car
  P and R at IoU 0.5 land within **±0.10** of the val
  figures. Contiguous blocks drift (different streets,
  different density), so the band is wide — but a test
  number far from val would mean the split leaked or
  the blocks differ categorically, and either is a
  finding.
- **S8 — Part B's record is smaller.** Our detector's
  sequence-00 record at ≥ 0.30 totals **500–2,100**
  detections against PointPillars' 2,164, with Car
  below 1,941: a 122k-parameter detector trained on
  this data sees less of the scene than the borrowed
  model. (If it lands above the band, that is the
  flood talking, not vision — the record counts
  detections, not truths, and this prediction is
  graded with that reading attached.)
- **S9 — Part B's tracks follow the record.** Arm B
  total tracks land **below** the PointPillars
  record's 181 (band **40–175**) and Arm A's below
  its 262; Arm B's median Car track length stays
  **≥ 3** — ego-compensation fattens the chains of
  whatever cars are seen, as it did on both prior
  records.

## Desk smoke run — results (Nov 27, 2026)

**Configuration.** The Colab edition was copied to a desk smoke vehicle
with exactly two plumbing changes (BASE pointed at a scratch folder,
`SEARCH_ROOTS` emptied) — the delivered notebooks were not touched.
Environment: `FS_SMOKE=1` (census limited to the first 40 labelled
frames; sequence frames = 12), `FT_EPOCH_CAP=2`, labels zip supplied by
the pinned path. VM CPU (torch 2.7.1+cpu), kernel from the desk venv.

**Outcome: every seam executed end-to-end, zero error cells** (20 code
cells), and `lidar_detector_fullscale_summary.json` was written with
`smoke_mode: true`.

- Census: 40 candidates → **40/40 frames with all three modalities**
  (labels + velodyne + calib). Split: **24 train / 8 val / 8 test**.
- Prep: **126 objects encoded** (Car 107 / Pedestrian 13 / Cyclist 6);
  checker passed (the transplanted prep checker, IoU bar 0.9999).
  Points stored 1,993,151.
- Train: 2 epochs on 24 frames, loss total **0.987 → 0.606**; model
  122,187 params (same as fulltrain ✓). The resume seam also fired:
  on re-runs the training cell detected the per-epoch checkpoint and
  skipped straight to grading.
- Grade: val AND test both graded at IoU 0.5/0.7. Smoke-scale numbers
  (2 epochs, 24 train frames — no quality meaning): val Car IoU 0.5
  P 0.0033 / R 0.133; test Car IoU 0.5 P 0.0053 / R 0.103;
  decoded-per-label on val 87.1 (the flood, at smoke scale).
- Part B: record over 12 seq-00 frames = 2,397 detections at ≥ 0.30
  (Car 1,137 / Ped 782 / Cyc 478); threshold stream at the picks
  1,137 / 782 / 207; **Arm A 528 tracks, Arm B 537 tracks**, Arm B
  median Car length 4; K=3 persistent shares computed (Car 0.893 /
  Ped 0.700 / Cyc 0.832 at smoke scale); the side-by-side block vs
  the PointPillars composed record is present with both columns.
- Identities: checkpoint sha256 `6413c63021cdfd2e…`, checkpoint member
  digest `734e116118ab433c…`, artifact member digest
  `9d0e9f6f56fc6516…`; outputs zip written.
- Prediction grades in the smoke summary read mostly False — **that
  is expected and is not a prediction result**: S1–S9 are written
  against the full run (7,481-frame census, 40 epochs) and are graded
  on the user's runs. (S5 and S7 already read True at smoke scale.)

**Timing observations (desk VM, CPU).** Census fetch of calib files
from the S3 mirror crawled at ~13 s/file (network latency, not
compute). Part B detect stage: 3,323.68 ms/frame on this CPU (vs
1,226 ms/frame for PointPillars in the composed desk run — the
from-scratch model is slower per frame here; the GPU editions are
the real measurement). Val+test decode+grade took ~98 s for 16
frames under the smoke flood; the fulltrain run on the 3050 graded
233 labels in 113.8 s, so this is a CPU-desk cost, not a build cost.

## Change records

- **Builder-side print defect (fixed before delivery).** The first
  smoke execution died at the prep loop's final print with
  `NameError: TIMING` — the transplanted f-strings referenced
  single-quoted dict keys (`TIMING['prep_loop_s']`) that the
  builder's double-quote-only replacements missed. Fixed in the
  builder for the prep loop, checker, feature-build, and training
  cells; the builder now asserts no bare `TIMING[` reference and no
  stray `START_FRAME` survives in any adapted cell. The artifact and
  manifest had already been written before the failing print, so the
  defect was cosmetic-but-fatal; the delivered notebooks never
  carried it.
- **CR-S2 — chunked range-fetch fallback (Part B acquisition).**
  Opening the 85 GB odometry archive makes `RemoteZip` read its
  ~5.3 MB central directory in a single response; this desk's
  network path truncates responses at ~3.4 MB, deterministically
  (three consecutive smoke runs broke at the same byte count,
  3,414,468 read of 5,289,276). Retrying the open (5 attempts) and
  retrying per-frame reads (4 attempts, session reopen) did not get
  past it. Fix: the Part B acquisition cell keeps the RemoteZip
  route as primary (it worked for the composed build and is the
  right route on an unrestricted network) and falls back to a
  chunked fetch — archive tail and each needed member pulled in
  256 KB range chunks, each chunk retried, written into a sparse
  local copy of the archive; `zipfile` then reads the members
  locally, CRC-checked as usual. The fallback fetched all 12 smoke
  frames cleanly. On the user's machines the primary route is
  expected to serve; the fallback costs nothing when unused.
- **CR-S3 — poses/calib zip validation.** The desk runtime restarted
  mid-download during one smoke attempt, leaving a truncated
  `data_odometry_calib.zip` cached; the next run accepted it on
  existence alone and died with `BadZipFile`. Fix: a cached zip is
  trusted only if it opens and lists; an invalid cache is deleted
  and re-downloaded (up to 3 attempts). Verified by leaving the
  corrupt file in place for the final smoke run — the cell detected,
  replaced, and extracted it.

## Known limits

- The full run is **unrun**: census at full 7,481-frame scale, the
  40-epoch train, and the 200-frame Part B have not executed anywhere
  yet. First-pass acquisition on the local edition range-fetches
  ~29 GB of velodyne from the S3 mirror — hours on a slow
  connection, and the local wrapper asks for ~50 GB free disk.
- Part B inference reuses prep's `pillarize`; its per-frame pillar
  cap draw uses a fresh `default_rng(7)` per frame (prep's own
  convention), while the inline feature computation seeds the cap
  draw per pillar index. Stated here so a future diff is not a
  surprise.
- The new artifact's member digest is minted at prep time and
  stored in `lidar_detector_fullscale_manifest.json`; the load gate
  checks the artifact against that manifest. There is no historical
  digest to pin — the artifact is new.
- Accuracy on sequence 00 stays **not computed** (no labels) — the
  fence is on the build, as in the composed and Kalman runs.

## Run instructions (summary)

- **Local (3050):** open `lidar-detector-fullscale-local.ipynb` in
  Jupyter from `C:\content` (prep-env kernel), run the one-time
  setup cell if torch/remotezip are missing, then Run All. The
  training cell resumes from its per-epoch checkpoint if
  interrupted. Outputs land in `C:\content\lidar_detector_fullscale\`
  — attach `lidar_detector_fullscale_summary.json` in chat for the
  desk diff.
- **Colab:** upload the notebook without opening it, set a T4 GPU
  runtime, Run All ("Run anyway" if prompted). Drive mount is
  optional. Download `lidar_detector_fullscale_summary.json` from
  `/content/lidar_detector_fullscale/` promptly — Colab reclaims
  idle runtimes and un-downloaded outputs are lost.

## Grade

**(b) — pieces checked, seam proven on smoke, full run unrun.**
Every stage of both parts executed end-to-end on the desk smoke
slice (census → prep → checker → features → 2-epoch train →
val+test grade → Part B acquire/poses/infer/arms/persistence →
summary + zip), and the 25 core cells are byte-identical across the
two editions. The grade rises to (a) per side when the user's 3050
and Colab runs land and their summaries diff against each other.

## Rung 4 run of record — grading (Nov 28, 2026)

The local (3050) run completed Nov 28, 2026 and is the
run of record: device `cuda`, torch 2.7.1+cu126, 40 of
40 epochs (loss total 0.3735 → 0.1440, epoch means),
artifact member digest `062120661adeff5a16ecf4843e9299
b962280c27286ac1ebe93d57db04e7fad7`, final checkpoint
file SHA-256 `c37fa8eb54f2b3ada49d3e1880ffad39c0e36906
d195a3b363a5b363a5c6f4ea8e32f9`, member digest
`862e2ab8dd4463725a6c4051ac0fe0b47c556c4e9548dd1aae1d
a9d6c400d24d`. (The run's path here was not clean: the
first attempt's prep died at 6,000 of 7,481 frames —
prep saves only at the end, so the restart cost prep
only — and the checker then passed digit-perfect and
the artifact gate passed on the re-run.) The Colab
twin was re-running from a fresh runtime after a
reclaim; its summary had not landed at grading time,
so the twin diff remains open and this grading is the
local side's, grade (a) for the local run.

Headline actuals: census 7,481 of 7,481 frames with
label + velodyne + calib; split 4,489 train / 1,496
val / 1,496 test; encoded in-range objects 34,324.
Val at the 0.30 reference: decoded 166,551 boxes
against 7,086 labels = **23.50 decoded per label**;
Car IoU 0.5 P **0.0334** / R **0.6527**; Pedestrian
R **0.0516**; Cyclist R **0.0997**; Car IoU 0.7
R 0.2368. Test: decoded 162,226 (24.02 per label);
Car IoU 0.5 P 0.0334 / R 0.6609. At the stack picks,
val Car P 0.0443 / R 0.6524. Part B: record 15,773
(Car 9,711 / Pedestrian 3,562 / Cyclist 2,500);
stream at the picks 7,912 / 3,180 / 1,796; Arm A
3,478 tracks; Arm B 2,895 tracks, median Car length
2.0, Car `lost` 1,659; K = 3 persistent shares Car
0.8414 / Pedestrian 0.8635 / Cyclist 0.8575.
Timings: prep 717 s, feature build 1,409 s, Part A
decode 3,890 s, decode + grade 4,375 s, Part B
detect 1,214.58 ms/frame.

| Prediction | Actual | Grade |
| --- | --- | --- |
| S1 — census ≥ 7,400; split ≥ 4,400 / 700 / 700; encoded 25,000–45,000 | 7,481 of 7,481; 4,489 / 1,496 / 1,496; 34,324 | **HELD** |
| S2 — decoded-per-label on val ≤ 21 | 23.50 | **MISSED** |
| S3 — Car R in 0.49–0.75 and P ≥ 0.047 | R 0.6527 (in band); P 0.0334 (below the bar) | **MISSED** (precision leg) |
| S4 — Pedestrian R in 0.05–0.35, P ≤ 0.10 | R 0.0516 (just inside the floor); P 0.00158 | **HELD** |
| S5 — Car R at IoU 0.7 ≤ 0.40 | 0.2368 | **HELD** |
| S6 — ordering Car > Cyclist > Pedestrian | 0.6527 > 0.0997 > 0.0516 | **HELD** |
| S7 — test Car P and R within ±0.10 of val | ΔP 0.00004; ΔR 0.0082 | **HELD** |
| S8 — Part B record 500–2,100, Car < 1,941 | 15,773; Car 9,711 | **MISSED** |
| S9 — Arm B tracks 40–175 and < 181; Arm A < 262; median Car ≥ 3 | Arm B 2,895; Arm A 3,478; median 2.0 | **MISSED** |

**Five held, four missed — and the four misses are
one finding.** S3's recall leg held and its precision
leg missed; S2, S8 and S9 missed outright. All four
are the decoder flood: the heatmap learned the scene
(recall at the top of the score order is real — the
sweep still recalls 0.59 at a 0.95 threshold) but the
CR1 decoder's per-class top-150 candidate budget lets
~111 boxes a frame out at the reference, and
precision, the Part B record size, and the track
counts drown in them. Per the standing ruling made
when the follow-on was queued — if S2 left the flood
standing, the peak-decode build fires — the next
rung is `lidar-peak-decode`: the same checkpoint and
artifact by digest, only the decode stage changed
(3×3 peak picking with a per-frame cap of 50, NMS
unchanged), graded against this record.

---

## PATCH RECORD — pod v2: parallel acquisition (Dec 1, 2026)

**Root cause.** Pod v1's section-1 acquisition fetched the
missing velodyne/calib frames **serially** — one per-frame
HTTPS range request at a time through a single RemoteZip
session against the eu-central-1 mirror. Measured on the
pod (Dec 1): `velodyne: fetched 500/7481 missing frames`
with ~4,800 s gone in the cell ≈ **9.6 s/frame** — the
per-request latency, paid 7,481 times in a row, was the
runtime; at that rate the fetch alone projected to 15+
hours. A fired gate is a finding: the pipe, not the data,
was the defect.

**The change (acquisition only).**
`lidar-detector-fullscale-pod-v2.ipynb` — the section-1
fetch is now a parallel, resumable fetch: 16 concurrent
workers (ThreadPoolExecutor), each holding its **own**
RemoteZip session (sessions are not thread-safe), v1's
retry behaviour kept (4 attempts/frame, session reopen,
growing pause). Same mirror and member names, same
on-disk layout, same skip-if-present ("missing frames")
semantics, same per-frame integrity (CRC-checked read +
size assert against the central directory), same progress
print every 500 completed, labels PIN check untouched.
The ~500+ frames v1 already fetched sit in the work root
on the volume and are skipped — the v2 run resumes, it
does not restart. A change-record cell at the top of the
notebook (index 1, below the assistance line) documents
all of this, including the identity guarantee: the
artifact member digest (recorded `062120661adeff…fad7`
from the serial-fetch runs) is printed by section 1 and
asserted by Part A's gate — different bytes in would
mean a different digest and a stopped run.

**Diff verification (programmatic).** v1 30 cells → v2 31
cells. Cell 0 byte-identical (assistance line verified
byte-identical); only v1 cell 6 (the acquisition cell)
differs; the inserted change record is the only addition;
every other cell's source is byte-identical to v1.

**Desk test of the new fetch (grade (a) for the fetch
function).** Standalone run of the patched machinery
against the real S3 mirror, 24 velodyne frames
(000000–000023), 45,867,552 bytes both ways: **serial
61.3 s (2.56 s/frame from this desk) vs parallel 15.0 s
(0.63 s/frame effective) — 4.1× — and all 24 files
byte-identical by SHA-256** between the serial and
parallel routes. Desk latency is lower than the pod's
measured 9.6 s/frame, so the pod gain is expected to be
at least this ratio (the latency being hidden is ~4×
larger there) — stated as an expectation, not a
measurement. Fresh-environment seam: v2 parses and
validates as nbformat, and every code cell compiles
(py_compile, all 20). Run-instruction audit: work root
`/workspace/lidar_detector_fullscale` and output
`lidar_detector_fullscale_summary.json` unchanged; no new
dependency (stdlib threading + the remotezip pin cell 3
already installs).

**Grade: (b)** — patch logic and fetch function grade
(a) (ran end-to-end here, bytes proven); the artifact
ships (b) because the pod seam (resume over v1's cached
frames + the digest printing `062120661adeff…fad7` on the
real run) closes only on his re-run.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

## FIELD RESULT — Dec 1, 15:52 EST (his photo of the pod run)
V2 acquisition on the pod: labels PIN OK; **resume verified — 6,722 missing of 7,481, so 759 frames from v1's serial run were on disk and skipped**. All 6,722 fetched in ~5 minutes (cell complete by the 15:52 photo; Run All ~15:47). Serial comparison from the same morning: ~759 frames in 80+ minutes (~6 s/frame; counter frozen at the 500 print for 698 s). **Field speedup ≳ 100×.** The patch's desk expectation (≥4.1×) was far too conservative — the pod's per-request latency was the serial pipe's whole cost, and 16 workers hid nearly all of it. Remaining seam for grade (a): the artifact digest printing 062120661adeff…fad7 at the section-1 gate on this run.
