# Design note — BIB SEQUENCE: frame stacking over the residual stream (time as data)

*Faint, Still, Rare — background design note, written Dec 1, 2026 under the director's background directive (Sequence to the front; kill criteria in advance; levers that cannot move the animal/pedestrian number get deleted, not parked). DESIGN ONLY — no run is authorized by this note, no data has been read for it, and every prediction below is written before any measurement. Misses stand.*

## 1. The job — which measured weakness this closes

The measured record this design answers to:

- **Arm 1 (Gap, frozen test, grade (a)):** the ground-filter residual stream carries the forgotten objects — signal presence Car 0.813 / Pedestrian 0.874 / Truck 0.939; blind clusters matched the animal in **13 of 19 graded frames** (signal present 12 of 19) — at a blind cost of **106.0 false clusters per frame** and single-frame blind precision **0.092** (9,599 of 158,067 clusters matched any cuboid). The production detector, by contrast, scored the animal **0 of 19**.
- **Arm 2 (Persistence, frozen test, grade (a)):** a k-of-n evidence rule over the *detector* stream lifted distance recall (Car 0.490 → 0.579, Pedestrian 0.100 → 0.216; median promotion latency 2 frames) at a precision cost (Car 0.450 → 0.232) — but at the animal the detector stream is **empty: 0 candidates within 2.0 m in all 26 visible frames**, so persistence had nothing to accumulate.
- **Stage 3 (persistence over residual candidates, CLOSED grade (a) as a graded negative, Dec 1, 2026):** the same voting rule over Arm 1's stream kept recall on val (up to Car 0.7011 / Pedestrian 0.8136) but the frozen selection bar (FP/frame ≤ 20 with precision ≥ 0.10) was unreachable — `SELECTION_EMPTY`; best val FP/frame 40.4, precision ceiling 0.1099. The FP mass is **static scene structure** (snowbanks, banks, ground-error ridges at fixed world positions). The test partition was never touched.

**The kill-criteria test:** the weakness still open after Stage 3 is the *faint* side of the cell. Every prior arm decides per frame whether an object exists, then reasons about the decisions. A faint object that puts 1–2 residual points into most frames and never crosses the per-frame clustering threshold (≥ 3 points) is invisible to that pipeline in every frame, forever — its evidence is discarded before accumulation begins. Sequence attacks exactly that discard step: accumulate the points first, decide second. If it cannot move the pedestrian/animal number at a fixed false-cluster cost, it is deleted under the kill criteria in §5 — not parked.

## 2. The mechanism — and precisely how it differs from Arm 2 / Stage 3 persistence

**Sequence (this design):** take Arm 1's residual points (height band [0.15, 1.2] m over the ground estimate, machinery imported unmodified, as Stage 3 did) from a window of W consecutive frames, transform them into a common frame with ego-motion compensation, and pool them into **one accumulated cloud**. Cluster and grade **once**, on the pooled cloud. A real object contributes its few points per frame to the same world location, so its pooled support grows ~W×; noise that is independent across frames (spray, snowfall, ground-error flicker) does not concentrate at one location and dilutes. The graded quantity is **accumulated point support at a location**.

**Persistence (Arm 2 / Stage 3):** cluster each frame independently, associate the resulting candidates frame-to-frame (greedy nearest-centre, 5.0 m sensor-frame gate), and **vote**: a track is promoted at ≥ k observations in a trailing n = 5 window. The graded quantity is a **count of per-frame detections**.

The differences that matter:

1. **Order of operations.** Persistence thresholds first (per-frame clustering: ≥ 3 points, 0.4 m grid), accumulates second. Sequence accumulates first, thresholds second. Everything sub-threshold is evidence to Sequence and a non-observation to persistence.
2. **Unit of evidence.** Votes over candidate identities vs pooled points at a location. Persistence needs an object to be *found* repeatedly; Sequence needs it to *deposit* repeatedly.
3. **Identity.** Persistence builds tracks (and fails by association swaps in dense traffic). Sequence detects in a window — no identity exists until after detection; tracking, if wanted, is a downstream step with a detected object to hold onto.
4. **Failure modes are different, and named in advance.** Persistence failed on cost: static clutter persists, so voting cannot separate it (Stage 3's finding). Sequence's named risks: (a) **smear** — uncompensated ego motion moves a still object's sensor-frame position by p50 2.74 m per frame (measured, n = 59,665 cuboid pairs; p90 4.55 m), so naive sensor-frame stacking destroys concentration within 2–3 frames; ego-motion compensation is not optional, it is the mechanism. (b) **Pooling concentrates clutter too** — in the compensated frame, a snowbank is exactly as stationary as an animal, so pooled static clutter also gains support. Sequence is therefore a **recall lever, not a cost lever**: it does not claim to solve Stage 3's static-FP problem (that is the Stationarity note's axis), and SQ-1 below is a genuine bet that sub-threshold recovery buys recall faster than pooling buys clutter.

**Dependency, stated plainly:** the full form of this design rides on the same ego-pose step as the Stationarity design (its §3, step 0 — the earlier arms used no pose source at all; CADC's loader gives no per-frame ego pose, per the Arm 2 build note). If the pose census fails, Sequence survives only in a pose-free short-window variant (W = 2–3, smear-tolerant cluster radius), graded under SQ-1's bar with the variant named — or dies under K-SQ-1.

## 3. What it would take to run (design scope only)

- **Machinery reused:** Arm 1 residual extraction, unmodified (one source of truth, as Arms 2–3 did); Stage 3's grading protocol unchanged (LiDAR-visible cuboids in the forward range, 2.0 m centroid match, per-class distance recall, FP/frame, precision against any-cuboid matching).
- **New machinery:** the ego-pose step (shared with Stationarity §3 — pose census first, drift bar ST-4 there); the pooling/clustering pass over W ∈ {3, 5} windows (pre-registered grid, no other axes in v1).
- **Partitions:** all design measurements on **val** (14 drives, 1,324 frames), the Stage 3 pattern. The frozen **test partition is not touched** by this design; the animal predictions (SQ-3) grade only if a configuration is frozen on val *and* a single test touch is separately authorized by the director, exactly as Stage 3's gate worked.
- **Cost shape:** desk-VM work of the same order as Stage 3's val stage (Arm 1's full test pass ran 4,857 s of machine time for 1,353 frames). **Machine time: hours, unattended. His time: read this note, one authorize/don't decision, grade one summary — ~15 minutes total.** The two are never the same number.

## 4. Predictions — pre-registered, bars derived from the cited record

Baselines (Stage 3 val frontier, from its §8 grid): best-FP config (gate 3.0, k = 3, min pts 6) — FP/frame **40.4**, precision **0.1099**, Car 0.4563 / Pedestrian 0.6056 (sum 1.0619). Best-recall config (gate 5.0, k = 2, min pts 3) — FP/frame **89.6**, precision 0.0766, Car 0.7011 / Pedestrian 0.8136 (sum 1.5147). Stage 3's frozen selection bar: FP/frame ≤ 20 AND precision ≥ 0.10.

- **SQ-1 — The headline bar persistence missed.** Pooled stacking (W = 5, ego-motion compensated) on val meets Stage 3's frozen selection bar — **FP/frame ≤ 20 AND precision ≥ 0.10** — at **Car + Pedestrian distance-recall sum ≥ 1.20** (a floor set between the two frontier sums above, so the bar cannot be met by collapsing recall).
- **SQ-2 — The mechanism is sub-threshold recovery.** Of the pooled stream's Pedestrian matches on val, **≥ 10%** are *aggregate-only* hits: cuboids matched by a pooled cluster that no single-frame cluster matched in any frame of the window. This is the design's reason to exist, measured directly — a headline pass without it is a pass by the wrong mechanism (see K-SQ-3).
- **SQ-3 — The animal (conditional, case study).** If a configuration is frozen under SQ-1 and a single test touch is authorized: stacked hits at the animal in **≥ 5 of the 19 graded frames**, with at least one hit inside the dense window (frames 27–39, where Arm 1 found the clean blind run) — Stage 3's ungraded S5 bar, carried unchanged. Counts within one encounter; never a rate.
- **SQ-4 — Latency stays honest.** Median frames-to-first-pooled-detection for matched val Pedestrian cuboids **≤ 3 frames** (Arm 2's median promotion latency on the detector stream was 2; a W = 5 window that needs its full window to see anything has bought recall with response time, and the response-layer record prices that trade in metres).

## 5. Kill criteria — in advance, per the standing directive

- **K-SQ-1 — No poses, no bar, no build.** If the shared pose census (Stationarity §3) fails its drift bar *and* the pose-free short-window variant also fails SQ-1 on val, this design is deleted. No test touch, no bar relaxation, no silent grid growth — the Stage 3 discipline.
- **K-SQ-2 — No dominance, no point.** If Sequence's val frontier does not dominate Stage 3's val frontier — at matched recall its FP/frame is never lower, at matched FP/frame its recall is never higher — the mechanism adds nothing over candidate voting and is deleted, whatever individual configurations score.
- **K-SQ-3 — Wrong mechanism, stop.** If SQ-1 passes but SQ-2 fails (< 10% aggregate-only Pedestrian hits), the gain came from somewhere other than sub-threshold recovery — most likely pooled clutter dynamics — and the design's premise is false even in victory. Report it as such and stop; do not re-badge the result as a Sequence win.

## 6. Fences

- Frozen test untouched by this design; any test touch is a separate, director-authorized, once-only step behind a frozen val configuration (Stage 3's gate, verbatim in spirit).
- No grade changes to closed arms: Arm 1, Arm 2, Stage 3, and Arm 8 results stand exactly as recorded; this note cites them, it does not revise them.
- The animal is an n = 1 case study — per-frame counts within the single 0079 encounter, never a class rate, never a nines claim (the Rule of Nines record prices why: the corpus supplies one encounter; the residual's 12-of-19 presence carries CI [0.384, 0.837] and no stacking changes the encounter count).

*“Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.”*
