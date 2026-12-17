# Design note — BIB STATIONARITY: the world frame as a discriminator

*Faint, Still, Rare — background design note, written Dec 1, 2026 under the director's background directive (world-frame stationarity design to the front; kill criteria in advance; levers that cannot move the animal/pedestrian number get deleted, not parked). This is the discriminating axis Stage 3's §8 named and its §9 closure left as "a possible future design, not an open task" — designed here, on the director's Dec 1 order. DESIGN ONLY — no run is authorized by this note, no data has been read for it, and every prediction below is written before any measurement. Misses stand.*

## 1. The job — which measured weakness this closes

Stage 3 (persistence over residual candidates, CLOSED grade (a) as a graded negative, Dec 1, 2026) produced the finding this design exists to exploit:

- On val (14 drives, 1,324 frames), persistence over Arm 1's residual stream **kept the recall** — up to Car 0.7011 / Pedestrian 0.8136 — but no configuration in the pre-registered 8-config grid met the frozen selection bar (FP/frame ≤ 20 with precision ≥ 0.10): best FP/frame **40.4**, precision ceiling **0.1099**. `SELECTION_EMPTY` fired; the test partition was never touched.
- The mechanism, in Stage 3's own words: the residual stream's FP mass is dominated by **static scene structure — snowbanks, banks, ground-error ridges at fixed world positions**. In the sensor frame, standing clutter has the same apparent motion as a real stationary object, so a sensor-frame persistence rule *cannot in principle* separate them. Arm 2's premise (winter noise mostly doesn't stay put) held for spray and flicker and failed for standing clutter.

**The kill-criteria test:** Stage 3's negative is a coordinate-system result. The clutter and the animal are indistinguishable in the sensor frame and *differently located* in the world frame: the clutter sits at fixed world positions, overwhelmingly **outside the road corridor** (banks, ridges, roadside structure), while the objects the programme cares about stand **in the corridor**. Transforming the residual stream into the world frame converts "static" from an unmeasurable suspicion into three measurable quantities (§2), explains the FP mass quantitatively instead of rhetorically, and subtracts the part of it that scene structure has no business producing — in the road. If it cannot cut FP/frame at fixed recall, it is deleted under §5.

## 2. The measurable quantities

All defined on residual clusters / Stage-3-style promoted tracks, computed in the world frame after ego-motion compensation:

- **World-frame drift** — the displacement of a cluster's (or track's) centroid in world coordinates between its first and last observation, in metres. Truly static structure: drift ≈ pose error only. Anything the ego passes, mis-associated, or genuinely moving: drift grows. (Arm 2's gate measurement is the sensor-frame shadow of this quantity: per-frame cuboid centre displacement p50 2.74 m / p90 4.55 m / p99 8.87 m, n = 59,665 pairs — ego-speed-dominated, which is precisely what the world transform removes.)
- **Dwell** — the number of frames (and span in metres of ego travel) over which a world-frame location keeps receiving residual support. Scene structure dwells for whole drives; transient noise dwells for frames.
- **Corridor membership** — whether the cluster's world position falls inside the driven road corridor (the swept path of the ego vehicle, widened by a pre-registered margin) or outside it. This is the design's separator: stationarity says *what* a thing is doing (nothing); corridor membership says *where* it is doing it (in the road, where scene structure does not belong — or at the roadside, where it does).

The rule this design tests: **world-stationary AND outside the corridor → scene structure, suppress. World-stationary AND inside the corridor → candidate, keep.** Everything else (non-stationary, short dwell) passes through to the existing grading unchanged.

## 3. What it would take to run (design scope only)

- **Step 0 — the pose census (this design's gate, and the Sequence design's shared dependency).** Verified from the record: **the earlier arms used no ego pose at all.** The Arm 2 build note states it plainly — CADC's loader gives no per-frame ego pose — so Arms 1–3 associated in the sensor frame, with the 5.0 m gate set from the measured cuboid displacement distribution instead. A world-frame build therefore needs a pose source the arms never had. Two candidates, both **unverified until the census runs**: (a) the GPS/IMU logs CADC ships with each drive (the dataset's own navigation material — per-drive availability and rate to be confirmed on the frozen val drives); (b) a pose-free fallback — frame-to-frame scan matching (ICP-class) on the full cloud to estimate ego-motion directly. The census grades whichever source is used against ST-4's drift bar on val before any FP measurement is taken. If neither passes, K-ST-1 fires and the design dies at step 0, cheaply.
- **Machinery reused:** Arm 1 residual extraction, unmodified; Stage 3's promoted-stream outputs and grading protocol (LiDAR-visible cuboids in the forward range, 2.0 m centroid match, per-class distance recall, FP/frame, precision) unchanged — this design re-measures Stage 3's val population in the world frame, it does not re-grade any closed arm.
- **Partitions:** all measurements on **val** (14 drives, 1,324 frames). The frozen **test partition is not touched** by this design; ST-3 grades only under a separately authorized single touch behind a frozen rule, as Stage 3's gate worked.
- **Cost shape:** the pose census is a small desk job; the world-frame re-measurement rides on Stage 3's cached val extraction. **Machine time: hours, unattended. His time: read this note, one authorize/don't decision, grade one summary — ~15 minutes total.** Stated separately, always.

## 4. Predictions — pre-registered, bars derived from the cited record

- **ST-1 — The explanation, quantified.** On val, at Stage 3's best-FP configuration (gate 3.0, k = 3, min pts 6; FP/frame 40.4), **≥ 80%** of promoted false-positive clusters have world-frame drift **≤ 0.5 m** over their track life — i.e., Stage 3's "static scene structure" account of the FP mass is literally true of at least four-fifths of it. (If the share lands between 50% and 80%, the explanation is half-true and the subtraction bar in ST-2 is re-derived from the measured share before any grading — by change record, not silently.)
- **ST-2 — The subtraction pays.** Applying the §2 rule (suppress world-stationary ∧ outside-corridor) to Stage 3's best-recall val configuration (gate 5.0, k = 2, min pts 3; FP/frame **89.6**, Car 0.7011 / Pedestrian 0.8136) cuts **FP/frame to ≤ 45** — a ≥ 50% cut, set at the conservative half of Stage 3's falsified 80% premise — while costing **≤ 0.03 Car and ≤ 0.03 Pedestrian** distance recall.
- **ST-3 — The animal survives the rule (conditional, case study).** If a single test touch is separately authorized behind the frozen rule: the animal's residual cluster in the dense window (frames 27–39 of 0079, where Arm 1 found the clean blind run) measures as world-stationary (drift ≤ 0.5 m) **and corridor-member**, so the rule classifies it **KEEP** — the design must not subtract the one object it exists to protect. Counts within one encounter; never a rate.
- **ST-4 — The pose quality gate.** Ego-pose error over a 5-frame window, measured as the median world-frame drift of long-dwell static clusters on val, is **≤ 0.30 m**. Poses worse than that make every quantity in §2 mush at the 2.0 m grading scale, and the build stops at step 0 rather than grading noise.

## 5. Kill criteria — in advance, per the standing directive

- **K-ST-1 — No poses, no build.** If neither pose source (CADC's shipped navigation logs, scan-matching fallback) passes ST-4's drift bar on val, this design is deleted at step 0 — before any FP measurement, any test consideration, any spend of the director's attention beyond the census summary.
- **K-ST-2 — The explanation is wrong.** If ST-1 fails low — **< 50%** of the FP mass is world-stationary — then Stage 3's static-structure account is itself wrong, this design's premise dies with it, and the finding goes back to the record as a correction to Stage 3's interpretation (its numbers stand; interpretations are revisable, grades are not).
- **K-ST-3 — The separator doesn't separate.** If, across the pre-registered corridor margins, every setting that reaches ST-2's FP cut costs more than 0.03 recall in either class on val, corridor position cannot separate road objects from structure on this stream. Delete the design; do not widen the grid hunting for a friendlier threshold.

## 6. The honest limit — named, not buried

**A perfectly still animal and a snowbank are both world-stationary.** Stationarity alone separates nothing; this design never claims it does. What the world frame actually buys is (a) a *measurement* of the FP mass's nature (ST-1) instead of an interpretation, and (b) one real separator — **corridor position**: the clutter Stage 3 indicted lives at the roadside, and the objects the programme exists for stand in the road. Inside the corridor, the design's remaining discriminator is **residual provenance** — the cluster arrived via the height-band residual stream at object scale, in the corridor, where scene structure is not supposed to be — and that is a plausibility ranking, not a proof of life. A snowbank that slumps into the corridor will be kept as a candidate by this rule, and a still animal at the corridor's edge may be suppressed by it; ST-2's recall-cost bar and ST-3 exist to price exactly those two errors before the design is believed. Conceded as a limitation of the design, in the design.

## 7. Fences

- Frozen test untouched by this design; any test touch is a separate, director-authorized, once-only step behind a frozen val rule (Stage 3's gate, verbatim in spirit).
- No grade changes to closed arms: Arm 1, Arm 2, Stage 3, and Arm 8 results stand exactly as recorded. K-ST-2, if it ever fires, revises an *interpretation* in Stage 3's note by appended change record — it does not touch a single graded number.
- The animal is an n = 1 case study — per-frame counts within the single 0079 encounter, never a class rate, never a nines claim (the Rule of Nines record prices why: the corpus supplies one encounter).

*“Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.”*
