# The return trip — build note

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

**What this is.** Rung 8 took the rung 4 detector somewhere it wasn't
trained — nuScenes-mini — and Car recall fell from 0.492 to 0.033.
Lever 1 priced the answer key (innocent: 3 boxes in 132). Beam-thinning
prices the sensor alone. Lever 2 is the repair: the same detector,
fine-tuned on nuScenes-mini's own training scenes. **This build is the
return trip.** Lever 2's fine-tuned weights come home to KITTI and are
graded on the exact population the original weights were measured on —
rung 4's frozen validation split — by the identical machinery, in the
same run as the original weights graded the same way. Arm B minus
Arm A, per class, is what adapting to the new world cost the old one.

- Notebook: `lidar-return-trip-local.ipynb` (21 cells, kernel
  `prep-env`)
- Work roots on his PC: `C:\content\lidar_detector_fullscale`
  (rung 4's folder — artifact, original checkpoint, `frames\`; the
  outputs are written here) and `C:\content\lidar_nuscenes_mini`
  (lever 2's folder — the fine-tuned checkpoint is read from there).
  Nothing is downloaded and nothing is trained.
- Outputs: `lidar_return_trip_summary.json` +
  `lidar_return_trip_outputs.zip` (summary + per-frame CSV), in
  `C:\content\lidar_detector_fullscale`.

## What changed / what did not

**Changed — exactly one thing between the arms.** The weights. Arm A
loads the pinned rung 4 checkpoint; Arm B loads lever 2's stage-2
output, `lidar_nuscenes_finetune_checkpoint.pt`, into a second instance
of the identical architecture. Everything else is shared: the same
1,496 validation frames, the same artifact ground truth, the same
pillarize, the same feature computation, the same decoder, the same
thresholds, the same Layer 3 grade.

**Not changed.** The original checkpoint (file SHA-256 `c37fa8eb…f9`,
member digest `862e2ab8…4d`, 122,187 params — all three gated in the
notebook), the frame population (the artifact's `split == 1`
positions: 1,496 frames, 5,874 Car / 891 Pedestrian / 321 Cyclist
encoded labels, gated against the run of record), the ground truth
(the artifact's own encoded rows via the fullscale build's
`gt_entries`, never re-parsed), prep's `pillarize`, the delivered
decoder (0.05 floor, top-k 150, NMS 0.5), the Layer 3 grade (0.30
reference + stack picks Car 0.40 / Pedestrian 0.35 / Cyclist 0.40,
IoU 0.5 and 0.7, all + moderate), and every threshold. Cloned
machinery is byte-identical to the source notebooks' cells — the
builder extracted `pillarize`, the whole grading cell, the whole
model cell, the checkpoint-load cell, the contract, the grade
functions and the frame-slice helper from the fullscale and rung 8
files and asserted each span survives verbatim in the delivered
notebook.

The load-bearing detail, stated plainly in the notebook: the 32-point
pillar cap's seeded draw uses the pillar's **global** index
(`SEED * 1000003 + s + j`, s = the frame's pillar start in the
artifact) — the fullscale feature build's form, the one that produced
the gated numbers. The gate grades Arm A on exactly this.

## The two checkpoints and their identities

- **Arm A — the original.** Gated against the run of record: file
  SHA-256 `c37fa8eb54f2…e32f9` and member digest `862e2ab8…4d`,
  enforced in the notebook; 122,187 params.
- **Arm B — the fine-tuned.** Lever 2's file carries no pin — it did
  not exist before lever 2 ran — so the notebook gates on existence,
  loads it strict (same keys, same shapes, same 122,187 params, or
  the load fails), and computes and prints both of its identities:
  file SHA-256 and member digest. Both are recorded in the summary,
  and lever 2's own summary records the same file's SHA-256, so the
  two runs cross-check by file identity alone.
- **The arms must not be the same weights twice.** The checker proves
  the two files' SHA-256s differ and their member digests differ. If
  lever 2's save never happened, or the wrong file was placed, this
  proof fails loudly instead of grading Arm A twice and calling it a
  finding.

**If lever 2 has not run yet**, the fine-tuned file is absent and the
notebook stops in section 1 with `FINETUNED_CHECKPOINT_NOT_FOUND` —
a named gate, with the instruction to run the fine-tune first. That
is the designed behaviour, verified at the desk (check 2 below).

## The reproduction gate

Arm A must equal the rung 4 run of record **exactly** — the
expectations are embedded in the summary cell from the filed summary
(never hand-typed): all 12 reference rows (`grade_at_ref`: IoU
0.5/0.7 × all/moderate × 3 classes — e.g. IoU 0.5, all, Car: TP 3,834
/ FP 110,850 / FN 2,040, P 0.033431, R 0.652707), all 6 val
stack-picks rows, and the decoded total at 0.30 (166,551). Counts and
precision/recall must match as exact values; the summary carries
`reproduction_gate.rows` (one boolean per row) and `all_passed`. A
failed gate is a finding about this build's seam, not about the
fine-tune.

## Predictions — written before the run, graded in the summary

- **R1 — adaptation costs something, not everything.** Fine-tuned
  Car recall @0.30 / IoU 0.5 (all) drops below Arm A's 0.6527 but
  stays **≥ 0.45**.
- **R2 — the flood habit survives the trip.** Fine-tuned Car
  precision @0.30 / IoU 0.5 (all) stays within **±50% relative** of
  Arm A's 0.033431.
- **R3 — no free transfer back.** Pedestrian recall on KITTI does
  **not** improve (Arm B ≤ Arm A at the same reference row): the
  nuScenes pedestrian lesson does not transfer back for free.

## Run instructions

Prerequisites (all already true on the PC that ran rung 4 **and**
lever 2):

- `C:\content\lidar_detector_fullscale\` holds
  `lidar_detector_fullscale.npz`,
  `lidar_detector_fullscale_checkpoint.pt`, and `frames\` with the
  validation `.bin` files — the notebook's gate stops with a named
  message if any is missing.
- **Lever 2 has completed on this PC**, so
  `C:\content\lidar_nuscenes_mini\lidar_nuscenes_finetune_checkpoint.pt`
  exists. If it does not, this notebook stops with
  `FINETUNED_CHECKPOINT_NOT_FOUND` — run the fine-tune first.
- The shared venv `C:\content\prep-env` (torch 2.7.1 + cu126)
  exists.
- Disk: outputs are small (summary + CSV + zip, a few MB); the run
  reads the existing ~13 GB artifact's small members and the frame
  files — no new bulk storage.

Steps:

1. Place `lidar-return-trip-local.ipynb` in `C:\content\` (or
   anywhere — it takes its work roots from the cells below, not
   from its own location).
2. Run the notebook's setup cell once. It is idempotent; on the
   rung 4 machine it is a no-op.
3. Launch the Jupyter server from the venv, in its own terminal
   window (leave that window open — closing it kills the server):

   ```
   cd C:\content
   ```

   ```
   C:\content\prep-env\Scripts\python.exe -m jupyter notebook
   ```

4. Open `lidar-return-trip-local.ipynb`, confirm the kernel is
   **prep-env**, and **Run All**.
5. The run prints progress per arm (original, then fine-tuned, in
   100-frame steps). Budget roughly 25 minutes per arm on the 3050
   — about 50 minutes for the run — by the sibling beam-thinning
   build's per-arm pace for the identical pass shape; that build's
   own note budgeted wider (one to two hours for two passes), so
   treat the first run's clock as the measurement.
6. When it prints DONE, send back `lidar_return_trip_summary.json`
   from `C:\content\lidar_detector_fullscale\`.

## The three checks

1. **Desk smoke — grade (a) for the seams covered.** A fixture work
   root (three real raw KITTI frames — prep census copies of 000000
   / 000001 / 000008 — a hand-built minimal artifact whose object
   rows decode back to their planted centres exactly, and **two**
   random-init checkpoints minted by the delivered notebook's own
   model code: seed 7 standing in for the rung 4 original, seed 8
   for lever 2's fine-tuned output) was executed end-to-end with
   zero error cells: data gate, both checkpoint loads, all four
   checker proofs, both inference arms, both grade tables, the
   deltas, the summary + zip. The gate reads `all_passed: false` on
   the fixture, as it must — the fixture is not the run of record —
   and the summary records `smoke_mode: true`, the fine-tuned
   fixture's SHA-256 matching the file on disk. Smoke grade numbers
   are meaningless by construction (random weights decoded 0 and 1
   boxes at the reference across the two arms) — they are seam
   checks, not measurements.
2. **Fresh-environment seam test — grade (a).** The same smoke was
   executed in a second, independent fresh directory with only the
   declared sidecars, with identical results. A third run with the
   fine-tuned fixture file withheld stopped at the section 1 gate
   with `FINETUNED_CHECKPOINT_NOT_FOUND` as its first and
   load-bearing error, and wrote no summary. (The desk harness
   executes with errors allowed, so later cells show cascade
   NameErrors after the stop; in Jupyter, Run All halts at the gate
   cell itself.)
3. **Instruction audit — done.** The run instructions above were
   checked against the notebook's own cells, programmatically where
   a name is at stake: the setup cell creates exactly the folder
   and venv named; the work-root cell defaults to
   `C:\content\lidar_detector_fullscale`; the fine-tuned path's
   default is `C:\content\lidar_nuscenes_mini\
   lidar_nuscenes_finetune_checkpoint.pt` — the exact filename
   lever 2's own notebook writes, verified against that file; the
   data gate names every file the later cells read (artifact, both
   checkpoints, `frames\*.bin`); the kernel pin is `prep-env`; the
   output filenames in the instructions are the summary cell's own.

**Real-data seam — grade (b), honestly.** Arm A's exact reproduction
on the real 1,496 frames is exercised only by his run: the machinery
is byte-identical and the cap seed follows the feature build's
global form, so exact reproduction is expected — and the embedded
gate is what proves it, closing the build to (a) on both sides. Arm
B's seam (lever 2's real checkpoint through this notebook's second
load) is likewise proven only when the real file exists and his run
grades it.

## Deviations from the sibling builds

- **`detect_frame` takes the model as an argument.** Beam-thinning's
  detect path reads a single global model; this build carries two
  detectors, so the model is passed in (`mdl`). The function body is
  otherwise the sibling's, unchanged — same pillarize call, same
  cap-seed form, same decoder call, same kept format.
- **Two environment overrides exist for the desk seam tests only**:
  `RT_BASE` on the work root (the beam-thinning `BT_BASE` pattern)
  and `RT_FT_CKPT` on the fine-tuned checkpoint path. Unset — every
  real run — both are the folders exactly as rung 4 and lever 2
  defined them.
- The desk smoke executes a copy whose Windows setup cell is
  blanked (its `!` cmd lines cannot run on the Linux desk); the
  delivered notebook is untouched.

## Limits, stated on the build

- The validation split only. Every delta is a statement about 1,496
  KITTI frames under the unchanged machinery; the summary's
  `claim_fence` says so, and "catastrophic forgetting" language
  beyond the measured deltas is not claimed anywhere in the build.
- Arm B is graded as lever 2 delivered it — this build does not
  re-judge lever 2's choices (split, LR, epochs). If R1 misses, the
  finding is about the fine-tune programme's end state, priced at
  home; attributing it to one lever-2 knob would need another build.
