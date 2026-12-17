Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Lever 3 — the decode: peak-decode discipline on the repaired detector

**What this is.** Rung 8 ran the rung 4 fullscale detector, as-is, over nuScenes-mini and graded it with the unchanged Layer 3 machinery: **Car P 0.0071 / R 0.0326** at the 0.30 reference, IoU 0.5 (run of record, Nov 29). Lever 1 (the union ruler) proved the labels innocent — scoring Car against every vehicle category moved TP 132 → 135 only. Lever 2 (the repair) fine-tuned the detector on mini's own training scenes and graded it on the two validation scenes (scene-1094, scene-1100; 80 key frames; original ruler): **Car P 0.0115 / R 0.2150** at the stack picks, all three of its predictions held. Its third prediction named the remaining wound and left it standing on purpose — **F3: the flood is a decoder habit.** Fine-tuning taught the detector to fire on real cars; it did not teach the decoder restraint (false positives *rose* to 9,896 as the repaired detector fired more). *"Precision is a later lever's problem, not this one's."* This build is that later lever, on Narsiesse's word.

**The question.** With lever 2's weights, on the same validation scenes, under the same ruler, at the same stack picks — changing **only** the decode policy to the peak-decode build's — how much precision does decode discipline buy here, and what recall does it cost? No training anywhere in this build; the weights are read-only.

**The precedent.** The peak-decode build proved the discipline on KITTI: rung 4's decoder flood (23.50 decoded per label, Car P 0.0334 at IoU 0.5) fell to 10.44 decoded per label and Car P 0.0783 under the single decode change, with recall intact (0.6527 → 0.6500). Its PD6 missed and stands; the policy's precision claim held. Lever 3 ports that one change to the repaired detector on the new world.

**The design (fixed before the build, not redesigned during it):**

1. **Arm A — the baseline decode, behind a reproduction gate.** Lever 2's own inference path — the CR1 decoder (per-class 3×3 local-max peaks, up to 150 per class per frame, per-class NMS at BEV IoU 0.5), decoded at the 0.05 grade floor — run on lever 2's fine-tuned weights over the validation scenes, graded at the 0.30 reference and the stack picks (Car 0.40 / Pedestrian 0.35 / Cyclist 0.40), IoU 0.5/0.7. Arm A's picks counts at IoU 0.5 must reproduce lever 2's Part C record **digit-for-digit** — Car TP 115 / FP 9,896 / FN 420 / ignored 4; Pedestrian TP 30 / FP 9,933 / FN 864 / ignored 0; Cyclist TP 1 / FP 6,678 / FN 111 / ignored 0 — or the run stops with the named message `BASELINE_REPRO_MISMATCH`. The gate constants were transcribed into the build **by code, from lever 2's summary JSON**, not by eye. A comparison against a baseline that is not lever 2's is no comparison; if the gate ever fires on the real run with the gated file in place, that is itself the finding (the forward pass did not reproduce across runs), and it is reported, not worked around.
2. **Arm B — the peak decode.** The peak-decode build's policy, stated precisely: peaks are cells equal to their 3×3 neighbourhood max in their class map, at or above the 0.05 decode floor, under the **plateau rule** (the comparison runs on `q = p − (scan index) × 1e-12` in float64, so among exactly-equal neighbours exactly one cell — the scan-first — is a peak; a flat shoulder yields one candidate, not a row of them; margins below ~1e-9 are ties for this purpose). **All peaks from all three class maps compete in one score-ordered list; at most 50 survive per frame.** Box parameters are read only at the surviving peak cells; the survivors pass **per-class NMS at BEV IoU 0.5, in score order** — rung 4's suppression rule, unchanged. The one thing removed is CR1's per-class candidate budget. `detect_frame_peak` is lever 2's `detect_frame` with the single decode call swapped; the swap is generated and verified programmatically at build time (transforming it back reproduces `detect_frame` exactly).
3. **Everything else identical.** Same weights, same frames, same adapter entries, same Layer 3 grader, same thresholds and IoU bars. The scene split is lever 2's, derived in-build the same way (scene names sorted; last two are validation).

**Checkpoint discipline.** The fine-tuned file (`lidar_nuscenes_finetune_checkpoint.pt`) is gated **two ways** before anything runs: its file SHA-256 must equal lever 2's run-of-record value (`b2f773b1…05c`, written into the build by code from lever 2's summary), and its member digest, computed at load, must **differ** from the rung 4 original's digest (`862e2ab8…d24d`) — the file must be lever 2's weights, not the original under a new name. Named stops: `FINETUNED_CHECKPOINT_NOT_FOUND`, `FINETUNED_CHECKPOINT_SHA_MISMATCH`, `FINETUNED_CHECKPOINT_NOT_DISTINCT`. The file is read, never written; its SHA-256 is verified **again** in the summary cell, after the grades — if the run changed the file, the summary does not write. This build writes only its own summary, frames CSV, and outputs zip.

**What was cloned, and how.** The notebook is lever 2's local edition, re-pointed. Byte-identical to lever 2's local edition (asserted programmatically at build time): the Windows setup cell, the work-root cell, the data gate, the Layer 3 grading machinery, the adapter (original ruler), the checker, the scene split, and the model cell (Detector + CR1 `decode_boxes`). From lever 2's section 5, only the inference machinery is carried (`pillarize`, `detect_frame`, the grade-floor constants) — its training-store build, target encoding and augmentation are **not** carried, because nothing trains here. `decode_boxes_peak` is byte-identical to the peak-decode build's decoder (extracted by code from its local edition). Adapted cells: the contract cell (summary/zip names are this build's; the checkpoint gate is the fine-tuned file's, as designed above), the checkpoint-load cell (loads the fine-tuned file; adds the distinctness gate and the 122,187-parameter assert), the grade cell (`detect_all` gains the arm's frame function as an argument; the Part A run becomes Arm A plus the reproduction gate), and the summary cell (both arms' tables, per-class deltas, decoded counts, L-predictions). Existing builds were read-only sources; nothing in the finetune, peak-decode, rung 8, union, fullscale, or beam-thinning folders was modified.

**The claim fence.** Validation scenes of nuScenes-mini only (scene-1094, scene-1100). Decode-policy comparison on lever 2's fine-tuned weights; no training performed; no generalisation beyond those scenes is claimed. Validation scenes are graded, never tuned against; this build prints no sweep and picks nothing from one — the cap of 50 is the peak-decode build's, carried unchanged, because retuning it on the graded scenes would be picking from them.

**Files** (this folder):

| file | size | cells | role |
|---|---|---|---|
| `lidar-nuscenes-lever3-local.ipynb` | 95,887 B | 26 | local edition only (3050, prep-env) |
| `lidar-nuscenes-lever3-build-note.md` | this file | — | the record |

## Predictions — written before the run

For the delivered configuration (lever 2's weights, scene split as derived, original ruler, stack picks, IoU 0.5, validation scenes), graded in the summary as booleans:

- **L1 — the discipline buys precision.** Validation Car precision at the picks rises to **≥ 0.0230** — at least double Arm A's 0.0115. On KITTI the same policy multiplied Car precision by 2.3 (0.0334 → 0.0783); the flood here is denser (9,896 FP over 80 frames), so the cap has more tail to cut.
- **L2 — recall survives.** Validation Car recall at the picks stays **≥ 0.1950** — a loss of at most 0.02 against Arm A's 0.2150. The cap is spent from the top of the score order, and the true peaks sit at the top; on KITTI the policy cost 0.003 of recall (0.6527 → 0.6500).
- **L3 — pedestrians stay hard, and get cleaner.** Validation Pedestrian recall stays **< 0.10** (no decode policy creates points on a person) while Pedestrian precision **improves** over Arm A's 0.0030 (the cap cuts the same flood in every class).

## Run instructions (complete, pre-checked)

**Prerequisites — all of them, before starting:**

- **Lever 2 has run on this PC** (it has — Nov 29). This build reuses its placements in the work root `C:\content\lidar_nuscenes_mini`: the extracted dataroot (`nuscenes\` holding `v1.0-mini\`; the archive `v1.0-mini.tgz` beside it also works — the notebook extracts it), and `lidar_nuscenes_finetune_checkpoint.pt` (lever 2's fine-tuned checkpoint, SHA-pinned by the gate). Nothing new to download, copy, or place.
- **Disk:** negligible beyond what rung 8 already required — this build writes only a summary, a frames CSV and a zip (no checkpoints, no feature store; nothing trains).
- **The Jupyter server must be the venv's** (kernel pinned to `prep-env` is not enough on its own — the F3/F6 lesson). If the server already runs from `prep-env`, just Run All.

**Steps:**

1. Download `lidar-nuscenes-lever3-local.ipynb` without opening it, then move it into the work root — one line, in PowerShell:

   ```
   Move-Item "C:\Users\Pixxi\Downloads\lidar-nuscenes-lever3-local.ipynb" "C:\content\lidar_nuscenes_mini\"
   ```

2. If the running server is not the venv's, relaunch it — two lines, in PowerShell:

   ```
   cd C:\content
   C:\content\prep-env\Scripts\python.exe -m jupyter notebook
   ```

   Then open the notebook from that server. **Leave that terminal open** — the server lives in it.
3. **Run All.** The setup cell is idempotent (venv and pins already in place from rung 8 — it passes as a no-op check).
4. Expect roughly **10 minutes** on the 3050. The estimate's basis: lever 2's single Part C pass measured 225 s of inference + 134 s of grading over the same 80 frames; this build runs two inference passes (one per arm), and Arm B's grading shrinks with its candidate count. Progress prints throughout: per-25-frame detection for each arm, both grade tables, the reproduction-gate line, and an L-grade line for each prediction before DONE — a silent notebook is a stopped notebook.
5. If the run is interrupted, just **Run All again**: nothing trains and nothing resumes — the run is minutes long and writes only at the end.
6. When it finishes, attach **`lidar_nuscenes_lever3_summary.json`** (in `C:\content\lidar_nuscenes_mini\`) in chat. The outputs zip (summary + per-frame CSV) is there too if wanted.
7. Read the L-grades first: the run prints `prediction L1…/L2…/L3…: HELD/MISSED` before DONE, and the Arm A → Arm B deltas just above them.

**If the run stops with a named message** (`NUSCENES_LAYOUT_MISMATCH`, `NUSCENES_ARCHIVE_NOT_FOUND`, `FINETUNE_SPLIT_EMPTY`, `FINETUNED_CHECKPOINT_NOT_FOUND`, `FINETUNED_CHECKPOINT_SHA_MISMATCH`, `FINETUNED_CHECKPOINT_NOT_DISTINCT`, `BASELINE_REPRO_MISMATCH`): that is a gate doing its job. Send the full message back as-is; do not work around it.

## Triple-check record (Nov 27 standing rule)

1. **Desk smoke, five runs — grade (a) for the seams it covers.** The delivered notebook was executed by nbconvert (torch 2.7.1+cpu, the house pin) against lever 2's schema-exact 3-scene fixture (the same fixture tree its smoke used) with a seed-7 random-init checkpoint minted by the delivered notebook's own model code standing in for lever 2's weights (122,187 params — the architecture is the real one; the weights are not, and every smoke grade number is meaningless by construction). **Run A** (baseline record deliberately falsified, Car TP 999): the run stopped at the reproduction gate with `BASELINE_REPRO_MISMATCH` — the gate fires. **Run B** (baseline record patched to Run A's harvested Arm A counts): **zero error cells, end-to-end**; the split census matched (val = scene-fixture-0002 + 0003, 2 frames); the summary was verified field by field — checkpoint SHA before = after = the minted file's SHA, member digest distinct from the rung 4 original's, both arms' full tables at both IoU bars, per-class deltas, decoded counts, L-booleans, and the claim fence verbatim; the fixture checkpoint's SHA on disk was unchanged after the run. **The mechanism bites at smoke scale:** the baseline decode emitted 667 boxes at the floor over the 2 val frames (333.5/frame); the peak decoder counted 3,943 peaks and kept exactly 100 — the 50/frame cap binding on both frames — for 50.0 decoded/frame. All three L-booleans read False in the smoke summary, which is expected and is not a prediction result: the predictions are written against the real weights, and a random-init detector finds nothing (every scored label is an FN in both arms).
2. **Fresh-environment seam test — grade (a).** Every smoke run executed in a **fresh empty directory** with nothing pre-placed but the fixture form under test; the notebook found and gated its inputs itself. **Run C** (fixture placed, no checkpoint) stopped with `FINETUNED_CHECKPOINT_NOT_FOUND`; **Run D** (checkpoint present, wrong bytes) stopped with `FINETUNED_CHECKPOINT_SHA_MISMATCH`; **Run E** (the delivered notebook alone in an empty folder) stopped at its first gate with `NUSCENES_ARCHIVE_NOT_FOUND` — no obscure crash, no partial state. The desk vehicles patch only the work-root path, the search roots, the checkpoint pin, the baseline record (Runs A/B), and the Windows setup cell (a no-op at the desk); the delivered file keeps all five as written for his PC.
3. **Instruction audit — done against the notebook's own cells.** The setup cell creates the work root + venv and installs the pins (idempotent; all already present from rung 8); the kernel is pinned `prep-env` and the venv-server relaunch is stated in the notebook's setup section and in the instructions above, before Run All; the data/checkpoint search order in the cells (work root first, then the search roots) matches the prerequisites as stated; every output name in the cells (summary, frames CSV, outputs zip) is a name the instructions or this note uses; the Move-Item destination is the work root the notebook reads. No input is discovered mid-run: every file the run needs is either already in the work root from lever 2 or created by the notebook.

**The honest grade for the real-data seam is (b): pieces checked, the seam itself untested.** What is verified end-to-end is the gate chain (data → SHA pin → distinctness → reproduction gate, in both directions), both decode arms, both grades, the deltas and the summary, against a schema-exact fixture, with the grading machinery, adapter, both decoders and the model byte-identical to the builds that produced lever 2's and peak-decode's runs of record. What no fixture can prove is the seam that only his machine holds: Arm A reproducing lever 2's Part C counts digit-for-digit from the real fine-tuned file on the 3050 (lever 2 graded its in-memory instance; this build reloads the saved file — the state-dict round-trip is exact, and every prior reproduction in this stack has held, but it is measured when he runs it, not assumed), and the L-grades on real weights. The build closes to grade (a) when his run returns a summary whose reproduction gate passed and the L-grades land, held or missed.

## Deviations and choices, stated

- **The gate includes the `ignored` counts.** The brief's headline record is TP/FP/FN; lever 2's summary also records `ignored` per class (Car 4, Pedestrian 0, Cyclist 0 at the picks). The gate checks all four counts — stricter than the headline, and stated here rather than hidden.
- **`detect_all` gains one argument.** Lever 2's grade cell hardcodes `detect_frame`; the two-arm design needs the frame function passed in. The signature extension (defaulting to `detect_frame`) is the only change to that cell's machinery — the grading functions themselves are byte-identical.
- **The load cell is written cleanly.** Lever 2's load cell carries a tuple-assignment quirk (`_missing, _unexpected = model.load_state_dict(...), None`); this build's load cell calls `load_state_dict` plainly and adds the parameter-count assert the peak-decode build used. The digest loop itself is lever 2's, verbatim.
- **Both IoU bars and both threshold sets, though the predictions sit at the picks.** Lever 2 graded reference + picks at IoU 0.5/0.7 in both its parts; this build keeps the same reporting shape for both arms so every number is comparable to lever 2's tables, and the L-predictions are stated at the picks, where F3 left the wound.
- **The split cell keeps lever 2's stop name** (`FINETUNE_SPLIT_EMPTY`) — the cell is byte-identical to lever 2's, and a renamed stop would be a second version of the same gate.
- **No Colab twin.** Lever 2 was local-only (its subject lives on the 3050's disk), and so is this build; the peak-decode build's Colab twin exists because rung 4's files travel. Nothing here travels.

## Limits, stated on the build

- Two graded scenes. A precision measured on two scenes of one mini dataset is a finding about those scenes; the fence in the summary says so, and the write-up must keep it there.
- The reproduction gate assumes the same machine and driver reproduce lever 2's forward pass bit-for-bit. That held for every reproduction in this stack so far (lever 1, beam-thinning, the return trip's Arm A); if it fails here, the failure is the finding and the Arm B comparison does not proceed on an unreproduced baseline.
- The cap is a budget, not a truth filter (the peak-decode build's limit, carried): it is spent from the top of the score order and cannot distinguish a true peak from a confident false one. If a frame held more than 50 real in-range objects the cap would clip truth; the graded scenes' densities make that a stated risk, not an expectation. L2 carries the recall side of the same risk, with its bar set in advance.
- The plateau rule's scope is the peak-decode build's: the tie-break collapses plateaus a 3×3 window can see; a hypothetical wider plateau could still yield more than one peak, and NMS remains behind the peaks regardless.

## Grade — his run, Mon Nov 30, 2026 (CLOSED grade (a))

Summary: `lidar_nuscenes_lever3_summary.json` (this folder). Gates: baseline reproduction PASSED (Arm A = lever 2 picks digit-for-digit: Car 115/9896/420, Ped 30/9933/864, Cyclist 1/6678/111); fine-tuned checkpoint SHA b2f773b1...05c identical before and after.

- **L1 HELD** — Car P 0.011487 -> 0.035730 (3.11x, bar was >= 0.0230); FP 9,896 -> 2,159 @picks IoU 0.5.
- **L2 MISSED, standing** — Car R 0.214953 -> 0.149533 (floor 0.1950); TP 115 -> 80. The 50/frame cap is NOT free on these weights: 61,014 peaks pre-cap over 80 frames (~763/frame), cap kept 4,000 (93.4% discarded), true peaks ranked below the cut. Contrast KITTI, where the same cap held recall (0.6527 -> 0.6500).
- **L3 HELD** — Ped R 0.033557 -> 0.016779 (< 0.10) and Ped P 0.003011 -> 0.009849.
- Cyclist: TP 1 -> 0 under the cap (R 0.0089 -> 0).
- Timing: Arm A infer 226 s + grade 133 s; Arm B infer 23 s + grade 21 s (peak decode is also ~10x cheaper to run and grade).
- Run history: first attempt (05:23) died when the local Jupyter server stopped mid-run — no summary written; re-run 05:49 on a detached server closed it. Notebook file, checkpoint and data were never at risk.

Finding carried to v2: on lever 2's fine-tuned weights the flood is a weights problem, not a decode problem — the cap trades recall for precision at a bad rate here. V2 (hard-negative fine-tune from lever 2's checkpoint) is the next build in the locked sequence.
