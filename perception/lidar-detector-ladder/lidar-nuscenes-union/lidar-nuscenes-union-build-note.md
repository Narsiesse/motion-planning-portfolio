Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Rung 8b — the fairer ruler: rung 8's detections, re-graded under two category rulers

**What this is.** Rung 8 ran the rung 4 fullscale detector, as-is, over nuScenes-mini and graded it with the unchanged Layer 3 machinery. Its headline at the 0.30 reference, IoU 0.5 (run of record, Nov 29): **Car P 0.0071 / R 0.0326** — a near-total collapse, measured and filed. Narsiesse's ruling: *rung 8 is not done if it is not good.* This build is lever 1 of the investigation he named — the **fairer ruler**. Lever 2 (fine-tune on nuScenes) is a separate, later build and is **not** in this notebook.

**The question.** Under rung 8's ruler, Car was scored against `vehicle.car` alone, while trucks, buses, trailers and construction vehicles sat in the ignore pool — a detection landing on one was excused, but could never be a hit. KITTI, the family the detector was trained on, does not split its vehicles that way. So: how much of the 0.0326 is the detector, and how much is the ruler?

**The change (and only this change).** This notebook is a clone of rung 8's local edition. It decodes the same pinned checkpoint over the same 404 key frames **once**, exactly as rung 8 did, and grades those same detections **twice**:

- **Original ruler** — rung 8's category map, thresholds, IoU bars, range fence, visibility/ignore handling: everything identical. Its grade is checked against rung 8's run of record by a **reproduction gate** in the summary (below).
- **Union ruler** — identical in every respect except that Car is scored against the union of `vehicle.car + vehicle.truck + vehicle.bus.rigid + vehicle.bus.bendy + vehicle.trailer + vehicle.construction`. Those five categories leave the ignore pool and become scored Car entries. Nothing else moves.

**What did not change.** The checkpoint and its gate (file SHA-256 + member digest, no fallback detector), the layout gate, the adapter's transform path, the Layer 3 machinery (`score_frame`, polygon IoU, greedy matching), the checker proofs, `pillarize`, the decode-once inference at the 0.05 floor, the thresholds (reference 0.30; stack picks Car 0.40 / Pedestrian 0.35 / Cyclist 0.40), the IoU bars (0.5, 0.7), the forward-only range fence, and the sweep (printed under the original ruler, as rung 8 printed it — a diagnostic; nothing is picked from it). Seven code cells are byte-identical to rung 8's local edition (setup, work root, data gate, machinery, model, checkpoint load, inference); the checkpoint cell differs only in the two output filenames. This was asserted programmatically at build time, not eyeballed.

**The claim fence.** Nothing in this build is tuned on nuScenes. The union ruler is a different *measurement* of the same detections — reported beside the original ruler's numbers, never replacing them. Rung 8's filed numbers stand exactly as filed; this build decomposes them.

**Files** (this folder):

| file | size | cells | role |
|---|---|---|---|
| `lidar-nuscenes-union-local.ipynb` | 70,415 B | 22 | local edition only (3050, prep-env) |
| `lidar-nuscenes-union-build-note.md` | this file | — | the record |

## The two rulers, stated exactly

Read from rung 8's notebook code (`SCORED_MAP` / `IGNORE_CATEGORIES` in its adapter cell), not assumed:

| | **Original ruler** (rung 8's) | **Union ruler** |
|---|---|---|
| **Car** (scored) | `vehicle.car` | `vehicle.car`, `vehicle.truck`, `vehicle.bus.rigid`, `vehicle.bus.bendy`, `vehicle.trailer`, `vehicle.construction` |
| **Pedestrian** (scored) | `human.pedestrian.adult`, `human.pedestrian.child`, `human.pedestrian.construction_worker`, `human.pedestrian.police_officer` | identical |
| **Cyclist** (scored) | `vehicle.bicycle`, `vehicle.motorcycle` | identical |
| **Ignore pool** (entered, never scored; a detection landing on one is excused) | `vehicle.truck`, `vehicle.bus.bendy`, `vehicle.bus.rigid`, `vehicle.trailer`, `vehicle.construction`, `vehicle.emergency.ambulance`, `vehicle.emergency.police`, `human.pedestrian.personal_mobility`, `human.pedestrian.stroller`, `human.pedestrian.wheelchair` | `vehicle.emergency.ambulance`, `vehicle.emergency.police`, `human.pedestrian.personal_mobility`, `human.pedestrian.stroller`, `human.pedestrian.wheelchair` |
| **Not entered at all** (a detection there is a false alarm) | `movable_object.*`, `static_object.*`, `animal` | identical |

The adapter builds both entry lists from the same adapted boxes, and the adapter cell **proves the switch on the entries themselves**: same entries, same order, bit-identical boxes and range flags — the only permitted difference is the five union categories flipping from ignore-pool to scored Car, counted and printed (`union_flip_entries` in the summary). Any other difference stops the run. The checker gains a proof 2b: rung 8's hand-built toy frame, with the truck entry scored as Car as the union adapter produces it, must flip the excused detection into a claim — exactly TP 2 / FP 1 / FN 1 / ignored 0 (against the original ruler's TP 1 / FP 1 / FN 1 / ignored 1 on the same frame).

On rung 8's run-of-record census, the flip moves 1,315 entered annotations' categories into scope for Car (649 truck + 353 bus.rigid + 57 bus.bendy + 60 trailer + 196 construction, before the range fence cuts them to the in-range subset the run will count).

## The reproduction gate (graded in the summary, as booleans)

Under the original ruler, at IoU 0.5 / 0.30 reference, the run must equal rung 8's run of record **exactly** (from `lidar-nuscenes-mini-summary-his-run-nov29.json`):

- Car: TP 132, FP 18468, FN 3916; precision 0.0070967741935483875; recall 0.03260869565217391 (exact float equality — same ints through the same `_pr` arithmetic)
- Pedestrian: TP 2, FP 5716, FN 2266
- Cyclist: TP 1, FP 4111, FN 284
- Decoded at 0.30: 28,434 boxes
- **Cross-ruler identity:** Pedestrian and Cyclist rows identical under both rulers, at both IoU bars and both threshold settings (their maps do not change — if they differ, the ruler switch leaked)

`reproduction_gate.all_passed` is the AND of all of these. If the gate fails on the real run, the union numbers beside it are not read until the failure is explained.

## Predictions — written before the run

For the union ruler at the 0.30 reference, IoU 0.5, graded in the summary:

- **U1 — partly the ruler, mostly the sensor.** Union Car recall rises above the original ruler's 0.0326 but stays **below 0.20**. (Graded against this run's own reproduced original-ruler recall, which the gate pins to 0.0326….)
- **U2 — the big vehicles were being seen.** Union Car TP grows by **at least 25%** over the original ruler's 132 (i.e. to ≥ 165) — trucks and buses are the largest targets on the road.
- **U3 — the flood is not a labelling artefact.** Union Car precision stays **below 0.02**: widening what counts as a hit does not drain the false-alarm flood.

## Run instructions (complete, pre-checked)

**Prerequisites — all of them, before starting:**

- **Rung 8 has run on this PC** (it has — Nov 29). This build reuses its placements in the work root `C:\content\lidar_nuscenes_mini`: the extracted dataroot (`nuscenes\` holding `v1.0-mini\`; the archive `v1.0-mini.tgz` beside it also works — the notebook extracts it), and `lidar_detector_fullscale_checkpoint.pt`. Nothing new to download, copy, or place.
- **Disk:** the ~15 GB free in `C:\content` rung 8 already required; this build's own outputs are a few MB.
- **The Jupyter server must be the venv's** (kernel pinned to `prep-env` is not enough on its own — the F3/F6 lesson). If the server already runs from `prep-env`, just Run All.

**Steps:**

1. Put `lidar-nuscenes-union-local.ipynb` in `C:\content` and open it in Jupyter.
2. If the running server is not the venv's, relaunch it — two lines, in PowerShell:

   ```
   cd C:\content
   C:\content\prep-env\Scripts\python.exe -m jupyter notebook
   ```

   Then reopen the notebook from that server. **Leave that terminal open** — the server lives in it.
3. **Run All.** The setup cell is idempotent (venv and pins already in place from rung 8 — it passes as a no-op check).
4. Expect roughly 15–20 minutes on the 3050: inference is rung 8's (~6 minutes, decode once), grading runs both rulers (a few minutes more than rung 8's grading).
5. When it finishes, attach **`lidar_nuscenes_union_summary.json`** (in `C:\content\lidar_nuscenes_mini\`) in chat. The outputs zip (summary + per-frame CSV) is there too if wanted.
6. Read the gate first: the run prints `reproduction gate … PASS/FAIL` per boolean before the prediction grades.

**If the run stops with a named message** (`NUSCENES_LAYOUT_MISMATCH`, `FULLSCALE_CHECKPOINT_NOT_FOUND`): that is a gate doing its job. Send the full message back as-is; do not work around it.

## Triple-check record (Nov 27 standing rule)

1. **Desk smoke, zero error cells — grade (a) for the seams it covers.** The delivered local notebook was executed end-to-end by nbconvert on rung 8's **synthetic fixture** (schema-exact dataroot: 13 tables, 3 key frames, 19 annotations spanning scored / ignore-pool / unentered / out-of-range / zero-point cases; the fixture already contained an in-range `vehicle.truck` and an in-range `vehicle.bus.rigid`, so the union flip is exercised by real fixture entries, not just the toy proof). Detector weights were a seed-7 random-init checkpoint minted by the delivered notebook's own model code (122,187 params — the architecture is the real one; the weights are not, and every smoke grade number is meaningless by construction). The smoke harness computed both rulers' expected censuses **independently** from the fixture's placed boxes. Results, in both data forms (extracted and archive): **zero error cells**; census exact under both rulers (original: Car 5 in / 2 out, Pedestrian 3, Cyclist 3, ignore pool 4 → union: Car 7 in, ignore pool 2, **flips exactly 2**); the adapter's flip assertion and checker proof 2b both fired as designed; Pedestrian/Cyclist rows identical across rulers in the summary; summary JSON and outputs zip written. On the fixture the grade-level union delta is TP 0 / FN +2 (Car FN 5 → 7): the random detector decodes nothing above the floor, so the flipped entries register as misses — the mechanism is proven at the entry and toy-frame level, which is what a smoke can prove. The reproduction gate reads `all_passed: false` on the fixture, as it must (it is graded against the real run of record); its one fixture-meaningful boolean, `ped_cyc_identical_across_rulers`, reads **true**. U-booleans on the fixture are vacuous (U1 false, U2/U3 true on zero detections) and carry no meaning.
2. **Fresh-environment seam test — grade (a).** Both smoke runs executed in **fresh empty directories** (the harness creates them per run; nothing pre-placed but the fixture data form and the minted checkpoint), one with the dataroot extracted, one with the archive only — the notebook found/extracted and gated the data itself in both. A third run with one table deleted stopped with the named message — `NUSCENES_LAYOUT_MISMATCH: missing table file v1.0-mini/sample_annotation.json` — as designed. The desk vehicle patches only the work-root path, the search roots, and the Windows setup cell (a no-op at the desk); the delivered file keeps all three as written for his PC.
3. **Instruction audit — done against the notebook's own cells.** The setup cell creates the work root + venv and installs the pins (idempotent; all already present from rung 8); the kernel is pinned `prep-env` and the venv-server relaunch is stated in the notebook's setup section and in the instructions above, before Run All; the data/checkpoint search order in the cells matches the prerequisites as stated (work root first, then the fullscale folder); output names in the cells are the names in step 5 above. No input is discovered mid-run: every file the run needs is either already in the work root from rung 8 or created by the notebook.

**The honest grade for the real-data seam is (b): pieces checked, the seam itself untested.** What is verified end-to-end is adapter + both-ruler grading + gate code against a schema-exact fixture, with the grading machinery and decode path byte-identical to the build that produced rung 8's run of record — so the original ruler's reproduction is expected to be exact, and the gate exists to prove it rather than assert it. The build closes to grade (a) both sides when his run returns `reproduction_gate.all_passed: true` and the U-grades land.

## Deviations and choices, stated

- **The sweep is graded under the original ruler only** (rung 8's diagnostic, unchanged). The union ruler is graded at the reference threshold and the stack picks on both IoU bars — the settings the gate and U1–U3 are stated at. A union sweep would double the sweep's grading cost to produce a second diagnostic nobody picks from.
- **The summary's side-by-side is original-vs-union**, replacing rung 8's KITTI anchor block: the comparison this build exists for is ruler against ruler on identical detections. The rung 4 summary JSON is therefore not an input to this build; the gate's expected values are embedded in the summary cell, sourced from rung 8's filed run of record.
- **The per-frame CSV gains one column** (`entries_scored_in_union`) and a union filename; all rung 8 columns are carried unchanged.
- **The fixture was reused as-is** — it already contained the truck and bus the union test needs (placed there by rung 8's build for the ignore pool), so no regeneration was required; the smoke harness's union expectations were computed from its placed boxes independently of the notebook.

## Limits, stated on the build

- One detector, one second family, now two rulers: the union number is a measurement decomposition, not a new capability claim. The detector still scores what it scores under the original ruler; both numbers are reported.
- The union correspondence (KITTI's vehicle eye ≈ nuScenes' six vehicle categories) is a stated modelling choice, fenced as such — emergency vehicles deliberately stay in the ignore pool under both rulers, as they did on KITTI's taxonomy rule.
- Forward-only grading on a 360° dataset, inherited from rung 8: the rear hemisphere is out of scope by construction, counted under both rulers, not hidden.
