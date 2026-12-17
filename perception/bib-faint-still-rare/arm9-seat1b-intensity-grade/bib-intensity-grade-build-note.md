# Build note — BIB Arm 9 Seat 1(b): the intensity-convention grade (×255 vs ×1 on the frozen test)

*Dec 1, 2026. Status: BUILT, desk-checked, NOT RUN. Built under Narsiesse's Dec 1, 17:22 EST ruling — "NOT PAUSE — DO. Every frozen/stopped/parked/shelved status is DELETED… Everything builds now" — and his same-day "Do all — build now." That ruling is cited in the notebook as the test-touch authorization of record for this seat.*
*Deliverable: `bib-intensity-grade.ipynb` in this folder (10 cells, 6 code).*

---

## Run instructions (read all of this before starting)

**Prerequisites — every one, verified before the run:**

- Seat: the desk PC / 3050 machine where Arm 8's transfer runs ran (the detector is the vendored CPU/ONNX-class instrument of Arm 1 + Arm 8; §R7's census priced inference at ~2.8 s/frame at the desk, so the frozen test at 1,353 frames × 2 conventions budgets roughly 2 × 65 min ≈ 2.2 h of machine time — an estimate from the transfer build note's measured rate, not a promise).
- Files beside the notebook's reach: the goal tree with `hidden_files/edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook), `files/edge-case-gap/edge-case-gap.py` (Arm 1's module — the detector pipeline), the Arm 8 base weights (Run 0's checkpoint, staged where `IG_WEIGHTS` points), and the CADC tree (test drives' `labeled.zip` or extracted trees) where `IG_CADC_ROOT` points.
- Kernel: Python 3, the same environment the transfer runs used; dependencies = numpy + the Arm 1 module's own (onnxruntime et al. as in `edge-case-gap.py`).
- No downloads. No GPU required. No new spending.
- **The touch is single and final:** this run touches the frozen test once for this seat. Do not start it as a rehearsal.

**Steps — one line per step:**

1. Stage the notebook; set `IG_CADC_ROOT` and `IG_WEIGHTS` if the seat's paths differ from the Arm 8 staging.
2. Open `bib-intensity-grade.ipynb` and run the **setup cell** — it must print `FREEZE OK` with the full digest `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1`, the partition counts {train 47, val 14, test 14}, and `SETUP OK`.
3. Run the **guards cell** and the **machinery cell** (definitions only).
4. Run the **desk-check cell** — it must print the synthetic volume pair (×255 187.9 / ×1 128.6 det/frame on the synthetic fixture) and `DESK CHECK PASS`.
5. Run the **guard self-test cell** — it must print `STOP: FROZEN_SELECTION_MISSING`, a first-touch line, `STOP: TEST_ALREADY_TOUCHED`, and `GUARD SELF-TEST PASS`. (This runs in a temp folder; it does NOT touch the real output directory.)
6. In the run cell's flow, first write the frozen selection from the val record (the notebook's `write_frozen_selection()` — its content is the Run 0 configuration + the pre-registered pair, sourced from the 20-val-frame census, 153.2 vs 119.9).
7. Run the **run cell** — it verifies the frozen selection, writes `TEST_TOUCHED` (timestamp + the Dec 1 authorization citation) BEFORE any test frame is read, then grades both conventions. If `TEST_TOUCHED` already exists it stops by name and nothing runs.
8. Send back `bib-intensity-grade-out/intensity-grade-summary.json` + the `TEST_TOUCHED` file. The results section gets appended to this note; misses stand.

**Named stops:** `MANIFEST_NOT_FOUND` · `FREEZE_MANIFEST_MISMATCH` · `GAP_MODULE_NOT_FOUND` · `FROZEN_SELECTION_MISSING` · `FROZEN_SELECTION_INCOMPLETE` · `TEST_ALREADY_TOUCHED` · `CADC_INCOMPLETE` · `WEIGHTS_NOT_FOUND`.

---

## Design / change record

- **Requirement:** research plan Arm 9, Seat 1(b) — "the intensity-convention grade — LiDAR intensity is the return's photon-count analogue (how much light came back), and the transfer census (R7) measured the ×255-vs-×1 convention moving detection volume ~28% on 20 val frames; Seat 1 grades both conventions on the frozen test under the Arm 1 protocol, per class, predictions first."
- **What §R7 actually measured (the basis, stated exactly):** CADC intensity is stored 0–1 (max 0.93–1.00, mean ~0.06–0.07, ~175 unique values per cloud); the nuScenes-trained base expects its native raw scale, so Run 0 feeds ×255. The convention check on 20 val frames: ×255 → **153.2** mean post-NMS detections/frame at ≥ 0.10; ×1 → **119.9**. Neither degenerate → ×255 stood as primary under the pre-stated rule. The ~28% figure is the swing relative to the ×1 volume ((153.2−119.9)/119.9 ≈ 27.8%).
- **The one change this build makes:** nothing but the convention. Same vendored detector, same Run 0 zero-shot configuration, same Arm 1 population and gates (IoU 0.5, distance 2.0 m), same frozen test (14 drives, 1,353 frames). Two passes, one per convention, both reported.
- **Hard guards, implemented in the notebook and desk-tested:**
  1. **Frozen-selection guard** — the run refuses unless `FROZEN_SELECTION` exists in the output directory naming the configuration selected on val (Run 0 config; ×255 primary per the val rule) AND the pre-registered pair (both conventions graded; no post-hoc picking — there is no code path that grades one convention and reports it as the result).
  2. **Touch marker** — before any test frame is read, the run writes `TEST_TOUCHED` with a UTC timestamp and the authorization citation ("Narsiesse, Dec 1, 2026: 'NOT PAUSE — DO. Do all — build now'"); if the marker already exists the run refuses with `STOP: TEST_ALREADY_TOUCHED`.
- **Machinery reuse:** Arm 1 Gap — `files/edge-case-gap/edge-case-gap.py` (path verified present at build time; the notebook stops `GAP_MODULE_NOT_FOUND` if absent at the seat). Frozen split: train 47 / val 14 / test 14 drives; manifest SHA-256 `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1` (recomputed at build time from `hidden_files/edge-case-freeze-manifest-nov27.csv` — matches).

## Pre-registered predictions (IG) — before any test frame is read by this build

- **IG-P1 (volume):** ×1 mean det/frame lands **15–35% below** ×255 on test (val measured ~28%; wider band for a different partition).
- **IG-P2 (Car):** ×255 IoU recall **0.42–0.52**; ×1 IoU recall **0.03–0.10 below** ×255; ×1 precision within **±0.06** of ×255.
- **IG-P3 (Pedestrian):** ×255 distance recall **0.19–0.30** (Run 0 recorded 0.2444); ×1 distance recall **0.02–0.09 below** ×255; ×1 IoU recall **0.02–0.08 below** ×255.
- **IG-P4 (Truck/Bus):** any-class distance recalls within **0.10** of each other across conventions — a volume dial, not a naming dial.
- **IG-P5 (animal fence):** animal reported as **counts only** per convention; no class rate, no recovery claim.
- **IG-P6 (direction):** ×255 ≥ ×1 on recall for every named class; a reversal is a finding.

**Kill criteria:** K-IG-1 — in-run ×255 fails to reproduce Run 0's recorded test grades within ±0.03 (Car IoU, Pedestrian distance) → seam broken, deltas void. K-IG-2 — test volume swing < 5% → graded negative, seat closes. K-IG-3 — any guard bypassed or edited to run → run void on its face.

**Fences:** this grades what the cooking costs; it does NOT claim intensity recovers the animal (animal = counts only, n=1 case study — Arm 9's fence, research plan). No claim wider than "the convention's measured cost on the frozen CADC test, per class, for this detector."

## Desk-check results (real, run Dec 1, 2026 at the desk, python3 + numpy)

The notebook's non-run cells were executed end-to-end at the desk (setup → guards → machinery → desk check → guard self-test; the run cell was not executed — it is the guarded test touch):

- **Setup against the real goal tree:** `FREEZE OK ebcf5ccb…c9a1` (full digest matches the frozen record), `GAP MODULE OK`, partitions {val 14, train 47, test 14}, `SETUP OK`.
- **Grader fixture (hand-computed):** Car recall 0.5 / precision 0.5 (TP 1, FP 1, n=2); Pedestrian recall 1.0 / precision 0.5 (TP 1, FP 1, n=1) — exactly the hand count.
- **Convention transform:** ×255 of [0, 0.06, 0.5, 0.93, 1.0] = [0, 15.3, 127.5, 237.15, 255.0]; ×1 = identity. Exact.
- **Volume mechanism (synthetic, labelled as such):** 20 frames × 300 synthetic candidates with CADC-like intensities (Beta(2,30), mean ≈ 0.0625): ×255 → **187.9** det/frame, ×1 → **128.6** det/frame, a 31.6% swing — same direction and scale family as §R7's measured 153.2 vs 119.9. This demonstrates the machinery responds to the convention; it is NOT a reproduction of the §R7 measurement.
- **Guards:** no selection file → `STOP: FROZEN_SELECTION_MISSING`; selection written → pair line reads back; first touch writes the marker with timestamp + authorization; second touch → `STOP: TEST_ALREADY_TOUCHED`. All as designed.

**Not desk-run (the seam, stated plainly):** the detector passes themselves on real test frames — that IS the run, and it is a single-touch run by design. The Arm 1 / Run 0 pipeline it reuses is grade (a) in its own record; this build's new machinery (transform, grader accounting, guards) is synthetic-verified.

## Grade

**Grade (b) — pieces checked, the seam between them untested.** The notebook is nbformat-valid, all code cells py-compile clean, and every non-run cell executed at the desk with the outputs above. The full grade (real detector × both conventions × frozen test) closes only when the single-touch run lands. Ceiling (b) is the honest grade for an unrun build.

## Limits

- One detector (the vendored nuScenes base), one dataset, one convention pair. The number prices THIS front end's cooking cost; another base could price it differently.
- Test is touched once for this seat; a failed run does not get a quiet second touch — a re-touch needs its own record and his word.
- Runtime at the seat is an estimate from Arm 8's measured desk rate (~2.8 s/frame), not a measurement of this build.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule

---

## Completion — Dec 3, 2026 (build completion pass)

**The trap this pass fixes:** the notebook's run cell verified the frozen selection, wrote `TEST_TOUCHED`, and then graded *nothing* (it printed "RUN CELL ARMED"). The grading pass now exists, so a run produces the full pre-registered grade. Predictions IG-P1..P6, kill criteria K-IG-1..3, and the hard guards' semantics are unchanged — the guard cell was not edited.

**What was written:**

- **`code/intensity_grade.py` (new): the full grading pass as a CLI** (`--cadc-root --weights --gap-module --manifest --out-dir --conventions x255,x1`; the notebook cell is a thin wrapper, and the pass is headless-runnable on its own). It loads the gap module by path (importlib, the Stage 3 pattern); verifies the model pin — bytes + SHA-256 against gap's own constants (`MODEL_BYTES=19342067`, `MODEL_SHA256=b48eada794191301b1255a327542b772152fd9a9364b2c7c184e11e58bcbf517`, read from `edge-case-gap.py` itself) → `STOP: MODEL_PIN_MISMATCH`; builds the ORT session via `gap.repair_model_for_ort`; iterates only the manifest's **test** partition (any other `--partition` value → `STOP: NON_TEST_PARTITION_REFUSED`); loads points **ZIP-AWARE** (extracted `labeled/lidar_points/data` tree when present, else the per-drive `labeled.zip`, the calibration runner's pattern — gap main's extracted-paths-only limitation is deliberately not copied); applies the convention to `points[:, 3]` via the notebook's `apply_convention` semantics **before** voxelize; per frame computes `kept_all` (post-NMS at ≥ 0.10, the volume population) and `kept` (≥ 0.30); grades per the Arm 1 protocol — per named class (Car/Pedestrian/Cyclist) IoU-0.5 recall + distance-2.0 m recall + precision (precision vs all in-range cuboids of the mapped classes, `DET_FOR_CADC` as in gap), Truck/Bus any-class distance recall (gap's `flags["any"]` pattern), animal counts only for drive 0079 (graded frames / graded cuboids / hits within 2.0 m — no rate). Per drive × convention a partial JSON is written under `<out-dir>/partials/`; a re-run skips completed partials (resumable). Aggregates to `intensity-grade-summary.json` with per-convention rows, deltas/volume swing, IG-P1..P6 verdicts, K-IG-1 (in-run ×255 Car IoU and Pedestrian distance vs the Run 0 baselines ± 0.03), K-IG-2 (volume swing < 5%), and the guard state — and prints everything.
- **K-IG-1 baselines of record, as coded:** Car IoU ×255 test = **0.4679**, taken from `files/edge-case-gap/desk-run-b/edge-case-gap-summary.json` (`per_class.Car.total.det_recall_iou05`, cited in the script header and in the summary's `run0_car_iou_source`). **Discrepancy check (required): 0.4679 sits inside IG-P2's pre-registered 0.42–0.52 anchor band — no contradiction, nothing to resolve.** Pedestrian baselines stay the notebook's Run 0 record (distance 0.2444, IoU 0.1752). One record difference is stated plainly rather than smoothed over: the desk-run-b file's own Pedestrian-label rows (distance 0.1001 / IoU 0.0813, totals) do *not* equal the notebook's 0.2444 / 0.1752 — the notebook attributes its numbers to Arm 8 Run 0, a different record from Arm 1's desk-run-b; per the completion brief the notebook values remain the Pedestrian baselines of record, the file value is used for Car, and K-IG-1 at run time is exactly the check that adjudicates whether the in-run ×255 seam reproduces them.
- **Notebook run cell (cell-8) rewritten, order exactly as the fence requires:** `write_frozen_selection()` (from the val record; idempotent — the note's step 6) → `require_frozen_selection()` → env/path stops (`CADC_INCOMPLETE` / `WEIGHTS_NOT_FOUND`) → `touch_test_once()` → the grading pass via subprocess (`capture_output=True, text=True`, output printed) with `--out-dir` anchored to the package folder (`PKG_DIR` from the setup cell; a relative `IG_OUT_DIR` is resolved against it, fixing the audit's cwd-relative flag while keeping the launch-from-the-package-folder pattern).
- **Packaging fix (recorded per instructions):** `edge-case-freeze-manifest-nov27.csv` was **copied into this package** from `bib-calibration/` (SHA-256 of the copy verified at the desk: `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1` — identical to the frozen record). The setup cell now prefers the in-package copy and falls back to the goal-tree path; its digest check is unchanged, so either copy must match the freeze or the setup stops.
- **`code/grade_fixture.py` (new): the desk smoke** — see evidence below. **`run_all.py` (new): automation-standard runner** (nbconvert --execute, tee to `run-output/run_log.txt`) — py-compiled but **deliberately not executed in this pass**: executing it runs the notebook's run cell, and the single-touch run is the seat's, on Narsiesse's word at the seat — not a desk smoke's.

**Smoke evidence (run at the desk, Dec 3, 2026; python3 3.12.3, numpy 1.26.4, no torch / no onnxruntime):**

- `python3 -m py_compile code/intensity_grade.py code/grade_fixture.py run_all.py` → OK; every notebook code cell also py-compiles after the edits.
- `python3 code/grade_fixture.py` → **GRADE FIXTURE PASS**. Key outputs, verbatim from the run:
  - Gap module loaded from the real goal tree; its pin read back as bytes 19342067, sha256 `b48eada7…cbf517` (full string above).
  - Notebook cells executed standalone (setup → guards → machinery → desk check → guard self-test; **the run cell was NOT executed**): setup prints `FREEZE OK ebcf5ccb…c9a1` (resolved via the new in-package manifest copy), partitions {val 14, train 47, test 14}, `SETUP OK`; desk check prints the synthetic volume pair ×255 187.9 / ×1 128.6 and `DESK CHECK PASS`; guard self-test prints `STOP: FROZEN_SELECTION_MISSING`, the pair line, a first-touch line (inside its temp dir), `STOP: TEST_ALREADY_TOUCHED`, `GUARD SELF-TEST PASS`.
  - `grade_frames` on synthetic box-space frames reproduces the notebook desk-check's hand counts exactly: Car recall IoU 0.5 / precision 0.5 (TP 1, FP 1, n=2), Pedestrian recall 1.0 / precision 0.5, volume 15.0 det/frame from the planted kept_all rows; the animal path returns counts only {graded_frames 1, graded_cuboids 1, hits 1} on a planted 0079-style frame.
  - Verdict logic on planted aggregates: an in-band case → IG-P1..P4 and IG-P6 all HELD, swing exactly 20.0%, K-IG-1/K-IG-2 clear; a planted ×255 Car IoU of 0.30 → IG-P2 MISSED and K-IG-1 FIRED; a planted 3.33% volume swing → K-IG-2 FIRED and IG-P1 MISSED.
- CLI guard checks (desk, dummy paths, both stop before any data read or ORT import): `--partition val` → `STOP: NON_TEST_PARTITION_REFUSED`; a 100-byte fake weights file → `STOP: MODEL_PIN_MISMATCH`.
- **Touch safety, verified after all desk work:** `find` over this package finds **no `TEST_TOUCHED` marker and no `bib-intensity-grade-out` directory** — the real run cell was never executed and the real OUT_DIR was never touched in this pass.

**Verification grade: (b)** — the grading arithmetic, verdict/kill logic, guards, pin and partition stops are desk-verified with the outputs above (grade_frames against hand counts using Arm 1's real matching machinery; the notebook's own desk check and guard self-test re-run standalone from the edited notebook). The seam — the real ORT detector pass over the frozen test — is untested by design: it *is* the single-touch run, and it has not happened. The Arm 1 / Run 0 pipeline it reuses is grade (a) in its own record.

**Automation-standard status:** the run is a single headless command at two levels — `python3 run_all.py` (nbconvert --execute, log teed to `run-output/run_log.txt`) or directly `python3 code/intensity_grade.py …` — with subprocess output captured and printed in the notebook cell, per-drive checkpoint partials making the pass resumable/idempotent, and the summary artefact + verdicts printed at the end. What prevents a desk demonstration of the full standard here: no jupyter/nbconvert and no onnxruntime on this desk VM, no CADC tree or weights staged here, and above all the run is a single-touch run that belongs to the seat.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule
