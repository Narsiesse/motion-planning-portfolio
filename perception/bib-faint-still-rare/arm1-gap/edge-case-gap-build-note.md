Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — Arm 1: GAP (the baseline measurement)

*Faint, Still, Rare — Arm 1 of the research plan (`files/edge-case-research-plan-nov27.md`). The foundation order was census → freeze → gap; the census (Phases 0–2) and the freeze (`hidden_files/edge-case-freeze-nov27.md`) stand before this build. This note, including every prediction in §4, was written BEFORE the Gap run. Misses stand.*

## 1. The job

Measure the gap: our existing stack, **unchanged**, on CADC (Waterloo winter) — per class, per condition — plus the ground-residual (height-above-road) layer graded as a detector in its own right, per the plan's ways-of-looking addendum (Arm 5's 3D form, ranked #1: every LiDAR stack's ground filter already computes this residual; mainstream pipelines subordinate it to closed-set detectors). The Gap number is the baseline every later arm is graded against. No baseline, no claims.

## 2. The machinery — unchanged, named

- **Detector:** the stack's detector of record — NVIDIA CUDA-PointPillars `pointpillar.onnx`, pinned (19,342,067 bytes, SHA-256 `b48eada7…cbf517`), ORT repair exactly as the cap-fix build shipped it (ReduceMax keepdims fix + PPScatterPlugin replacement, weights verified byte-identical), pipeline carried **verbatim** from `lidar-cap-fix.ipynb` cells 7–9: spec constants from the model's published config, `voxelize` with the cap fix (seeded sampling at SAMPLE_SEED 7), `decode` at 0.1, NMS at IoU 0.01, kept boxes at the stack's reporting threshold **≥ 0.30**. A secondary line reports the composed run's swept operating point (Car 0.40 / Pedestrian 0.35 / Cyclist 0.40).
- **What changes:** only the frame source — CADC `labeled/lidar_points/data/*.bin` instead of KITTI odometry `.bin`. Both are (N, 4) float32 x, y, z, intensity in the vehicle LiDAR frame. Dataset plumbing is not machinery.
- **Stated risk, on the record before the run:** CADC is a 32-beam sensor in snow vs the model's 64-beam fair-weather training; a near-zero result everywhere would raise a frame-convention question. The annotation geometry argues the frames agree (Phase 0: the roadside animal's cuboid sweeps x +69.8 → −117.3 m at near-constant y — x longitudinal, y lateral, as KITTI). If the detector returns ~nothing on Cars, that is reported as the measured gap with the convention question named — not silently "fixed" by rotating inputs, which would break the unchanged fence.

## 3. Grading — rules fixed in advance

- **Data:** the frozen **test** partition only (freeze §7: headline numbers come from test). Every frame of every test drive.
- **Gates (both project conventions, both reported):** strict = BEV IoU ≥ 0.5 (the Layer 3 accuracy convention); association = centre distance ≤ 2.0 m (the tracking convention). One-to-one greedy matching, detector boxes by descending score.
- **Populations (Phase 0 §4 rule — counts name their population):** headline = LiDAR-visible cuboids (`points_count > 0`) whose centre lies in the detector's forward range (x ∈ [0, 69.12], |y| ≤ 39.68); secondary lines = all annotated cuboids in range, and all cuboids overall. The range fence is part of the machinery (the model cannot see behind the vehicle) and is reported, not hidden.
- **Class mapping:** Car→Car, Pedestrian→Pedestrian, Bicycle→Cyclist. *Pedestrian With Object* is graded against Pedestrian detections as its own named row (no exact class). **Unnamed classes** (Truck, Bus, Garbage Containers on Wheels, Traffic Guidance Objects, Horse and Buggy, Animals) have no detector class: they are graded for **any-class hits** — a kept box of any class at the gate — which measures whether the stack sees anything there at all.
- **Per class × per date** (2018_03_06 / 2018_03_07 / 2019_02_27 = the condition axis CADC offers), recall at both gates; precision for the three named classes.
- **The animal:** drive 0079, per-frame, fenced as a case study (freeze §3): for each of the 26 LiDAR-visible frames — the animal's `points_count`, detector any-class hit at 2.0 m (≥ 0.30), residual signal presence, residual blind-cluster hit. The 58 zero-point frames are listed as not gradeable, not as misses.
- **Ground-residual layer (graded two ways, both named):**
  - *Signal presence* — a cuboid counts as signal-present if ≥ 3 of its own points (pinned convention: rotate by −yaw, half-extents (dim.y, dim.x, dim.z)/2) have height-above-ground in the band **[0.15, 1.2] m**. This grades whether the signal exists on the object — "the ground filter's waste bin" claim.
  - *Blind clusters* — the deployable form: residual points (same band) clustered blind (0.4 m grid connected components, ≥ 3 points), cluster centroid matched to cuboids at the 2.0 m gate, one-to-one. Clusters matching no annotated cuboid are counted per frame as the false-positive cost.
  - *Ground estimate:* 0.8 m BEV cells over the detector range; ground z = 10th percentile of point z per cell (cells with ≥ 5 points); empty cells filled from nearest filled neighbours; 3×3 mean smoothing. Points in cells that stay unfilled are excluded from residual grading and counted.

## 4. Predictions — written before the run; misses stand

- **G1** — Car recall (LiDAR-visible, in-range, IoU ≥ 0.5, ≥ 0.30) lands in **0.55–0.85** — real but below the KITTI record (Layer 3: R 0.979 @ 0.5 on its sparser population): 32-beam winter costs returns.
- **G2** — Pedestrian recall (2.0 m gate) below Car's, in **0.15–0.45**.
- **G3** — Bicycle (as Cyclist) recall at 2.0 m **< 0.30** (few, thin, snow-season rare).
- **G4** — **The animal: detector any-class hits in 0 of the 26 LiDAR-visible frames** (2.0 m gate, ≥ 0.30). The emblem prediction of the whole project: the closed set does not fire on it, ever.
- **G5** — Truck any-class hit rate (2.0 m) in **0.30–0.60** — truck-sized geometry partially fires the Car class; the other unnamed classes (Bus, Garbage Containers, Traffic Guidance, Horse and Buggy) each below Truck's rate.
- **G6** — Residual signal presence on the animal in **≥ 12 of the 26** visible frames (17 frames carry ≥ 3 points in total; the height band will remove some).
- **G7** — Residual blind clusters match the animal in **≥ 8 of 26** frames at 2.0 m — AND blind-cluster false positives average **≥ 3 per frame** across the test drives (snowbanks, spray, vegetation): the residual is a proposer, not a detector, and its cost side will show it.
- **G8** — Car residual signal-presence recall (LiDAR-visible, in-range) **≥ 0.85**, above the detector's Car recall: geometry survives where classification drops.
- **G9** — Car precision at ≥ 0.30 (IoU 0.5) in **0.20–0.50**, below the KITTI record (0.629): snow clutter fires the classifier.

## 5. Deliverables

- `edge-case-gap.py` — the desk build (pipeline carried verbatim; CADC loader; both graders).
- `edge-case-gap-summary.json` — the run's numbers, per class × per date, both gates, both populations, the animal per-frame table, timings with the machine named.
- `edge-case-gap-per-frame.csv` — per-frame detector + residual counts for every test frame.
- This note, with §6 appended after the run: results, prediction grades, misses standing.

## 6. Results — desk run, Nov 28, 2026 (grade (a): ran here, output in hand)

**Run:** frozen test partition, 14 drives, **1,353 frames**, every frame graded. Machine: desk VM (Linux x86_64, shared CPU), onnxruntime 1.32.0, CPU provider. Wall 4,857 s (3.59 s/frame, detector + residual passes). Model PIN OK (`b48eada7…`); ORT repair as shipped (`keepdims_fixed 1, nodes_added 21`). Outputs: `desk-run-b/edge-case-gap-summary.json` + `edge-case-gap-per-frame.csv`. (First launch was killed by a VM replacement after 1 drive; the completed run is the clean relaunch into `desk-run-b/`. Two sibling attempts by another session died the same way in `desk-run/`; no outputs were shared between attempts.)

### Headline — the Gap, per class (LiDAR-visible, in-range population; detector ≥ 0.30)

| Class | Cuboids | Detector recall (IoU 0.5) | Detector recall (2.0 m) | Any-class (2.0 m) | Residual signal | Residual blind |
|---|---|---|---|---|---|---|
| Car | 10,950 | **0.468** | 0.490 | 0.490 | 0.813 | 0.752 |
| Pedestrian | 3,458 | 0.081 | **0.100** | 0.186 | 0.874 | 0.749 |
| Truck (unnamed) | 706 | — | — | 0.482 | 0.939 | 0.772 |
| Bus (unnamed) | 120 | — | — | 0.017 | 1.000 | 0.525 |
| Garbage Containers (unnamed) | 131 | — | — | 0.061 | 0.710 | 0.542 |
| Traffic Guidance (unnamed) | 265 | — | — | 0.072 | 0.094 | 0.343 |
| Pedestrian With Object | 44 | — | — | 0.091 | 0.546 | 0.636 |
| **Animals (0079)** | **19 graded** | **0.000** | **0.000** | **0.000** | **0.632** | **0.684** |
| Bicycle | **0 in test** | — | — | — | — | — |

Precision (IoU 0.5, ≥ 0.30): Car **0.450** (11,391 detections, 5,124 TP) · Pedestrian 0.453 (620 detections) · Cyclist 0.000 (161 detections, **zero TP — and the test partition contains no Bicycle cuboids at all**, so every Cyclist detection was necessarily false).

Per date, Car IoU recall: 2018_03_06: 0.503 · **2018_03_07: 0.152** · 2019_02_27: 0.550. The heavy-snow date is where the detector collapses; the residual signal on the same date holds 0.609.

The swept KITTI thresholds (Car 0.40) made Car recall *worse* on CADC (0.428 vs 0.468 at 0.30): the KITTI-picked operating point does not transfer.

### The animal (0079, case study — never a class rate)

Of 26 LiDAR-visible frames, 19 are in the detector's forward range (frames 40–44, 49, 72 are past the sensor as the ego passes). **Detector: 0 hits in all 19 graded frames** (and nothing in the 7 out-of-range frames either). **Residual signal presence: 12 of 19. Residual blind-cluster match: 13 of 19** — a clean run through the dense pass (frames 27–39), exactly where Phase 1 found the points. The signal is there, in the waste bin, on every frame the laser touched the animal with ≥ 3 usable points. The six graded frames without signal carried 1–2 points each or sat over unfilled ground cells.

### The residual layer's cost, stated plainly

Blind clusters: 158,067 total; **143,468 matched no annotated cuboid — 106.0 false clusters per frame.** The signal-presence grade (which cheats by looking inside known boxes) shows the information exists; the blind proposer, at this ground estimate and band on winter data, buries it under snowbanks, spray, banks and ground error. As implemented it is a measurement of what's available, not yet a usable candidate source. That gap — signal 0.63–0.87 by class vs 106 FP/frame blind — is the honest Arm 1 output, and it prices the work Arms 2/5 have to do.

### Prediction grades (§4, unedited)

- **G1 — MISSED.** Car recall 0.468, below the 0.55–0.85 band. The gap is bigger than predicted even for the detector's best class.
- **G2 — MISSED.** Pedestrian recall (2.0 m) 0.100, below the 0.15–0.45 band. The ordering clause held (Pedestrian far below Car).
- **G3 — UNGRADEABLE.** The frozen test partition contains **zero Bicycle cuboids** (label census over all 14 test drives: none). Date-only stratification put the dataset's bicycles in train/val. No population, no grade — the claim stays unmeasured, and the 161 Cyclist detections stand as pure false positives.
- **G4 — HELD.** Animal: detector any-class hits in **0** of the visible frames, as predicted.
- **G5 — HELD.** Truck any-class recall 0.482, inside 0.30–0.60; every other unnamed class below it (Bus 0.017, Garbage 0.061, Traffic Guidance 0.072, PWO 0.091).
- **G6 — HELD, exactly at the bar.** Animal residual signal in **12** of the graded frames (12 of 19 in-range; 12 of 26 visible counting the out-of-range frames the detector cannot see either). Predicted ≥ 12.
- **G7 — HELD as written, magnitude flagged.** Blind-cluster animal matches 13 (≥ 8 ✓); blind FP **106.0 per frame** (≥ 3 ✓) — the FP leg held in the wrong direction by 35×. The prediction's floor framing stands, and so does the finding: the proposer's noise on winter data is the dominant problem.
- **G8 — MISSED.** Car residual signal recall 0.813, below the 0.85 bar — while standing far above the detector's 0.468, as the ordering clause required.
- **G9 — HELD.** Car precision 0.450, inside 0.20–0.50.

**Score: 5 held, 3 missed, 1 ungradeable.**

### What Arm 1 establishes (claim scope: this detector, this data, these gates)

1. The stack's detector, unchanged, loses roughly **half the cars, nine-tenths of the pedestrians, and all of the animal** on frozen winter test data. The 2018_03_07 snow date is the worst of it (Car 0.152).
2. A class-free height-above-ground signal is present for most visible objects the detector misses — Pedestrian 0.874, Car 0.813, the animal 12–13 of 19 graded frames — **in the points the ground filter throws away**.
3. Recovering that signal blind costs ~106 false clusters/frame with this ground estimate. The information exists; the cheap proposer can't yet afford it. Persistence (Arm 2) is the named next test: real objects persist, snow noise mostly doesn't stay put — that is a prediction Arm 2 now has to carry.
