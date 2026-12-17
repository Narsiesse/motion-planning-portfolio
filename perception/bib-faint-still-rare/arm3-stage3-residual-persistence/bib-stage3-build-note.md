Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — BIB Stage 3: PERSISTENCE OVER RESIDUAL CANDIDATES

*Faint, Still, Rare — Stage 3, recorded in the research plan as Arm 9 Seat 1's core build. Status: DESIGN + PREDICTIONS written Nov 30, 2026, before the val selection and before any test frame is read by this build. Misses stand. Pulled forward from the post-Dec-4 list under the director's "nothing freezes anymore" order (Nov 30, 2026).*

## 1. The job

Arms 1 and 2 compose into one sentence (Arm 2 build note §6): **the signal for the forgotten objects exists in the residual stream (Arm 1), and temporal accumulation works when a stream contains the object (Arm 2) — the open build is persistence over residual candidates, which neither arm alone tested.** This build is that combination:

- Arm 1 measured the ground-filter residual (height-above-ground) stream carrying the animal signal — blind clusters matched the animal in **13 of 19 graded frames**, Car 0.752 / Pedestrian 0.749 blind recall — buried under **106.0 false clusters per frame**.
- Arm 2 proved a k-of-n evidence rule over a candidate stream lifts recall (Car +0.089, Pedestrian +0.116 distance recall) — but the detector's stream is *empty* at the animal (0 candidates within 2.0 m in all 26 visible frames), so there was nothing to accumulate.

Stage 3 applies Arm 2's persistence rule to Arm 1's residual candidates: cluster the ground filter's waste bin, persist clusters across frames, and grade what survives. The question is whether persistence can keep the residual's recall while cutting its 106-per-frame false-cluster cost — and whether the animal, present in this stream, gets promoted.

## 2. Machinery — reused, not reinvented

- **Residual extraction:** imported from the Arm 1 build (`files/edge-case-gap/edge-case-gap.py`), unmodified: ground estimate (0.8 m BEV cells, per-cell 10th-percentile z, nearest-fill, 3×3 smoothing), height band **[0.15, 1.2] m**, blind clustering (0.4 m grid connected components, ≥ 3 points). One source of truth for the machinery, as Arm 2 did for the detector pipeline.
- **Persistence rule:** Arm 2's, carried in shape: frame-to-frame greedy nearest-centre association in the sensor frame, one-to-one, candidates ordered by cluster size (the residual stream's analogue of score); a track is **promoted** at the first frame holding ≥ **k** observations in a trailing window of **n = 5** frames; promoted tracks emit their current centroid on every frame they are observed from the promotion frame onward; a track dies after **3 consecutive missed frames** (Arm 2's death convention).
- **Association gate:** CADC's apparent motion is ego-speed-dominated; Arm 2 set its gate from the measured per-frame cuboid displacement distribution (n = 59,665; p50 2.74 m, p90 4.55 m) at **5.0 m**. The same measurement governs this stream; the gate is a selection-grid axis (§3), not a test-tuned knob.
- **Data:** CADC frozen split (manifest SHA-256 `ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1`, verified by the script before any stage runs). Val partition (14 drives, 1,324 frames) for criteria selection; test partition (14 drives, 1,353 frames) touched **once**, after the criteria are frozen.

## 3. Criteria selection — on val, frozen, then test once (the active-learning seat, #44)

The persistence criteria are **selected on the val partition** under a pre-registered rule, written to `stage3-selection.json`, and frozen before the test stage can run. The test stage refuses to run without a selection file whose manifest SHA matches the freeze, and writes its `TEST_TOUCHED.json` marker *before* reading any test frame; a completed test run can never be re-run (a mid-run kill may resume only from its own checkpoint — the Arm 2 CR-P3 pattern).

- **Grid (8 configurations):** gate ∈ {3.0, 5.0} m × k ∈ {2, 3} × minimum cluster points ∈ {3, 6}. Fixed across the grid: n = 5, death = 3 misses.
- **Selection rule (pre-registered):** among configurations with val promoted **FP/frame ≤ 20** and val promoted **precision ≥ 0.10**, choose the one maximising **Car + Pedestrian distance recall** on val; tie-break by fewer FP/frame, then smaller gate, then larger k. If no configuration qualifies, the build stops with the named stop `SELECTION_EMPTY` — the rule is never relaxed silently.

## 4. Grading — rules fixed in advance

- **Population:** LiDAR-visible cuboids (`points_count > 0`) whose centre lies in the detector's forward range (x ∈ [0, 69.12], |y| ≤ 39.68) — Arm 1's headline population, unchanged.
- **Match:** promoted emission centroid to cuboid centre, distance ≤ **2.0 m**, one-to-one greedy (emissions ordered by cluster size, descending). The stream is class-free: per-class numbers are the stream's recall *for that class's cuboids*, reported per class as Arm 1 reported its any-class rows.
- **Precision:** a promoted emission is a true positive if it matches (above) **any annotated cuboid in the frame** (any class, any visibility — the cost-side convention Arm 1 used for blind-cluster FPs); otherwise it is a false positive. FP/frame is reported beside it.
- **Baselines in the same pass:** the single-frame blind-cluster stream, graded identically in-run, is the reproduction check against Arm 1 (§5, S1) and the delta source: Stage 3's numbers are reported **as deltas from the single-frame residual stream**, the way Arm 2 reported deltas from Arm 1.
- **The animal:** drive 0079, per-frame, fenced as a case study (n = 1 encounter, never a class rate): for each of the 19 graded frames (LiDAR-visible, in range) — single-frame blind hit, promoted hit, and the frame of any promotion near the animal. The 7 visible-but-out-of-range frames and 58 zero-point frames are listed as not gradeable, not as misses.

## 5. Predictions — written before the val selection and before any test run; misses stand

- **S1 — Reproduction.** The in-run single-frame blind baseline on test reproduces Arm 1: Car blind recall **0.752 ± 0.02**, Pedestrian **0.749 ± 0.03**, animal blind hits **13 of 19**, blind FP **106 ± 12 per frame**. (If S1 fails, the arm's deltas are void and the seam gets found first — Arm 2's P1 discipline.)
- **S2 — The cost collapses.** Promoted-stream FP/frame **≤ 21** — an ≥ 80% cut from 106.0. Basis: Arm 1's FP mass is snowbanks, spray and ground error; Arm 2's premise, now tested on this stream, is that winter noise mostly doesn't stay put while real objects persist.
- **S3 — Car recall survives, reduced.** Promoted Car distance recall in **0.40–0.65** — below the single-frame 0.752 (promotion latency and association losses are real) but in the detector's neighbourhood (0.490) from a class-free stream.
- **S4 — Pedestrian recall survives, reduced.** Promoted Pedestrian distance recall in **0.30–0.60**, below the single-frame 0.749.
- **S5 — The animal is promoted.** Promoted hits in **≥ 5 of the 19 graded frames**, with at least one promotion inside the dense window (frames 27–39, where Arm 1 found the clean blind run). Basis: the signal is present in this stream in 13 of 19 frames with a consecutive run; a k-of-n rule has something to accumulate here, unlike Arm 2's empty detector stream.
- **S6 — Precision multiplies.** Promoted precision **≥ 0.20**, against the single-frame blind precision of 0.092 (9,599 of 158,067 clusters matched any cuboid — Arm 1's totals). Median promotion latency across promoted tracks **≤ 3 frames**.

## 6. Scope and fences

- Frozen CADC test only for the headline; val only for selection. The animal is a **case study of one encounter** — per-frame hits within that encounter, never a class rate, never a nines claim (the Rule of Nines file prices why: the corpus supplies one encounter).
- The claim, if the numbers carry it, is *measured detection change from a k-of-n evidence rule over ground-residual candidates on CADC winter sequences* — nothing wider.
- This seat does **not** include Arm 9 Seat 1's second piece (the intensity-convention grade); that is a separate graded piece, not silently folded in.
- Failure catalogue entries expected and welcome: promoted snowbank ghosts that *do* stay put (static clutter persists too — the honest risk to S2), association swaps in dense traffic, latency on fast passes.

## 7. Deliverables

- `bib-stage3.py` — the desk build (residual extraction imported from Arm 1; stages: `smoke`, `select`, `test`).
- `desk-run/stage3-selection.json` — the frozen criteria + the full val grid table.
- `desk-run/bib-stage3-summary.json` — test numbers: single-frame baseline, promoted stream, per-class deltas, the animal per-frame table, timings with the machine named.
- `desk-run/bib-stage3-per-frame.csv` — per-frame cluster / promoted / FP counts for every test frame.
- This note, with §8 appended after the run: results, prediction grades, misses standing.

## 8. Results — selection stage (Nov 30, 2026; grade (a) for what ran: output in hand)

**Checks before the run:** desk smoke **PASS** (synthetic CADC-layout fixture: persistent object promoted, 6/8 graded hits; falsified gate 0.01 m → zero promotions; noise-only stream → zero promotions; guards `SELECTION_NOT_FOUND` and `TEST_ALREADY_TOUCHED` both fire). Fresh-folder seam **PASS** (`MANIFEST_NOT_FOUND`, `MANIFEST_SHA_MISMATCH`, `DATA_ROOT_NOT_FOUND`, `SELECTION_NOT_FOUND` all fire as named stops, no obscure crashes). Two defects found and fixed by the checks, machinery and predictions unchanged: **CR-S1** — the animal recorder in the grader was hardcoded to drive 0079, so the smoke fixture's own synthetic animal recorded no rows; the recorder now fires wherever an Animals cuboid appears (on the frozen split that is still 0079 only). **CR-S2** — the script's default manifest/data-root paths resolved one directory short (found by the fresh-folder seam); corrected and re-verified.

**Val selection run:** all 14 val drives extracted (1,324 frames, per-drive checkpoints in `desk-run/cache-val/`), the full pre-registered grid graded on val:

| gate | k | min pts | Car recall | Ped recall | sum | precision | FP/frame |
|---|---|---|---|---|---|---|---|
| 3.0 | 2 | 3 | 0.6199 | 0.7864 | 1.4063 | 0.0777 | 80.8 |
| 3.0 | 2 | 6 | 0.5379 | 0.6747 | 1.2126 | 0.1020 | 50.8 |
| 3.0 | 3 | 3 | 0.5177 | 0.7125 | 1.2302 | 0.0825 | 65.1 |
| 3.0 | 3 | 6 | 0.4563 | 0.6056 | 1.0619 | 0.1099 | 40.4 |
| 5.0 | 2 | 3 | 0.7011 | 0.8136 | 1.5147 | 0.0766 | 89.6 |
| 5.0 | 2 | 6 | 0.6275 | 0.7006 | 1.3281 | 0.1018 | 56.8 |
| 5.0 | 3 | 3 | 0.6320 | 0.7658 | 1.3978 | 0.0793 | 78.9 |
| 5.0 | 3 | 6 | 0.5626 | 0.6519 | 1.2145 | 0.1056 | 49.5 |

**Outcome: `SELECTION_EMPTY` — the pre-registered selection rule fired its named stop.** No configuration met FP/frame ≤ 20 with precision ≥ 0.10 (best FP/frame 40.4; precision ceiling 0.1099). The rule was **not** relaxed, the grid was **not** shrunk, and **the test partition was not touched** — no `TEST_TOUCHED.json` exists, no test frame was read by this build. The test stage remains locked behind a frozen selection that does not exist.

**What the val stage measured (the finding):** persistence over residual candidates **keeps the recall** — up to Car 0.70 / Pedestrian 0.81 on val, at or above the single-frame blind level, because promotion also bridges single-frame flicker. What it does **not** do is collapse the false-cluster cost. The mechanism is visible in the grid's shape: tightening every axis (larger k, more points, smaller gate) trades recall away roughly linearly instead of cutting FP preferentially — because the residual stream's FP mass is dominated by **static scene structure** (snowbanks, banks, ground-error ridges at fixed world positions). In the sensor frame, standing clutter has the same apparent motion as a real stationary object, so a persistence rule cannot separate them. This is the §6 failure-catalogue entry — "promoted snowbank ghosts that do stay put" — arriving as the dominant effect, not a tail case. Arm 2's premise (winter noise mostly doesn't stay put) holds for the detector stream's spray and flicker; it fails for the residual stream's standing clutter.

**Prediction status:** S1, S3, S4, S5, S6 are test-partition predictions and stand **ungraded** — the design's own gate stopped the run before the single test touch, which is the gate working as designed. S2's underlying mechanism (promoted FP/frame ≤ 21 via an ≥ 80% cut) is **falsified on val**: the best val FP/frame at any recall worth having is ~40–57, roughly a 50–60% cut, not 80%. S2 itself remains formally ungraded (it is a test prediction), with its premise measured false on the selection partition.

**Next step is the director's pick, not this build's:** (1) accept `SELECTION_EMPTY` as Stage 3's val-stage result — a measured negative on the FP premise with a positive recall side, test never touched; (2) amend the selection rule on this val evidence by a recorded change record (e.g. the FP cap moved to the measured frontier), freeze a configuration, and proceed to the single test touch with S1–S6 graded exactly as written; or (3) add a discriminating axis aimed at static clutter (cluster size / height profile / world-frame stationarity over longer horizons) as a design change with new predictions. The build as specified does not choose among these.

## 9. Closure — the director's pick (Dec 1, 2026, 00:03 EST)

Narsiesse chose **option (1)**: `SELECTION_EMPTY` is accepted as Stage 3's val-stage result, and Stage 3 is **CLOSED grade (a) as a graded negative**. The frozen selection rule fired its named stop; the rule was not amended after the fact and the single test touch was not taken. The test partition remains untouched (verified: no `TEST_TOUCHED.json` exists). S1, S3–S6 stand ungraded by design — the gate working as designed, not a gap. S2's premise (an ≥ 80% FP cut) stands measured false on val. The standing finding: persistence over ground-filter residual candidates preserves recall (val up to Car 0.70 / Ped 0.81) but cannot separate real stationary objects from static scene structure in the sensor frame, so the frozen precision/FP bar is unreachable on this stream. Options (2) and (3) were not taken; the static-clutter discriminator remains a possible future design, not an open task.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
