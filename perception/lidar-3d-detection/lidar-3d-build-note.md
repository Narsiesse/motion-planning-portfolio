# Build note — LiDAR 3D object detection notebook

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 21, 2026. Deliverables, in this folder (new files
only; nothing existing was modified):

- `lidar-3d-detection.ipynb` — 19 cells: 9 markdown, 10 code
- `lidar-3d-build-note.md` — this file
- `lidar-3d-explainer.md` — plain-words study material with
  explain-back questions (questions only, no answers)

Row 2 of the programme map, and the heaviest of the five
builds. It was built as far as honestly possible and no
further: everything except the detector itself is proven;
the detector seam is stated plainly below, not varnished.

## Revision — Nov 22, 2026: rebuilt the ONNX way (supersedes the seam and grade below)

The user approved a design change: retire the
MMDetection3D/MMCV seam instead of fighting it. The notebook
was rebuilt in place (same filename; now **21 cells: 10
markdown, 11 code**). Everything that was good survived
verbatim — frame download + SHA-256 gates, point-cloud
load/statistics, raw BEV plot, the synthetic renderer check
with exact asserts, the detection plots, the summary JSON +
outputs zip, and the no-accuracy-claim stance. Only the
detector middle was replaced.

**What replaced it**

- **Model:** PointPillars exported to ONNX, published by
  NVIDIA's **CUDA-PointPillars** project — an
  OpenPCDet-trained KITTI checkpoint (publisher's validation
  table: Car 77.00 / Pedestrian 52.50 / Cyclist 62.26, 3D AP
  R11 moderate — their numbers, quoted as provenance only).
  File: `model/pointpillar.onnx` via Git LFS —
  **19,342,067 bytes, SHA-256
  `b48eada794191301b1255a327542b772152fd9a9364b2c7c184e11e58bcbf517`**,
  which is the publisher's own LFS object id, verified
  byte-for-byte at the desk. Pinned in the notebook as a
  hard gate beside the frame pin (275,808 bytes, SHA-256
  `3b9de6cc9…02d1`, unchanged).
- **Runtime:** ONNX Runtime (single clean pip wheel) +
  `onnx`. No GPU gate any more — one frame of CPU inference
  takes ~3 s (measured at the desk Nov 22, 2026: 2.8–3.8 s
  over three timed re-runs, median 3.1 s; timing log
  retained in `hidden_files/lidar-onnx-scratch/
  timing-rerun-2026-11-22.log`).
- **Pre/post-processing in plain NumPy**, written against
  the model's published spec (its repo's config + reference
  code): pillarization (0.16 m grid over [0, −39.68, −3,
  69.12, 39.68, 1], ≤32 points/pillar, 10 features per
  point), ResidualCoder anchor decode with direction-bin
  yaw correction, and greedy class-agnostic NMS on rotated
  BEV IoU at the publisher's 0.01 threshold. Reporting
  threshold stays 0.30, with counts printed at every stage.
- **Two graph defects in the published file, repaired
  mechanically in the notebook, weights untouched:**
  (1) a `ReduceMax` node stores `keepdims` as a list —
  modern runtimes refuse to load the graph; rewritten as a
  scalar int. (2) the pillar scatter is a TensorRT-only
  custom op (`PPScatterPlugin`) no standard runtime knows;
  replaced with standard ops (Slice/Cast/Range/Less/Where →
  Concat indices → ScatterND onto a canvas with one spill
  row for padding, cropped away → Transpose), downstream
  graph untouched. The repair cell hashes all **60 original
  weight tensors before and after and asserts
  byte-identity** — the model that runs is the pinned
  model, not a quietly altered one.

**Desk-run evidence (Nov 22, 2026)**

- Repair: 1 attribute fixed, 21 nodes added, 60/60 weights
  verified unchanged; ONNX Runtime session loads with
  exactly the documented shapes — inputs `voxels`
  (10000, 32, 10), `voxel_idxs` (10000, 4), `voxel_num`
  (1,); outputs (1, 248, 216, 18) / (1, 248, 216, 42) /
  (1, 248, 216, 12).
- Same real frame: 17,238 points → **3,947 occupied
  pillars** → CPU inference 2.8–3.8 s (three timed
  re-runs, Nov 22, 2026, median 3.1 s — retained log:
  `timing-rerun-2026-11-22.log` in
  `hidden_files/lidar-onnx-scratch/`; the original 2.1 s
  figure had no retained evidence) → **262 candidates** at
  the publisher's 0.10 decode threshold → **24 after NMS**
  → **11 reported at ≥ 0.30: 10 Car, 1 Pedestrian,
  0 Cyclist**. Car sizes 2.3–4.2 × 1.4–1.7 × 1.4–1.7 m;
  the pedestrian 0.7 × 0.5 × 1.8 m. BEV overlay eyeballed
  against the raw cloud: every box sits on a real point
  cluster; no box floats on empty ground.
- Two bugs were caught by the desk proof and fixed before
  this note was written, both recorded here rather than
  hidden: the polygon clipper's orientation test flipped a
  sign, so rotated-IoU returned 0 for identical boxes and
  NMS kept near-duplicates (unit-checked after the fix:
  identical boxes IoU 1.0, partial overlap 0.53, disjoint
  0.0); and the notebook's `bev_iou` initially passed
  9-field candidate rows to the 7-field renderer function —
  caught by executing the notebook's own cells, fixed by
  slicing the box fields.
- **The notebook's own cells were then executed end-to-end
  at the desk** (nbconvert, fresh `/content/lidar_3d`,
  downloads re-fetched and re-hashed): all 11 code cells
  ran, zero errors, and the summary JSON reproduced the
  pipeline numbers exactly (262 / 24 / 11; 10 / 1 / 0).
  The delivered `.ipynb` carries no stored outputs, as
  before.

**New grade: (a) — ran it here, output in hand.** The
notebook's own pipeline ran end-to-end at the desk on the
real frame and produced real detections, visually checked
against the cloud. The one thing that remains untested is
the Colab environment itself — the first Run-all there is
still owed, and until it happens the notebook's own title
cell says exactly that. The original sections below are
kept as the record of the first build; where they conflict
with this revision (the seam, the grade, the "detector has
never run" gap), this revision governs.

## The published model's defects and the repair — full record (Nov 22, 2026)

The revision section above summarises this. This section is
the full record, kept in three separate parts: defects in
the file as the vendor shipped it, the repair process as it
actually happened, and — under its own heading — the bugs
that were ours, not the vendor's. The categories are not
interchangeable and are not merged anywhere in this note.

### A. Defects in the published model file (vendor defects)

The file is `model/pointpillar.onnx` from NVIDIA-AI-IOT/
CUDA-PointPillars (19,342,067 bytes; SHA-256
`b48eada794191301b1255a327542b772152fd9a9364b2c7c184e11e58bcbf517`,
the publisher's own Git LFS object id, verified
byte-for-byte before any repair). As shipped, the graph
cannot be loaded and run by a standard ONNX runtime, for
two reasons:

1. **`ReduceMax` stores `keepdims` in the wrong form.** The
   node's `keepdims` attribute is stored as a list (ONNX
   attribute type INTS, value [0]). The current ONNX
   specification defines `keepdims` for `ReduceMax` as a
   single integer (type INT). Modern ONNX Runtime enforces
   the specification and refuses to load the graph.
   **Repair:** the attribute is rewritten in place as a
   scalar int holding the same value. **Logic:** this is a
   change of encoding, not of meaning — same attribute,
   same value, spec-compliant form. The reduction the node
   computes is identical before and after.
2. **The pillar scatter is a TensorRT-only plugin node.**
   The graph performs the scatter step — placing each
   pillar's feature vector into its cell of the bird's-eye
   grid — with a single custom node of op type
   `PPScatterPlugin`. That op exists only inside NVIDIA's
   TensorRT; no standard runtime implements it, so the
   graph cannot execute outside TensorRT regardless of the
   first defect. **Repair:** the plugin node is replaced,
   at its exact position in the graph, with 21 standard
   ONNX ops (Slice ×3, Cast, Squeeze, Range, Less, Where →
   Concat → ScatterND → Slice → Transpose), and every node
   downstream of it is left untouched. **Logic:** the
   plugin's entire job is a scatter — write each pillar's
   features to the (row, column) its coordinates name —
   and a scatter is exactly what the standard `ScatterND`
   op expresses. The replacement extracts each pillar's
   batch/row/column indices, builds the index triples, and
   scatters the features onto a zero canvas one row taller
   than the grid. Pillar slots at or beyond the real pillar
   count are padding; the `Less`/`Where` step re-aims their
   row index at the one extra spill row, and a final
   `Slice` crops that row away — so a padding write lands
   where it can never touch a real cell, and the result is
   the exact grid, not an approximation of it.

**Proof the repair touched nothing else:** the repair
routine hashes every original weight tensor (SHA-256 over
each tensor's bytes) before it changes anything, hashes
them again afterwards, and asserts the two sets are
byte-identical — all **60** original tensors. If any
weight had changed, the notebook would refuse to run
rather than run a quietly altered model. The repairs are
structural only: one attribute re-encoded, one node
replaced by standard ops. No weight, and no other node,
was modified.

### B. The repair process, as it happened

1. **Reproduce the failure.** The published file,
   downloaded and hash-verified against the publisher's
   LFS id, was handed to ONNX Runtime as shipped. It would
   not load and run as a standard graph.
2. **Extract and inspect the graph.** The graph was loaded
   with the `onnx` library (which parses without
   enforcing runtime rules) and its nodes and attributes
   read directly, to find exactly where the graph departed
   from the portable standard.
3. **Identify the non-portable nodes.** Two, and only two:
   the `ReduceMax` `keepdims` encoding (A.1) and the
   single `PPScatterPlugin` node (A.2). Everything else in
   the graph was standard.
4. **Apply the minimal structural repair** described in A:
   re-encode the one attribute; substitute the 21-op
   standard scatter for the one plugin node. Nothing else
   was edited.
5. **Verify the weights.** All 60 original weight tensors
   hashed before and after: byte-identical (asserted in
   the notebook's repair cell, not just observed once).
6. **Run inference on the real frame.** The repaired graph
   ran under ONNX Runtime (CPU) on the same pinned,
   hash-verified KITTI frame used throughout this build:
   17,238 points → 3,947 occupied pillars → 2.8–3.8 s
   inference (three timed re-runs, median 3.1 s) →
   262 candidates at the publisher's 0.10
   decode threshold → 24 after NMS.
7. **Sanity-check the output against the scene.** 11
   detections stand at the 0.30 reporting threshold —
   10 Car, 1 Pedestrian, 0 Cyclist — the highest-scoring
   a Car at 0.97. Plotted over the raw point cloud, every
   reported box sits on a real point cluster; no box
   floats on empty ground. Sizes are physical (cars
   2.3–4.2 × 1.4–1.7 × 1.4–1.7 m; the pedestrian
   0.7 × 0.5 × 1.8 m). No accuracy metric is claimed: the
   frame ships without labels, so there is nothing to
   score against — the check is plausibility against the
   cloud, stated as such.

   *Corrections, Nov 22, 2026, on Narsiesse's ruling: two
   figures in this section as first written were wrong and
   are corrected in the text above. Step 6's inference
   time read 2.1 s — a figure with no retained evidence
   behind it; three timed re-runs measured 2.8–3.8 s,
   median 3.1 s (log retained in
   `hidden_files/lidar-onnx-scratch/`). Step 7's car
   lengths read 3.1–4.2 m; the retained detections
   include a 2.3 m car, so the range is 2.3–4.2 m. The
   section was corrected rather than left frozen in
   contradiction with the evidence.*

### C. Our own bugs — ours, not the vendor's

Two defects found during this rebuild were in code written
for this build, not in the published model. They are
recorded here, separately, so the vendor's account is not
inflated and ours is not hidden:

1. **Flipped sign in the rotated-IoU polygon clipper.**
   The orientation test in the Sutherland–Hodgman clipper
   used for rotated bird's-eye IoU had a sign error, so
   the IoU of two identical boxes computed as 0. With IoU
   broken, non-maximum suppression saw no overlaps and
   kept near-duplicate boxes. After the fix the function
   was unit-checked: identical boxes IoU 1.0, partial
   overlap 0.53, disjoint boxes 0.0.
2. **Row-width mismatch between `bev_iou` and the
   renderer.** Candidate rows carry 9 fields; the
   renderer's box function takes 7. `bev_iou` initially
   passed the full 9-field rows through. Fixed by slicing
   the box fields before the call.

Both were caught the same way: by executing the notebook's
own cells end-to-end at the desk, not by reading them. Both
are fixed in the delivered notebook.

## What it is

A Run-all Colab notebook that runs a **pretrained
PointPillars** 3D object detector (MMDetection3D 1.4.0,
OpenMMLab's 3-class KITTI checkpoint: Car, Pedestrian,
Cyclist) on **one real KITTI LiDAR frame**, extracts the
reported 3D boxes, tabulates them to CSV, and plots them
over the point cloud in bird's-eye view and in a tilted 3D
view. Nothing is trained; nothing is faked. The final cell
writes a summary JSON mirroring the printed numbers and zips
all outputs (`lidar_3d_outputs.zip`: summary, detections
CSV, four plots).

Style follows the transfer-learning rep notebook beside
this build's folder: loud early GPU gate (an assert stops
Run-all on a CPU runtime), numbered sections, plain-language
markdown in learner order before each code cell, pinned
downloads asserted on size + SHA-256, and a final
summary-and-zip cell.

Structure around the seam, by design:

1. GPU gate.
2. Detector-stack install — pinned versions, MMCV wheel
   index built from the runtime's actual CUDA/PyTorch
   versions, and any failure re-raised as a plain-language
   `RuntimeError` naming the cause and the options.
3. Pinned downloads (frame, checkpoint) + shallow clone of
   the MMDetection3D repo at tag v1.4.0 for the model
   config (the pip package does not ship configs).
4. Point-cloud load + statistics (pure NumPy).
5. Bird's-eye plot of the raw cloud.
6. **Renderer check**: synthetic cloud + one hand-placed
   box, proving the box-corner geometry with exact asserts
   before the detector is trusted with a box. Labelled in
   the notebook, in the plot title, and here: NOT a
   detection.
7. Model build (`init_model`) and inference
   (`inference_detector`), each wrapped so a failure stops
   the run loudly at the seam.
8. Detection plots (BEV + 3D wireframes) using the proven
   drawing function; score threshold 0.30 for reporting,
   with the raw count printed so the choice is visible.
9. A "read it like an engineer" section: boxes must sit on
   real clusters; **no accuracy metric is computed or
   claimed** — the demo frame ships without ground-truth
   labels, so precision/recall/mAP are impossible here and
   none is invented.

## Data and weights — provenance, licences

- **Frame:** `demo/data/kitti/000008.bin` from the
  MMDetection3D repository, pinned at tag **v1.4.0** (a
  fixed tag, not the moving main branch; the file was
  confirmed byte-identical between the two at build time).
  URL:
  `https://raw.githubusercontent.com/open-mmlab/mmdetection3d/v1.4.0/demo/data/kitti/000008.bin`
  — **275,808 bytes, SHA-256
  `3b9de6cc966534900f6a1bdc93b21772e47a334eb2ef18082021956520d902d1`**,
  both asserted inside the notebook before use.
  Contents, measured at the desk: 17,238 points × (x, y, z,
  intensity), all finite; x 2.89…76.83 m, y −26.42…10.28 m,
  z −3.61…2.87 m, intensity 0.00…0.99. The BEV plot of the
  raw cloud was eyeballed at the desk: scan rings on the
  ground and object clusters ahead — a genuine road scene,
  consistent with a KITTI Velodyne HDL-64E frame covering
  the forward field of view.
- **Weights:** OpenMMLab model-zoo checkpoint
  `hv_pointpillars_secfpn_6x8_160e_kitti-3d-3class_20220301_150306-37dc2420.pth`
  from `download.openmmlab.com` — **19,419,845 bytes,
  SHA-256
  `37dc242098f0d3dd7d870e0fe7cd4514f76fd85a04fb1377681279f963b3cbe5`**,
  asserted inside the notebook. The SHA-256's first eight
  hex digits match the hash in the publisher's own filename
  (`37dc2420`), an independent consistency check. The
  checkpoint was downloaded and hash-verified at the desk
  but deliberately **not loaded** there: a torch checkpoint
  is a pickle and can carry code, so it is only ever opened
  by the library inside the Colab run it was pinned for.
- **Config:** `pointpillars_hv_secfpn_8xb6-160e_kitti-3d-3class.py`
  from the same v1.4.0 tag; its existence and contents were
  read at the desk (it is the 3-class config, point cloud
  range [0, −39.68, −3, 69.12, 39.68, 1]).
- **Licences:** MMDetection3D code is Apache-2.0. KITTI
  data is CC BY-NC-SA 3.0 — non-commercial learning use,
  which is what this is; the notebook states exactly that.
  The checkpoint is distributed through OpenMMLab's model
  zoo, and KITTI's terms travel with anything trained on
  KITTI. Personal learning use throughout.

## Design decisions

- **MMDetection3D over OpenPCDet:** both are maintained,
  but MMDetection3D publishes its checkpoints on a plain
  HTTPS model-zoo address (verifiable, hashable, no
  account, no Drive link) and ships a demo KITTI frame in
  its own repo. OpenPCDet's weights are distributed less
  directly, which would have weakened the pinning story
  that this portfolio's verification method depends on.
- **3-class checkpoint over the car-only one:** the
  explainer's core idea is cars, pedestrians *and*
  cyclists; the 3-class variant is the one that matches
  the claim. Both were downloaded and hashed at the desk;
  the car-only file is not used.
- **One frame, honestly scoped:** the demo frame is the
  largest KITTI sample with a reliable, pinnable direct
  download. A full KITTI download is tens of gigabytes
  behind a registration form — not pinnable from this
  environment — so the build runs one real frame and says
  so, instead of pretending at a dataset.
- **The renderer check exists** because a drawing bug
  inside a detector plot is indistinguishable from a
  detector error. Proving the geometry on synthetic data
  first (with exact corner asserts) separates the two.
- **No ground truth, no metric.** The demo frame ships
  without labels. Rather than fetching labels of uncertain
  provenance to manufacture an mAP, the notebook makes no
  accuracy claim at all and explains why.

## Verification performed

- **Notebook structure:** JSON parses; 19 cells; cell ids
  unique; no stored outputs; execution counts null.
- **Compile:** all 10 code cells extracted and
  `py_compile`d clean (re-checked after the final edit).
- **Downloads:** frame and checkpoint both fetched in full
  from this environment; byte sizes and SHA-256 match the
  values pinned in the notebook; the frame was additionally
  fetched from both the v1.4.0 tag and main and confirmed
  byte-identical.
- **Desk smoke test** (script + plots kept in
  `hidden_files/lidar-scratch/`): pin asserts pass on both
  artifacts; the cloud loads to (17238, 4) with the ranges
  above; box-corner geometry passes exact asserts at 0° and
  90° yaw; BEV plot of the real cloud written and eyeballed.
- **Notebook cells executed verbatim at the desk** (in a
  harness that supplied only the paths/imports earlier
  notebook cells provide): the load/stats cell, the BEV
  cell, and the renderer-check cell all ran on the real
  frame and produced their outputs; the detections-plot
  cell (BEV + 3D wireframes) also ran, fed hand-made boxes
  in the harness only — that proves the plotting code, and
  is not, and is nowhere presented as, a detection result.
- **Detector install attempts (the seam, tested twice):**
  two bounded attempts were made in a desk venv (Python
  3.12, CPU-only, logs in `hidden_files/lidar-scratch/`):
  1. torch 2.1.0+cpu has no wheel for this Python (the CPU
     index starts at 2.2.0 for it) — attempt stopped at
     step 1.
  2. torch 2.2.2+cpu installed; MMCV 2.1.0 then had no
     prebuilt wheel for this combination either, pip fell
     back to a source build, and the build died in its
     isolated build environment (`ModuleNotFoundError:
     No module named 'pkg_resources'`). Attempt stopped
     at the MMCV step; MMDetection3D was never reached.
  Both failures are desk-environment facts (a Python 3.12
  CPU box is not the era this stack was built for). They
  prove the seam is real and exactly where the notebook
  says it is; they do **not** prove the install fails in
  Colab, and they do not prove it succeeds.

## Gaps / open seams — stated without varnish

- **The detector has never run.** Not here, not in Colab,
  not anywhere on this build's behalf. The `init_model` /
  `inference_detector` cells are written against the
  MMDetection3D 1.4.0 API and compile, but no box has ever
  come out of them. Until a Colab Run-all gets past section
  2 and through section 6, every detection this notebook
  will ever produce is hypothetical.
- **The install seam may bite in Colab too.** MMCV 2.1.0's
  prebuilt wheels cover a bounded set of Python / PyTorch /
  CUDA combinations. If the current Colab runtime is
  outside that set, section 2 fails loudly and the
  notebook's named fallback (an era-matched runtime —
  Python 3.10/3.11, PyTorch 2.1, CUDA 12.1 — with the
  matched PyTorch installed first and the runtime
  restarted) is the next move. That fallback is reasoned,
  not tested.
- **API details rest on documentation, not execution:**
  `model.dataset_meta["classes"]`, the
  `pred_instances_3d` field names, and the (x, y, z, dx,
  dy, dz, yaw) tensor order are the documented MMDetection3D
  1.x conventions, transcribed carefully — grade-(c)
  material until the first real run confirms them.
- Colab's exact torch/CUDA/Python versions at run time are
  whatever Colab ships that day; the notebook prints them
  and builds the MMCV wheel address from them rather than
  assuming.
- Runtime estimate: unestimated, deliberately. A build
  whose install seam is unproven does not get a runtime
  promise.

## Grade

**Superseded Nov 22, 2026 — see the revision section at the
top of this note. New grade: (a)**, on the desk evidence
recorded there; only the Colab environment itself remains
untested.

Original grade, kept for the record: **(b) — pieces
checked, seam untested.** The data path is
verified byte-for-byte; the loading, statistics, plotting
and box-geometry code ran at the desk on the real frame,
including as the notebook's own verbatim cells; the
detector cells compile and are written against the pinned
library's documented API. The seam — install the stack,
build the model, run inference — has never been crossed,
and two desk install attempts failed at its first step for
recorded environment reasons. It becomes (a) only when a
Colab Run-all produces `lidar_3d_outputs.zip` with real
detections in it, and the build note is updated with what
that run actually printed.

## Colab completion addendum — Nov 22, 2026

The notebook's Colab run (CPU) reproduced the desk run exactly: frame and model SHA-256 matching the pinned gates, 17,238 points -> 3,947 occupied pillars -> 262 candidates -> 24 after NMS -> 11 detections kept at >= 0.30 (10 Car, 1 Pedestrian, 0 Cyclist), on the pinned onnxruntime 1.32.0 / onnx 1.23.2. The one untested remainder named at rebuild time — the Colab environment itself — is now closed. Outputs in run-outputs-nov22/.
