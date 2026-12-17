Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — the peak-decode fix: rung 4's detector, decoded by peaks

Built Nov 28, 2026. Deliverables, in this folder (new
files only; the sibling builds were read, never
modified):

- `lidar-peak-decode-local.ipynb` — the 3050 edition:
  kernelspec pinned to `prep-env`, work root
  `C:\content\lidar_peak_decode`, rung 4's outputs
  loaded from `C:\content\lidar_detector_fullscale`
- `lidar-peak-decode-colab.ipynb` — the Colab twin:
  `/content/lidar_peak_decode`, rung 4's outputs
  loaded from `/content/lidar_detector_fullscale`,
  T4 GPU
- `lidar-peak-decode-build-note.md` — this file
- No `.py` run vehicle — notebooks only, per the
  standing delivery rule.

**The twin rule:** the two editions share every core
cell byte-identical (gates, features, grading
machinery, model + peak decoder, predictions, Part A
grade, Part B acquisition, poses, pillarize, Part B
inference, trackers, arms, accounting, summary) —
19 core cells, diffed programmatically at build
time. Only the environment wrapper cells differ
(setup + work root).

## What this build is

Rung 4's run of record (graded in the fullscale
build note, Nov 28) held five predictions and missed
four — S2, S3, S8, S9 — and all four misses are one
wound: **the decoder flood**. At the 0.30 reference
the CR1 decoder emitted 166,551 boxes on the
validation split (23.50 decoded per label), Car
precision at IoU 0.5 was 0.0334 despite recall
0.6527, and Part B's sequence-00 record swelled to
15,773 detections. The standing ruling, made when
this follow-on was queued: if S2 left the flood
standing, the peak-decode build fires. S2 missed
(23.50 vs the ≤ 21 bar). This is that build.

**The change is one stage only — the decode.** No
retraining, no new data. The notebook loads rung 4's
final checkpoint and rung 4's artifact, each pinned
by member digest (artifact `06212066…fad7`,
checkpoint `862e2ab8…d24d`, checkpoint whole-file
SHA-256 `c37fa8eb…32f9` recorded as the second
identity), and hard-stops with a named remedy if
either file is absent or is not the run-of-record
file. Part A grades val **and** the frozen test
split with the Layer 3 machinery at the 0.30
reference and the stack picks (Car 0.40 /
Pedestrian 0.35 / Cyclist 0.40); Part B runs
sequence 00 frames 0–199 through the threshold
stage, Arm A, Arm B and the K = 3 persistence
accounting, against rung 4's Part B record embedded
from its summary (and the composed PointPillars
record behind it).

**The fence, on the build itself:** sequence 00
ships without labels, so **accuracy is NOT computed
on sequence 00** — Part B is structural only, as in
every build of this family. The test block is never
tuned against: the peak cap was fixed from
validation-side evidence (rung 4's val sweep) and
the labels-per-frame arithmetic before this
notebook ran anywhere, and both splits are graded
from the same single decode.

## The decoder, honestly: what CR1 already did, and what changes

The build note of record should not oversell the
delta. Rung 4's CR1 decoder already extracted 3×3
local maxima (the max-pool test), already read box
parameters only at peak cells, and already applied
per-class NMS at BEV IoU 0.5. What it left open is
the **candidate budget**: up to 150 peaks **per
class** per frame — up to 450 boxes a frame before
NMS — and the flood is what walks through that
budget: at the 0.05 grading floor the smoke slice
alone carries ~176 peaks per frame, and at the 0.30
reference rung 4 still emitted ~111 boxes a frame.
NMS cannot merge noise hills that sit cells apart;
they are legitimately non-overlapping boxes.

`decode_boxes_peak` closes the budget in the
recipe's canonical (CenterNet) form, and tightens
one edge:

- **One budget per frame.** All peaks from all
  three class maps compete in a single
  score-ordered list; at most **PEAK_CAP_PER_FRAME
  = 50** survive (chosen — the reasoning is stated
  in the notebook's section 2: ~10× the mean
  in-range labels per frame, 4.7; the true peaks
  sit at the top of the score order per rung 4's
  sweep; and the cap bounds decoded-per-label on
  val at ≈ 10.6 arithmetically, whatever the
  heatmap does).
- **The plateau rule.** The local-max test runs on
  `q = p − (scan index) × 1e-12` in float64, so
  among exactly-equal neighbours exactly one cell —
  the scan-first — is a peak. A flat shoulder
  (bilinear upsampling makes 2×2 apex plateaus)
  yields one candidate, not a row of them. Margins
  below ~1e-9 are ties for this purpose; nothing
  else is affected.
- **Unchanged:** the 0.05 decode floor, box
  parameters read only at peak cells, per-class
  NMS at BEV IoU 0.5 in score order, and every
  downstream stage.

Everything else is transplanted verbatim from the
fullscale build: the `Detector` class, the Layer 3
grading machinery (`score_frame`, `bev_iou`,
`gt_entries`), the feature computation (rung 4's
per-frame feature store is reused when present —
it is a deterministic function of the pinned
artifact — and rebuilt by the same code when
absent), prep's `pillarize`, the Part B acquisition
(including CR-S2's chunked fallback and CR-S3's zip
validation), poses, both trackers, the threshold
stage at the stack picks, and the persistence
accounting. The summary's shape mirrors rung 4's,
with the rung-4 record embedded for the
side-by-side.

## Predictions — written before the run (PD1–PD6)

Stated in the notebook before the grading cells,
anchored to rung 4's run of record (val
decoded-per-label 23.50; Car IoU 0.5 P 0.0334 /
R 0.6527; Pedestrian R 0.0516; Cyclist R 0.0997;
test decoded-per-label 24.02; Part B record 15,773,
Arm A 3,478 tracks, Arm B 2,895, median Car length
2.0). Misses stand.

- **PD1 — the flood falls.** Val decoded-per-label
  at 0.30 in **3–11** (the cap's arithmetic ceiling
  is ≈ 10.6; the floor guards against a degenerate
  decode-nothing "win").
- **PD2 — Car: precision jumps, recall survives.**
  Val IoU 0.5 at 0.30: P in **0.07–0.30**, R in
  **0.55–0.66**.
- **PD3 — the small classes are not starved.** Val
  IoU 0.5 recall at 0.30: Pedestrian **≥ 0.04**,
  Cyclist **≥ 0.08** — with the failure mode named
  in advance (if Car's peaks crowd the global
  budget out, this misses, and the miss is the
  measurement that argues for a per-class floor
  under the cap in a future build).
- **PD4 — the frozen split stays honest.** Test
  decoded-per-label within **±25%** of val's; test
  Car P at IoU 0.5 within **±0.03** of val's.
- **PD5 — Part B's record shrinks.** Sequence-00
  record at ≥ 0.30 in **4,000–10,000** (ceiling
  50 × 200), Car below 9,711.
- **PD6 — Part B's tracks follow, chains fatten.**
  Arm B tracks in **800–2,600**, Arm A below
  3,478, Arm B median Car track length **≥ 3**
  (S9's test, which the flood failed).

## Desk smoke run — results (Nov 28, 2026)

**Configuration.** A smoke vehicle was copied from
the delivered local edition with exactly three
plumbing changes (setup cell bypassed — the desk
venv already carries the pins; work roots pointed
at the fullscale build's 40-frame smoke slice; the
gate pins swapped for that slice's digests, computed
by the family's conventions and verified against
its summary) plus one desk-only cell, the
reproduction gate below, which is **not** in the
delivered notebooks. Environment: `PD_SMOKE=1`
(sequence frames = 12), VM CPU, torch 2.7.1+cpu,
kernel from the fullscale desk venv. Two passes:
pass 1 reusing the slice's feature store, pass 2
with the store withheld so the feature-build branch
ran.

**Outcome: both passes executed end-to-end, zero
error cells**, and `lidar_peak_decode_summary.json`
+ the outputs zip were written each time.

- **Gates.** Artifact and checkpoint member
  digests matched the smoke slice's run-of-record
  values; the checkpoint's whole-file SHA-256 was
  identical. The model loaded at 122,187 params
  (asserted).
- **Reproduction gate: EXACT MATCH.** The desk-only
  cell ran rung 4's CR1 decoder (verbatim) through
  the transplanted machinery on the gated smoke
  checkpoint: decoded totals 1,480 (val) and 1,961
  (test) and every TP/FP/FN at IoU 0.5 and 0.7
  reproduced the fullscale smoke summary
  digit-for-digit. The transplant and the
  checkpoint loading are rung 4's — proven, not
  assumed.
- **Feature paths agree.** Pass 2's rebuilt
  features produced a summary **identical** to
  pass 1's on every graded number (decoded totals,
  decoded-per-label, the full grade tables, the
  Part B record) — the reuse branch and the build
  branch are the same store, as designed.
- **The mechanism bites at smoke scale.** Peaks at
  the floor: 2,823 over 16 Part A frames (~176 per
  frame — the budget CR1 admitted); the cap kept
  800 (50 per frame, binding on every frame). Val
  decoded at 0.30 fell 1,480 → **395**; Car FP at
  IoU 0.5 fell 601 → 234 with Car TP unchanged
  (2 = 2). Part B: 1,774 peaks → 600 kept, record
  600 over 12 frames, arms ran (A 175 / B 156
  tracks), surgery and delay bill computed.
- **Smoke-scale fences.** The smoke checkpoint is
  a 2-epoch model on 24 train frames — its grades
  carry no quality meaning, exactly as the
  fullscale smoke's did not. PD1–PD6 all read False
  in the smoke summaries, which is expected and is
  not a prediction result: the predictions are
  written against the full run. One arithmetic
  note: the smoke val split carries only 2.1
  labels/frame (17 labels over 8 frames) against
  the full split's 4.7, so the cap's
  decoded-per-label floor at smoke scale is
  ~50 / 2.1 ≈ 23.5 — the smoke val figure (23.2)
  sits exactly there, while the smoke test split
  (5.1 labels/frame) reads 9.73, under the full
  run's PD1 ceiling. The mechanism's arithmetic
  checks out on both densities.
- **Fresh-folder seam tests.** Each delivered
  notebook, copied alone into an empty folder and
  executed, stops at its gate cell with the named
  remedy — `AssertionError: rung 4's artifact not
  found at … run the fullscale notebook first …
  or copy the three files there, and re-run` — no
  obscure crash, no partial state.
- **Instruction audit.** The run instructions in
  each edition's setup section were checked against
  the notebook's own setup cells: local = the
  shared `prep-env` venv (torch 2.7.1+cu126,
  remotezip 0.12.6, kernelspec `prep-env`, server
  relaunched from the venv) and the rung-4 folder
  contents named as prerequisites; Colab = T4
  runtime, rung-4 files present in
  `/content/lidar_detector_fullscale` (practically:
  the fullscale Colab run first in the same
  runtime).

## Change records

- **Builder defect 1 — PP_RECORD over-extraction
  (fixed before delivery).** The builder's first
  extraction of the composed run's `PP_RECORD`
  literal from the fullscale summary cell sliced
  past the assignment's end and swallowed the
  following side-by-side block; the first smoke
  execution died on it (`NameError: _arm_a_total`).
  Fixed by bounding the slice at the side-by-side
  assignment and asserting the literal evaluates to
  the record (Car total 1,941; Arm A 262; Arm B
  181). The delivered notebooks never carried it.
- **Builder defect 2 — hand-typed pin split
  (fixed before delivery).** The gate cell's
  artifact pin, typed by hand as two string halves,
  dropped two hex characters at the seam; the
  builder's verification assert against the
  run-of-record summary caught it before anything
  was written. The builder now writes all three
  pins programmatically from rung 4's summary JSON
  and asserts the joined values — the delivered
  pins are transcribed by code, not by eye.
- **No change to any sibling file** except the one
  this build was tasked with: the run-of-record
  grading section appended to the fullscale build
  note.

## Known limits

- **The full run is unrun.** The run-of-record
  checkpoint and artifact live on the user's PC;
  the desk holds only the 40-frame smoke slice and
  its 2-epoch checkpoint. Every stage executed
  end-to-end at smoke scale and the reproduction
  gate proves the machinery + checkpoint path
  against rung 4's own numbers, but the full-scale
  decode, grade and Part B have not executed
  anywhere. That seam — the pinned full-size files
  on the user's machines — is the untested one,
  and it is exactly what the user's runs close.
- **The cap is a budget, not a truth filter.** It
  is spent from the top of the score order and
  cannot distinguish a true peak from a confident
  false one. If a frame held more than 50 real
  in-range objects the cap would clip truth; the
  population's densities (4.7 labels/frame mean)
  make that a stated risk, not an expectation.
  PD3 carries the small-class version of the same
  risk, with its failure mode named in advance.
- **Plateau rule scope.** The tie-break collapses
  plateaus a 3×3 window can see (the bilinear
  upsampler's 2×2 apex plateaus are the case in
  point); a hypothetical plateau wider than the
  window could still yield more than one peak.
  None is expected from this network's upsampling,
  and NMS remains behind the peaks regardless.
- **Timing expectations are the sibling's, fenced
  as such.** Rung 4's decode + grade of the same
  frames measured 4,375 s on the 3050; this build
  decodes the same frames once with a cheaper
  candidate set (its grading cost shrinks with the
  candidate count, its forward cost does not). No
  wall-clock for this notebook exists yet.

## Run instructions (summary)

- **Prerequisite (both editions):** rung 4's
  outputs in the fullscale work folder —
  `lidar_detector_fullscale.npz`,
  `lidar_detector_fullscale_manifest.json`,
  `lidar_detector_fullscale_checkpoint.pt` (the
  gates stop with the remedy if any is missing or
  is not the run-of-record file). Rung 4's
  `features\` folder is reused if present.
- **Local (3050):** download
  `lidar-peak-decode-local.ipynb` without opening
  it; open it in Jupyter from `C:\content` with the
  server launched from `prep-env`
  (`C:\content\prep-env\Scripts\python.exe -m
  jupyter notebook`); run the one-time setup cell
  if the folder is missing; then Run All. Outputs
  land in `C:\content\lidar_peak_decode\` — attach
  `lidar_peak_decode_summary.json` in chat for the
  desk diff.
- **Colab:** upload the notebook without opening
  it, set a T4 GPU runtime, first ensure rung 4's
  outputs are in `/content/lidar_detector_fullscale`
  in that runtime (practically: run the fullscale
  Colab notebook first in the same runtime), then
  Run All ("Run anyway" if prompted). Download
  `lidar_peak_decode_summary.json` from
  `/content/lidar_peak_decode/` promptly — Colab
  reclaims idle runtimes and un-downloaded outputs
  are lost.

## Grade

**(b) — pieces checked, every seam executed at
smoke scale, full run unrun.** Both editions
executed end-to-end on the desk smoke slice in two
passes (feature reuse and feature rebuild,
summaries identical), the reproduction gate matched
rung 4's smoke summary digit-for-digit, both
delivered notebooks hard-stop cleanly at the gate
from an empty folder, and the 19 core cells are
byte-identical across the editions. The untested
seam is named: the run-of-record checkpoint and
artifact at full scale, which exist only on the
user's machines. The grade rises to (a) per side
when the user's 3050 and Colab runs land and their
summaries diff against each other and against the
PD1–PD6 bands.
