# Build note — transfer-learning full-dataset notebook

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 25, 2026.
Deliverable: `transfer-full.ipynb` (19 cells: 10 markdown,
9 code), in this folder. No explainer yet — it comes later,
by design, after the run.

## What it is

The transfer-learning rep beside it
(`../transfer-learning/transfer-learning-lstm-rep.ipynb`)
with its declared limitation removed. The rep capped the
data at the first 4,000 of the dataset's 8,036 frames and
said so on its face; this build lifts the cap and runs the
identical recipe on **every frame the log supports**.

The recipe, unchanged: frozen ResNet50 (ImageNet
`IMAGENET1K_V2` weights, `fc` replaced with `Identity`,
2,048 features per frame, asserted in the notebook) →
features extracted once and cached to `features.npz` →
10-frame windows → the same three contenders
(predict-the-mean, single-frame linear head, LSTM hidden
128 + linear head) → RMSE on the same kind of held-out
stretch. Same dataset, same SHA-256 gate, same cleaning
rules (center camera only, time order, recording segments
respected), same single time-cut 80/20 split rule, same
training setup (MSE, Adam lr 1e-3, batch 128, 15 epochs).
Sequence length stays 10 **on purpose**: dataset size is
the only intended change, so the comparison against the
rep stays clean.

The questions the run answers:

- Does the ordering (sequence > frame > mean) survive at
  full scale?
- How do the three RMSEs move when the training windows
  roughly double (3,177 → 6,396)?

The rep's numbers, from its verified Nov 22, 2026 Colab
run (782 validation windows): predict-the-mean **0.15860**,
single-frame head **0.14154**, LSTM **0.13681**. The
validation stretch in this build is *different road* — the
80% cut of 8,036 frames falls later in the log than the
rep's cut — so the notebook compares the trained models as
a pattern, and its prediction P4 states in advance that the
mean baseline is not graded as a model result.

## Data — source, provenance, licence

Identical to the rep's, restated because this build stands
on its own:

- **Dataset:** Udacity's recorded driving dataset (the data
  Udacity published for its self-driving behavioural-
  cloning project): a human-driven car, three cameras,
  every frame logged with steering / throttle / brake /
  speed.
- **Download:** `https://d17h27t6h515a5.cloudfront.net/topher/2016/December/584f6edd_data/data.zip`
  — 333,137,665 bytes, SHA-256
  `7ca6aba7f72df475de32959b3b7a5a825b345c94307e715639dc2a13eb61dd0c`.
  The notebook asserts both size and SHA-256 before
  unzipping; on a failed download it raises with the link
  and instructions. No data is faked or substituted.
- **Contents:** `data/driving_log.csv` (8,036 rows +
  header) and flat `data/IMG/` (8,036 center + 8,036 left
  + 8,036 right JPEGs, 320×160 RGB). Center camera only.
  Full-log steering −0.943…1.000; ~55.4% of frames
  near-straight (|steering| < 0.01) — measured at the desk
  from the real log (below), not assumed.
- **Licence, stated honestly:** Udacity distributes this
  archive publicly for its self-driving coursework; the
  archive contains no licence file of its own. The
  notebook says exactly that and claims no more. Personal
  learning use.
- **Recording segments:** the full log falls into 7
  segments (sizes 4,469 / 3,536 / 26 / 2 / 1 / 1 / 1) under
  the notebook's 0.5 s gap rule. Windows are built inside
  segments only, as in the rep.

## Design decisions

- **`FRAME_CAP` parameter, default `None` = full dataset.**
  The rep's cap survives only as a clearly labelled
  fallback: set it to an integer and the run uses the
  first N frames in time order (the rep's slicing rule).
  The notebook's opening cell and §2 both state that a
  capped run is a smoke run, not this build's result.
- **Device gate, stated plainly.** The notebook targets a
  GPU for feature extraction (a T4 is the expected
  session; pure FP32, no BF16 / compute-capability
  requirement). On a CPU-only runtime with `FRAME_CAP`
  unset, §2 **stops loudly** — desk timing (below)
  measures ~0.9 s/frame for CPU extraction on this
  throttled VM, i.e. roughly two hours for 8,036 frames,
  and Colab CPU is no faster. With a cap set, the CPU
  branch proceeds with warnings printed in plain sight.
  (An early drafting said "many hours"; the wording was
  corrected to the measured "hours" before delivery.)
- **Extraction is babysat, not guessed at.** The
  extraction cell prints progress every 10 batches with
  elapsed time and an ETA, and the total wall time at the
  end. Features are cached to disk with the rep's
  cache-integrity asserts (shape **and** steering values
  must match the current data), so a dropped session that
  keeps its files does not pay for extraction twice. The
  cache lives under a separate base folder
  (`/content/transfer_learning_full`) so it can never
  collide with the rep's.
- **Expected full-scale counts, desk-computed.** Running
  the notebook's own split logic over the real full log
  (no CNN involved) gives: cut at frame **6,428** of
  8,036; **6,396 training sequences** and **1,590
  validation sequences** (the SEQ_LEN−1 guard applies —
  the cut lands inside the long final segment). These
  counts are stated in the notebook's §5 as the expected
  printout: if the run disagrees, stop and look.
- **Predictions before the run (house method).** §6 of
  the notebook writes five predictions down before
  training: P1 the ordering survives; P2 both trained
  models improve on the rep's numbers, modestly; P3 the
  LSTM's edge over the frame head stays a few thousandths;
  P4 the mean baseline moves with the different validation
  road and is not graded as a model result; P5 T4
  extraction wall time is minutes, not hours. The metrics
  cell grades P1–P4 in code and prints the verdicts; P5
  is graded from the extraction cell's own printout. The
  graded verdicts ride into the summary JSON.
- **Full-log mean baseline, desk-computed.** Predict-the-
  mean needs no CNN, so its full-split value is already
  known: **0.1340** over the 1,590 full-run validation
  windows (float64 desk computation from the CSV; the
  notebook computes in float32, so expect agreement to
  tolerance, not digit-for-digit). It sits just under the
  rep's 0.15860 — consistent with P4: different road, not
  a model result.
- **Determinism — reproducible to tolerance:** seeds set
  (`torch.manual_seed(0)`), no cuDNN deterministic flags,
  exactly as the rep chose, and stated in the notebook.

## Verification performed

- **Notebook structure:** JSON parses; 19 cells; cell ids
  unique; no stored outputs; execution counts null. The
  assistance line at the top of this note and in the
  notebook's opening cell is byte-identical (verified by
  string comparison). Anonymization grep clean (no real
  company / site / street / town names).
- **Compile:** all 9 code cells extracted and
  `py_compile`d clean.
- **Dataset gate path:** no cached copy existed locally,
  so the archive was downloaded fresh in this environment
  from the pinned URL: **333,137,665 bytes, SHA-256
  matches the pinned value exactly**. In the smoke run
  below, the notebook's own gate cell then verified the
  file again and printed "Dataset verified: size and
  SHA-256 both match." The CSV was parsed end to end —
  8,036 rows, time order asserted, segment structure and
  the full-scale split counts measured (above).
- **Desk smoke run** (script + log kept in
  `hidden_files/transfer-full-scratch/`): the notebook's
  own code cells were executed in order, end to end, on
  CPU (torch 2.15.0+cpu / torchvision 0.29.2+cpu — the
  rep's desk versions) with the **real** ImageNet weights,
  under four documented adaptations:
  - (A1) DEVICE = cpu — the notebook's own device logic
    took its CPU branch; no GPU exists at the desk.
  - (A2) `FRAME_CAP` 600 instead of `None` — the
    notebook's own labelled fallback parameter, exercised
    exactly as designed; the setup cell printed its
    CPU-fallback warning in plain sight.
  - (A3) `BASE` redirected to the scratch dir, with the
    verified `data.zip` pre-placed so the gate cell ran
    verbatim (verify + unzip).
  - (A4) `EPOCHS` 15 → 2 (seam proof, not training
    quality — the rep's smoke used the same cut).
  Results:
  - Log cell on the real log at cap 600: 600 frames, 6 of
    7 segments among them, steering −0.326…0.578 on the
    cap, 63.5% near-straight on the cap.
  - Extraction (real weights, real images): features
    **(600, 2048)**; 558 s for 600 frames on this
    throttled VM (~0.93 s/frame — the measurement behind
    the CPU warning above). Cache written and asserted.
  - Split cell verbatim: cut at frame 480; train **457**
    sequences, val **102**; tensor shapes (457, 10, 2048)
    / (102, 10, 2048); all split asserts pass.
  - Training cell: both heads trained forward/backward;
    per-epoch losses fell (frame 0.02497 → 0.02122; LSTM
    0.13112 → 0.07940 over the 2 smoke epochs);
    `training_log.json` written.
  - Metrics + grading cell: three RMSEs computed and the
    prediction-grading block executed and printed its
    verdicts; plot PNG written; pack cell wrote
    `transfer_full_summary.json` and
    `transfer_full_outputs.zip` containing all five
    outputs (summary, metrics, training log, plot,
    feature cache).
  - **Smoke RMSEs — SMOKE NUMBERS, NOT the build's
    results** (cap 600, 2 epochs, CPU, 102 validation
    windows): predict-the-mean 0.07297, single-frame head
    0.20656, LSTM 0.07781. The frame head landing *above*
    the mean is an undertrained-smoke artifact (457
    windows, 2 epochs), and the grading verdicts printed
    at smoke settings are machinery checks only — no
    prediction is graded for real until the full run.
    The smoke run's job was the seam, and the seam held:
    gate → log → chop → features → windows → train →
    evaluate → grade → plot → pack, on the notebook's own
    code, with no cell edited beyond A1–A4.

## Gaps / open seams

- The notebook has **not** run at full scale anywhere:
  the 8,036-frame extraction, the 15-epoch training at
  6,396 windows, and the full-scale RMSE comparison
  happen on its first Colab run (T4 expected). That run
  is the seam this grade rests on, and it is also where
  predictions P1–P5 get their real grades.
- Runtime estimate for the Colab run: extraction
  single-digit to low-tens of minutes on a T4 (prediction
  P5 — an estimate carried from the rep's desk and Colab
  timings, not a measured full-scale run); training at
  ~6,400 windows is minutes more. The whole Run-all is
  expected well inside one Colab session.
- Colab's exact torch/torchvision versions at run time
  are unpinned (deliberately — Colab ships a matched
  pair; the notebook prints both at start). The desk used
  torch 2.15.0+cpu / torchvision 0.29.2+cpu.
- At full scale the stacked window tensors are ~525 MB
  (train) + ~130 MB (val) in float32 — comfortable in a
  Colab session's RAM and on a T4, and the notebook keeps
  the rep's stack-everything approach deliberately, so
  the code stays line-comparable with the rep's.

## Grade

**(b) — pieces checked, seam untested.** Every cell
compiles, the data path is verified byte-for-byte against
a fresh download, the full-scale split counts are
desk-computed from the real log with the notebook's own
logic, and the whole pipeline executed end to end at the
desk on the notebook's own code (real data, real weights)
through its own labelled fallback path. It becomes (a)
when the full run has executed in Colab and its zip comes
home with P1–P5 graded for real.
