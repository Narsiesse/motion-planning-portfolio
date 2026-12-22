# XYZ-only provenance labels — Dec 22, 2026

Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt —
*Faint, Still, Rare: night, winter, small animals*. 36 of 50, no adds.
Simulation and real-data results are labelled separately below; neither
is a hardware claim. Graded loop 9,987.4 m unchanged.

## One-sentence label (use this wording)

> On real CADC validation data (1,324 frames), the XYZ-only LP-FT
> retrain missed all three registered real-data predictions: Car
> distance recall fell from 3,885/7,464 (0.5205) to 3,146/7,464
> (0.4215), Pedestrian distance recall fell from 684/3,600 (0.1900)
> to 107/3,600 (0.0297), and Pedestrian IoU-0.5 precision fell from
> 541/1,857 (0.2913) to 41/254 (0.1614); on the separate 60-frame
> simulation probe, the same retrained weights raised coincident
> vehicle share from the Q1 baseline 22/480 (0.0458) to 270/480
> (0.5625), while pedestrian share went from 9/330 (0.0273) to
> 0/330 (0.0).

## What each number belongs to

### A. Real dataset — CADC validation, XYZ-only retrain cost

Dataset and grader, identical for control and XYZ-only LP-FT:

- **Dataset:** CADC validation partition, **14 drives, 1,324 frames**.
- **Control:** frozen base detector **with intensity** (Run 0).
- **Treatment:** XYZ-only **LP-FT retrain** — intensity channel removed,
  heads then backbone block 2 + deblock 2 fine-tuned. LP-FT is the
  registered deciding arm; LP and surgery-only init are diagnostics.
- **Detection threshold:** score **≥ 0.30**.
- **Recall denominator:** ground-truth cuboids with **points_count > 0**
  whose centre is in range, **x in [0, 69.12) m, y in [-39.68, 39.68) m**.
  It is not all annotated cuboids and not frames.
- **Recall match:** same detector class, greedy by score, BEV centre
  distance **≤ 2.0 m** (`det_recall_dist2m`).
- **Precision:** stored as **TP / (TP + FP)** at BEV IoU **≥ 0.5**;
  in these control/LP-FT results TP + FP equals the stated detection
  count exactly. Target eligibility is asymmetric in the grader: TP
  counts matches to **visible-in-range** targets (`points_count > 0`),
  while FP matching uses **annotated-in-range** targets, including
  `points_count = 0` cuboids. Recall and precision therefore use
  different matches and must not be combined into one TP count.
- **Pedestrian recall class:** CADC label `Pedestrian` only.
  **Pedestrian precision group:** detector class 8 matched against CADC
  `Pedestrian` plus `Pedestrian With Object` targets. The recall
  greedy-matching pool also includes visible-in-range
  `Pedestrian With Object` cuboids competing for detector-class-8
  detections, although only `Pedestrian` cuboids enter that recall
  numerator/denominator. The labels differ; the wording above keeps
  them as separate metrics.

| ID | Real-data metric | Control with intensity | XYZ-only LP-FT | Change | Registered band/bar | Verdict |
|---|---|---:|---:|---:|---|---|
| PX-1a | Car distance recall ≤2 m | **3,885 / 7,464 = 0.5205** | **3,146 / 7,464 = 0.4215** | **−9.90 points** (739 fewer matched Cars) | Δ in [−6, +1] points | **MISSED** |
| PX-1b | Pedestrian distance recall ≤2 m | **684 / 3,600 = 0.1900** | **107 / 3,600 = 0.0297** | **−16.03 points** (577 fewer matched Pedestrians) | Δ in [−4, +2] points | **MISSED** |
| PX-2, Car prong | Car IoU-0.5 precision | **3,820 / 11,562 = 0.3304** (FP 7,742) | **2,945 / 8,539 = 0.3449** (FP 5,594) | **+1.45 points** | drop ≤5 points | Held |
| PX-2, Pedestrian prong | Pedestrian-group IoU-0.5 precision | **541 / 1,857 = 0.2913** (FP 1,316) | **41 / 254 = 0.1614** (FP 213) | **−12.99 points** | drop ≤5 points | **MISSED**, so PX-2 missed |

Numerator note: recall numerators are recovered exactly from the
summaries' rounded recall × stated visible-in-range denominator and
round-trip to the published 4-decimal recall (3,885/7,464 = 0.520498…;
3,146/7,464 = 0.421489…; 684/3,600 = 0.1900; 107/3,600 = 0.029722…).
Precision numerators and denominators are explicit TP/detection fields
in the seat summaries. Deltas use the published rounded metrics, as
registered and graded.

### B. Simulation probe — same XYZ-only weights, separate dataset

- **Dataset:** 60 labelled simulation probe frames, not CADC and not
  real-world driving.
- **Metric:** coincident share at detection score **≥ 0.30** under the
  Q1 matcher. Denominator is placed ground-truth actors. Per GT actor,
  coincident means a detection centre inside the GT BEV footprint
  **or** within **1.0 m** of the GT centre; any detector class can
  coincide, it is not one-to-one assignment, and the recorded class
  is the highest-score coincident detection's class.
- **Weights identity:** LP-FT val summary and sim match summary carry
  the same weights SHA-256, `c84bbb27…db60f1`, so A and B grade the
  same retrained model on two datasets.

| ID | Simulation metric | Q1 frozen baseline | XYZ-only LP-FT | Registered bar | Verdict |
|---|---|---:|---:|---|---|
| PX-3a | Vehicle coincident share @0.30 | **22 / 480 = 0.0458** | **270 / 480 = 0.5625**, all 270 coincident vehicle GT boxes had highest-score coincident detection class `car` | ≥0.30 resurrection | **RESURRECTION**, with NEAR-SPLIT flag standing because 0.5625 is inside matcher caution band [0.40, 0.60] |
| PX-3b | Pedestrian coincident share @0.30 | **9 / 330 = 0.0273** | **0 / 330 = 0.0** | ≥0.15 resurrection; <0.10 null | **NULL** |

Baseline provenance fence: the Q1 baseline shares in the XYZ package
are a desk transcription of the Q1 seat result; the original Q1 match
summary was not on this desk. The XYZ-only 270/480 and 0/330 are
explicit counts in the seat `match_summary.json`.

### C. Do not mix — frozen-detector mute/zero is a different experiment

These are **not** XYZ-only retrain numbers and **not** real CADC val
numbers:

- Frozen detector, simulation vehicle placements: **22/480 live →
  276/480 muted (0.575) → 372/480 zeroed (0.775)**.
- That experiment changed the input to a frozen detector. XYZ-only
  removed the channel and retrained. Quote them as separate arms or
  not at all.

### D. Diagnostics, not the headline

- **LP arm:** diagnostic split only; it decides nothing.
- **Surgery-only init:** no training; PX-4 fence not tripped. Its
  Pedestrian precision was null because it fired **0 detections**
  (TP 0 / FP 0); ruling A reads that precision as 0.0 for the
  diagnostic. Do not quote init precision as LP-FT precision.
- **PX-4:** fence not tripped; it is a wiring/leakage diagnostic, not
  a fourth real-data prediction.

## Exact short wording

> XYZ-only retraining resurrected placed simulation vehicles
> (270/480, 0.5625, versus 22/480 baseline) but missed every
> registered real-data prediction on CADC val: Car recall
> 0.5205 → 0.4215, Pedestrian recall 0.1900 → 0.0297, and
> Pedestrian precision 0.2913 → 0.1614. Intensity is a crutch the
> real-data model leans on and the simulation placement punishes;
> removing it did not meet the registered cure conditions.

## Exact interview wording

> I registered both sides before training. On 1,324 real CADC val
> frames, XYZ-only LP-FT lost 9.90 points of Car distance recall,
> from 3,885 of 7,464 visible in-range Cars to 3,146, and 16.03
> points of Pedestrian recall, from 684 of 3,600 to 107; Pedestrian
> IoU precision fell from 541 of 1,857 detections to 41 of 254.
> All three real-data predictions missed. On the separate 60-frame
> simulation probe, the same weights raised vehicle coincident
> share from 22 of 480 to 270 of 480, while pedestrians stayed at
> zero of 330. So the channel carries real signal at home and
> is implicated in the simulation transfer failure. The misses
> stand; XYZ-only did not meet the registered cure conditions.

## Sources read

- Seat results pack: desk record (path withheld)
  - `transfer-xyzonly-lpft-val-summary.json`
  - `transfer-xyzonly-lp-val-summary.json`
  - `transfer-xyzonly-init-val-summary.json`
  - `match_summary.json`
  - `match_records.json` (810 records recounted by second checker:
    480 vehicle + 330 pedestrian, 270 vehicle coincident, 0 pedestrian)
  - `preflight-census.json` (val 14 drives / 1,324 frames)
- Control: desk record (path withheld)
- Registration: desk record (path withheld)
- Grade: desk record (path withheld)
- Grader definitions: desk record (path withheld),
  `code/probe_stats.py`, `code/match_detections_xyz.py`, and
  `code/xyz_verdict.py` in the same package
- Frozen mute/zero context: desk record (path withheld)
  and desk record (path withheld)
- Programme context (36/50, graded loop): desk record (path withheld)
- Q1 baseline transcription fence: desk record (path withheld)

Second checker: independent audit PASS on every count, denominator,
delta, verdict, and experiment separation; definition/source gaps it
named are closed above.

Verification grade: **(a)** for arithmetic recomputed here from seat
summaries and control summary; **(b)** for Q1 baseline provenance
(transcribed shares, original Q1 summary not on desk) and for the
weights-file hash seam (two seat artifacts agree; seat weights file
itself was not re-hashed here).
