# BIB #3 — Post-hoc OOD scores (energy + Mahalanobis) — build note (Dec 2, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## Run instructions (read first)

- **Seat:** desk CPU or his PC — no GPU, no download, no pod. Python: the transfer venv (`hidden_files/edge-case-transfer-venv/bin/python`) so torch and the pack's byte-identical `pp_model.py` import cleanly.
- **Order:** open `bib-ood-scores.ipynb` → run the two desk-check cells (synthetic + smoke; both must print PASS / SMOKE OK) → set `RUN_FULL = True` and run the run-stage cell (extracts val, then test) → run the grade cell and the OOD-P4 cell.
- **Machine time:** order 1–3 h CPU for both partitions at Run 0's inference pace (slower on the shared desk VM). **His time:** ~10 min — launch, then return the grade cell's printed AUROC table + verdict lines.
- **Named stops:** `K-OOD-1 REPRODUCTION FAIL` / `K-OOD-1b TAP MISMATCH` (extractor guards — stop, do not grade); `STOP: CALIBRATION_INPUT_MISSING` is a different pack's stop (#33), not this one.

## What this is

Recipes §R14 entry #3 (post-hoc OOD scoring) stood **HAVE-PARTIAL**: the MSP half is the programme's de facto gate — every 0.30 threshold in the programme is an uncalibrated max-softmax gate — while the **energy** and **Mahalanobis** halves had never been computed. This pack computes both for Arm 8's Run 0 detector on the frozen partitions and grades their TP-vs-FP separation against the raw score's, under the pre-registration in the notebook (OOD-P1…P4, kills K-OOD-1/1b/2/3).

**Definitions, with the adaptation stated, not hidden:** the published energy score assumes one classifier's logits; this detector has six anchor head-groups, so energy is computed over **the detection's own head-group class logits at its anchor** (T = 1). Mahalanobis uses the **64-d shared-conv feature** at the detection's anchor location — the penultimate representation every head reads — with class Gaussians fitted on **val** GT-matched detections (Arm 1 protocol), tied covariance, shrinkage 0.05.

## The premise correction (a finding of this build)

§R14's cheapest test read: "compute both scores from Run 0's saved outputs on the frozen test — desk arithmetic on files that exist." **The files do not carry what the test needs.** Run 0's saved outputs are decoded detections only — per-frame (N, 9) rows of [box7, label, score]; no logits, no features were ever saved. The build therefore re-runs the forward pass with two taps, replicating the decode with anchor indices carried through `postprocess`'s exact procedure (thresholds and per-class NMS unchanged; `pp_model.py` copied byte-identical, SHA-256 `f159735765f656e830209fb1639c1423c09410397613eaa5d6e6d9540cd2d9e1`). The §R14 entry's HAVE-PARTIAL status stands; its cheapest-test line is corrected by this note.

## Desk checks (ran here, Dec 2, 2026)

- `ood_core.py` synthetic tests: **ALL PASS** — energy vs hand-computed logsumexp; AUROC perfect / reversed / tied cases exact; Mahalanobis ranks a far point above the 99th percentile of inliers.
- Extractor smoke (val drive 2018_03_06_0001, first 10 frames): **SMOKE OK — worst |det − saved| = 0.00e+00.** The indexed decode reproduces Run 0's saved detections bit-for-bit, and K-OOD-1b (sigmoid of the max tapped logit = the detection's score, ≤ 1e-4) passed on every kept detection — the logit/feature tap mapping is verified, not assumed.
- Notebook: 10 cells, all code cells compile; grade cell's matching calls Arm 8's verified runner functions (`greedy_match_det`, `cuboid_box`, `in_range`, `GROUPS`) imported, not re-typed; TP = claimed under either the IoU 0.5 or the dist 2.0 m gate for its group (the union the runner's grade counts), cuboids fenced to points_count > 0 and in range, detections at the 0.30 reporting threshold.

## Grade

**Grade (b)** — machinery desk-verified including a bit-exact real-data reproduction smoke; the full val-fit + test-score run is the untested seam, at the seat named above. The frozen test is re-read for inference only — the same forward pass Run 0 already graded; the grade taken is the §R14 pre-registered score comparison, not a new detector claim.

## Limits

- Energy's per-group adaptation is this build's stated convention; cross-group energy comparisons are not claimed.
- Mahalanobis inherits the val-fit's composition: a group under 200 val TP features is ungradeable by K-OOD-2, printed, never filled.
- OOD-P4 is a single-encounter observation (n = 1), fenced as such in the notebook and here.
