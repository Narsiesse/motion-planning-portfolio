Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Lever 2 — the repair: fine-tuning the rung 4 detector on nuScenes-mini

**What this is.** Rung 8 ran the rung 4 fullscale detector, as-is, over nuScenes-mini and graded it with the unchanged Layer 3 machinery: **Car P 0.0071 / R 0.0326** at the 0.30 reference, IoU 0.5 (run of record, Nov 29). Lever 1 (the union ruler) proved the labels were innocent — scoring Car against every vehicle category moved TP 132 → 135 only. The blindness is in the detector, not the ruler. Narsiesse's ruling: *rung 8 is not done if it is not good.* This build is lever 2 of the investigation he named — the **repair**. Lever 3 (train from scratch) stays parked on his word, behind this build's results.

**The question.** Does fine-tuning on the new world — same detector, same machinery, trained on nuScenes-mini's own training scenes — lift the grade on the scenes it never trained on?

**The design (fixed before the build, not redesigned during it):**

1. **Scene split, derived in-build.** Scene names sorted; the **last two scenes are validation**, the rest are training. The split is by scene, never by frame (consecutive key frames are near-duplicates; a frame-level split would leak the graded world into training). The notebook computes and prints the census — scenes, key frames, annotations, and in-range label counts per side — from the dataset's own scene table. No count is hardcoded anywhere in the build. (On mini's 10 scenes this yields 8 train / 2 val scenes, roughly 320 / 80 key frames; the run's own census is the record, not this estimate.)
2. **Part A — the apples-to-apples baseline.** The rung 4 checkpoint as-is, graded on the **validation scenes only**, under rung 8's original ruler (Car = `vehicle.car` only), at the 0.30 reference and the stack picks (Car 0.40 / Pedestrian 0.35 / Cyclist 0.40), IoU 0.5/0.7. Rung 8's headline was over all 404 frames; Part C is compared against Part A, measured on the same frames.
3. **Part B — LP-FT discipline.** Stage 1, linear probe: a fresh instance loaded from the rung 4 file, every weight frozen except the detection head (`heat_head` + `reg_head`, the two 1×1 convolutions — 363 of 122,187 parameters), trained on the training scenes. Stage 2, full fine-tune: all weights unfrozen, a fresh optimizer, from the probed weights. **40 epochs per stage.** The training machinery is the fullscale build's — same pillarization, same 32-point cap with its seeded draw in the fullscale feature-build form (seed from the pillar's **global** index, `SEED*1000003 + s + j`), same balanced focal loss, same seeded y-flip augmentation (with its proof, re-pointed at this build's target store), same `encode_frame` target encoding, transplanted verbatim. **The single training knob changed against rung 4 is the learning rate: 0.001** (rung 4: 3e-3), cosine to 1e-4 — the same 10:1 cosine ratio. One LR serves both stages, so the knob count stays at one.
4. **Part C — the repair, graded.** The fine-tuned weights graded on the validation scenes with the **original ruler**, same thresholds and IoU bars as Part A. The summary JSON (`lidar_nuscenes_finetune_summary.json`) carries: the split census, Part A and Part C tables (reference + stack picks, both IoU bars), per-class deltas, both stages' per-epoch training losses, the predictions graded as booleans, the claim fence, and timings.

**Checkpoint discipline.** The rung 4 file is read, never written — the smoke verifies its SHA-256 is unchanged after a full run. This build's weights save under its own names: `lidar_nuscenes_finetune_probe_checkpoint.pt` (after stage 1) and `lidar_nuscenes_finetune_checkpoint.pt` (after stage 2), each with a per-epoch `*_last.pt` resume file (the CR4 pattern: an interruption costs an epoch, not the run; `FT_NO_RESUME=1` forces a fresh start).

**What was cloned, and how.** The notebook is rung 8's local edition, extended. Byte-identical to rung 8's local edition (asserted programmatically at build time): the Windows setup cell, the work-root cell, the data gate, the Layer 3 grading machinery, the adapter (original ruler), the checker, and the model cell. The checkpoint cell differs only in output filenames (this build's summary/zip plus its own checkpoint paths) and its closing print. The checkpoint-load cell differs only in its closing print. New cells: the scene split + census, the feature/target build, the augmentation proof, Part A's val-only grade (rung 8's grade machinery re-pointed at a frame subset and a model instance), the LP-FT training cell (the fullscale loop body, staged), and Part C + summary. Existing builds were read-only sources; nothing in the rung 8, union, fullscale, or beam-thinning folders was modified.

**The claim fence.** Every number this build produces is a statement about the validation scenes of a 10-scene mini dataset — eight scenes taught, two scenes graded. No generalisation beyond those scenes is claimed: not to the full nuScenes, not to another city, not to another sensor. Validation scenes are graded, never trained on, never tuned against; this build prints no sweep and picks nothing from one.

**Files** (this folder):

| file | size | cells | role |
|---|---|---|---|
| `lidar-nuscenes-finetune-local.ipynb` | 101,842 B | 28 | local edition only (3050, prep-env) |
| `lidar-nuscenes-finetune-build-note.md` | this file | — | the record |

## Predictions — written before the run

For the delivered configuration (scene split as derived, LP-FT as designed, original ruler, 0.30 reference, IoU 0.5, validation scenes), graded in the summary as booleans:

- **F1 — the repair reaches cars.** Validation Car recall rises from the Part A baseline to **≥ 0.20**. The detector already knows what a car is; it has to learn this sensor's and these cities' way of showing one, and the training side holds thousands of in-range cars.
- **F2 — pedestrians improve, and stay hard.** Validation Pedestrian recall improves over Part A but stays **< 0.10**: a 32-beam sensor puts very few points on a person, and a few hundred training examples do not change that arithmetic.
- **F3 — the flood is a decoder habit.** Validation Car precision stays **< 0.05**: fine-tuning teaches the detector to fire on real cars; it does not, by itself, teach the decoder restraint. Precision is a later lever's problem, not this one's.

## Run instructions (complete, pre-checked)

**Prerequisites — all of them, before starting:**

- **Rung 8 has run on this PC** (it has — Nov 29). This build reuses its placements in the work root `C:\content\lidar_nuscenes_mini`: the extracted dataroot (`nuscenes\` holding `v1.0-mini\`; the archive `v1.0-mini.tgz` beside it also works — the notebook extracts it), and `lidar_detector_fullscale_checkpoint.pt`. Nothing new to download, copy, or place.
- **Disk:** the ~15 GB free in `C:\content` rung 8 already required, plus a few hundred MB for this build's feature store, targets record, and checkpoints.
- **The Jupyter server must be the venv's** (kernel pinned to `prep-env` is not enough on its own — the F3/F6 lesson). If the server already runs from `prep-env`, just Run All.

**Steps:**

1. Put `lidar-nuscenes-finetune-local.ipynb` in `C:\content` and open it in Jupyter.
2. If the running server is not the venv's, relaunch it — two lines, in PowerShell:

   ```
   cd C:\content
   C:\content\prep-env\Scripts\python.exe -m jupyter notebook
   ```

   Then reopen the notebook from that server. **Leave that terminal open** — the server lives in it.
3. **Run All.** The setup cell is idempotent (venv and pins already in place from rung 8 — it passes as a no-op check).
4. Expect roughly **20–40 minutes** on the 3050. The estimate's basis: feature build scales from the fullscale build's (~0.2 s/frame → ~1 minute for ~320 train frames); training is ~320 frames × 80 epochs ≈ 26,000 steps at the fulltrain build's measured step rate (the uncertain term — if the step rate halves, training alone approaches half an hour); Parts A and C each decode ~80 val frames at rung 8's measured ~0.85 s/frame plus a few seconds of grading. Progress prints throughout: per-50-frame feature build, per-25-frame detection, per-40-step training, and an EPOCH DONE line with a checkpoint save every epoch — a silent notebook is a stopped notebook.
5. If the run is interrupted, just **Run All again**: each stage resumes from its per-epoch checkpoint and loses at most an epoch. (Set `FT_NO_RESUME=1` in the environment only if a fresh start is wanted deliberately.)
6. When it finishes, attach **`lidar_nuscenes_finetune_summary.json`** (in `C:\content\lidar_nuscenes_mini\`) in chat. The outputs zip (summary + per-frame CSV) is there too if wanted.
7. Read the F-grades first: the run prints `prediction F1…/F2…/F3…: HELD/MISSED` before DONE, and the Part A → Part C deltas just above them.

**If the run stops with a named message** (`NUSCENES_LAYOUT_MISMATCH`, `NUSCENES_ARCHIVE_NOT_FOUND`, `FULLSCALE_CHECKPOINT_NOT_FOUND`, `FINETUNE_SPLIT_EMPTY`): that is a gate doing its job. Send the full message back as-is; do not work around it.

## Triple-check record (Nov 27 standing rule)

1. **Desk smoke, zero error cells — grade (a) for the seams it covers.** The delivered local notebook was executed end-to-end by nbconvert (torch 2.7.1+cpu, the house pin) on a **synthetic fixture**: rung 8's schema-exact dataroot (13 tables, 3 key frames, 19 annotations spanning scored / ignore-pool / unentered / out-of-range / zero-point cases, including an in-range `vehicle.truck` and `vehicle.bus.rigid`) with its single scene rewritten as **three scenes, one sample each** — the original fixture's one scene cannot exercise a scene split, so the variant was built for this build and its census computed independently by the harness from the placed boxes. Detector weights were a seed-7 random-init checkpoint minted by the delivered notebook's own model code (122,187 params — the architecture is the real one; the weights are not, and every smoke grade number is meaningless by construction). Training ran under the desk partial-run knob (`FT_EPOCH_CAP=2`, the fullscale build's own mechanism; unset in the delivered configuration). Results, in both data forms (extracted and archive): **zero error cells**; split census exact (train: `scene-fixture-0001`, 1 frame, Car 3 in-range / 2 out, Pedestrian 1, Cyclist 2, ignore 2, 11 annotations; val: `scene-fixture-0002` + `scene-fixture-0003`, 2 frames, Car 2, Pedestrian 2, Cyclist 1, ignore 2, 8 annotations); the augmentation proof passed; both LP-FT stages trained and recorded per-epoch losses; probe and fine-tuned checkpoints written with summary SHAs matching the files; **the rung 4 fixture checkpoint's SHA-256 verified unchanged**; Part A and Part C tables, deltas, and F-booleans all present in the summary; outputs zip and targets record written. The smoke also caught a real defect before delivery — an early assembly ordered the grading machinery before the contract cell that defines its constants; the smoke failed on it by name, the order was fixed to rung 8's (contract → machinery → adapter → checker → split), and the suite re-passed.
2. **Fresh-environment seam test — grade (a).** Both smoke runs executed in **fresh empty directories** (the harness creates them per run; nothing pre-placed but the fixture data form and the minted checkpoint), one with the dataroot extracted, one with the archive only — the notebook found/extracted and gated the data itself in both. A third run with the checkpoint absent stopped with the named message — `FULLSCALE_CHECKPOINT_NOT_FOUND` — as designed. The desk vehicle patches only the work-root path, the search roots, and the Windows setup cell (a no-op at the desk); the delivered file keeps all three as written for his PC.
3. **Instruction audit — done against the notebook's own cells.** The setup cell creates the work root + venv and installs the pins (idempotent; all already present from rung 8); the kernel is pinned `prep-env` and the venv-server relaunch is stated in the notebook's setup section and in the instructions above, before Run All; the data/checkpoint search order in the cells matches the prerequisites as stated (work root first, then the fullscale folder); every output name in the cells (summary, zip, CSV, feature store, targets record, probe/fine-tuned checkpoints and their resume files) is a name the instructions or this note uses. No input is discovered mid-run: every file the run needs is either already in the work root from rung 8 or created by the notebook.

**The honest grade for the real-data seam is (b): pieces checked, the seam itself untested.** What is verified end-to-end is split + census + feature/target build + LP-FT training + both grades + summary against a schema-exact fixture, with the grading machinery, adapter, decoder, and loss byte-identical to the builds that produced rung 8's and rung 4's runs of record. What no fixture can prove is the training dynamics on real nuScenes frames at 40 + 40 epochs — loss behaviour, memory, and wall-clock on the 3050 are estimated, not measured. The build closes to grade (a) both sides when his run returns a summary whose Part A reproduces the as-is detector's val-scene behaviour and the F-grades land, held or missed.

## Deviations and choices, stated

- **Split rule: last two sorted scenes.** The design allowed a fixed stated subset (e.g. every 5th scene, or the last 2 of 10); the last-two rule was chosen — it is the simplest deterministic rule that keeps whole scenes intact and needs no scene list from memory. Its consequence is stated, not hidden: the val side is whichever two scenes sort last by name, and the claim fence is written against exactly those scenes.
- **40 epochs per stage.** The design's "40 epochs to match the house standard" is applied to each LP-FT stage (40 probe + 40 fine-tune), so each stage is directly comparable to a rung 4 training run. The runtime estimate above is built on 80 total epochs.
- **One learning rate for both stages (0.001).** The design pinned stage 2's LR and named it the single knob changed against rung 4; giving stage 1 the same LR keeps the knob count at exactly one. (Textbook LP-FT often probes hotter; that would be a second knob, and one knob at a time is the house rule.)
- **No sweep.** Rung 8 printed a threshold sweep as a diagnostic of the as-is detector. This build grades at the reference and the stack picks only — the settings F1–F3 are stated at — because nothing may be picked from a sweep on the graded scenes, and an unpickable sweep here would be decoration.
- **The training population is the graded population.** Targets are encoded only from scored, in-range adapter entries — the same entries, under the same range fence, that the grader scores. Ignore-pool boxes are not taught as objects and not taught as background either; they are simply absent from the targets, as KITTI's unencoded classes were absent from rung 4's.
- **`FT_EPOCH_CAP` exists in the delivered file** (the fullscale build's desk mechanism, same name family): unset, the full 40 + 40 epochs run. It is how the desk smoke trained 2 epochs per stage without forking the notebook.

## Limits, stated on the build

- Two graded scenes. A recall measured on two scenes of one mini dataset is a finding about those scenes; the fence in the summary says so, and the write-up must keep it there.
- The probe trains 363 parameters; if F1 misses, the probe stage is not thereby indicted — the design's claim is about the two-stage programme's end state, graded at Part C only.
- Fine-tuning on the training scenes can overfit them; the val grade is the only evidence either way, and it is measured, not assumed.
