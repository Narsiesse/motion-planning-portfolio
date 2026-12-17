# Beam-thinning — build note

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

**What this is.** Rung 8 took the rung 4 detector somewhere it wasn't
trained — nuScenes-mini — and Car recall fell from 0.492 to 0.033.
That trip bundled three changes into one: a different sensor (32
beams against KITTI's 64), different cities, and a different answer
key. A bundled failure cannot say which dial caused it. Lever 1
(the union re-grade, its own build) prices the answer key. **This
build prices the sensor — alone.** Same pinned rung 4 checkpoint,
same KITTI validation frames (the frozen split's 1,496), same
labels, same Layer 3 grading. One thing changes: each frame's
64-beam scan is thinned to a simulated 32-beam scan by dropping
alternate beam rings, and the identical machinery grades both arms.

- Notebook: `lidar-beam-thinning-local.ipynb` (20 cells, kernel
  `prep-env`)
- Work root on his PC: `C:\content\lidar_detector_fullscale` — the
  fullscale build's own folder; every input is already there from
  the rung 4 run. Nothing is downloaded, nothing is trained.
- Outputs: `lidar_beam_thinning_summary.json` +
  `lidar_beam_thinning_outputs.zip` (summary + per-frame CSV), in
  the same work root.

## What changed / what did not

**Changed — exactly one thing.** Before pillarizing, each
validation frame's points are assigned to recovered beam rings and
every second ring (positions 0, 2, 4, …, 62 of the
sorted-by-elevation list) is kept, the rest dropped. The thinned
arm consumes that subset through the identical pipeline.

**Not changed.** The checkpoint (file SHA-256
`c37fa8eb…f9`, member digest `862e2ab8…4d`, 122,187 params — all
three gated in the notebook), the frame population (the artifact's
`split == 1` positions: 1,496 frames, 5,874 Car / 891 Pedestrian /
321 Cyclist encoded labels, gated against the run of record), the
ground truth (the artifact's own encoded rows via the fullscale
build's `gt_entries`, never re-parsed), prep's `pillarize`, the
feature computation, the delivered decoder (0.05 floor, top-k 150,
NMS 0.5), the Layer 3 grade (0.30 reference + stack picks Car 0.40
/ Pedestrian 0.35 / Cyclist 0.40, IoU 0.5 and 0.7, all + moderate),
and every threshold. Cloned machinery is byte-identical to the
fullscale local notebook's cells — the builder extracted
`pillarize`, the whole grading cell, the whole model cell, the
checkpoint-load cell, the grade functions and the frame-slice
helper from the source files and asserted each span survives
verbatim in the delivered notebook.

One load-bearing detail, stated plainly in the notebook: the
32-point pillar cap's seeded draw uses the pillar's **global**
index (`SEED * 1000003 + s + j`, s = the frame's pillar start in
the artifact) — the fullscale feature build's form, the one that
produced the gated numbers. The sequence-00 / rung 8 path used the
frame-local index; this build deliberately follows the feature
build, because the reproduction gate is graded against Part A's
val numbers.

## The ring method + its fence

KITTI `.bin` points carry no ring id. Rings are recovered from
elevation angle, `atan2(z, sqrt(x² + y²))`, in two steps:

1. **Calibrate once, on the validation population itself.** All
   1,496 frames' elevations are histogrammed together (0.02°
   bins); a Gaussian-smoothed greedy peak pick (highest peak,
   suppress ±0.18°, repeat) takes exactly 64 centres, asserted.
   No labels are involved, and the full arm never touches rings.
2. **Assign per frame** by nearest centre; thin by ring parity.

**Deviation from the original brief, with the evidence.** The
brief specified per-frame tolerance clustering into 64 bands.
Desk tests on real raw KITTI frames (the prep census copies)
showed that cannot work: neighbouring rings' elevation
distributions overlap — range noise at close range is wider than
the ~0.4° ring spacing — so a gap split of one frame's sorted
elevations finds 1–7 clusters, never 64. The
aggregate-calibration + nearest-centre assignment above is the
replacement, and it was validated on those same real frames
before the build was written: over 9 census frames the pick found
exactly 64 centres (spacings 0.20–1.00°, the HDL-64's lattice
shape, including the ~1° block-boundary gap); per frame, all 64
rings populated (min ring 874 points, median ~1,800), and
even-ring thinning kept 47.6–49.1% of points. On his run, the
summary records the recovered centres, the count of frames with
all 64 rings, any deviating frame ids, and the kept fraction —
the recovery is measured in the open, not assumed.

**The fence.** This simulates 32-beam *vertical sampling
density*. A real VLP-32's exact beam pattern and field of view
differ (its beams are not simply KITTI's even rings). The build
isolates sampling density, not the nuScenes sensor itself.

## The reproduction gate

The full arm must equal the rung 4 run of record **exactly** —
the expectations are embedded in the summary cell from the filed
summary (never hand-typed): all 12 reference rows
(`grade_at_ref`: IoU 0.5/0.7 × all/moderate × 3 classes — e.g.
IoU 0.5, all, Car: TP 3,834 / FP 110,850 / FN 2,040, P 0.033431,
R 0.652707), all 6 val stack-picks rows, and the decoded total at
0.30 (166,551). Counts and precision/recall must match as exact
values; the summary carries `reproduction_gate.rows` (one boolean
per row) and `all_passed`. A failed gate is a finding about this
build's seam, not about the sensor.

## Predictions — written before the run, graded in the summary

- **B1 — the sensor's share is real but a minority.** Car recall
  @0.30 / IoU 0.5 (all) drops under thinning but stays ≥ 0.40
  (full arm: 0.6527; rung 8's cross-dataset figure: 0.033).
- **B2 — small classes pay proportionally more.** Pedestrian
  recall's relative drop under thinning is at least 1.5× Car's
  relative drop.
- **B3 — the flood is not a density artefact.** Car precision
  @0.30 / IoU 0.5 (all) stays within ±30% relative of the full
  arm's 0.033431.

## Run instructions

Prerequisites (all already true on the PC that ran rung 4):

- `C:\content\lidar_detector_fullscale\` holds
  `lidar_detector_fullscale.npz`,
  `lidar_detector_fullscale_checkpoint.pt`, and `frames\` with
  the validation `.bin` files — the notebook's gate stops with a
  named message if any is missing.
- The shared venv `C:\content\prep-env` (torch 2.7.1 + cu126)
  exists.
- Disk: outputs are small (summary + CSV + zip, a few MB); the
  run reads the existing ~13 GB artifact's small members and the
  frame files — no new bulk storage.

Steps:

1. Place `lidar-beam-thinning-local.ipynb` in `C:\content\` (or
   anywhere — it takes its work root from the cell below, not
   from its own location).
2. Run the notebook's setup cell once. It is idempotent; on the
   rung 4 machine it is a no-op.
3. Launch the Jupyter server from the venv, in its own terminal
   window (leave that window open — closing it kills the
   server):

   ```
   cd C:\content
   ```

   ```
   C:\content\prep-env\Scripts\python.exe -m jupyter notebook
   ```

4. Open `lidar-beam-thinning-local.ipynb`, confirm the kernel is
   **prep-env**, and **Run All**.
5. The run prints progress per arm (calibration, then full, then
   thinned, in 100-frame steps). Budget on the order of one to
   two hours on the 3050 (estimate, from rung 4's Part A/B stage
   timings — two inference passes over 1,496 frames plus the
   grade).
6. When it prints DONE, send back
   `lidar_beam_thinning_summary.json` from
   `C:\content\lidar_detector_fullscale\`.

## The three checks

1. **Desk smoke — grade (a) for the seams covered.** A fixture
   work root (three real raw KITTI frames — prep census copies of
   000000 / 000001 / 000008 — a hand-built minimal artifact whose
   object rows decode back to their planted centres exactly, and
   a seed-7 random-init checkpoint minted by the delivered
   notebook's own model code) was executed end-to-end with zero
   error cells: data gate, ring calibration (exactly 64 centres
   from the 3-frame aggregate), the four checker proofs, both
   inference arms, both grade tables, the summary + zip. The
   checker proves the thinner directly: on a synthetic 64-ring
   frame planted at the calibrated centres, assignment recovers
   every planted ring and thinning keeps exactly the 32 even
   rings; a planted box survives whole on a kept ring and is
   removed whole on a dropped ring. Smoke grade numbers are
   meaningless by construction (random weights) — the gate reads
   false on the fixture, as it must, and the summary records
   `smoke_mode: true`.
2. **Fresh-empty-directory seam test — grade (a).** The same
   smoke was executed twice, in two independent fresh
   directories, each building its fixture from nothing; both
   completed with zero error cells and identical structure.
3. **Instruction audit — done.** The run instructions above were
   checked against the notebook's own cells: the setup cell
   creates exactly the folder and venv named, the work-root cell
   defaults to `C:\content\lidar_detector_fullscale`, the data
   gate names every file the later cells read (artifact,
   checkpoint, `frames\*.bin`), the kernel pin is `prep-env`,
   and the output filenames in the instructions are the
   summary cell's own.

**Real-data seam — grade (b), honestly.** The full-arm
reproduction seam (this notebook's re-pillarized inference vs
rung 4's disk-feature grade) is exercised only by his run: the
machinery is byte-identical and the cap seed follows the feature
build's global form, so exact reproduction is expected — and the
embedded gate is what proves it, closing the build to (a) on
both sides. The ring recovery's behaviour on real KITTI frames
*was* desk-checked (see the method section: 9 real frames, 64/64
rings populated, ~48% kept); the full 1,496-frame census is
reported by his run's summary.

## Deviations from the brief

- **Ring recovery method** (above): per-frame tolerance
  clustering was replaced by aggregate calibration +
  nearest-centre assignment, on desk evidence that the brief's
  method cannot separate KITTI's rings. The brief's intent —
  deterministic recovery, recovered counts printed and fenced —
  is preserved and strengthened (the calibration is asserted at
  exactly 64 and the per-frame census is in the summary).
- The work-root cell carries one extra line over rung 4's: a
  `BT_BASE` environment override, present only so the desk seam
  tests can point the notebook at a fixture directory. Unset —
  every real run — it is rung 4's folder exactly.
- The desk smoke executes a copy whose Windows setup cell is
  blanked (its `!` cmd lines cannot run on the Linux desk); the
  delivered notebook is untouched.
