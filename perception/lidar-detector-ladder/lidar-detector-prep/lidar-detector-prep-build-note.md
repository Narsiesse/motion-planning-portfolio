Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — Layer 7, notebook 1: detector data prep

Built Nov 26, 2026. Deliverables, in this folder (new files
only; the sibling builds were read, never modified):

- `lidar-detector-prep-local.ipynb` — the primary edition,
  for Narsiesse's Windows PC (the 3050 machine): 13 cells,
  `C:\content` work root + `prep-env` venv, following the
  stateful port's conventions
- `lidar-detector-prep-colab.ipynb` — the Colab twin:
  11 cells
- `lidar-detector-prep-build-note.md` — this file
- No explainer — written later, by design.

**The twin rule, verified at build time:** the two editions
share **10 core cells byte-identical** (intro, data,
acquisition, spec + functions, predictions, prep loop,
checker, summary) — diffed programmatically when the
notebooks were assembled. Only the environment/acquisition
wrapper cells differ: Colab's pip install + `/content`
root against the local edition's `py -3.12` venv setup +
`C:\content` root.

Layer 7 is where the pillars stack stops borrowing its
detector. Notebooks 1..6 of the stack graded the published
PointPillars model; Layer 7 trains a small centre-based
model of our own (pillars → pseudo-image → small CNN →
class + box heads, no anchors). **This notebook is only
the data prep for that training, plus the checker that
proves the prep.** Training is a later notebook and is not
in this build.

## What the prep does

For each of frames **000000–000299** of the KITTI object
training set — the accuracy build's slice, so the future
detector is graded on the same ground the borrowed one
was — it pillarizes the sweep on the sibling grid and
encodes the labels into centre-based targets, then
persists one artifact (`lidar_detector_prep.npz` +
`manifest.json`):

- **Pillarization** is the sibling contract verbatim:
  range x 0…69.12 m, y ±39.68 m, z −3…1 m; 0.16 m pillars;
  grid 496 × 432; the 10,000-pillar budget; over-cap
  frames take the cap fix's seeded uniform draw
  (`SAMPLE_SEED = 7`, fresh generator per frame) — the
  same thinning the stack's record describes.
- **Targets** per encodable label (Car / Pedestrian /
  Cyclist, centre in range; each carrying its KITTI
  moderate flag): a Gaussian heatmap splat at the centre
  cell in the class channel (radius from the box's smaller
  footprint side, σ = radius/3, stored sparsely — the
  dense map is exactly the scatter of the stored cells),
  and a per-object regression row at that cell: sub-cell
  offset, centre height, length, width, height, yaw as
  (sin, cos) plus yaw. Box parameters are derived from the
  label's eight corners after the accuracy build's
  camera→velodyne transform, and the encoder asserts the
  derived length/width/height reproduce the label file's
  own numbers before storing anything.
- **Split:** seeded permutation (`SPLIT_SEED = 7`), 240
  train / 60 validation frames; the manifest lists the
  frame ids on each side and the per-class counts.

**The checker is the heart of the build.** It reloads the
persisted artifact from disk, decodes a deterministic
sample of frames (every 10th, plus 000008) back into
boxes, and matches them against freshly parsed labels —
per class, greedy by centre distance, bars stated in
advance: centre distance ≤ 0.25 m and BEV IoU ≥ 0.90 (the
sibling polygon IoU). It also verifies every decoded
object's centre cell sits at heat exactly 1.0 in its class
channel, and that the stored (sin, cos) agrees with the
stored yaw. Any miss raises and stops the notebook.

## The census — taken before the build, and it changed it

Per the standing rule, the data was censused before the
notebook was designed (labels + calibration for all 300
frames; velodyne for a 9-frame sample including the
richest known frame):

- **Label census reproduces the accuracy build's counted
  answer key exactly** — Car 1,094 rows, Pedestrian 141,
  Cyclist 71 (Van 100, Truck 42, Misc 38, Tram 32,
  Person_sitting 14). In-range scored instances: **Car
  1,077, Pedestrian 141, Cyclist 71 — 1,289 objects**.
- **Same-cell same-class centre collisions: 0** in the
  slice. The regression store is per-object anyway, so a
  collision would cost the heatmap a peak, never a label.
- **The finding that redesigned the build:** the sibling
  pipeline's 32-point feature cap, applied at prep time,
  would have silently discarded **16.8%** of the points in
  kept pillars (9-frame sample: 80,474 of 478,550 points)
  — worst on the under-cap frames, whose near-field
  pillars are the densest. So prep stores **all** points
  of kept pillars, and the 32-point cap stays where the
  sibling architecture puts it: at feature-build time, as
  the training notebook's stated choice. The manifest
  records that the cap was not applied at prep.
- Occupied-pillar spot checks against the accuracy build
  agree: frame 000008 → 7,262 pillars (its prototype's
  count), frame 000250 → 9,960 (the accuracy run's
  under-cap maximum).

## Predictions — as written in the notebook, before the run

- **D1. Gates and census.** The labels pin verifies, the
  slice's label census reproduces the answer key above,
  and encoded objects total the 1,289 in-range instances.
- **D2. The cap bites the same frames.** Exactly **185 of
  300** frames exceed 10,000 occupied pillars and take
  the seeded sampling path — the accuracy build's skipped
  count, because the pillarization math is the same math.
- **D3. The checker is exact.** 100% of sampled labels
  recovered at the bars; worst centre error ≤ 0.01 m;
  worst matched IoU ≥ 0.99.
- **D4. Centre collisions are rare and harmless here.**
  Census count: 0. The regression store keeps every
  object regardless.
- **D5. Prep itself drops nothing.** Stored points equal
  in-range points minus pillar-sampling losses, exactly,
  on all 300 frames.
- **D6. Artifact size.** The compressed `.npz` lands in
  **110–180 MB** (census estimate: ~16M stored points,
  ~0.57 compression ratio measured on the sample).

## Desk verification — Nov 26, 2026

Environment: desk VM (Linux, x86_64, CPU), Python 3.12.3,
numpy 2.5.5, remotezip 0.12.6 — the sibling lidar builds'
desk environment. The delivered Colab edition's own cells
were executed end-to-end (nbconvert, fresh
`/content/lidar_detector_prep`, full 300-frame
configuration, no configuration changes); the delivered
files' cell sources were then verified identical to the
executed copy's, and both delivered notebooks carry no
stored outputs. Two executions, because the first one did
its job and caught two defects:

**First execution — two findings, both fixed, both
standing in this record.**

1. *A transcription typo in the checker's IoU code.* The
   sibling `_clip_polygon`'s `intersect` helper, copied
   into this notebook, dropped the subscripts on two
   coordinates (`p[0]` for `p1[0]` / `p2[0]`) and the
   checker cell died with `NameError` on its first IoU
   call. Fixed to the sibling text; every transcribed
   function was then diffed against the sibling originals
   programmatically — after the fix, all are identical
   apart from comments and one line wrap. (The prep loop
   had already completed and written its artifact before
   the checker stopped; nothing upstream was affected.)
2. *D1 missed by one object — and the miss was a
   definition, not noise.* Encoded Car came out 1,078
   against the predicted 1,077. Mechanism, measured: the
   notebook fenced on the true 3D centre (the 8-corner
   mean); the accuracy build — and the census — fence on
   the footprint centre. The two differ by a
   centimetre-scale pitch effect, and exactly one label
   in the slice straddles the fence between them: frame
   000276's Car, footprint centre x = 69.127 (out),
   3D centre x = 69.117 (in), 14.3 mm apart across the
   69.12 m fence. A full-slice scan confirmed it is the
   only straddler, and that no in-fence label's 3D centre
   falls off the grid. **Fix:** the fence now follows the
   accuracy build's definition (footprint centre), so
   this build's population is that build's population —
   the stored target centre remains the true 3D centre —
   and the encoder gained a loud assert that an in-fence
   label's centre cell is on the grid. This is a change
   record, not an edit to the prediction: D1 as written
   graded MISSED on the first run, and the re-run below
   is the fixed build's own run.

**Second execution (the fixed build, delivered
configuration): zero cell errors.**

- Pin gate passed (labels zip, size + SHA-256). Slice
  census reproduced: label totals exact, DontCare 610.
- **Encoded: Car 1,077, Pedestrian 141, Cyclist 71 —
  1,289 objects.** Split 240 train / 60 validation.
- **185 of 300 frames** over the pillar cap took the
  seeded sampling path. Points: 17,820,290 in range,
  2,925,348 lost to pillar sampling, **14,894,942
  stored** — the D5 identity exact. Pillars stored
  2,708,406; heatmap cells 91,791.
- **The checker, on 31 frames: Car 86/86, Pedestrian
  10/10, Cyclist 3/3 matched — worst centre error
  0.000000 m, worst matched IoU 1.000000.** The decode is
  exact, not merely inside the bars: the bars were set
  where a coding slip cannot pass, and the run landed at
  the rounding floor of float32.
- **Artifact: 143,648,827 bytes** (SHA-256
  `9350bf3f…7eaa`), inside the D6 band; outputs zip
  139,338,443 bytes with exactly the promised contents
  (`.npz`, `manifest.json`, summary JSON).
- **Timing, load separate from compute, this desk:**
  cold acquisition fetched 573 MB of frames plus labels
  and calibration over ~13 minutes of the first
  execution's wall (network time to the S3 mirror); on
  the verification re-run the cached acquisition recorded
  5.4 s. Prep loop 38.9 s CPU; checker 0.2 s.

**Prediction grades on the fixed build's run, as printed
by the notebook's own summary cell:** D1 gates + census —
HELD. D2 cap frames == 185 — HELD. D3 checker exact —
HELD. D4 collisions — the census count is 0; nothing to
keep, nothing lost. D5 prep drops nothing — HELD. D6
artifact 143.6 MB in the 110–180 MB band — HELD. The
first run's D1 miss stands above, unedited, with its
mechanism and its fix.

Desk scratch (census script and data sample, builder
scripts, the executed notebook, the run's outputs zip,
manifest and summary) is retained in the goal's
`hidden_files/lidar-detector-prep-scratch/`.

## Gaps / open seams — stated without varnish

- **The local edition's Windows wrapper is untested at
  the desk.** The desk is Linux; the local edition's
  `py -3.12` / venv shell cells and its `C:\content` root
  cannot execute here. What the desk run proves is the
  **core** — byte-identical in both editions — in the
  Colab edition's delivered configuration. The local
  wrapper follows the stateful port's conventions, whose
  seams (host vs venv imports, path spelling) are named
  in its own setup markdown, but its first run is
  Narsiesse's, on his machine, like every local port's.
- **Yaw is the length axis, in fixed corner order.** The
  derived yaw is the box's length-axis angle in the
  velodyne plane, deterministic from the label; the
  checker proves the round trip under that convention.
  Whether a given box's stored yaw points at the
  vehicle's front or rear follows the label file's own
  corner convention uniformly — a training notebook that
  needs a direction bit must add it the way the sibling
  decode does (a direction classification), not read it
  into this angle.
- **The artifact is the dataset, and it is not small.**
  The outputs zip carries the full `.npz` (143.6 MB).
  The small file to send back for a verification
  pass is `lidar_detector_prep_summary.json`; the zip
  itself moves by the slower road.
- **No training happened here.** Nothing in this build
  says the future model will be any good — it says the
  targets it will learn from decode back into the labels
  they came from. That is the claim, and it is the whole
  claim.
- **Timing is this desk's.** Acquisition is network time
  to the S3 mirror; the loop and checker are CPU time on
  this VM. Both are reported separately in the summary,
  as the standing rule requires, and neither is promised
  to reproduce on another machine.

## Grade

**(a) — ran it here, output in hand**, for the shared
core in the Colab edition's delivered configuration: the
full 300-frame slice executed end-to-end at the desk with
zero cell errors, the pin gate passed, the checker exact
(100% round-trip at the rounding floor), all six
predictions graded by the notebook's own summary cell,
and the delivered files verified identical to the
executed copy. The one seam the grade does not cover is
named in the gaps above: the local edition's Windows
wrapper cells are untested at this desk — its core is
byte-identical to the core that ran, and its first run
is Narsiesse's, on his machine.

## Change record — Nov 26, 2026, local-edition kernel pin (F6)

- **What broke:** on the user's PC the local edition repeatedly died at the acquisition cell with `ModuleNotFoundError: No module named 'numpy'`, even after the setup cell had installed numpy 2.5.5 into `prep-env` and the server was relaunched from the venv.
- **Root:** the delivered notebook's metadata named the generic `python3` kernelspec. On that machine `python3` resolves to a Python without numpy, and an already-open notebook keeps its stored kernel — server relaunch and kernelspec registration alone did not switch the running kernel.
- **Change:** local edition only — notebook metadata kernelspec pinned to the registered `prep-env` kernelspec (`Python (prep-env)`), so the file opens on the right kernel by itself. Metadata only; all 13 cells byte-identical, core untouched. Assistance: Beulah (diagnosis from the user's screenshots; the venv, its packages, and the kernelspec were all verified present before the pin).
- **Result/test:** desk-side — metadata re-read after the edit shows `prep-env`; the user's re-run on the pinned file is the closing test.
- **Addendum (same evening):** the pinned file still met the old session on his PC (an already-open notebook session keeps its kernel and autosaves its state back over the file), so the run vehicle was changed: `lidar-detector-prep-run.py` — the local edition's core cells verbatim (BASE, acquisition, encoding, prep loop, checker, summary/pack) with an interpreter banner — run directly by `prep-env`'s python (`-u`, unbuffered). The command-line test on his machine had already proven that interpreter imports numpy 2.5.5. The notebook remains the artifact of record; the script is the local run vehicle for this run. Desk check: script compiles; cell sources taken programmatically from the delivered notebook.
- **Colab twin run verified (Nov 26, 2026, 16:19):** his Colab summary filed at `colab-outputs-nov26/lidar_detector_prep_summary.json` (Linux, Python 3.13.18). Every figure matches the desk record exactly: encoded Car 1,077 / Pedestrian 141 / Cyclist 71; label census identical; 185 frames cap-sampled; points stored 14,894,942 / dropped 2,925,348 / in-range 17,820,290; split 240/60; checker 31 frames, Car 86/86, Pedestrian 10/10, Cyclist 3/3, worst centre 3.3e-09 m, worst IoU 0.99999984; artifact 143,648,827 bytes, SHA-256 `9350bf3f011221bf93bab2dcbcb9096cd172cb08798c4a45e614b9a100527eaa`. The PC run (run of record, via the script vehicle) remains to land; its summary's hash cross-checks against this full digest.
- **PC run of record finished (Nov 26, 2026, 16:30, via the script vehicle):** his screenshot shows all 31 check frames matched; Car 86/86, Pedestrian 10/10, Cyclist 3/3 (all rate 1.0000); worst centre error 0.000000 m, worst matched IoU 1.000000; CHECKER PASSED; predictions D1/D2/D3/D5/D6 HELD (D4 per build note); PREP DONE; outputs zip 139,338,578 bytes in `C:\content\lidar_detector_prep`. Formal closure waits on his summary JSON's artifact hash matching the Colab full digest.
- **Colab artifact byte-verified (Nov 26, 2026, 16:31):** the full outputs zip was pulled from the user's Google Drive (139,338,447 bytes) into `colab-outputs-nov26/`. The npz inside hashes to `9350bf3f011221bf93bab2dcbcb9096cd172cb08798c4a45e614b9a100527eaa` — exactly the digest the Colab summary claims and the desk record carries; the zipped summary is byte-identical to the one sent by chat. Colab arm closed at the byte level, not just the summary level.
- **CLOSED grade (a) ALL THREE SIDES (Nov 26, 2026, 16:39):** his PC member digest printed `736e4ce90d3a3273223c39895d2af25f40c2122dae6579be0bdc3468bb66677d`, identical to the desk-computed digest over the Colab artifact's 11 members. The PC whole-file hash (`c152bcfd…`) differs from desk/Colab (`9350bf3f…`) because the npz zip container's compression stream is platform-written; every array inside is bit-identical, and every summary figure matches, including the checker's worst centre error to 16 digits. **Lesson banked: for npz artifacts, record the member digest in the summary alongside the file hash — the member digest is the portable identity; the file hash is platform-sensitive.** Layer 7 notebook 1 (data prep) is complete: desk, Colab, and the user's PC (run of record) all reproduce the same dataset.
