# BIB #23 — Domain Generalisation as Measurement — BUILD NOTE

**Date:** Dec 1, 2026. **Status: BUILT, desk-run end-to-end on the real existing output files (see Grade).**
**Governing source:** §R14 entry #23 in `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` — "Domain generalisation … MISSING … Cheapest test: a DG-style holdout re-slice of existing grades — desk arithmetic on Arm 1's per-date outputs; it prices Arm 6's taxonomy claim before any DG method is adopted." Seat: Arm 6 × Arm 8.
**Deliverable:** `bib-dg-reslice.ipynb` (6 cells, 4 code) + `edge-case-freeze-manifest-nov27.csv` (package copy, SHA-256 verified below) + `dg23_summary.json` (the desk run's output, in this folder).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cell before any measurement runs:**

- The **pack folder** sits as ONE folder containing: `bib-dg-reslice.ipynb` · `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`).
- **No CADC download, no GPU, no model run.** This build is arithmetic on two existing summary files. Both must be reachable from the notebook's folder (the setup cell searches upward from the notebook for them and stops by name if absent):
  - Arm 1 summary: `files/edge-case-gap/desk-run-b/edge-case-gap-summary.json`
  - Arm 8 Run 0 summary: `hidden_files/edge-case-transfer-scratch/runs/run0/transfer-run0-test-summary.json`
- **Python:** any Python 3 with the standard library only (json / hashlib / csv / pathlib). No numpy, no torch, no Jupyter server requirement beyond opening the notebook — Jupyter with a plain Python 3 kernel, or run the cells in order in any Python session.
- **Time:** seconds. **His time ~5 min:** run the cells, send back `dg23_summary.json`.

**Steps (run the cells top to bottom, one at a time):**

1. Run the **setup cell** — it must print `FREEZE OK ebcf5ccb…` with the split `train 47 / val 14 / test 14`, then the two source paths it found.
2. Run the **machinery cell** — it must print `MACHINERY SELF-TEST OK` (a synthetic two-date table with hand-checkable numbers).
3. Run the **measurement cell** — prints the full re-slice for Arm 1 and Run 0, Car and Pedestrian.
4. Run the **verdict cell** — prints DG23-P1…P5 as HELD/MISSED and whether DG23-K1/K2 fired, and writes `dg23_summary.json`. Send that file back.

**Named stops** (the notebook raises `STOP: <NAME>`): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `PARTITION_FENCE` · `ARM1_SUMMARY_NOT_FOUND` · `RUN0_SUMMARY_NOT_FOUND`.

---

## Design / change record

§R14 #23 asks for domain generalisation **as measurement, not as a method**: before anyone adopts a DG training method, price how much of the headline grade is a domain (date/condition) effect, using grades that already exist. This pack does exactly that and nothing more:

- **No new inference. No new test touch.** The frozen test partition was graded once by Arm 1 and once by Run 0; this build re-slices those two already-produced per-date tables. Re-slicing already-produced test outputs is arithmetic on records, and it is stated that plainly wherever the numbers are used.
- **The re-slice, per detector × class:** pooled recall (recomputed from the per-date table, checked against the recorded pooled figure), per-date recall, leave-one-date-out (LODO) pooled recall and its delta vs pooled, each date's share of total false negatives, per-date spread (max − min), and the worst date.
- **Frozen split fence:** train 47 / val 14 / test 14 drives; manifest SHA-256 `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1` (verified on the package copy at build time and in-notebook at run time). The manifest is used here only as the fence record — this build enumerates no drives at all.

## Pre-registered predictions (registered in the notebook before its measurement cells)

- **DG23-P1** — Arm 1 Car LODO after removing 2018_03_07 rises **+0.05 to +0.10** over pooled 0.4679 (known symptom: that date reads 0.1515 vs pooled 0.4679).
- **DG23-P2** — 2018_03_07's share of Arm 1's total Car FN **> 0.25**, despite holding only 0.195 of visible Car cuboids.
- **DG23-P3** — Arm 1 Car per-date spread **> 0.30**.
- **DG23-P4** — Run 0's worst Car date is also 2018_03_07, with a positive LODO delta **smaller** than Arm 1's.
- **DG23-P5** — Arm 1 Pedestrian FN mass is dominated by 2019_02_27 (share **> 0.70**) — the single-date story is class-dependent.

## Kill criteria

- **DG23-K1** — All Car LODO deltas within ±0.02 AND spread ≤ 0.10 → per-date spread is within noise of pooled; Arm 6's taxonomy premise weakens — record it, adopt no DG method on this evidence.
- **DG23-K2** — The two detectors disagree on the worst date → the "one bad date" story is detector-specific, not a domain fact — record it and stop the taxonomy pricing here.

**Neither kill fired** (desk run, below).

## Desk-check results — actually run here, Dec 1, 2026

- **Notebook validity + syntax:** `nbformat.validate` passes (6 cells); all **4 code cells py-compile clean**.
- **End-to-end desk run on the real files** (the notebook's own cells, executed in order against `files/edge-case-gap/desk-run-b/edge-case-gap-summary.json` and `hidden_files/edge-case-transfer-scratch/runs/run0/transfer-run0-test-summary.json`; output written to `dg23_summary.json` in this folder):
  - Arm 1 Car: pooled **0.4679** (n = 10,950 — recomputed, matches the recorded pooled figure). Per-date: 2018_03_06 **0.5025** · 2018_03_07 **0.1515** · 2019_02_27 **0.5502**. Spread **0.3987**.
  - LODO Car (Arm 1): removing 2018_03_07 → **0.5448 (Δ +0.0768)** · removing 2018_03_06 → 0.4645 (Δ −0.0035) · removing 2019_02_27 → 0.2635 (Δ −0.2044).
  - Car FN shares (Arm 1): 2018_03_07 **0.312** · 2019_02_27 0.603 · 2018_03_06 0.086.
  - Run 0 Car: pooled 0.4545; per-date 0.3779 / **0.3058** / 0.5051 — worst date is again **2018_03_07**; its LODO delta **+0.0361**, smaller than Arm 1's +0.0768.
  - Arm 1 Pedestrian: pooled 0.0813; 2019_02_27 holds FN share **0.843**.
  - **Verdicts: DG23-P1 HELD · P2 HELD · P3 HELD · P4 HELD · P5 HELD. DG23-K1 not fired · DG23-K2 not fired.**
- **Machinery self-test:** synthetic two-date table (100 @ 0.5, 100 @ 0.0) → pooled 0.25, LODO 0.5, FN share 0.6667 — exact.
- **Freeze pin:** package manifest SHA-256 re-verified = `ebcf5ccb…a6a1`; split counted 47/14/14 in-notebook.

**What the measurement prices:** one date (2018_03_07) costs Arm 1's Car headline ~7.7 points of pooled recall and carries 31% of its Car misses on 20% of its Car cuboids; the effect is real in both detectors but roughly half as strong in Run 0. That is the price tag Arm 6's snow-taxonomy claim has to beat before any DG method is adopted. Pedestrian does not follow the same story (its FN mass sits in 2019_02_27) — a taxonomy that only explains Car is a partial taxonomy, and the pack records that.

## Grade

**(a) for the re-slice measurement only** — it is pure desk arithmetic on existing outputs, and it was run end-to-end here on the two real files named above, output in hand (`dg23_summary.json`). Everything beyond that measurement (any DG method, any taxonomy adoption) is unbuilt and ungraded — this pack prices the claim, it does not adopt it.

## Limits

- Only 3 distinct dates exist in the frozen test partition; a "domain" here is a date, and dates bundle weather, route, and scene mix — this prices the taxonomy claim, it does not identify which bundled factor drives the gap.
- Per-date tables are rounded to 4 decimals in the source summaries; TP counts recovered from n × recall are approximate at the ±1-cuboid level. Deltas at the 0.01 level are safe; at the 0.001 level they are not.
- Re-slicing is arithmetic on records of already-run test grades. It licenses no new headline and no new test touch.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule
