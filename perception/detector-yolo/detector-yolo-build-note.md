Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — detector with boxes (YOLO fine-tune) notebook

Built Nov 25, 2026. Deliverables, all new, in this folder:
`detector-yolo.ipynb` (19 cells: 11 markdown, 8 code) and
this note. Nothing existing was modified — in particular
`map-builds/object-detection/` was read for reference only.
No explainer / explain-back file — that comes later, by
design.

## What it is

The extension the credit-use review ranked second
(Nov 24, 2026): it closes the object-detection rep's
declared limit. That rep trained a CNN from scratch for
**classification only** — its own Q10 limit sentence, in
his words, was "no box, no position," and it reported no
mAP because it predicted no boxes.

This build is a **true detector**: it fine-tunes a small
**pretrained** detector — **YOLO11n** via the
`ultralytics` package, pinned to **8.4.218** — on a
dataset that ships **with bounding boxes**, and reports
the detector's standard headline, **mAP50**, twice on the
same held-out images:

1. **Before** — the pretrained weights, zero-shot.
2. **After** — the fine-tuned weights.

Plus per-class AP50 for the classes the held-out slice
actually contains (road classes printed first), six
annotated prediction images from the fine-tuned model
and two from the pretrained model for an eyeball
comparison, and the framework's per-epoch training log —
all packed into `detector_yolo_outputs.zip` by the
final cell.

The contrast with the sibling rep is deliberate and is
stated in the notebook: that rep trained a classifier
**from scratch**; this one **fine-tunes** a pretrained
detector. Same family, opposite ends — the same contrast
the transfer-learning rep drew against the from-scratch
CNN.

## Data and weights — source, provenance, licence

- **Dataset: COCO128** — the first 128 images of COCO
  train2017 with YOLO-format box labels for the 80 COCO
  classes, distributed as a release asset of the
  `ultralytics` GitHub project:
  `https://github.com/ultralytics/assets/releases/download/v0.0.0/coco128.zip`
  — **6,983,030 bytes, SHA-256
  `61e5e3028863d8ffc3b81d6a514603954889f0edd5e4b44c4ce60b2da99aeb8e`**,
  both asserted by a gate cell before unzipping.
  Chosen because: it downloads directly (no account, no
  API key — Kaggle/Roboflow routes were excluded on that
  ground alone), it is ~7 MB, it ships real box
  annotations, and the COCO class list includes the road
  classes the portfolio cares about — person, bicycle,
  car, motorcycle, bus, truck, traffic light, stop sign.
  COCO images and annotations are distributed by the
  COCO consortium under its stated terms (annotations
  CC BY 4.0; image rights remain with the photographers).
  Personal learning use.
- **Weights: YOLO11n** (`yolo11n.pt`), pretrained on
  full COCO by Ultralytics, from the project's release
  assets:
  `https://github.com/ultralytics/assets/releases/download/v8.3.0/yolo11n.pt`
  — **5,613,764 bytes, SHA-256
  `0ebbc80d4a7680d14987a577cd21342b65ecfd94632bd9a8da63ae6417644ee1`**,
  asserted by the same gate cell. Nano size is
  deliberate: minutes per fine-tune on a T4, and the rep
  measures the before/after, not a big model.
- **Package:** `ultralytics==8.4.218`, pinned in the
  setup cell (the current release at build time; the
  desk smoke test ran exactly this version, so the API
  the cells use — including the per-class AP attributes
  in the metrics extractor — is the API that was
  exercised, not an assumed one).

## Design decisions

- **Our own split, not upstream's.** Upstream's COCO128
  config trains and validates on the *same* 128 images.
  The notebook makes a seeded split (seed 0): **102
  train / 26 validation**, and both headline numbers are
  measured on the 26 the fine-tune never trains on.
  Judging on training images proves memory, not sight —
  the same rule the classification rep's dedupe-and-split
  cell exists for.
- **The caveat, printed in the notebook before any
  number exists:** COCO128 is drawn from COCO train2017,
  the pool YOLO11n was pretrained on, so the "before"
  mAP50 is **not** a clean unseen-data baseline — the
  pretrained model has likely seen the validation images
  in its own training, and the number will flatter it.
  The rep's honest claim is the pipeline and the delta
  on identical held-out images. A clean-room baseline
  (images from outside COCO) is named in the notebook
  as future work.
- **Settings, stated in the notebook:** 50 epochs,
  image size 640, batch 16, seed 0, deterministic where
  the framework allows. 50 epochs over 102 images is
  minutes on a T4 and is deliberately enough passes to
  overfit — prediction P2 prices that in.
- **Predictions before runs (house method):** a
  Predictions markdown cell sits before the evaluation
  cells — P1: before-mAP50 lands 0.30–0.70 and flatters;
  P2: the delta stays within ±0.15 and may be negative
  without falsifying the rep; P3: per-class AP is only
  readable for classes with ≥3 held-out instances
  (person/car expected to qualify; stop sign / traffic
  light flagged unreadable if they land at 0–1). The
  closing cell grades them after the run. These are
  **predictions, not results** — no mAP number from the
  real run exists yet, and none is claimed anywhere in
  either deliverable.
- **Graceful no-GPU behaviour:** unlike the earlier
  reps' loud stop, the setup cell prints a loud warning
  and continues on CPU if no GPU is attached (the
  fine-tune is then much slower; re-attaching a T4 and
  re-running is the user's call, stated in the cell).
- **Per-class honesty in the output, not just the
  prose:** the after-eval cell prints every class with
  validation instances alongside its instance count and
  flags any class under 3 instances as *unreadable*
  instead of letting a one-instance AP pose as a
  finding.

## Verification performed

- **Notebook structure:** JSON parses; 19 cells; cell
  ids unique; no stored outputs; execution counts null;
  all 8 code cells `py_compile` clean. Opening markdown
  cell's first line and this note's first line verified
  byte-identical (the standing assistance line).
- **Downloads:** both files were downloaded at the desk
  from the pinned URLs and their byte sizes and SHA-256
  digests match the values gated in the notebook.
- **Desk smoke test** (script + outputs kept in
  `hidden_files/detector-yolo-scratch/`): the notebook's
  own cells were executed end-to-end on CPU
  (ultralytics 8.4.218, torch 2.15.0+cpu — the pinned
  package version) with four documented adaptations —
  (A1) CPU instead of GPU, exercised through the
  notebook's own device branch, which printed the
  graceful no-GPU warning as designed; (A2) the setup
  cell's pip install replaced by a version print (the
  pinned version was already installed in the test
  venv); (A3) the download cell replaced by a synthetic
  fixture — 128 generated images in exact COCO128
  layout with YOLO box labels across 6 classes, and a
  randomly-initialized YOLO11n checkpoint built from
  the installed package's `yolo11n.yaml` — because the
  real downloaded dataset and weights were **not
  extracted or loaded at the desk** (an execution-risk
  hold on downloaded content; the gate asserts were
  verified against the real files' size and SHA-256
  only); (A4) training truncated to 1 epoch at image
  size 320 (string shims on the extracted cell sources)
  so the chain runs in minutes on CPU. Results:
  - Label-parsing cell verbatim on the fixture: 128
    images, 255 boxes, 6 classes, all format asserts
    passed.
  - Split cell verbatim: **102 train / 26 validation**,
    zero overlap, `data.yaml` and split record written.
  - Zero-shot val → train (1 epoch) → after val chain
    ran end to end: BEFORE/AFTER/DELTA lines printed;
    the per-class AP extractor worked against the real
    8.4.218 API (returned AP50 for the 4 classes present
    in the fixture's validation slice); the section-7
    per-class table printed with instance counts.
  - Pack cell: `detector_yolo_outputs.zip` produced
    with all 11 expected entries — metrics JSON,
    training summary JSON + full `results.csv`,
    split record, `data.yaml`, 6 fine-tuned sample
    prediction images, 2 zero-shot ones.
  - All smoke mAP values are **0.0** — a randomly
    initialized model after 1 epoch detects nothing,
    which is the correct pipeline output for the
    fixture. They prove the seam; they are not results,
    and no real-data mAP is stated anywhere.

## Gaps / open seams

- The notebook has **not** run on the real data with
  the real pretrained weights anywhere: the full
  50-epoch T4 run, the real before/after mAP50, and the
  real per-class table all happen on its first Colab
  run. That run is the seam this grade rests on.
- The real COCO128 label files have not been parsed by
  the inspection cell at the desk (fixture only, per
  A3). COCO128 is the framework's own test dataset and
  its format is not in doubt, but the cell's asserts
  have only been exercised against fixture labels.
- Runtime on a T4 (~10–25 min) is an estimate from the
  training-set size and the desk CPU timings, not a
  measured Colab run.
- Colab's torch version at run time is unpinned
  (deliberately — Colab ships a matched torch +
  ultralytics-compatible stack; the notebook prints
  both versions into the metrics). The desk used torch
  2.15.0+cpu.

## Grade

**(b) — pieces checked, seam untested.** Every cell
compiles; both downloads are verified byte-for-byte by
size and SHA-256; the full pipeline — parse → split →
zero-shot evaluation → fine-tune → after evaluation →
per-class table → prediction plots → pack — executed
on the notebook's own code against the pinned package
version. The untested seam is the first Colab T4 run
on the real dataset and pretrained weights. It becomes
(a) when that run's zip comes home and its numbers are
checked at the desk.

---

## Change record — Nov 26, 2026: the missing-label fold-in

**What broke.** On the first real run (his Colab run,
Nov 25, 2026), the notebook stopped **twice** on the
same upstream fact: COCO128 image `000000000250.jpg`
has **no label file** — it is a background image, a
photo containing none of the 80 COCO classes. First
the section-3 inspect cell stopped on its
`assert lbl.exists()`; once that was fixed live, the
section-4 split cell stopped again, on its
unconditional `shutil.copy` of the same missing file.
The run then completed: zero-shot mAP50 **0.7503** →
fine-tuned **0.7485** (delta −0.0017); outputs filed
in `colab-outputs-nov25/`. (Run grading, for the
record: P1 **missed** — 0.7503 landed just above the
0.30–0.70 band, by the flattery mechanism the
prediction itself named; P2 **held** — |−0.0017| ≤
0.15; P3 **held** — the per-class flags behaved as
predicted.)

**Root.** The desk build assumed upstream ships
exactly one label file per image. That assumption was
never exercised at the desk: the smoke test's fixture
carried a label for all 128 of its synthetic images,
so both asserts passed there (see "Gaps / open seams"
above — this is that gap, met in the wild). In YOLO
format a missing label file is not corruption; it is
how a background image is represented.

**Change.** The two fixes that got his run through
are now folded into the shipped notebook
(`detector-yolo.ipynb`, via its builder), in the
notebook's own style:

1. **Section 3 (inspect):** a missing label file no
   longer trips the assert. The image is counted as a
   background image, carried as zero boxes, and the
   cell prints a **census line — the count and names
   of all label-less images in the dataset** — as part
   of every run.
2. **Section 4 (split):** the label copy checks for
   the file first; for a background image it writes
   the **empty label file** the framework expects
   beside every split image, instead of copying a file
   that does not exist. The split record also gains a
   `labelless_images` field carrying the census into
   the packed outputs.

The section-3 markdown gains a paragraph stating the
rule in the open. Nothing else in the notebook
changes: same split, same seed, same settings, same
evaluation cells. The in-session edits themselves were
made live in Colab and never saved back, so the
fold-in reproduces their behaviour; it is not a
byte-for-byte recovery of the live edits.

**Predictions for the desk re-verification** (written
Nov 26, 2026, before the desk run; graded below,
misses standing):

- **V1 — the census.** The real COCO128 holds exactly
  **1** label-less image, `000000000250.jpg`: the
  download cell prints images 128 / labels 127, and
  the patched inspect cell's census line prints a
  count of 1 naming that file.
- **V2 — the bug reproduces at the desk.** The
  unpatched inspect cell, run against the real data,
  stops on that image (AssertionError on the missing
  `.txt`). With only fix 1 applied, the unpatched
  split cell then stops on the same image
  (FileNotFoundError on the label copy) — the same two
  hits, in the same order, as his Colab session.
- **V3 — the patched path runs clean.** With both
  fixes in, inspect + split execute end to end on the
  real data: 128 images parsed, split **102 train /
  26 validation**, `000000000250.jpg` in **train**
  (the seeded split is deterministic; his Colab split
  record already places it there) carrying a written
  empty label file, and every other split label
  byte-identical to upstream's.
- **V4 — the framework accepts it.** ultralytics
  8.4.218's own dataset machinery loads both splits
  of the patched `data.yaml` and builds its label
  caches to completion — 102 train images, 26
  validation images, no exception.

**Result** (desk re-verification, Nov 26, 2026;
harness + logs in `hidden_files/detector-yolo-scratch/
verify-foldin/`, stages A–D; the notebook's own cells
executed against the real download, one documented
adaptation — the setup cell's pip-install line
replaced by a version assert, the scratch venv
already carrying the pinned ultralytics 8.4.218):

- **V1 — MISSED, and the miss is the finding.** The
  census counts **2** label-less images, not 1:
  `000000000250.jpg` **and** `000000000508.jpg`, both
  background images, both landing in train under the
  seeded split. And the download cell prints images
  128 / labels **128**, not 127: upstream also ships
  2 **orphan** label files (`000000000656.txt`,
  `000000000659.txt`) with no matching image, so the
  raw counts mask the mismatch exactly. His Colab run
  stopped only on `000000000250` because it is the
  first missing file in sorted order; `000000000508`
  passed silently under the same live fixes. The
  prediction above stands unedited; the census print
  exists precisely to catch a guess like it.
- **V2 — HELD.** Both failures reproduced at the
  desk, in his session's order: the unpatched inspect
  cell stops with AssertionError on
  `000000000250.txt`; with only fix 1 in, the
  unpatched split cell stops with FileNotFoundError
  on the same file.
- **V3 — HELD.** The patched path runs clean on the
  real data: **128 images parsed, 929 boxes, 71
  classes**; split **102 train / 26 validation**
  (the same seeded split as his Colab run's record);
  both label-less images sit in train, each carrying
  a written **0-byte** label file; every one of the
  other 126 split labels is **byte-identical** to
  upstream's (SHA-256 compared); the split record
  carries `labelless_images` with both names.
- **V4 — HELD.** The framework's own machinery
  accepts the patched split: `check_det_dataset`
  passes, and `build_yolo_dataset` — the trainer's
  data path — builds both label caches to completion:
  train **102 images, "2 backgrounds, 0 corrupt"**
  in ultralytics' own scan line (the framework
  independently counting the same two background
  images), validation **26 images, 0 backgrounds**.

**Test.** As scoped above: the patched notebook's
**data path** executed end to end on the real
downloaded COCO128 — hash gate → extract → inspect
(patched) → split (patched) → framework dataset
load — plus the two failure reproductions (V2). A
full 50-epoch retrain at the desk was **not**
performed and is not claimed: the training record —
the before/after mAP50 above — remains his Nov 25
Colab run, which ran with these same two fixes
applied live. This also closes, for the data path,
the "Gaps / open seams" item above about the real
label files never being parsed at the desk: they
now have been, by the shipped cells.

**Grade after this change record.** The shipped
notebook is now the notebook that runs on the real
dataset: data path **(a) at the desk** (ran it here,
output in hand, failure modes reproduced first), and
the training record stands on his Colab run — the
build is **(a) both sides**, with the desk side
covering the data path and the Colab side covering
the 50-epoch train, as stated, not blurred.

**Assistance.** The original build and this fold-in:
AI assistance (Beulah), per the standing line at the
top of this note. The two in-session fixes during his
Nov 25 Colab run were made with **Colab Gemini's
help**, in the live session, directed and run by
Narsiesse, and verified correct by Beulah from photos
at the time. All three contributions are recorded
here, openly, per his standing rule.
