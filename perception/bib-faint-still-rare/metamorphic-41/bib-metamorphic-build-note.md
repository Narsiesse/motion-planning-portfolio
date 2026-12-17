# BIB #41 — Coverage-Guided + Metamorphic Testing of Our Own Graders — BUILD NOTE

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked on synthetic fixtures; the real Arm 1 grader is wired by path, compiled, and inventoried — its matching code is not re-run by this pack (see Grade).**
**Governing source:** §R14 entry #41 in `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` — "Coverage-guided & metamorphic testing … MISSING as named methods — though §R7's intensity-convention census was an unnamed metamorphic test, and it caught a 28% volume swing. Seat: our own graders. Cheapest test: formalise §R7 plus identity/shuffle relations over the Arm 1 grader and run them — pure desk work."
**Deliverable:** `bib-metamorphic-graders.ipynb` (6 cells, 4 code) + `edge-case-freeze-manifest-nov27.csv` (package copy, SHA-256 verified below) + `mt41_summary.json` (the desk run's output, in this folder).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cells before any relation runs:**

- The **pack folder** sits as ONE folder containing: `bib-metamorphic-graders.ipynb` · `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`).
- **Python:** Python 3 standard library only for the relations (json / hashlib / csv / pathlib / random / ast). No numpy, no torch, no GPU, no downloads.
- **Real-grader wiring (optional at run time, named if absent):** the notebook searches upward from its folder for the real Arm 1 grader at `files/edge-case-gap/edge-case-gap.py`. If it is not found, the notebook prints `STOP: ARM1_GRADER_NOT_FOUND`, the synthetic relations still run, and the wiring is recorded as UNVERIFIED — never silently assumed (MT41-K3).
- **Time:** seconds. **His time ~5 min:** run the cells, send back `mt41_summary.json`.

**Steps (run the cells top to bottom, one at a time):**

1. Run the **setup cell** — it must print `FREEZE OK` with the split `train 47 / val 14 / test 14`, then either `ARM1 GRADER FOUND <path>` or the named stop line above.
2. Run the **machinery cell** — builds the reference grader, the synthetic detector, and the 20-frame fixture (the same 20-frame shape as §R7's convention check).
3. Run the **relations cell** — prints MT41-P1…P5 verdicts with the actual numbers.
4. Run the **coverage / wiring cell** — prints the coverage report and the real-grader inventory, and writes `mt41_summary.json`. Send that file back.

**Named stops:** `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `PARTITION_FENCE` · `ARM1_GRADER_NOT_FOUND` (non-fatal: recorded, synthetic results stand).

---

## Design / change record

§R7 was a metamorphic test before this programme had the word: Run 0's build-time convention check ran 20 val frames under both intensity conventions — ×255: **153.2** mean post-NMS detections/frame at ≥ 0.10; ×1: **119.9** (recorded in the transfer build note §1). A pure unit change should not change the world; volume moved **+27.8%** ((153.2 − 119.9)/119.9 ≈ the "28% volume swing" §R14 #41 cites). This pack formalises that test and adds the oracle-free relations around it:

- **Reference grader (included in the pack):** a small deterministic counts-grader (`grade_counts`: per-class recall/precision + totals) and a synthetic detector (`detect`: candidate scores, an intensity scale multiplying effective scores — the S8 shape). The relations run against this pair on synthetic fixtures.
- **Relations:** identity (same input → same grade) · label-shuffle (permuting class names permutes the table, totals invariant) · intensity-rescale in two forms (unit-true: threshold rescaled with the scores → grades exactly invariant; fixed-threshold: the §R7 accident shape → volume moves, rankings hold within tolerance) · frame-drop (TP never increases; recall gap within tolerance on a homogeneous stream).
- **Coverage report:** the notebook records which grader/detector functions the relations exercise and which relations ran, and inventories the real Arm 1 grader's functions by AST (presence + py-compile, no import, no run).
- **Fixture scale note (stated in the notebook, before its graded run):** the synthetic detector's scores are linear, so a literal ×2.55 rescale saturates the fixture. The graded analogue uses **×1.28 at threshold 0.50**, the scale taken from §R7's own measured ratio (153.2/119.9 = 1.278) — the scale that produced the real swing. The first desk attempt (threshold 0.30, ×2.55) is recorded under Desk checks as a fixture defect, fixed once.
- **Frozen split fence:** train 47 / val 14 / test 14; manifest SHA-256 `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1`. This build touches no partition's data at all — the manifest is the fence record only.

## Pre-registered predictions (registered in the notebook)

- **MT41-P1 (identity)** — grading the same fixture twice gives identical tables.
- **MT41-P2 (label-shuffle)** — permuting class names permutes the table exactly; totals invariant.
- **MT41-P3 (intensity)** — unit-true rescale: grades exactly invariant. Fixed-threshold rescale: detection volume moves **+15% to +40%** on the fixture.
- **MT41-P4 (ranking tolerance)** — under the fixed-threshold rescale, Spearman rank correlation of per-class recalls vs the original ranking **≥ 0.80**.
- **MT41-P5 (frame-drop)** — subset TP ≤ full TP (exact); subset recall within **0.10** of full-set recall on the homogeneous fixture.

## Kill criteria

- **MT41-K1** — identity or label-shuffle fails on the reference grader → the grader pattern is unsafe; fix the pattern before trusting it on any real grade.
- **MT41-K2** — unit-true rescale changes any grade → a hidden absolute-scale assumption exists in the grading path; name it before any further convention change.
- **MT41-K3** — real Arm 1 grader absent at run time → named stop; wiring recorded UNVERIFIED.

**No kill fired** on the graded desk run (below). K1/K2 are wired as the P1/P2 and P3-unit-true verdicts respectively.

## Desk-check results — actually run here, Dec 1, 2026

- **Notebook validity + syntax:** `nbformat.validate` passes (6 cells); all **4 code cells py-compile clean**.
- **Fixture defect, recorded and fixed once:** desk attempt 1 (threshold 0.30, ×2.55) saturated the fixture — base recalls Car 1.0 / Pedestrian 0.95 / Truck 1.0, fixed-threshold swing only **+10.2%** (vol 254 → 280), ranking Spearman **0.5** on ties. A saturated fixture exercises nothing. Fix: threshold 0.50 and the ×1.28 analogue scale from §R7's own ratio (above). The prediction bars did not move.
- **Graded desk run (the notebook's own cells, executed in order; output in `mt41_summary.json` in this folder):**
  - MT41-P1 identity: **True** (two gradings identical).
  - MT41-P2 label-shuffle: **True** (table permutes exactly, totals invariant).
  - MT41-P3: unit-true rescale **exactly invariant (True)**; fixed-threshold swing **+26.4%** (vol 178 → 225) — inside the +15–40% band and close to §R7's real +27.8%. **HELD.**
  - MT41-P4: Spearman **1.0** (rankings unchanged: Truck > Car > Pedestrian at recalls 0.95/0.88/0.875 → 1.0/0.99/0.90). **HELD.**
  - MT41-P5: TP monotonicity **True**; subset-vs-full recall gap **0.0125**. **HELD.**
- **Coverage:** functions exercised = `detect`, `grade_counts`; relations run = identity, label_shuffle, intensity_unit_true, intensity_fixed_threshold, ranking, frame_drop.
- **Real-grader wiring:** `files/edge-case-gap/edge-case-gap.py` found, **py-compile OK**, and all 7 inventoried grader functions present: `bev_iou`, `greedy_match_det`, `blind_clusters`, `ground_heights`, `voxelize`, `decode`, `nms`.
- **Freeze pin:** package manifest SHA-256 re-verified = `ebcf5ccb…a6a1`; split counted 47/14/14 in-notebook.

## Grade

**(b) — pieces checked, the seam between them untested.** The relations run end-to-end here on the included reference grader over synthetic fixtures (that desk run is (a)-grade for the reference grader itself), and the real Arm 1 grader is verified present, compilable, and complete in its function inventory. What is NOT done: the relations are not run through the real grader's matching code (`greedy_match_det` / `bev_iou` on real detections) — that seam is the next step and is stated, not hidden. Per the pack's grade ceiling, the pack as a whole is (b).

## Limits

- A pass here certifies the grading *pattern* and the intensity convention's behaviour, not every line of `edge-case-gap.py`.
- Frame-drop recall monotonicity is not a theorem in general (dropping bad frames can raise recall); MT41-P5 registers TP monotonicity as exact and the recall gap as a tolerance check on a homogeneous stream. A failure on heterogeneous real data is a heterogeneity finding first, a grader finding only after that is ruled out.
- The §R7 numbers (153.2 vs 119.9) are quoted from the transfer build note's recorded convention check; this pack does not re-run the detector.
- The synthetic detector's score model is linear; a real network's response to an intensity rescale is not — which is precisely why §R7's real swing (27.8%) and the fixture's analogue swing (26.4%) agreeing is a sanity check, not a validation of the model.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule
