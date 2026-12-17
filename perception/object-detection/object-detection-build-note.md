# Build note — object-detection CNN rep notebook

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 21, 2026. Deliverables, all new, in this folder:
`object-detection-cnn.ipynb` (16 cells: 7 markdown, 9 code),
`object-detection-explainer.md`, and this note. Nothing
existing was modified.

## What it is

Row 1 of the programme map — the GAP row: he has evaluated
other people's trained models (AutoE2E) but never trained a
detector himself. This rep trains a **small CNN from scratch**
(no pretrained weights anywhere — the deliberate contrast with
the transfer-learning rep, where the backbone stayed frozen)
on labelled driving images, and judges it against a trivial
baseline.

**The form, named honestly:** this is **traffic-sign
classification**, the bounded form of the detection task the
task allowed. The model answers "which of 58 signs is this?"
for one cropped sign photo. It draws **no bounding boxes**
and reports **no mAP**, and the notebook's opening cell says
exactly that, with the reason: detection = classification +
localization, and the public box-annotated scene datasets
are large or registration-gated, with no direct download
that could be verified byte-for-byte from this environment
(see the GTSRB attempt below). The rep trains the
classification half — the same core skill a detector's
classifier uses — and the explainer teaches the box half
(IoU, NMS, mAP) in words.

Style follows the `transfer-learning/` rep beside it: loud
early GPU gate, numbered sections, plain-language markdown
before each code cell, and a final cell that writes a summary
JSON mirroring the printed numbers and zips all outputs
(`object_detection_outputs.zip`: summary, metrics, training
log, split record, training-curves plot, validation gallery,
and the trained model's state dict).

**GPU gate note:** the gate follows the transfer rep's
convention — **any** GPU passes (a T4 included), no GPU stops
loudly. This model is small FP32 with no BF16 anywhere, so a
T4 is genuinely sufficient; a gate that refused a T4 would
make the notebook unrunnable on free Colab for no technical
reason.

## Data — source, provenance, licence

- **Dataset:** TSRD (Traffic Sign Recognition Database),
  training archive — published by the Pattern Analysis and
  Learning group, Institute of Automation, Chinese Academy
  of Sciences, on its public dataset page
  (`https://nlpr.ia.ac.cn/pal/trafficdata/recognition.html`).
  6,164 images in 58 categories per the authors; their split
  is 4,170 train / 1,994 test. The notebook uses the
  **training archive only** and makes its own held-out split
  (the split is where this dataset's trap lives — below);
  the official test archive is named in the notebook as
  future work, not used.
- **Download (verified from this environment, Nov 21):**
  `https://nlpr.ia.ac.cn/pal/trafficdata/TSRD-Train.zip`
  — **153,887,532 bytes, SHA-256
  `9bab03348886180933ff25c2dd24f3481f0da86b3632f5c0882445d75e0e0593`**.
  The notebook re-downloads from this URL and asserts both
  size and SHA-256 before unzipping; on a failed download it
  raises with the link and instructions. No data is faked or
  substituted anywhere. The host is slow (~130 KB/s from the
  desk; the download took ~20 minutes here) — the notebook
  warns about that in the download cell.
- **First choice that failed verification:** GTSRB (the
  better-known sign benchmark) was tried first. Its canonical
  host archive (`sid.erda.dk/public/archives/daaeac0d7ce1152aea9b61d9fc1e19370/`)
  returned **404 for every file** from this environment —
  training zip, test zip, even the archive index page — so
  it could not be pinned or trusted, and was dropped. TSRD
  is the dataset whose download actually proved out.
- **Contents, inspected at the desk:** the archive is 4,170
  PNGs and nothing else (no licence file, no annotation
  file). Images are real photos of single signs in the wild,
  RGB, sizes vary. The label is the filename: the first
  number is the class (000–057). Two images were opened and
  looked at: class 000 is a speed-limit sign photo, class 027
  a roundabout sign photo — prefixes are distinct sign types,
  as documented. The archive gives class **numbers only**;
  the notebook invents no class names.
- **Licence, stated honestly:** the institute offers the
  archives as public downloads for traffic-sign research;
  the archive contains no licence file of its own. The
  notebook says exactly that and claims no more. Personal
  learning use.

## The finding that shaped the design (found at the desk)

**The "4,170-image" training archive contains only 1,615
distinct photos.** The rest are copies of the same photo
under variant names (an added `_1`, a trailing `_j` for
recompressed versions — and some identical bytes appear
under several different photo indices). Measured at the
desk: 1,672 byte-unique contents; 2,027 class-and-index name
groups; linking files that share bytes **or** a name key
(union-find) gives **1,615 photo groups, 2,555 copies**.

A naive file-level split would put identical photos in both
training and validation, and the accuracy would measure
memory, not sight. So section 4 of the notebook dedupes by
photo group first, then splits stratified by class over
photos (seed 0): **train 1,299 photos, validation 316**,
majority train class 3 (103 of 1,299). Thirteen classes have
fewer than 5 photos each and are train-only; the notebook
prints them by number and carries the list into the metrics,
instead of letting a headline accuracy hide them. This
dedupe-and-split cell is the correctness centre of the rep.

## Design decisions

- **Model:** `SmallCNN`, from scratch — three convolution
  blocks (32 → 64 → 128 channels, batch-norm, ReLU, pooling;
  64×64 → 8×8) plus a linear head to 58 scores.
  **101,178 parameters** (printed and asserted by shape check
  in the notebook).
- **Pipeline:** resize 64×64, mild rotation (±10°) and
  colour jitter as training augmentation. **No horizontal
  flip** — a flipped arrow sign is a different sign; the
  notebook and explainer both make this point.
- **Training:** cross-entropy, Adam lr 1e-3, batch 64,
  12 epochs, per-epoch train loss + validation accuracy
  logged to `training_log.json`.
- **Judging:** validation accuracy vs the trivial baseline
  (always predict the majority training class), per-class
  accuracy, the five worst tested classes, and the top
  confusions — all on the same held-out photos; plus a
  gallery plot of validation photos with true → predicted
  labels.

## Verification performed

- **Notebook structure:** JSON parses; 16 cells; cell ids
  unique; no stored outputs; execution counts null.
- **Compile:** all 9 code cells extracted and `py_compile`d
  clean.
- **Dataset:** downloaded in full from this environment;
  byte size and SHA-256 match the values pinned in the
  notebook; archive listing inspected (4,170 PNGs, nothing
  else); duplication structure measured, not assumed
  (counts above); two sample images visually checked.
- **Desk smoke test** (script + outputs kept in
  `hidden_files/object-detection-scratch/`): the notebook's
  own cells were executed against the real data with three
  documented adaptations — (A1) CPU instead of GPU (no GPU
  at the desk; gate cell shimmed to `DEVICE = "cpu"`),
  (A2) the Colab base path replaced with the scratch dir and
  the **verified** zip pre-copied, so the download cell's
  size + SHA-256 asserts and unzip ran **verbatim on the
  real archive**, (A3) training truncated to ≤20 train /
  ≤6 validation photos per class and 2 epochs. Results:
  - Dedupe cell verbatim on the real archive: 4,170 files →
    **1,615 distinct photos, 2,555 copies**; split verbatim:
    **train 1,299 / validation 316**, majority class 3,
    13 train-only classes — the notebook's §4 numbers are
    real, measured numbers.
  - Pipeline cell: batch shape (64, 3, 64, 64) and label
    range asserts pass; model cell: forward (2, 3, 64, 64)
    → (2, 58) assert passes; 101,178 parameters.
  - Train → evaluate → plots → pack chain ran end to end:
    all seven outputs packed into the zip, metrics JSON
    written with baseline and CNN accuracies in [0, 1].
  - The smoke run's accuracies (baseline 0.032, CNN 0.155
    after 2 epochs on the truncated subset; train loss
    3.95 → 3.56) are **pipeline outputs only** — a
    2-epoch, truncated-subset run proves the seam, and its
    numbers are not results.

## Gaps / open seams

- The notebook has **not** run end-to-end on a GPU: the full
  12-epoch training on all 1,299 training photos and the
  real full-split accuracy happen on its first Colab run.
  That run is the seam this grade rests on.
- Download time in Colab is unmeasured; the dataset host was
  slow from the desk (~20 min for 154 MB). If Colab is
  similarly slow, the download cell is the long pole of the
  run — Run-all still completes unattended, but it is named
  here rather than discovered there.
- Colab's exact torch/torchvision versions at run time are
  unpinned (deliberately — Colab ships a matched pair; the
  notebook prints both at start). The desk used torch
  2.15.0+cpu / torchvision 0.29.2+cpu.
- Runtime estimate (minutes of training on a T4 once the
  data is down) is an estimate from the desk timings, not a
  measured Colab run.

## Grade

**(b) — pieces checked, seam untested.** Every cell compiles,
the data path is verified byte-for-byte, the dedupe/split
numbers printed in the notebook were reproduced at the desk
on the real archive, and the pipeline → model → train →
evaluate → pack chain executed on the notebook's own code.
It becomes (a) when it has run end-to-end in Colab and its
zip comes home.

## Completion addendum — Nov 22, 2026

Ran end-to-end in Colab and verified at the desk from the run's own outputs — grade (a). Dataset as designed: 4,170 archive files, 1,615 distinct photos after dedupe (2,555 copies set aside before the split), 58 classes, archive SHA-256 matching the pinned gate. Majority-class baseline 0.0823; the from-scratch CNN reached 0.4557 validation accuracy on 316 photos (~5.5x baseline), with the expected small-data profile — common classes learned, rare classes (n=1-4) at zero, reported per-class in metrics.json. Outputs in run-outputs-nov22/.
