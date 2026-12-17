Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — Arm 2: PERSISTENCE (the unworked cell)

*Faint, Still, Rare — Arm 2 of the research plan. Status: DESIGN STAGED Nov 27, 2026. Predictions (§4) are written after Arm 1's Gap numbers land and before this arm's run — misses stand. Nothing in this note is a result.*

## 1. The job

The literature pass found the cell empty: persistence as a **detection aid** — accumulating sub-threshold evidence over frames to *create* a detection — has never been measured on adverse-weather driving data. This arm measures it: a k-of-n evidence rule over the pinned detector's sub-threshold stream, on the frozen CADC test partition, graded as a **difference from the Gap number** (Arm 1) on the same drives, same gates, same populations. Latency is reported with the gain — a detection that arrives after the pass is a different product than one that arrives during it.

## 2. The rule under test

- **Stream:** the same pinned PointPillars pipeline as Arm 1, unchanged, except the kept stream is taken at the decode floor: candidates with score ≥ 0.10 survive NMS and are recorded per frame with scores. (Arm 1's record at ≥ 0.30 is the per-frame baseline; nothing about the model, pillarization, or NMS changes.)
- **Association:** frame-to-frame greedy nearest-centre association in the sensor frame, forming candidate tracks from ALL recorded candidates (any class; class carried from the majority/first observation — the rule is stated in the build). The gate is a named open parameter at design time: the sprint's tracking convention is 2.0 m, but CADC's loader gives no per-frame ego pose, and a stationary object's apparent motion is the ego's own speed. **Before the run, the gate is set from a stated measurement** — the distribution of per-frame centre displacement of LiDAR-visible cuboids across the test drives — and the chosen gate is recorded in §4 beside the predictions. One gate, set by measurement, not tuned on outcomes.
- **Promotion (the k-of-n rule):** a track is **promoted** to a detection at the first frame where it holds ≥ **k = 3** observations within any trailing window of **n = 5** frames (k = 3 carries the sprint persistence build's convention). Promoted detections are reported from the promotion frame onward while the track lives; a track dies after 3 consecutive missed frames (the tracking build's convention).
- **What counts as the arm's output:** the promoted set (promoted sub-threshold tracks ∪ the ≥ 0.30 per-frame detections), graded per class at the Gap gates (IoU 0.5 / 2.0 m), LiDAR-visible in-range population, per class × per date, **as deltas from Arm 1**.

## 3. The animal, again

Drive 0079 per-frame, same fence as Arm 1: does the sub-threshold stream contain the animal at all (candidates within 2.0 m of its centre, any class, score ≥ 0.10), in how many of the 26 visible frames, and does the k-of-n rule promote it — and if so, at which frame, i.e. with what latency relative to the pass (frames 27–44 are the dense window)? A promotion is the project's emblem result if it happens; a non-promotion with the stream's contents measured is the honest negative.

## 4. Predictions

**Written Nov 28, 2026, after Arm 1's results, before this arm's run.**

**Association gate — set from measurement, as designed (§2).** Per-frame centre displacement of LiDAR-visible cuboids over consecutive frames, frozen test drives (annotations only): n = 59,665 pairs; **p50 = 2.74 m, p90 = 4.55 m, p99 = 8.87 m, max 24.5 m.** Apparent motion is ego-speed-dominated; the sprint's 2.0 m gate would associate almost nothing on CADC. **Gate chosen: 5.0 m** (≈ p91 of true displacement). One gate, set by this measurement, not tuned on outcomes. k = 3, n = 5 as designed.

**The baseline these predictions grade against (Arm 1, frozen test):** Car recall IoU 0.468 / dist 0.490, precision 0.450 · Pedestrian IoU 0.081 / dist 0.100 · animal detector hits 0 of 19 graded frames · residual blind FP 106.0/frame (Arm 1 §6).

- **P1 — Reproduction.** This arm's internal ≥ 0.30 baseline (same machinery, same pass) reproduces Arm 1's IoU recalls within ±0.01: Car 0.468, Pedestrian 0.081; animal baseline hits = 0. (If P1 fails, the arm's deltas are void and the seam gets found first.)
- **P2 — Car gain, modest.** Promotion lifts Car distance recall by **+0.02 to +0.10** over the 0.490 baseline. The sub-threshold stream is richer, but the composed-run lesson stands: flicker, not threshold, is what kills chains.
- **P3 — Pedestrian gain, small.** Promotion lifts Pedestrian distance recall by **+0.01 to +0.08** over the 0.100 baseline.
- **P4 — The animal is not recovered by persistence of detector candidates.** The ≥ 0.10 candidate stream contains a box within 2.0 m of the animal in **0–6 of the 19 graded frames**, and the animal is **not promoted** (no k=3-in-5 run at any class). Basis: at ≥ 0.30 the stream held nothing within 2.0 m in any frame; the 0.10 floor adds flood, not aim. If either leg surprises, it stands as measured — a promotion would be the headline of the whole project.
- **P5 — The cost is real.** Promoted output adds **≥ 1,000 detections** across the test set that the baseline doesn't emit, and Car precision (IoU) **falls by ≥ 0.05** from 0.450. Persistence buys recall with precision; the trade is reported, not hidden.
- **P6 — Latency is short when it works.** Median promotion latency for promoted Car tracks ≤ 3 frames from first sub-threshold sighting (k = 3 in n = 5 promotes fast when the stream is dense; the failures are absence, not slowness).

## 5. Scope and fences

- v1 is CADC frozen test only. **NightOwls** (279k night frames, 40 sequences — the plan's second Persistence dataset) is **not yet harvested**; it enters as a named extension after its own census/download step, never silently.
- The claim, if the numbers carry it, is *measured detection change from a k-of-n evidence rule on CADC winter sequences* — nothing wider. The animal remains a case study of one.
- Failure catalogue entries expected and welcome: promoted snowbank/spray ghosts (the FP cost), promotion latency on fast passes, class flicker inside a track.

## 6. Results — desk run, Nov 28, 2026 (grade (a): ran here, output in hand)

**Run:** frozen test partition, 14 drives, 1,353 frames; gate 5.0 m (set from the §4 measurement), k = 3, n = 5. Wall 2,900 s for the completing process. Outputs: `desk-run/edge-case-persistence-summary.json` (+ `checkpoint.pkl`, run logs incl. the preserved killed attempt). Three change records (CR-P1–P3) document the defects found and fixed on the way; grading gates and predictions were never changed by them.

### The reproduction comes first (P1)

The arm's internal ≥ 0.30 baseline reproduces Arm 1 **exactly** — Car IoU 0.4679, Pedestrian IoU 0.0813, distance recalls 0.490 / 0.100, precisions 0.4498 / 0.4532 / 0.000, detection counts 11,391 / 620 / 161, animal 0. Two independent passes over the frozen test set, digit-for-digit. The deltas below stand on a proven seam.

### What persistence bought (baseline → arm, distance recall, visible + in-range)

| Class | Baseline | Arm | Δ | Precision (IoU) base → arm |
|---|---|---|---|---|
| Car | 0.490 | **0.579** | **+0.089** | 0.450 → 0.232 |
| Pedestrian | 0.100 | **0.216** | **+0.116** | 0.453 → 0.296 |
| Truck (any-class) | 0.482 | 0.577 | +0.095 | — |
| Pedestrian With Object (any) | 0.091 | 0.409 | +0.318 | — |
| **Animals** | **0.000** | **0.000** | **0** | — |

IoU recalls move the same way (Car 0.468 → 0.525; Pedestrian 0.081 → 0.146). Promoted tracks: Car 3,762 · Pedestrian 423 · Cyclist 93; median promotion latency **2 frames** (Car and Pedestrian; p90 4). Added detections: **+14,610** (Car +13,351, Pedestrian +1,087, Cyclist +172).

### The animal — the honest negative, measured at the floor

The ≥ 0.10 candidate stream was recorded around the animal on every frame: **candidates within 2.0 m of its centre: 0, in all 26 LiDAR-visible frames** (best score within 2.0 m: none — there is never a box there at any threshold the decoder emits). Nothing to associate, nothing to promote; arm hits 0. **Persistence of detector candidates cannot recover the animal, and the reason is now measured, not guessed: the detector's stream is empty at the animal's location.** Set beside Arm 1 — where the class-free residual signal was present in 12–13 of the same 19 graded frames — the two arms together localise the failure precisely: it is the detector's representation that never fires, not the temporal accumulation. The pipeline the plan drew (residual proposes → persistence grades) is the route the evidence now points to; persistence applied to the *residual* stream is the unworked combination these two arms jointly motivate.

### Prediction grades (§4, unedited)

- **P1 — HELD, exact.** Baseline reproduction digit-for-digit (see above).
- **P2 — HELD.** Car distance-recall gain **+0.089**, inside +0.02 to +0.10 (top of band).
- **P3 — MISSED, in the good direction.** Pedestrian gain **+0.116**, above the +0.08 band top. Persistence more than doubled pedestrian recall; the band was set too low and the miss stands as written.
- **P4 — HELD, both legs, stronger than predicted.** Stream presence 0 of 26 visible frames (predicted 0–6 of 19 graded); animal not promoted. The stream is not sparse at the animal — it is empty.
- **P5 — HELD.** +14,610 added detections (≥ 1,000 ✓); Car precision fell 0.450 → 0.232, a drop of 0.218 (≥ 0.05 ✓). The trade is steep and is reported as measured: roughly +0.09–0.12 recall for roughly half the precision.
- **P6 — HELD.** Median Car promotion latency 2.0 frames (≤ 3 ✓).

**Score: 5 held, 1 missed (P3, over-delivery).**

### What Arm 2 establishes (claim scope: this detector, this data, these gates)

1. A k-of-n evidence rule over sub-threshold detector candidates **measurably lifts recall on winter data** — Car +0.089, Pedestrian +0.116 (distance recall) — at a steep, measured precision cost. The prior-art census called this cell unworked on adverse data; it is now worked, once, here.
2. The same rule does **nothing** for the animal, because there is nothing in the stream to accumulate. Temporal evidence amplifies a faint signal; it cannot substitute for an absent one.
3. The two arms compose into one sentence: **the signal for the forgotten objects exists in the residual stream (Arm 1), and temporal accumulation works when a stream contains the object (Arm 2) — the open build is persistence over residual candidates, which neither arm alone tested.**

## Change records

- **CR-P1 (Nov 28, 2026, pre-run):** smoke test on synthetic data (6-frame fixture, real CADC directory layout) exposed a crash in the animal-stream section when drive 0079 is absent from the data root — the section ran *after* all grading, so on the real run it would have risked the summary for a section that is guaranteed-present on the frozen test set (0079 is forced into test). Fix: the 0079 annotation load is now existence-guarded (empty list when absent). Grading machinery untouched; predictions (§4) written before this fix and unchanged by it. Smoke re-run after the fix: **SUMMARY WRITTEN**, both modes clean.
- **CR-P2 (Nov 28, 2026, at first launch):** the run crashed on its first drive — `Track` uses `__slots__` without `promotion_frame`, but the promotion step assigns it (`AttributeError`). The CR-P1 smoke missed it because the synthetic scene produced no candidates, so the promotion path never executed. Fixes: `promotion_frame` added to `__slots__` and initialised; promotion latency (promotion frame − first-observation frame, per class) is now collected and written to the summary (the design promised latency reporting; the staged code recorded the frame but never emitted it). Grading gates, k/n, gate, and predictions unchanged. **Verification:** a deterministic stub-stream smoke (fixed sub-threshold Car candidate, 6 frames) — baseline emits 0, promotion fires at frame 2 (k = 3), latency recorded as 2, arm emits from the promotion frame onward. PASS.
- **CR-P3 (Nov 28, 2026, after the second VM kill):** the relaunched run completed 5 of 14 drives in ~19 min before a VM replacement killed it; the script held all frames in memory and wrote only at the end, so the 5 drives were lost (log preserved as `desk-run/persistence-run-killed1.log`). Fix, following the project's own CR4 resume pattern: per-drive checkpointing — after each drive, (baseline frames, arm frames, latencies, animal candidates, done list) are pickled atomically to `checkpoint.pkl` in the out-dir; on startup an existing checkpoint is loaded and completed drives are skipped (processing order is always manifest order, so the graded frame sequence is unchanged). Grading, gates, k/n, gate, predictions unchanged. **Verification:** two-phase smoke on the synthetic fixture — run 1 processes and writes checkpoint + summary; run 2 with the summary deleted prints "resumed checkpoint: 1 drives done", skips the drive, and writes the full summary from checkpointed state. PASS.
