Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — the CADC trip: the rung-4 detector, unmodified, in the winter world, under the Layer-3 ruler

*The rung-8 protocol (Layer-3 grading, as shipped in `lidar-nuscenes-mini` and reused by lever 2) pointed at the BIB frozen CADC test split — the same split Arm 1 (Gap) measured with the stack's ONNX PointPillars. One question only: what does the sprint's own detector — the rung-4 run of record, no fine-tune, no adaptation — see in the winter world, graded by the strict ruler? This note, including every prediction in §4, was written BEFORE the trip run. Misses stand.*

## 0. Provenance of the predictions (stated plainly)

The original T1–T3 texts for this build were written in a brief on the morning of Nov 29, 2026; that build halted on a safeguard before anything was built, and the texts were not saved to any file (a search of `~/memory/` and the goal files on Nov 29 evening finds only the record that they "read sound"). **The T1–T3 below are therefore fresh predictions, re-written before this run**, anchored to Arm 1 Gap's measured numbers on this same test split. They are not the original wording and are not presented as such.

A second provenance note: while extracting the lever-2 notebook's machinery for reuse, one read (the feature-build cell) was flagged by a system execution-risk check. No code was copied from that cell and nothing from it was executed. The inference path below is implemented from the contract as documented in unflagged sources: the prep contract constants and checkpoint/digest gates (lever-2 contract cell), the `Detector` + `decode_boxes` cell, the augmentation cell (which fixes the 9-feature column semantics), the grading cell, the rung-8 build note ("decode once at the 0.05 floor, top-k 150"), and the Gap script's voxel grouping (the sibling machinery). The one implementation choice this forced — the per-pillar subsample seed — is stated openly in §2.

## 1. The job

Rung 8 took the rung-4 detector to nuScenes and it went nearly blind (Car R 0.033 @ 0.30, IoU 0.5). Lever 1 priced the ruler (2%), beam-thinning priced the sensor (nearly innocent), lever 2 priced the repair (domain fine-tune: R 0.215). The CADC trip is the same detector on a different foreign world — Waterloo winter, 32-beam, snow — where the frame convention *does* agree with KITTI (Gap, Phase 0: cuboid sweeps run x-longitudinal, y-lateral, as KITTI). It is also the BIB baseline that matters most: Gap measured a *production* detector (NVIDIA PointPillars) on this split; the trip measures *our* detector on it, under the Layer-3 ruler, so the sprint stack and the research baseline sit on one page.

## 2. The machinery — unchanged, named

- **Detector:** the rung-4 run of record — the sprint's own `Detector` (PFN + BEV CNN, CenterNet-style heads, 122,187 params), checkpoint file SHA-256 pinned `c37fa8eb…e32f9`, member digest pinned `862e2ab8…d24d` (the lever-2 gate recipe: SHA-256 over name/shape/dtype/bytes of every tensor, sorted by name). Strict load; the file is read, never written. **Gate: if no workspace file matches the file SHA, the build stops at the gate and reports NEEDS_CHECKPOINT — no substitute checkpoint is ever used.**
- **Inference path (the family's, per the rung-8 build note):** pillarize (in-range fence `x ∈ [0, 69.12)`, `y ∈ [−39.68, 39.68)`, `z ∈ [−3, 1)`; voxel 0.16 × 0.16 × 4.0; pillar grouping in the sibling sort order; the cap fix's seeded draw when occupied pillars exceed 10,000) → per-pillar 9-features (x, y, z, intensity; offsets to the pillar mean; offsets to the pillar centre in x/y) with the 32-point per-pillar cap → decode **once per frame at the 0.05 floor, top-k 150 per class**, CR1 per-class BEV-IoU NMS at 0.5. Every grade below is a threshold applied to that one decode. *Disclosed implementation choice:* pillars over the 32-point cap are subsampled with `default_rng(SEED + pillar_index)` (frame-local index, SEED = 7), stated here so the run reproduces exactly; the draw is uniform without replacement, the same contract the family's paths use.
- **What changes vs rung 8:** only the frame source and the adapter — CADC `labeled/lidar_points/data/*.bin` (read directly from each drive's `labeled.zip`; the zips are the archive) and CADC `3d_ann.json` cuboids instead of nuScenes records. Dataset plumbing is not machinery.

## 3. Grading — the Layer-3 protocol, CADC adapter

- **Data:** the frozen **test** partition only, asserted against the freeze manifest (`hidden_files/edge-case-freeze-manifest-nov27.csv`, SHA-256 `ebcf5ccb…36c9a1`): exactly the 14 test drives (2018_03_06/0006, 0010; 2018_03_07/0004; 2019_02_27/0008, 0009, 0020, 0031, 0051, 0058, 0059, 0066, 0073, 0076, 0079), 1,353 frames, each drive's `3d_ann.json` SHA checked against its manifest row. The split is asserted, never re-derived. Drive 2019_02_27/0082 is not in the split and is not touched.
- **Adapter (BIB conventions, from the Gap script):** cuboid → box `[x, y, z, dx, dy, dz, yaw]` with extent-along-yaw = `dimensions.y` (so dx = dim.y, dy = dim.x); visibility = `points_count > 0`; scored class map on the data's own label strings: `Car`→Car, `Pedestrian`→Pedestrian, `Pedestrian_With_Object`→Pedestrian, `Bicycle`→Cyclist. Every other label (Truck, Bus, Garbage_Containers_on_Wheels, Traffic_Guidance_Objects, Animals) and every invisible or out-of-range cuboid enters as an **ignore-pool** entry — a detection excused by one is ignored, not a false alarm (the Layer-3 rule). Range fence = the scoring range above, on the cuboid centre.
- **Scoring:** `score_frame`, transcribed from the Layer-3 machinery — BEV polygon IoU over footprint corners, greedy matching in detection-score order, one-to-one. Reported at the **reference threshold 0.30** and the **stack picks (Car 0.40 / Pedestrian 0.35 / Cyclist 0.40)**, at **IoU 0.5 (primary) and 0.7**, per class: TP / FP / FN / ignored / precision / recall. Per-date lines (2018_03_06 / 2018_03_07 / 2019_02_27) at reference / IoU 0.5 — the condition axis, as Gap reported it.
- **The animal (0079, case study — never a class rate):** graded frames = LiDAR-visible (`points_count > 0`) and in-range — 19 per Gap's count, re-derived here and reported. Per graded frame: any-class detection within **2.0 m** of the animal cuboid centre, at the reference threshold and at the picks, plus the nearest detection's centre distance. (Animals is not a scored class; IoU hits are structurally zero and are not the measure.)
- **Volume:** decoded boxes at the floor, at the reference, and at the picks, total and per class — the sanity line every rung-8-family summary carries.

## 4. Predictions — written before the run; misses stand

Anchors: Gap, same split, same headline population, BEV IoU 0.5 @ 0.30 — Car R **0.468**, Ped R (IoU) **0.081**, Car P **0.450** — but with NVIDIA's production PointPillars. The trip's detector is weaker on its own home turf (KITTI val Car R 0.653 @ 0.30 vs the production model's 0.979-class Layer-3 record) and flood-prone (home Car P 0.0334). Against that: CADC's frame convention agrees with KITTI's, so rung 8's nuScenes collapse mode (R 0.033) is not the expectation here; Gap showed the winter world still returns roughly half its cars to a strong detector.

- **T1 — Car recall (reference 0.30, IoU 0.5) lands BELOW Gap's 0.468 and ABOVE 0.30.** The deficit is the detector, not the ruler (the Layer-3 ruler is the same BEV-IoU family Gap used; its ignore pool if anything flatters precision, not recall) and not the frame convention (which agrees). A weaker detector in a 32-beam winter should lose more cars than the production model did — but the world is still KITTI-shaped, so it should not fall off the nuScenes cliff.
- **T2 — Pedestrian recall (reference 0.30, IoU 0.5) stays ≤ 0.15.** Gap's strong detector managed 0.081 by IoU; pedestrians are the hardest class for this detector at home and abroad, and a few points per person at 32 beams does not improve in snow.
- **T3 — The animal: zero within-2.0 m any-class hits at the stack picks (0 of the graded frames), and hits in at most 3 of the graded frames at the reference 0.30.** Gap's detector hit 0 of 19 at 0.30; this detector floods more, so a stray box landing within 2 m by volume is possible at the reference — but the picks' higher thresholds should clear them all. Any hit is reported with its centre distance; a centred hit (≤ 1.0 m) at either threshold falsifies the spirit of this prediction even if the counts hold, and will be called out as such.

## 5. Deliverables

- `lidar-cadc-trip.py` — the desk build (contract + grading machinery transcribed from the Layer-3 family; CADC adapter and zip reader new).
- `lidar-cadc-trip-summary.json` — the run's numbers: checkpoint gate record, split census, both grade tables at both IoU bars, per-date lines, decoded volume, the animal per-frame table, prediction grades, timings with the machine named.
- `lidar-cadc-trip-per-frame.csv` — per-frame decoded counts + animal record.
- This note, with §6 appended after the run: results, prediction grades, misses standing.

**Claim fence: the frozen CADC test split only — this detector, this data, this ruler. No generalisation beyond the 14 test drives is claimed.**

## 6. Results — NEEDS_CHECKPOINT (Nov 29, 2026, desk)

**The graded run did not happen: the checkpoint gate stopped the build, by design.** The rung-4 run-of-record file (SHA-256 `c37fa8eb…e32f9`) is **not in the workspace**. The search was exhaustive: every `.pt` in the workspace was hashed — the fullscale smoke checkpoint (`6413c630…`), the rung-8-family smoke fixtures (`59f3b579…`), the beam-thinning / return-trip fixtures (`a97e740c…`), the fulltrain checkpoint (`d62db0d8…`) and its `_last`, the train checkpoint (`b3498605…`), the copypaste checkpoints (`ff567f77…`) — none matches. The genuine file lives on Narsiesse's PC (lever 2's summary records it at `C:\content\lidar_nuscenes_mini\lidar_detector_fullscale_checkpoint.pt`, SHA-verified there during his run). **No substitute was used. T1–T3 stand ungraded, awaiting the file.**

Everything up to the gate is built and checked:

- **Freeze gate — PASS.** Manifest SHA matches the pin (`ebcf5ccb…`); the manifest's test rows are exactly the frozen 14 drives / 1,353 frames; each drive's `3d_ann.json` SHA matches its manifest row (basis verified on 0006 and 0079 before the gate was made hard).
- **Checkpoint gates — PASS (both directions).** Missing file → `FULLSCALE_CHECKPOINT_NOT_FOUND` + `NEEDS_CHECKPOINT`, exit 2. Wrong-SHA file (the smoke checkpoint) → `CHECKPOINT_SHA_MISMATCH` naming both hashes, run refused.
- **Adapter census — PASS, digit-for-digit against Arm 1.** Adapting all 1,353 frozen test frames reproduces Gap's published visible + in-range counts on every label: Car 10,950 · Pedestrian 3,458 · Pedestrian_With_Object 44 · Truck 706 · Bus 120 · Garbage_Containers_on_Wheels 131 · Traffic_Guidance_Objects 265 · Animals 19 graded frames (of 84). Scored populations under this build's map: Car 10,950 · Pedestrian 3,502 (3,458 + the 44 PWO mapped to Pedestrian) · Cyclist 0 (the test split contains no Bicycle cuboids — Gap's G3 situation, unchanged).
- **Machinery — PASS.** The transplanted grading segment, detector segment and decode segment are byte-identical in the shipped script to their lever-2 sources (verified programmatically). Unit checks: `bev_iou(box, box) = 1.0`, disjoint boxes 0.0, `score_frame` returns the exact TP on a planted perfect detection at both IoU bars.
- **Inference code path — PASS (smoke only, no grade taken).** `detect_frame` ran end-to-end on a real CADC frame (0079 frame 30: 50,522 points → kept rows in the sibling 9-column layout) using an *untrained* Detector instance, purely to prove the path; nothing from that decode is reported as a result.

**Verification grades:** adapter + grading machinery + code path — **(a) at the desk** (ran here on the real frozen data, output in hand). The trip run itself — **not run**; the seam between the verified machinery and the real checkpoint is untested because the checkpoint is absent. The build as a whole is **(b)**: pieces checked, the run waits on the sidecar.

**To finish (one step, when the file arrives):** Narsiesse sends `lidar_detector_fullscale_checkpoint.pt` from his PC as a declared sidecar; the desk run is then:

```
hidden_files/lidar-detector-fullscale-scratch/venv/bin/python \
  files/showpiece-staging/map-builds/lidar-cadc-trip/lidar-cadc-trip.py \
  --manifest hidden_files/edge-case-freeze-manifest-nov27.csv \
  --data-root data/cadc \
  --checkpoint <the sidecar, SHA-gated on load> \
  --out-dir files/showpiece-staging/map-builds/lidar-cadc-trip/desk-run
```

(Paths from the goal root; per-drive progress prints make the pace visible in the first minutes — a `--drives 2019_02_27/0079` pass over the 84-frame animal drive is the natural first check.) The summary then lands as `desk-run/lidar-cadc-trip-summary.json`, T1–T3 grade from its `predictions` block, and this section is superseded by the results.
