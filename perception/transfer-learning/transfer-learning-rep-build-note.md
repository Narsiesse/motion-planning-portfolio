# Build note — transfer-learning LSTM rep notebook

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 21, 2026; fix pass Nov 22, 2026 (below).
Deliverable: `transfer-learning-lstm-rep.ipynb` (18 cells:
9 markdown, 9 code), in this folder, plus the explainer
`transfer-learning-explainer.md` added by the fix pass.

## What it is

A small-scale reproduction of the "third-place recipe" from
MIT 6.S094 Lecture 4 (Fridman), transcript-verified: the
third-place finisher in the Udacity steering competition took
a large CNN pretrained on ImageNet, chopped off its final
layer, took its ~3,000 features, and fed them to an LSTM
(sequence length 50) to predict steering from image sequences.

The notebook rebuilds that recipe at rep scale: frozen
ResNet50 (ImageNet weights, `fc` replaced with `Identity`) →
features extracted once per frame and cached to `features.npz`
→ sliding 10-frame windows → a small LSTM (hidden 128, 1 layer)
+ linear head → steering-angle regression. It is labelled a
learning rep in its own opening markdown; every number it
produces is a small-subset number, never comparable to
competition results.

Style follows the `../../benchmarks/autoe2e-capstone/` notebooks: loud early GPU gate
(assert stops Run-all on a CPU runtime), numbered sections,
plain-language markdown before each code cell, and a final
cell that writes a summary JSON mirroring the printed numbers
and zips all outputs (`transfer_learning_outputs.zip`:
summary, metrics, training log, plot, feature cache).

## Data — source, provenance, licence

- **Dataset:** Udacity's recorded driving dataset (the data
  Udacity published for its self-driving behavioural-cloning
  project): a human-driven car, three cameras, every frame
  logged with steering / throttle / brake / speed.
- **Download (verified from this environment, Nov 21):**
  `https://d17h27t6h515a5.cloudfront.net/topher/2016/December/584f6edd_data/data.zip`
  — 333,137,665 bytes, SHA-256
  `7ca6aba7f72df475de32959b3b7a5a825b345c94307e715639dc2a13eb61dd0c`.
  The notebook re-downloads from this URL and asserts both
  size and SHA-256 before unzipping; on a failed download it
  raises with the link and instructions. No data is faked or
  substituted anywhere.
- **Contents, inspected at the desk:** `data/driving_log.csv`
  (8,036 rows + header; columns center, left, right, steering,
  throttle, brake, speed) and flat `data/IMG/` with 8,036
  center + 8,036 left + 8,036 right JPEGs, 320×160 RGB. The
  notebook uses the center camera only.
- **Label check:** steering runs −0.94…1.00 over the full log
  (float, one value per frame, in time order — timestamps are
  embedded in the image filenames). ~55% of frames are
  near-straight (|steering| < 0.01), which is stated in the
  notebook because it makes the predict-the-mean baseline a
  real hurdle.
- **Licence, stated honestly:** Udacity distributes this
  archive publicly for its self-driving coursework; the
  archive contains no licence file of its own. The notebook
  says exactly that and claims no more. Personal learning use.
- This is the historically faithful family of data (Udacity's
  own steering data for its self-driving programme), though
  not the competition's exact CH2 archive, whose distribution
  is split-file and unreliable to fetch; the behavioural-
  cloning log is a single direct download and carries the same
  fields the recipe needs (image sequence + steering truth).

## Design decisions

- **Backbone:** torchvision ResNet50, `IMAGENET1K_V2` weights,
  official `weights.transforms()` preprocessing. Feature
  dimension actually produced: **2,048** (asserted in the
  notebook). Fridman's ~3,000 belonged to a different, larger
  backbone; the notebook states ours plainly and makes no
  equivalence claim beyond the recipe.
- **Extract once, cache to disk:** features are computed in a
  single pass (batch 64) and saved as float32 npz (~33 MB for
  4,000 frames); both trained models consume the cache, so
  retraining never re-runs the CNN.
- **Subset cap:** first 4,000 of 8,036 frames in time order.
  Feature extraction is the slow step; the cap keeps the full
  Run-all to an estimated well under an hour on any GPU
  (desk CPU extracted 128 frames in ~55 s; GPU extraction of
  the capped 4,000 is expected to take minutes — an estimate
  from those desk timings, not a measured Colab run).
- **Hardware requirement — any GPU, stated plainly:** the
  notebook is pure FP32, so any GPU runs this rep; a T4
  works, slower. The gate asserts only
  `torch.cuda.is_available()`. No BF16 or compute-capability
  requirement applies to this notebook — it is a filler rep,
  meant to run on whatever GPU session is open. (An earlier
  draft's framing implied an L4-class expectation left over
  from an early BF16 gate design; the fix pass removed that
  framing from the notebook and from this note.)
- **Determinism — reproducible to tolerance:** seeds are set
  (`torch.manual_seed(0)`), but no cuDNN deterministic flags
  are set. That is the fix pass's chosen branch: stating
  "reproducible to tolerance, not bit-for-bit" in the
  notebook and here, rather than setting the flags, to
  avoid Colab friction.
- **Feature cache check:** on a cache load the notebook
  asserts the cached steering values match the current
  data's steering value for value, in addition to the
  existing feature-shape assert — a right-shaped cache of
  the wrong data no longer passes silently.
- **Sequences:** length 10 (~1 s at the log's ~10 fps), target
  = last frame's steering. The original used 50; with ~4,000
  frames, 50-frame windows would leave too few near-independent
  sequences. The notebook says this.
- **Split — by time, never shuffled:** one cut at 80% of the
  frames used; windows built separately per side and only
  inside recording segments (gaps > 0.5 s — the log has 7
  segments, the longest gap ~80 s), so no window crosses a
  gap or the cut, and no frame appears in both sets. Where
  the cut falls inside one long recording, the first
  SEQ_LEN−1 validation frames are dropped as a guard.
- **Evaluation — the lesson is the comparisons:** (1)
  predict-the-mean RMSE, (2) single-frame linear head on the
  same features (snapshot model), (3) the LSTM, all on the
  same 782 validation windows; plus a predicted-vs-actual
  plot over the longest validation run, saved to the zip.
  Training: MSE, Adam lr 1e-3, batch 128, 15 epochs, per-epoch
  losses saved to `training_log.json`.

## A finding from the desk smoke test (fixed before delivery)

The first version of the split cell assigned **whole segments**
to train/val. Run against the real log, it produced an empty
validation side and its own assert stopped the run — because
in the first 4,000 frames the segments are five fragments of
1–26 frames plus one stretch of 3,969, so whole-segment
assignment cannot form an 80/20 split at all. The cell was
rewritten to the single-time-cut design above (with the
guard), the notebook text was updated to match, and the
notebook carries a comment recording why. Re-verified after
the fix (below).

## Verification performed

- **Notebook structure:** JSON parses; 18 cells (16 at the
  original build, plus the §2 and §8 markdown heading cells
  added by the fix pass so the notebook's §2/§8 references
  point at headings that exist); cell ids unique; no stored
  outputs; execution counts null. Re-verified after the fix
  pass, including `py_compile` of all 9 code cells.
- **Compile:** all 9 code cells extracted and `py_compile`d
  clean.
- **Dataset:** downloaded in full from this environment;
  byte size and SHA-256 match the values pinned in the
  notebook; archive listing and one image inspected
  (320×160 RGB JPEG); CSV parsed end to end — 8,036 rows,
  steering range and segment structure measured, not assumed.
- **Desk smoke test** (script + logs kept in
  `hidden_files/transfer-learning-scratch/`): the notebook's
  own cells were executed against the real data with three
  documented adaptations — (A1) CPU instead of GPU (no GPU at
  the desk), (A2) feature extraction run on the first 128 real
  frames with the **real** ImageNet weights (downloaded fine),
  downstream cells fed synthetic random features of the true
  (4000 × 2048) shape so the logic ran at real scale cheaply,
  (A3) training cut to 2 epochs / 800 windows. Results:
  - Cell 5 verbatim on the real log: 4,000 frames used,
    6 segments among them, steering −0.924…1.000 on the cap.
  - Cell 7: chopped ResNet50 → features **(128, 2048)** —
    the CNN-chop → features seam proven on real images with
    real weights.
  - Cell 9 (fixed version) verbatim: cut at frame 3,200;
    train 3,177 sequences, val 782; tensor shapes
    (3177, 10, 2048) / (782, 10, 2048); all split asserts pass.
  - Cells 11–13, 15: both heads trained forward/backward,
    three RMSEs computed, plot PNG written, summary JSON
    printed, zip packed with all five outputs.
  - The smoke run's model RMSEs are **pipeline outputs only**
    (synthetic features carry no steering signal) and are not
    results. One smoke number is real: predict-the-mean RMSE
    0.1587, computed from the true validation steering values.

## Gaps / open seams

- The notebook has **not** run end-to-end on a GPU: the full
  4,000-frame extraction, the 15-epoch training at full window
  count, and the real-features RMSE comparison happen on its
  first Colab run. That run is the seam this grade rests on.
- Colab's exact torch/torchvision versions at run time are
  unpinned (deliberately — Colab ships a matched pair; the
  notebook prints both at start). The desk used torch
  2.15.0+cpu / torchvision 0.29.2+cpu.
- Runtime estimate (well under an hour on any GPU; a T4
  works, slower — pure FP32, no BF16/capability requirement)
  is an estimate from the desk timings, not a measured
  Colab run.

## Fix pass (Nov 22, 2026)

- AI-assistance line added verbatim at the top of this note
  and in the notebook's opening cell.
- The notebook's opening cell now states the grade — (b),
  pieces checked, seam untested — and names the untested
  remainder (the first full GPU run), matching this note.
- GPU wording made consistent everywhere: pure FP32, any
  GPU runs it, a T4 works slower, no BF16/capability
  requirement. No compute-capability assert was added —
  documenting reality was the chosen branch.
- "Well under an hour" qualified as an estimate in the
  notebook (opening cell and the subset-cap comment) and in
  this note.
- Determinism: "reproducible to tolerance" stated in the
  notebook (§6) and in Design decisions above; cuDNN
  deterministic flags deliberately not set.
- §2 and §8 markdown heading cells added so every section
  reference in the notebook resolves (16 → 18 cells).
- Cache-load assert added: cached steering must match the
  current data, not just the feature shape.
- Explainer created in this folder
  (`transfer-learning-explainer.md`), matching the sibling
  explainers' format; its explain-back section is questions
  only, no answers.
- No verified number changed: dataset pin 333,137,665 bytes
  and its SHA-256, 8,036 rows, split counts train 3,177 /
  val 782 sequences, and predict-the-mean RMSE 0.1587 all
  stand as built.

## Grade

**(b) — pieces checked, seam untested.** Every cell compiles,
the data path is verified byte-for-byte, the chop → features
→ windows → train → evaluate → pack chain executed at the
desk on the notebook's own code, and the one real bug that
execution exposed (the split) was fixed and re-verified. It
becomes (a) when it has run end-to-end in Colab and its zip
comes home.

## Completion addendum — Nov 22, 2026

Ran end-to-end in Colab on a Tesla T4 (FP32, as designed) and verified at the desk from the run's own files — grade (a). 782 validation windows. Predict-the-mean RMSE 0.15859681732578376; single-frame head 0.14153924895112122; LSTM sequence 0.13681238920108757 — the recipe's ordering reproduced: sequence beats frame beats mean. Training log shows real training (frame-head train MSE 0.01517 -> 0.00536 over 15 epochs). Outputs in run-outputs-nov22/ (metrics, summary, training log). The full 33 MB outputs zip (mostly features.npz) exceeds the chat transfer limit and stays on his Mac; the number-bearing files are home and verified.
