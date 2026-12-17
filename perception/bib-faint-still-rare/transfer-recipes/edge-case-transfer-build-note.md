Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Arm 8 — TRANSFER, Stage 2 build note

*Faint, Still, Rare. Stage 2 of the transfer arm: Run 0 (zero-shot control) and the §3 dial sequence. Design authority: the Stage 1 first-principles pass (`edge-case-transfer-first-principles-nov28.md`, esp. §2 saddle map and §3 search design) and the Stage 2 recipe mining (`edge-case-transfer-published-recipes-nov28.md`, dispositions R1–R7). Predictions in §4 were written before Run 0 executed; misses stand. Grades use the project's VRG labels.*

## 1. The instrument

**Model.** PointPillars-MultiHead (OpenPCDet `cbgs_pp_multihead`), nuScenes-trained, as converted to safetensors by the torch-pointcloud project (HF `torch-pointcloud/pointpillars-multihead.nuscenes.openpcdet`, posted Apache-2.0; posted figures mAP 44.12 / NDS 57.07 vs the zoo's 44.63 / 58.23 — conversion fidelity is a named suspect if Run 0 is anomalous, Stage 1 §1.1).

- Weights file: `model.safetensors`, 24,404,688 B, SHA-256 `01bf65c4bfca1fb00bc91522ad370a196665ea6a4c28e9437f308c504800275b`; config `config.json` SHA-256 `98db200faac35783444847ac837f94e75f7cbf8e204b3cab678a1c883dc0025a`.
- Implementation: **vendored, written for this arm** in pure PyTorch (no torch-geometric, no spconv), replicating the conversion's published semantics exactly — PillarFeatureNet feature construction (raw 5 + cluster-mean offset 3 + pillar-centre offset 3 = 11), BEVBackbone (blocks [3,5,5], strides [2,2,2], deblock strides [0.5,1,2], concat 384 @ stride 4), shared conv 384→64, six group heads with separate reg branches (reg:2, height:1, size:3, angle:2, velo:2; sincos heading), anchor generation on the inclusive range grid, ResidualCoder decode. Module names mirror the checkpoint so the state dict loads directly; a load report (missing/unexpected keys) is part of every run's log. The library wheel was read as text only and never executed (it failed an execution-risk check on download); the vendored code is ours, written from the read semantics.
- BatchNorm (S7): eval mode everywhere for inference (frozen running statistics). eps 1e-3 / momentum 0.01 in VFE, backbone and shared conv (the conversion's `norm_kwargs`); eps 1e-5 in the group heads' middle convs (the conversion keeps the framework default there — recorded as a build decision, not an accident).
- Known conversion deviation, recorded: the conversion's VFE uses a 3-dim pillar-centre offset (11 input features) where OpenPCDet's PillarVFE uses 2 (10). The checkpoint's first linear is (64, 11), so the conversion is self-consistent; we replicate the conversion, not the yaml, wherever they differ.

**Input pipeline** (per R1/R7): points (x, y, z, intensity × 255, timestamp 0); hard voxelisation at 0.2 × 0.2 × 8.0 m over ±51.2 m / z ∈ [−5, 3], max 20 points per pillar (first 20 in file order), max 30,000 pillars (first 30,000 encountered) — spconv-generator encounter-order semantics, replicated in NumPy.

**Post-processing** (per R1): per-class BEV NMS, IoU 0.2, pre-max 1000, post-max 83 per class, score floor 0.10 at inference; the programme's reporting threshold 0.30 is applied at grading time from the stored ≥ 0.10 detections.

**Build-time convention check (S8), decision rule written in advance:** before Run 0, 20 val frames are run under both intensity conventions (×255 primary, ×1 alternative). ×255 stands unless it is degenerate (near-zero detections while ×1 fires normally), in which case the check's numbers are recorded as an S8 finding and ×1 becomes primary. This is a build-time verification, not a tuning decision; no test data is involved.

## 2. Grading protocol — Arm 1's, verbatim, with declared extensions

The grader replicates Arm 1's code paths (cuboid convention, BEV IoU, greedy one-to-one matching by descending score, populations, per-date breakdowns): graded population = LiDAR-visible (points_count > 0) cuboids inside the Arm 1 fence (x ∈ [0, 69.12), y ∈ [−39.68, 39.68)); gates IoU 0.5 and centre distance 2.0 m; reporting threshold 0.30; precision per Arm 1's construction (visible-TP over visible-TP + FP, FPs matched against all in-range annotated cuboids of the mapped class). Two declared differences, both forced by the instrument change and recorded here rather than hidden:

- **Swept-threshold column dropped.** Arm 1's swept thresholds (Car 0.40 / Ped 0.35 / Cyc 0.40) were the *old* detector's KITTI sweep picks; applying them to a different base would grade the old stack's diary, not this base. The transfer arm reports at the common 0.30 only.
- **Residual columns omitted.** The ground-residual proposer is Stage 3's subject; Arm 1's residual numbers stand as their own record. The animal case study here records detector hits only.

## 3. Class-mapping table (S10 — frozen; does not change after predictions)

Detector classes are the nuScenes 10, in config order. Named grading mirrors Arm 1's three classes; two secondary groups are declared additions (labelled as such in every summary, never conflated with the Arm 1 comparables).

| Detector class(es) | Grades against CADC label(s) | Role |
|---|---|---|
| car | Car | **named — Car** |
| pedestrian | Pedestrian, Pedestrian With Object | **named — Pedestrian** |
| bicycle | Bicycle | **named — Cyclist** |
| truck, construction_vehicle, trailer | Truck | secondary — TruckGroup (declared extension) |
| bus | Bus | secondary — BusGroup (declared extension) |
| motorcycle, barrier, traffic_cone | — | any-class pool only |
| (all 10 classes) | (all visible in-fence cuboids) | **any-class** grade, Arm 1's definition |

CADC labels with no detector map (e.g. Garbage Containers, Horse and Buggy) sit in the any-class pool only, exactly as in Arm 1.

## 4. Run 0 — zero-shot control: specification and predictions

**Spec.** The base exactly as published: §1's pipeline and post-processing, no training, no dial turned. Graded on the **frozen test** partition (14 drives, 1,353 frames) — the control grade the charter permits on test. Baseline of record (Arm 1, same population, same gates): Car IoU **0.4679** / dist **0.4900**, precision **0.4498** (n = 10,950); Pedestrian IoU **0.0813** / dist **0.1001**, precision 0.4532 (n = 3,458); Truck any-class dist **0.4816** (n = 706); Bus any-class dist 0.0167 (n = 120); animal **0 of 19**.

Landscape facts the predictions must respect (censuses in the recipe mining, R2/R7): only **0.733** of graded cars, 0.887 of pedestrians, 0.797 of trucks lie inside the model's ±51.2 m range at all — those are hard ceilings on recall; CADC-vs-anchor size ratios are within ~5% on Car/Pedestrian, so S1 predicts no large size-driven deficit.

**Predictions (written before the run; bands are the claim):**

- **P0-1** Car recall, IoU 0.5, ≥ 0.30: **0.28–0.52**. (A stronger, density-matched base against a cross-dataset drop, snow it has never seen, and the 0.733 ceiling. Arm 1's 0.4679 inside the band is a live outcome.)
- **P0-2** Car recall, distance 2.0 m: **0.38–0.60** (distance exceeds IoU, per S1's localisation signature).
- **P0-3** Pedestrian recall, distance: **0.05–0.22**; IoU: **0.03–0.16**. (Arm 1: 0.1001 / 0.0813.)
- **P0-4** Car precision, IoU: **0.15–0.45**. (Snow clutter is the FP risk; Arm 1's 0.4498 is the band top.)
- **P0-5** Truck any-class distance recall: **0.30–0.65**, and the new named TruckGroup distance recall lands within 0.10 of the any-class figure (the base has real truck classes; if the group grade diverges far below any-class, the mapping — not the model — is the first suspect).
- **P0-6** Animal: **0 of 19** detector hits (S5 fence; any hit is reported as a surprise finding, not a success).
- **P0-7** Volume sanity: mean post-NMS detections per frame at ≥ 0.30 in **3–80**. Outside the band → S8 diagnosis (conventions, conversion fidelity) before any landscape conclusion is drawn.
- **P0-8** Bus any-class distance recall **≥ 0.05** (the base has a bus class; Arm 1 managed 0.0167 with none; n = 120, so the band is wide and the claim is only the floor).

## 5. The dial sequence (specifications; each run's own predictions are written into §6 before it executes)

Per Stage 1 §3 and the recipe dispositions: **Run 1** input-representation A/B on val — only if Run 0 is anomalous (a P0-7 violation, or a headline grade outside its band on the low side with the S8 signature); if Run 0 is sane, Run 1 is skipped and the skip recorded. **Run 2** freeze depth at LP: group heads retrained on frozen features (shared conv frozen with the trunk — LP here means *everything* below the heads is frozen; the heads' middle convs + output convs train), few-shot subset of the frozen train split, subset size declared in §6 before the run. **Run 3** learning rate: probe the largest rate that trains at all on a short val run, back off ~3× to plateau; that rate freezes for all later runs. **Run 4** LP-FT one block deeper: unfreeze backbone block 2 (the last block) at the frozen rate, heads initialised from Run 2/3's trained heads (R3: never a random head in front of an unfrozen block). **Run 5** data mix: exactly the one change Run 4's per-class val evidence calls for (class balancing / replay if S3 erosion appeared; ROS-augmented objects if size is the binding error; nothing if neither appeared — a no-change Run 5 is recorded as such). **Run 6** size-statistics re-anchoring to CADC train statistics (R2's dial in target-side form), last among the cheap dials. Tuning decisions on **val only**; per-class deltas on every grade (S3); a run that changes two things is void and re-run. The **headline grade** — final configuration on the frozen test, once — closes the sequence.

Training honesty note: all training here is CPU few-shot adaptation in Wang et al.'s sense (R2). Subset sizes, epochs and wall times are reported with every run; no grade from this arm claims full-data training.

## 6. Run log

**Build-time verification (Nov 28, 2026, before Run 0).** Vendored model load report: **missing [], unexpected [], 420/420 tensors** — the vendored implementation is structurally exact against the checkpoint. Anchors table (327,680 × 10) generated per §1. **Convention check (S8), per the §1 decision rule:** 20 val frames run under both intensity conventions — ×255: **153.2** mean post-NMS detections/frame at ≥ 0.10; ×1: **119.9**. Neither is degenerate, so **×255 stands as primary** (the rule's stated default). Side observation, recorded as a finding: the ×1 convention also fires heavily — the intensity channel's absolute scale moves detection volume by ~28%, not by orders of magnitude, so S8's blast radius for this base is smaller than the saddle map feared; the convention still matters and stays as set. Inference cost at the desk: **~2.8 s/frame** (4 threads), so the full frozen test (1,353 frames) budgets ~65 min.

**Run 0 — executed Nov 28, 2026** (predictions §4, written before the run). Results and prediction grades are appended below on completion.

**Run 0 — RESULTS (graded Nov 28, 2026, from the stored ≥ 0.10 detections at the 0.30 reporting threshold; grader = §2 protocol, Arm 1's functions verbatim + declared extensions; summary `runs/run0/transfer-run0-test-summary.json`; grading grade (a) — ran here, output in hand).** Frozen test, 1,353 frames. Per-class deltas are against the Arm 1 baseline of record (§4).

| Class / measure | Run 0 | Arm 1 | Δ |
|---|---|---|---|
| Car recall, IoU 0.5 (n = 10,950) | 0.4545 | 0.4679 | −0.0134 |
| Car recall, dist 2.0 m | 0.4705 | 0.4900 | −0.0195 |
| Car precision, IoU | 0.4165 | 0.4498 | −0.0333 |
| Pedestrian recall, IoU 0.5 (n = 3,458) | 0.1752 | 0.0813 | **+0.0939** |
| Pedestrian recall, dist 2.0 m | 0.2444 | 0.1001 | **+0.1443** |
| Pedestrian precision, IoU | 0.2513 | 0.4532 | −0.2019 |
| Truck any-class recall, dist (n = 706) | 0.6246 | 0.4816 | **+0.1430** |
| TruckGroup (named) recall, dist | 0.5085 | — | — |
| Bus any-class recall, dist (n = 120) | 0.7333 | 0.0167 | **+0.7166** |
| BusGroup (named) recall, dist | 0.6667 | — | — |
| Animal (0079, graded frames) | **0 of 19** | 0 of 19 | 0 |
| Mean detections/frame ≥ 0.30 | 14.358 | — | — |

Per-date Car IoU: 2018_03_06 0.3779 (n = 1,003) · 2018_03_07 0.3058 (n = 2,139) · 2019_02_27 0.5051 (n = 7,808). 2018_03_07 remains the worst date for both detectors (Arm 1: 0.152 there — the borrowed base doubles it). Cyclist is ungradeable on test (the partition contains zero Bicycle cuboids, as in Arms 1–2); the base emitted 130 bicycle-class detections ≥ 0.30, false positives by construction. BusGroup precision is 0.0591 (1,353 bus detections, 80 TP) — the base over-fires *bus* on winter scenes; recorded as an observation for the data-mix dial, not a headline (secondary group).

**Prediction grades (misses stand):**
- **P0-1 HELD** — Car IoU 0.4545 ∈ [0.28, 0.52]. The borrowed base ties the from-scratch record on Car; it does not beat it zero-shot.
- **P0-2 HELD** — Car dist 0.4705 ∈ [0.38, 0.60].
- **P0-3 MISSED (high side, both gates)** — Pedestrian dist 0.2444 > 0.22 band top; IoU 0.1752 > 0.16 band top. The base's pedestrian recovery is *stronger* than the landscape priced: 2.4× Arm 1 at the distance gate. An over-delivery miss; the band was set from the KITTI base's weakness and the nuScenes base is not that weak on people. Miss stands.
- **P0-4 HELD** — Car precision 0.4165 ∈ [0.15, 0.45].
- **P0-5 SPLIT** — any-class clause HELD (Truck 0.6246 ∈ [0.30, 0.65]); the TruckGroup-within-0.10 clause **MISSED**: named-group dist recall 0.5085 sits 0.1161 below the any-class figure. Per the prediction's own text, the mapping is the first suspect — **finding F-T1: ≈ 12% of visible trucks are hit only by detections from outside the truck group (car-class confusion is the prime candidate)**. The model sees the trucks; the taxonomy leaks them.
- **P0-6 HELD** — animal 0 of 19. The S5 fence stands exactly as written: zero-shot transfer does not recover the animal.
- **P0-7 HELD** — volume 14.358/frame ∈ [3, 80]. No S8 signature.
- **P0-8 HELD** — Bus any-class dist 0.7333 ≥ 0.05, by an order of magnitude; a bus class in the base transforms the class (Arm 1: 0.0167).

**Anomaly verdict — Run 0 is SANE; Run 1 is SKIPPED, per §5.** §5 admits Run 1 only on a P0-7 violation or a headline grade below its band on the low side with the S8 signature. Neither occurred: volume is mid-band, no headline grade fell below its band (the two misses are a high-side over-delivery and a taxonomy-divergence clause), and the §1 convention check had already cleared ×255 as non-degenerate. Conversion weight-fidelity is therefore *not indicted* by Run 0 — a broken conversion does not produce in-band Car, 2.4× Pedestrian, and 0.73 Bus simultaneously. The landscape Run 0 prices: **the Gap is partly a base-selection fact for Pedestrian/Truck/Bus (large zero-shot recoveries) and not for Car (a tie) or the animal (S5, unmoved).** The dial sequence proceeds to Run 2 (LP) with Run 0's per-class grades as the zero-shot reference; LP's bar per §3 is set on val, and Run 0's test grades are not re-measured until the headline.

**Run 2 — LP (freeze depth at its safest end): SPECIFICATION AND PREDICTIONS, written before the run (Nov 28, 2026).**

*Spec.* Trainable parameters: the six group heads only — for each `AnchorGroupHead`, the middle convs and output convs of `conv_cls` and of every `conv_box` branch. Everything below the heads is frozen (VFE, backbone, deblocks, shared conv), BN in eval mode throughout (S7). Features are therefore computed once per training frame and cached (shared-conv output, fp16); training runs on the cache.
- **Subset (declared):** the frozen **train** partition, every 10th frame of each drive (frame indices 0, 10, 20, … in manifest order across all 47 drives; ≈ 430 frames — exact count and the subset's per-class GT census are recorded at prep, below, as census facts, not results). Few-shot in Wang et al.'s sense (R2): the claim is head adaptation, not full training (§5's honesty note stands).
- **Ground truth:** all annotated cuboids whose centres fall in the model's own field (x, y ∈ ±51.2 m), converted by Arm 1's `cuboid_box`, mapped per §3's table extended to detector classes: Car→car, Truck→truck, Bus→bus, Bicycle→bicycle, Pedestrian + Pedestrian With Object→pedestrian. All other CADC labels are unassigned (background) — the base was trained the same way on its own taxonomy; recorded, not hidden. No visibility or grading-fence filter is applied to training GT (training uses the model's field; grading keeps Arm 1's fence).
- **Assignment:** per class, AxisAligned thresholds from the cbgs yaml (car 0.6/0.45, truck 0.55/0.4, bus 0.55/0.4, bicycle 0.5/0.35, pedestrian 0.6/0.4 — matched/unmatched), rotated-BEV IoU, each anchor scored against GTs of its own class only. **Declared build decision:** each GT also forces its single best anchor positive (IoU > 0), because on the 0.806 m anchor grid a sub-metre pedestrian box can fail the 0.6 threshold at *every* anchor — pure thresholding would give the smallest classes near-zero positives and the run would measure starvation, not adaptation. Positives-per-class under both rules are reported in the prep census so the decision's size is on record.
- **Loss:** sigmoid focal (α = 0.25, γ = 2.0) over all non-ignored anchors, positive/negative terms weighted 1.0 / 2.0 per the yaml's LOSS_WEIGHTS, normalised by the batch's positive count (floor 1); regression = smooth-L1 (β = 1/9) × the yaml's code_weights [1,1,1,1,1,1,1,1,0.2,0.2] × loc_weight 0.25, positives only, targets encoded by the conversion's own ResidualCoder semantics (decode is the authority; velocity targets are 0 — CADC carries no velocity and grading ignores it). **No direction loss:** the conversion's head has no dir branch (the yaml's dir_weight has no counterpart in this instrument) — recorded here so the absence is a fact of the instrument, not an oversight.
- **Optimiser:** Adam, LR **0.001** (provisional — the R8 literature bracket centre; Run 3 probes around it and the frozen rate is set there), weight decay 0.01, cosine decay to 0, batch 4 frames, 15 epochs over the subset, grad-norm clip 10 (yaml).
- **Amendment (Nov 28, 2026, before the run, on measured timing):** epochs 15 → **10**, cosine over 10. Evidence: the mechanics smoke (12 frames × 2 epochs on the smoke cache) ran clean — init load 420/420, 1,463,276 trainable head parameters (BN excluded per S7), loss/positive 0.7439 → 0.6451, 93 head tensors replaced, output load report clean — at ≈ 12 s/frame-epoch under full CPU contention with the val inference; the uncontended rate prices 15 epochs at roughly 6–9 hours of desk time for a probe whose question (the frozen features' ceiling) is answered well before that. 10 epochs with checkpoint saves every 5 (this project's runs have been killed by VM replacements before; the checkpoint is insurance, not a grade point). No prediction in P2-1…P2-6 depends on the epoch count. Target encoding was verified independently before the smoke: encode→decode round-trip over 300 random box/anchor pairs, worst error ~1e-6.
- **Grade:** full **val** (1,324 frames) at 0.30 under §2's protocol, against the zero-shot val reference (Run 0's instrument on val, graded the same way — the §3 bar). Test is not touched.

*Zero-shot val reference — measured Nov 28, 2026, after the predictions below were written (the §3 bar for Runs 2–6; summary `runs/val0/transfer-run0-val-summary.json`; grade (a)):* Car IoU **0.5118** / dist 0.5205 / precision 0.3304 (n = 7,464) · Pedestrian IoU 0.1503 / dist **0.1900** / precision 0.2913 (n = 3,600) · TruckGroup dist **0.4378**, Truck any-class dist 0.5787 (val F-T1 leak = 0.1409) · BusGroup dist 0.5604, Bus any-class 0.6135 · volume 14.296 det/frame (test: 14.358 — the instrument reads consistently across partitions). Val is not test: Car reads higher and Car precision lower here than on the test partition; that difference is exactly why dial decisions are taken on val and the headline is measured once, separately, on test.

*Prep census (Nov 28, 2026 — census facts, recorded before training):* subset = **437 frames** (every 10th frame, 47 train drives). GT in the model's field: **11,831** (car 8,668 · pedestrian 2,391 · truck 599 · bus 111 · bicycle 62). Positives under the pure yaml thresholds: **14,531** (car 12,236 · truck 1,270 · bus 623 · pedestrian **385** · bicycle **17**); after the declared forced-anchor step: **18,802** (car 14,013 · truck 1,506 · bus 650 · pedestrian **2,569** · bicycle **64**); GTs covered by ≥ 1 positive: 11,829 of 11,831 (2 GTs had no anchor with IoU > 0). The census proves the forced-anchor decision was load-bearing, exactly where the spec said it would be: pure thresholding leaves 2,391 pedestrian GTs sharing 385 positives — most would have had no positive anchor at all on the 0.806 m grid, and the run would have measured starvation instead of adaptation. Cache: `cache-train-s10/` (per-drive npz, features fp16).

*Predictions (val, deltas vs the zero-shot val reference; the reference is measured after these are written, which is the correct order — the bands are the claim):*
- **P2-1** Car IoU recall moves within **−0.03 … +0.06**. (Frozen features cap the gain; S2 says LP forgets nothing, so a large fall would indict the training, not the landscape.)
- **P2-2** Pedestrian distance recall improves by **+0.03 … +0.15** — the class with the most head-room gets the head retrain's largest gain.
- **P2-3** TruckGroup distance recall improves by **≥ +0.05**, and the F-T1 leak shrinks: TruckGroup lands within **0.06** of Truck any-class on val (training on CADC trucks addresses the truck anchors directly).
- **P2-4** No named class's val recall falls more than **0.02** below its zero-shot val grade (the S3/LP check — a larger fall is a finding against the run, reported as such).
- **P2-5** Car precision improves by **0.00 … +0.10** (CADC negatives teach the heads what winter clutter is not).
- **P2-6** No animal claim is made or gradeable from Run 2: the animal drive (0079) is in test, and test stays untouched until the headline.

**Run 2 — INTERRUPTION AND RESUME (Nov 28, 2026).** A service restart killed the training in epoch 9 (losses through epoch 8: 0.7391, 0.7054, 0.7012, 0.7122, 0.7132, 0.7178, 0.7072, 0.7008 — a plateau band, no divergence) and killed the grading chain with it. The epoch-5 checkpoint — written for exactly this failure mode, this project having lost runs to VM replacements before — survived. **Resume, declared:** leg 2 initialises from the epoch-5 checkpoint and trains the remaining 5 epochs. Two deviations from the uninterrupted run, both forced and both recorded: the cosine schedule restarts over leg 2's 5 epochs instead of continuing its decay, and Adam's moment state restarts fresh (the checkpoint carries weights only). Total dose stays the declared 437 frames × 10 epochs; P2-1…P2-6 are unaffected (none speaks to schedule continuity).

**Run 2 — RESULTS (Nov 28–29, 2026; grade (a) — ran end-to-end at the desk; summary `runs/run2/transfer-run2-val-summary.json`).** Val, 1,324 frames, ≥ 0.30, deltas vs the zero-shot val reference:

| Class | Metric | Zero-shot | LP (Run 2) | Δ |
|---|---|---|---|---|
| Car | IoU recall | 0.5118 | 0.4822 | −0.0296 |
| Car | distance recall | 0.5205 | 0.5029 | −0.0176 |
| Car | precision | 0.3304 | 0.3416 | +0.0112 |
| Pedestrian | IoU recall | 0.1503 | 0.0356 | −0.1147 |
| Pedestrian | distance recall | 0.1900 | 0.1011 | −0.0889 |
| Pedestrian | precision | 0.2913 | 0.1520 | −0.1393 |
| TruckGroup | distance recall | 0.4378 | 0.1354 | −0.3024 |
| Truck | any-class distance recall | 0.5787 | 0.5103 | −0.0684 |
| BusGroup | distance recall | 0.5604 | 0.1208 | −0.4396 |
| Bus | any-class distance recall | 0.6135 | 0.1643 | −0.4492 |
| Volume | detections/frame | 14.296 | 8.842 | −38% |

**The LP run damaged the detector.** Every named class lost recall; the rare groups collapsed (TruckGroup −0.30, BusGroup −0.44); Pedestrian — the class LP was meant to help most — fell on every measure; detection volume dropped 38%. Only Car roughly held (IoU −0.030) with a small precision gain (+0.011). Loss arc (for the record): leg 1 epochs 1–8: 0.7391, 0.7054, 0.7012, 0.7122, 0.7132, 0.7178, 0.7072, 0.7008; leg 2 (from the epoch-5 checkpoint): 0.7361, 0.7332, 0.7200, 0.7149, 0.7083 — a plateau band throughout, no divergence: the failure mode at this scale is *degradation*, not divergence. (Execution notes: training was interrupted by a service restart in epoch 9 and resumed per the declared resume above; the val inference was interrupted once at 7 of 14 drives by an environment kill and resumed from per-drive checkpoints under `setsid` — per-drive detection files make both resumes exact.) The mechanism is **not established**; candidates, labelled as candidates: rare-class positives swamped in the shared focal loss (bus had 111 GTs in the subset against car's 8,668); LR 0.001 too hot for already-trained heads over 10 epochs; the two-leg restart's second LR peak. Run 3 exists to discriminate the rate question.

*Prediction grades:* **P2-1 HELD, at the band's edge** (Car Δ −0.0296 vs band floor −0.03) · **P2-2 MISSED** (Pedestrian distance Δ −0.0889, wrong direction) · **P2-3 MISSED, badly** (TruckGroup Δ −0.3024; any-class gap widened to 0.3749) · **P2-4 MISSED** (three named classes fell > 0.02) · **P2-5 HELD** (Car precision Δ +0.0112, inside +0.00…+0.10) · **P2-6 HELD** (procedural — no animal claim made or possible). Score: 3 held (one at the edge), 3 missed. The misses stand.

**Run 3 — learning-rate probe: SPECIFICATION AND PREDICTIONS, written before the run (Nov 28, 2026).**

*Spec.* Same cache, same LP configuration as Run 2 (heads only, BN frozen, batch 4, cosine), shortened to **3 epochs** per probe. Probe rates, high first per §3: **0.03, 0.01, 0.003** (Run 2 itself is the 0.001 point, at full length). A probe *diverges* if its loss/positive at epoch 3 exceeds its epoch-1 value or goes non-finite — the loud failure §3 expects at the saddle's high end. The two finalists — the largest non-diverging rate and 0.001 (Run 2's saved weights) — are graded on a fixed **val slice** (the first 3 val drives: 2018_03_06/0001, 2018_03_06/0005, 2018_03_07/0006; 300 frames, §2 protocol) — the slice is a *comparison instrument only*; no dial decision is ever reported as a val grade, and the slice is never the headline. **Freeze rule:** the frozen rate is the largest non-diverging rate whose slice grade is not worse than the next lower rate's by more than 0.01 on both Car IoU recall and Pedestrian distance recall; if it is worse, step down ~3× and re-check. The frozen rate binds Runs 4–6.

*Predictions:*
- **P3-1** LR 0.03 diverges or visibly degrades by the rule above — the divergence edge for these heads on this cache sits at or below 0.03.
- **P3-2** LR 0.01 trains without diverging, but does not beat 0.003 on the slice by more than 0.02 Car IoU — the plateau is broad, which is why three independent published recipes cluster at 0.001 (R8).
- **P3-3** The frozen rate lands in **{0.001, 0.003}**.

**Run 3 — AMENDMENT (Nov 29, 2026, after Run 2's results, before Run 3 executes; P3-1…P3-3 stand exactly as written above and will be graded as written).** Run 2 refuted the grid's premise: at 0.001 the failure mode is degradation with a *plateaued* train loss, not divergence — so a probe that only looks for the divergence edge would walk past the real edge. Amended procedure: (1) **loss-only probes** at 0.03 and 0.01, 3 epochs on the first 219 cache frames — these test P3-1's divergence claim and P3-2's first clause cheaply; (2) **candidate probes** at 0.01, 0.003, 0.0003 (3 epochs, full cache), each graded on the val slice (drives 0001/0005/0006, 300 frames) alongside the zero-shot slice and Run 2's slice, both computed from their existing detection files — this keeps P3-2's comparison testable; (3) **amended freeze rule:** the frozen rate is the candidate whose slice grade is best on Pedestrian distance recall without Car IoU falling more than 0.02 below the zero-shot slice; if every candidate damages the slice, probe 0.0001 the same way; if that also damages, LP is declared damaging at every probed rate and the stage proceeds on that finding; (4) **confirmation:** LP re-run at the frozen rate for the full 10 epochs, graded on full val — that number, not Run 2's, becomes the stage's LP result (at most two confirmation runs; if the first confirmation damages where its 3-epoch slice did not, the finding is dose-dependence and one step-down confirmation is allowed).

**Run 3 — INTERIM RESULTS (Nov 29, 2026; the confirmation run follows).** *Loss probes* (3 epochs; subset probes on 219 frames, candidates on the full cache) — epoch-1 loss/positive by rate: **0.03 → 219.4** (then 1.90, 1.00 as cosine decay rescued the trajectory), **0.01 → 5.42** subset / **2.05** full cache (recovering to 0.82 by epoch 3), **0.003 → 0.786**, **0.001 → 0.739** (Run 2), **0.0003 → 0.774**. The spike threshold sits between 0.003 and 0.01: at and above 0.01 the first epoch destroys the pretrained heads' calibration and the remaining epochs re-learn on the subset; at and below 0.003 there is no spike. *Slice grades* (300 val frames; the comparison instrument):

| Slice metric | Zero-shot | LP 0.001 (Run 2) | Cand 0.003 | Cand 0.0003 |
|---|---|---|---|---|
| Car IoU recall | 0.5208 | 0.4697 | 0.4752 | **0.5030** |
| Pedestrian distance recall | 0.1501 | 0.1394 | 0.1501 | **0.2748** |
| Pedestrian IoU recall | 0.0942 | 0.0569 | 0.0844 | **0.2561** |
| Pedestrian precision | — | — | 0.3308 | **0.5128** |
| TruckGroup distance recall | 0.5385 | 0.3077 | 0.3291 | 0.4231 |
| BusGroup distance recall | 0.9327 | 0.0673 | 0.0000 | 0.6538 |
| Volume (det/frame) | 26.44 | 17.16 | 16.83 | 19.52 |

**Freeze decision (amended rule):** LR **0.0003** is the only candidate that passes — best Pedestrian distance recall (0.2748, +0.125 over zero-shot) with Car IoU 0.5030, inside the 0.02 guard (zero-shot 0.5208 − 0.0178). Truck and Bus remain below zero-shot at every rate, but 0.0003's are recoveries, not collapses (0.4231 / 0.6538 vs 0.001's 0.3077 / 0.0673). The rate is **frozen at 0.0003** for Runs 4–6. *Prediction grades so far:* **P3-1 HELD on substance** — 0.03 blew up (219 vs the 0.74 plateau); recorded caveat: the spec's epoch-3-vs-epoch-1 letter would have missed it, because cosine decay pulled the loss back down — the spike itself is the divergence signature, and the grading says so openly rather than bending silently. **P3-3 MISSED** — the frozen rate is 0.0003, outside {0.001, 0.003}; the miss stands (the published-recipe bracket centred an order of magnitude too hot for this conversion). **P3-2 PENDING** — its slice comparison needs candidate 0.01's slice grade; 0.01's candidate training was killed by the environment in epoch 2 (its loss probes completed) and the re-run is queued behind the confirmation run. (Execution notes: candidate 0.01's first training died to an environment kill; candidate 0.0003's training was killed by a service restart in epoch 3 and completed by a declared resume — 1 epoch at LR 0.0001 from the epoch-2 checkpoint, approximating the original cosine tail; CR-T5's per-epoch checkpoints made both recoveries possible.)

**Run 2 — SECOND AMENDMENT (Nov 28, 2026, before any Run 2 result; the first launch was stopped in epoch 1 and discarded).** Two measured facts forced it: (1) on this 1.5-core cell, torch with 4 threads is ~1.9× *slower* than 2 threads for the head-training step (58 s vs 31 s per batch of 4, same batch, same weights — thread oversubscription); (2) batching the four frames through each head once, instead of per-frame head calls, cuts the step to **5.8 s** (fwd+loss 2.92 s, backward 2.87 s). Training now runs at **2 threads with the batched loss (CR-T4)**; inference is untouched (4 threads, as Run 0 and the val reference were run — comparability of grades is preserved). Epochs stay at the amended 10; priced from the measured step, the run is ≈ 2 hours instead of the ≈ 9 the first launch faced. No prediction depends on any of this.

**Run 3 — CONFIRMATION (Nov 29, 2026).** LP re-run at the frozen rate 0.0003, 10 epochs, full cache, from base weights. Training completed in two legs after a service restart killed leg 1 in epoch 6 — resumed from the epoch-5 checkpoint with leg 2's LR set to 0.00015, the value the original cosine had reached at that point (declared deviation: fresh Adam state; unlike Run 2's restart there was **no loss bump** — leg 2 opened at 0.6667 against leg 1's epoch-5 0.6694). Full loss arc: 0.7737, 0.7004, 0.6812, 0.6734, 0.6694 | 0.6667, 0.6665, 0.6640, 0.6622, **0.6609**. Full-val grade (1,324 frames; summary `runs/run3/confirm/transfer-run3confirm-val-summary.json`; grade (a)):

| Class | Metric | Zero-shot val | Confirm LP (0.0003) | Δ |
|---|---|---|---|---|
| Car | IoU recall | 0.5118 | 0.5180 | **+0.0062** |
| Car | distance recall | 0.5205 | 0.5301 | +0.0096 |
| Car | precision | 0.3304 | 0.3420 | +0.0116 |
| Pedestrian | IoU recall | 0.1503 | 0.1903 | **+0.0400** |
| Pedestrian | distance recall | 0.1900 | 0.2303 | **+0.0403** |
| Pedestrian | precision | 0.2913 | 0.3495 | +0.0582 |
| TruckGroup | distance recall | 0.4378 | 0.2421 | **−0.1957** |
| Truck | any-class distance recall | 0.5787 | 0.4720 | −0.1067 |
| BusGroup | distance recall | 0.5604 | 0.2899 | **−0.2705** |
| Volume | detections/frame | 14.296 | 10.520 | −26% |

**The stage's LP result is a measured trade, not a uniform win:** at the frozen rate, LP preserves Car (slightly above zero-shot on every Car measure) and genuinely improves Pedestrian (+0.04 recall on both criteria, +0.06 precision — the class Arms 1–2 found weakest), while materially damaging the named big-vehicle groups (TruckGroup −0.20, BusGroup −0.27; the dose deepened their suppression — the 3-epoch slice read Truck 0.4231 / Bus 0.6538). This per-class pattern is the evidence Runs 4–5 are aimed at: LP-FT tests whether feature-level adaptation recovers the big vehicles; the data-mix dial (Run 5) is called for by the subset's scarcity (truck 599 / bus 111 GTs against car's 8,668).

**Run 4 — LP-FT (one stage deeper): SPECIFICATION AND PREDICTIONS, written Nov 29, 2026, before the run.**

*Spec.* Identical to the confirmation LP (same cache, loss, assignment, batch 4, 10 epochs, LR frozen at **0.0003**, BN in eval throughout per S7) with exactly one change, per §5: the trainable set grows one stage deeper — backbone `blocks[2]` + `deblocks[2]` unfreeze alongside the six group heads — and the heads initialise from the **confirmation LP weights** (the backbone stage initialises from base, never having been trained in this stage). Features for the unfrozen stage are recomputed per frame from the prep cache's stored `b1`/`ups0`/`ups1` tensors (the cache was built for this). Grade: full val vs both the zero-shot reference and the confirmation LP.

*Amendment (Nov 29, 2026, after epoch 1, before any Run 4 grade):* dose 10 → **5 epochs total**. Evidence: the measured LP-FT epoch costs 36 wall-minutes (the unfrozen stage's forward+backward dominates) — 10 epochs ≈ 6 hours of training in an environment killing processes every 1–3 hours; and LP-FT's epoch-1 train loss (0.6524) already sits below the confirmation LP's *final* loss (0.6609) — with 4.8M trainable parameters on 437 frames, the marginal epochs buy overfitting risk faster than adaptation (the confirmation LP's own loss had plateaued by epoch ~6). Implementation: epoch 1 stands (trained at the 10-epoch cosine's opening rate, indistinguishable from a 5-epoch cosine's); leg 2 runs the remaining 4 epochs from the epoch-1 checkpoint at LR 0.0003, cosine over 4, fresh Adam (declared). P4-1…P4-6 are unaffected in substance — none names the dose.

*Predictions (full val; deltas vs the confirmation LP grade, which is measured before Run 4 executes):*
- **P4-1** Pedestrian distance recall improves by **+0.00…+0.08** — feature-level adaptation should buy the small class something head-only training could not, capped by the gentle frozen rate.
- **P4-2** Car IoU recall stays within **±0.02** of the confirmation LP — at 0.0003 the deeper unfreeze does not destabilise the majority class.
- **P4-3** TruckGroup distance recall changes by **0.00…+0.12** (recovery direction: the truck deficit was partly feature-level, per F-T1's confusion pattern).
- **P4-4** BusGroup distance recall changes by **0.00…+0.15** (it has the furthest to recover).
- **P4-5** No named class falls more than **0.03** vs the confirmation LP — the guardrail claim for the deeper unfreeze at this rate.
- **P4-6** Detection volume stays within **±25%** of the confirmation LP's.

*Execution (Nov 29, 2026):* first launch crashed on batch 1 (CR-T6), relaunch killed by a restart inside epoch 1 (CR-T7 adopted), dose amended 10 → 5 epochs after epoch 1 (above); leg 2 (4 epochs from the epoch-1 checkpoint) was itself killed in its final epoch and finished as a declared 1-epoch leg 3 from the epoch-3 checkpoint at LR 0.00005 (the leg-2 cosine's tail value; fresh Adam, declared). Loss arc over the 5 epochs: 0.6524 / 0.6503 / 0.6588 / 0.6484 / **0.6387**. Inference: first launch failed on the removed CADC trees (CR-T8); after lidar re-extraction it ran in two legs (restart kill during drive 0043; resumed exactly from per-drive checkpoints). Summary `runs/run4/infer/transfer-run4-val-summary.json`; grade (a).

*Results (full val, 1,324 frames; deltas vs the confirmation LP):*

| Class | Metric | Zero-shot val | Confirm LP | Run 4 LP-FT | Δ vs LP |
|---|---|---|---|---|---|
| Car | IoU recall | 0.5118 | 0.5180 | 0.5181 | +0.0001 |
| Car | distance recall | 0.5205 | 0.5301 | 0.5419 | +0.0118 |
| Car | precision | 0.3304 | 0.3420 | 0.3386 | −0.0034 |
| Pedestrian | IoU recall | 0.1503 | 0.1903 | 0.1478 | −0.0425 |
| Pedestrian | distance recall | 0.1900 | 0.2303 | 0.2100 | −0.0203 |
| Pedestrian | precision | 0.2913 | 0.3495 | 0.3091 | −0.0404 |
| TruckGroup | distance recall | 0.4378 | 0.2421 | **0.0068** | **−0.2353** |
| Truck | any-class distance recall | 0.5787 | 0.4720 | 0.4569 | −0.0151 |
| BusGroup | distance recall | 0.5604 | 0.2899 | 0.0773 | **−0.2126** |
| Bus | any-class distance recall | 0.6135 | 0.3333 | 0.1353 | −0.1980 |
| Volume | detections/frame | 14.296 | 10.520 | 10.029 | −4.7% |

*Prediction verdicts:* P4-1 **MISSED** (Pedestrian distance recall fell 0.0203 instead of rising), P4-2 **HELD** (Car IoU +0.0001), P4-3 **MISSED badly** (−0.2353 against a 0.00…+0.12 band), P4-4 **MISSED badly** (−0.2126), P4-5 **MISSED** (two named classes fell > 0.20), P4-6 **HELD** (−4.7%). **2 held, 4 missed.**

*Reading:* LP-FT is a negative result, and a sharp one. Going one stage deeper did not recover the big vehicles — it nearly erased their names: TruckGroup distance recall collapsed to 0.0068 while any-class truck recall held at 0.4569, i.e. the adapted features still find the trucks but the classifier no longer calls them trucks (F-T1's leak, driven to its limit); Bus degraded on both measures. Pedestrian also gave back part of the LP gain. Across Run 2 → confirmation → Run 4 the dose/depth response is now consistent: **on this 437-frame, car-dominated subset, more adaptation capacity trades rare-class naming away** — the binding constraint reads as data composition (car 8,668 GT vs truck 599 / bus 111 in the subset), not features or capacity. That is precisely the evidence Run 5's data-mix dial exists for.

**Run 5 — Data mix (class balancing): SPECIFICATION AND PREDICTIONS, written Nov 29, 2026, before the run.** *Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

The §4 protocol names Run 5's dial as "class balancing / replay if S3 erosion appeared" — it appeared in its purest form (Runs 2–4). Form chosen: **per-class positive weighting** over frame replay, on measured dilution arithmetic: 285 of the 437 subset frames bear a truck/bus positive, so frame replay mostly replays car signal (rare share of positive presentations would move only 11.5% → ~18% at ×3 replay, at 2.3× epoch cost), while weighting moves the rare classes' share of positive loss mass 11.5% → 28.0% at ×3 with zero dilution and zero added epoch cost (CR-T9). Everything else is the confirmation LP exactly: LP mode, base-weight init, LR 0.0003 frozen, 10 epochs, same cache, same loss — one knob: `--balance-rare 3` (positive focal weight ×3 for detector classes {1, 2, 3, 4} = TruckGroup + BusGroup).

*Predictions (full val; deltas vs the confirmation LP):*
- **P5-1** TruckGroup distance recall recovers by **+0.05…+0.20** (0.2421 → ~0.29–0.44) — the naming failure is a classification-balance failure, and this is the first run that pushes on it directly.
- **P5-2** BusGroup distance recall recovers by **+0.03…+0.20**.
- **P5-3** Truck any-class distance recall does not fall below **0.4420** (LP 0.4720 − 0.03) — balancing must not cost detection itself.
- **P5-4** Pedestrian distance recall stays within **±0.03** of the LP's 0.2303 — pedestrian positives are unweighted, but the shared head budget shifts.
- **P5-5** Car IoU recall stays within **±0.02** of the LP's 0.5180.
- **P5-6** Detection volume stays within **±25%** of the LP's 10.520/frame.

*Execution (Nov 29–30, 2026):* training ran in two legs (restart kill during epoch 4; resumed from the epoch-3 checkpoint as 7 epochs at LR 0.00024 — the 10-epoch cosine's value at that point — fresh Adam, declared). Loss arc: 0.8628 / 0.7835 / 0.7623 | 0.7543 / 0.7501 / 0.7454 / 0.7430 / 0.7414 / 0.7398 / **0.7379** (the scale is not comparable to the LP's — the ×3 weighting inflates it by construction). Inference ran in three legs (two restart kills; per-drive checkpoints absorbed both). Summary `runs/run5/infer/transfer-run5-val-summary.json`; grade (a).

*Results (full val, 1,324 frames; deltas vs the confirmation LP):*

| Class | Metric | Zero-shot val | Confirm LP | Run 5 balanced | Δ vs LP |
|---|---|---|---|---|---|
| Car | IoU recall | 0.5118 | 0.5180 | 0.5121 | −0.0059 |
| Car | distance recall | 0.5205 | 0.5301 | 0.5241 | −0.0060 |
| Car | precision | 0.3304 | 0.3420 | 0.3464 | +0.0044 |
| Pedestrian | IoU recall | 0.1503 | 0.1903 | 0.1931 | +0.0028 |
| Pedestrian | distance recall | 0.1900 | 0.2303 | 0.2372 | +0.0069 |
| Pedestrian | precision | 0.2913 | 0.3495 | 0.3387 | −0.0108 |
| TruckGroup | distance recall | 0.4378 | 0.2421 | **0.3953** | **+0.1532** |
| TruckGroup | precision | 0.1436 | 0.4127 | 0.2330 | −0.1797 |
| Truck | any-class distance recall | 0.5787 | 0.4720 | 0.5595 | +0.0875 |
| BusGroup | distance recall | 0.5604 | 0.2899 | **0.5024** | **+0.2125** |
| BusGroup | precision | 0.0944 | 0.2500 | 0.2725 | +0.0225 |
| Bus | any-class distance recall | 0.6135 | 0.3333 | 0.5459 | +0.2126 |
| Volume | detections/frame | 14.296 | 10.520 | 11.094 | +5.5% |

*Prediction verdicts:* P5-1 **HELD** (+0.1532 inside +0.05…+0.20), P5-2 **MISSED — high** (+0.2125 against a +0.20 band top; an over-delivery in the recovery direction, recorded as a miss on the letter, same species as P0-3), P5-3 **HELD** (0.5595 ≥ 0.4420), P5-4 **HELD** (+0.0069), P5-5 **HELD** (−0.0059), P5-6 **HELD** (+5.5%). **5 held, 1 missed-high.**

*Reading:* **the data-mix dial is the stage's first clear win.** Balancing recovered most of the adaptation damage — TruckGroup back to 0.3953 (zero-shot 0.4378), BusGroup to 0.5024 (zero-shot 0.5604) — while *keeping* the LP's Pedestrian gain (0.2372, the best Pedestrian distance recall of any adapted model) and Car parity. The price is TruckGroup precision (0.4127 → 0.2330): at ×3 the head over-claims truck, though it remains well above the zero-shot model's 0.1436. Net: the balanced LP dominates the plain LP on every recall line that moved, and is the stage's standing best configuration and presumptive final, pending Run 6.

**Run 6 — Re-anchoring to CADC size statistics: SPECIFICATION AND PREDICTIONS, written Nov 30, 2026, before the run.** *Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

The last cheap dial (§3 row 6+; S1: object-size statistics are the dominant cross-dataset factor, and its signature is a strict-IoU deficit with a gentler distance-gate deficit). One knob: **the anchor set**. New anchors = CADC **train** partition medians over in-range cuboids (census Nov 29–30, desk-counted from the 47 train drives' annotations): car (n = 85,834) 4.548 × 1.854 × 1.660 m, bottom −2.257; truck (n = 5,868) 5.833 × 2.106 × 2.007, bottom −2.299; bus (n = 1,104) 12.691 × 2.920 × 3.269, bottom −2.335; bicycle (n = 628) 1.520 × 0.558 × 1.108, bottom −0.986; pedestrian (n = 23,995) 0.811 × 0.742 × 1.792, bottom −2.092. Classes 2 (construction_vehicle) and 4 (trailer) inherit the truck statistics (graded as TruckGroup; CADC trucks are their only local evidence); classes 5, 6, 9 keep the published anchors (no CADC counterpart). Notable deltas vs published: CADC trucks are smaller than the nuScenes truck anchor (5.83 vs 6.93 m long), buses longer (12.69 vs 10.5), and the CADC bottoms sit ~1.3–2.2 m below the published ones (a z-origin difference between the datasets, absorbed by the regression targets either way). Everything else is Run 5's winning recipe exactly: fresh cache prepped against the new anchors (same every-10th-frame subset), LP + balance ×3, LR 0.0003, 10 epochs, base init; A/B against Run 5 on val. Anchor file `runs/run6/anchors-cadc.json`, delivered through CR-T10's switch.

*Predictions (full val; deltas vs Run 5):*
- **P6-1** Car IoU recall improves by **+0.01…+0.06** — S1's steep-at-strict-IoU signature, on the class whose anchor barely moves in size but whose bottom drops 1.3 m to the local frame.
- **P6-2** Pedestrian IoU recall improves by **+0.00…+0.05** (footprint grows ~10% toward the local median).
- **P6-3** Car and Pedestrian distance recalls stay within **±0.03** — S1's gentle-at-the-distance-gate clause.
- **P6-4** TruckGroup distance recall stays within **±0.05** of Run 5's 0.3953 (the truck anchor shrinks toward the local median; direction genuinely uncertain, band is a guardrail).
- **P6-5** BusGroup distance recall changes by **0.00…+0.10** (the bus anchor lengthens 10.5 → 12.69 m toward the local fleet).
- **P6-6** Detection volume stays within **±25%** of Run 5's 11.094/frame.

*Execution (Nov 30, 2026):* cache re-prepped against the CADC anchors (same 437 frames; assignment census: 18,595 positives after forcing vs Run 5's 18,802 — car 13,701 / truck 1,494 / bus 715 / pedestrian 2,622 / bicycle 63; GT covered 11,830 of 11,831). Training ran in two legs (restart kill during epoch 4; resumed from the epoch-3 checkpoint as 7 epochs at LR 0.00024, fresh Adam, declared). Loss arc: 0.9033 / 0.7993 / 0.7760 | 0.7672 / 0.7626 / 0.7579 / 0.7554 / 0.7533 / 0.7517 / **0.7497**. Inference in two legs (restart kill during drive 0006; resumed exactly). Summary `runs/run6/infer/transfer-run6-val-summary.json`; grade (a).

*Results (full val, 1,324 frames; deltas vs Run 5):*

| Class | Metric | Run 5 balanced | Run 6 re-anchored | Δ |
|---|---|---|---|---|
| Car | IoU recall | 0.5121 | 0.5083 | −0.0038 |
| Car | distance recall | 0.5241 | 0.5206 | −0.0035 |
| Car | precision | 0.3464 | 0.3475 | +0.0011 |
| Pedestrian | IoU recall | 0.1931 | 0.2078 | **+0.0147** |
| Pedestrian | distance recall | 0.2372 | 0.2483 | **+0.0111** |
| Pedestrian | precision | 0.3387 | 0.3453 | +0.0066 |
| TruckGroup | distance recall | 0.3953 | 0.3967 | +0.0014 |
| TruckGroup | precision | 0.2330 | 0.2434 | +0.0104 |
| Truck | any-class distance recall | 0.5595 | 0.5527 | −0.0068 |
| BusGroup | distance recall | 0.5024 | 0.4976 | −0.0048 |
| BusGroup | precision | 0.2725 | 0.2775 | +0.0050 |
| Volume | detections/frame | 11.094 | 11.045 | −0.4% |

*Prediction verdicts:* P6-1 **MISSED** (Car IoU −0.0038 against a +0.01…+0.06 band — S1's steep-at-strict-IoU signature did not appear for the class whose anchor size barely moved), P6-2 **HELD** (+0.0147), P6-3 **HELD**, P6-4 **HELD** (+0.0014), P6-5 **MISSED — marginally low** (BusGroup −0.0048 against a 0.00 floor; effectively flat), P6-6 **HELD**. **4 held, 2 missed.**

*Reading:* re-anchoring is a wash with a Pedestrian tilt. The big vehicles are unchanged within noise; Car is flat; Pedestrian — the class whose anchor footprint grew ~10% toward the local median — improves on all three measures, giving Run 6 the best Pedestrian line of the stage (IoU 0.2078 / dist 0.2483 / P 0.3453), and every precision ticks up. Per the §3 A/B rule (keep the winner; record the loser's grades — Runs 5's stand above), **the final configuration is Run 6's: CADC-median anchors + LP + class balancing ×3 at LR 0.0003** — the win is a Pedestrian win, recorded at its real (small) size, not a general one.

**Headline grade — final configuration on the frozen test partition (Nov 30, 2026).** *Final configuration (the dial sequence's output):* **CADC-median anchors (Run 6 anchor set) + LP (heads only, backbone frozen) + rare-class positive weighting ×3 + LR 0.0003 cosine, 10 epochs, 437-frame stride-10 subset** — weights `runs/run6/lp-reanchored-leg2.safetensors`, inference with `PP_ANCHOR_JSON=runs/run6/anchors-cadc.json`. This is the protocol's single final touch of the frozen test partition: inference once, grade once, against Run 0's zero-shot test grade as the comparison baseline (Run 0's detections are not overwritten; the final run writes to `runs/final/`).

*Headline results (frozen test, 1,353 frames, graded once, Nov 30, 2026; summary `runs/final/transfer-final-test-summary.json`; grade (a)):*

| Class | Metric | Zero-shot (Run 0) | Final configuration | Δ |
|---|---|---|---|---|
| Car | IoU recall | 0.4545 | 0.4105 | −0.0440 |
| Car | distance recall | 0.4705 | 0.4289 | −0.0416 |
| Car | precision | 0.4165 | 0.4171 | +0.0006 |
| Pedestrian | IoU recall | 0.1752 | 0.1862 | +0.0110 |
| Pedestrian | distance recall | 0.2444 | 0.2461 | +0.0017 |
| Pedestrian | precision | 0.2513 | 0.2835 | +0.0322 |
| TruckGroup | distance recall | 0.5085 | 0.4547 | −0.0538 |
| TruckGroup | precision | 0.1649 | 0.2705 | +0.1056 |
| Truck | any-class distance recall | 0.6246 | 0.5722 | −0.0524 |
| BusGroup | distance recall | 0.6667 | 0.5333 | −0.1333 (n = 30; ±4 hits) |
| BusGroup | precision | 0.0591 | 0.1951 | +0.1360 |
| Bus | any-class distance recall | 0.7333 | 0.5833 | −0.1500 |
| Volume | detections/frame | 14.358 | 10.703 | −25% |
| Animal (0079) | hits / graded frames | 0 / 19 | **0 / 19** | 0 |

*Reading — the headline is a trade, not a win, and it is recorded as one:* on unseen drives the adapted model does **not** beat the zero-shot model on recall. It buys precision (TruckGroup +0.106, BusGroup +0.136, Pedestrian +0.032) and a 25% quieter output at the cost of vehicle recall (Car −0.044, TruckGroup −0.054, BusGroup −0.133 on a 30-instance class). Pedestrian is the only class whose val gain survives to test, and only just (+0.011 IoU / +0.002 dist / +0.032 P). The val→test gap is itself a finding: the dial sequence's val recovery (Runs 5–6) was partly val-distribution-specific, which is exactly the failure the frozen-test-once protocol exists to catch rather than hide. And the animal: **0/19 for the third independent method** (Gap, Persistence, now the adapted detector) — the transfer arm's answer on the edge case agrees with the other two arms: the signal is not in the detector stream; the case-study frames show the animal carrying 0–1 LiDAR points in most graded frames.

**Stage 2 (Arm 8, TRANSFER) is complete at this grade.** One protocol item remains formally open: prediction P3-2's second clause (candidate 0.01's slice grade) was never run — the environment killed that candidate's training twice and the frozen rate it was meant to check was already confirmed by the confirmation run; it is recorded as ungraded rather than silently dropped.

## 7. Change records

**CR-T10 — Anchor-set override switch (Nov 30, 2026).** `pp_model.py` reads the `PP_ANCHOR_JSON` env var at import: when set, the JSON's `sizes`/`bottoms` replace the published anchor sets; when unset, the published sets stand. Verified both ways before adoption: env unset, the generated anchors' sha256 is `0482fb95…f5`, bit-identical to the pre-change baseline; env set to Run 6's file, the CADC set loads (sha256 `44dc38e5…`). Runs 0–5 and any configuration not naming the switch are unaffected.

**CR-T9 — Per-class positive weighting switch (Nov 29, 2026).** `train_transfer.py` gains `--balance-rare MULT` (default 1.0): when ≠ 1.0, the focal positive weight for detector classes {1, 2, 3, 4} (TruckGroup + BusGroup) is multiplied by MULT in `compute_loss`, via the module-level `POS_CLASS_MULT` map. Verified before adoption on the smoke cache's fixed reference batch: default path loss 0.596176266670227 — bit-identical to the CR-T4 reference — all-1.0 multipliers reproduce it exactly, and ×3 changes it (0.7193), so the knob is wired and the default path is untouched. The run's train log records the multiplier.

**CR-T8 — CADC extracted trees removed mid-stage; lidar re-extracted from on-disk zips (Nov 29, 2026).** Run 4's first inference launch failed instantly: every val/test drive's extracted `labeled/` tree — present and read by all of the stage's earlier inferences — had been removed from `data/cadc` sometime that afternoon (drive-dir mtimes Nov 29), leaving only `3d_ann.json` + `labeled.zip` per drive; the removing process is outside this stage and unidentified in the record. No data was lost (the zips are the canonical Phase-2 form). The stage re-extracts only `labeled/lidar_points/*` from each drive's own zip as needed (14 val drives extracted for Run 4's grade, ~1 GB); test drives will be re-extracted the same way before the headline grade. If the trees are removed again mid-inference, per-drive checkpoints bound the loss.

**CR-T7 — Checkpoints every epoch for all runs (Nov 29, 2026).** Run 4's relaunch was killed by a service restart inside epoch 1; under the previous rule (epoch 5, or every epoch only for ≤ 5-epoch runs) a 10-epoch run carried up to 5 epochs of uninsured work in an environment that has now killed processes five times in two days. `train_transfer.py` now checkpoints at every epoch end for every run (a ~24 MB write, seconds). Resumes follow the established declared pattern (init from the last epoch checkpoint; leg LR matched to the original cosine's value at that point; fresh Adam state, declared). Run 4 relaunched from scratch under this rule — it had completed less than one epoch.

**CR-T6 — Cache key-name mismatch, LP-FT tensors (Nov 29, 2026).** Run 4's first launch crashed on its first batch: prep stored the LP-FT feature tensors as `b1_{k}` / `ups0_{k}` / `ups1_{k}` (underscore) while `FrameStore.get` constructed `{key}{k}` — a naming inconsistency latent since prep was written, invisible to every LP run (the LP keys match on both sides) and caught the first time anything read the LP-FT tensors. Fix: `FrameStore.get` maps the three LP-FT keys to their stored underscored names; nothing else changed, cache untouched. Verified by an LP-FT smoke step (loss + backward on the smoke cache) before Run 4's relaunch.

**CR-T5 — Per-epoch checkpoints for short runs (Nov 29, 2026).** Environment kills took the Run 3 candidate-0.01 training in epoch 2 of 3, and a 3-epoch run had no checkpoint to resume from (the rule saved only at epoch 5). `train_transfer.py` now also checkpoints at every epoch when the run's total is ≤ 5 epochs. No loss, data, or schedule change; Run 3's remaining candidates re-run under this rule (candidate 0.01's completed loss probes are unaffected — they finished before the kill).

**CR-T4 — Batched loss + training thread count (Nov 28, 2026).** `train_transfer.py`'s loss looped frames × groups with per-frame head calls; it now stacks the batch's shared features and calls each head once, gathering regression rows by index. **Equivalence verification:** on a fixed reference batch (smoke cache frames 0–3, base weights), old loss 0.596176266670227 vs new loss 0.596176266670227 — bit-identical, npos 75 both. Training thread count became an argument (default 2, per the measurement recorded in Run 2's second amendment); prep/inference thread counts unchanged. No loss term, weight, threshold, or target changed.

**CR-T3 — Runner gained `--weights` / `--tag` options (Nov 28, 2026, before Run 2).** `run_transfer.py` hardcoded the base weights path and the `run0` summary tag; the dial sequence needs to infer/grade with trained weights and per-run summary names. Added `--weights` (default: the base file — behaviour identical when absent) and `--tag` (default `run0`), and the grade summary now records the SHA-256 of the weights actually used. No grading function, threshold, mapping, or default changed. **Verification:** the zero-shot val inference launched before this edit runs the pre-edit code from memory (identical defaults); the first post-edit invocation is smoke-checked for a clean load report and identical check-mode numbers before any trained-weight use.

**CR-T2 — Anchors-per-location bug in the vendored head (found Nov 28, 2026, by an OOM kill during the first load test).** The head construction passed *total* anchors per class (32,768) where the conversion's semantics call for anchors *per location* (2 = 1 size × 2 rotations); the output convolutions were built with ~131k channels and the load test was OOM-killed (6 GB shared memory) before printing anything. **Fix:** per-location count corrected (2 per class, group total 2 × |group|); the forward's view/permute then spreads them over the 128 × 128 map exactly as the conversion does. **Verification:** clean load (missing [], unexpected [], 420 tensors, peak RSS 291 MB) and the 20-frame convention check ran end-to-end. No prediction or protocol element was touched.

**CR-T1 — Recipe-mining file truncated on first write (found Nov 28, 2026, on re-read).** The first write of `edge-case-transfer-published-recipes-nov28.md` ended mid-R4 (inside the ROS row; 9,694 B on disk) — a tool-output limit cut the write, and the loss was silent: the file *looked* complete at a glance. R5–R7 and the R4 tail were missing. **Repair:** R4–R7 restored from the coordinator's session record; R7's census numbers cross-checked against this note's §1/§4 (which carry the same measurements independently); the HF mining (16:31 directive) appended as R8. **Verification:** file re-read after repair (26,771 chars; R1–R8 all present, R8's HF figures traced to the fetched cards/configs in the session scratch). No run, prediction, or grade in this note was affected — the build note, not the recipes file, is the run authority.
