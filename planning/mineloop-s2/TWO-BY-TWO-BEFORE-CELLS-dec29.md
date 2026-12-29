# MineLoop 2×2 — "Before" Cells Recovered From the Bundles (Dec 29, 2026)

**Scope.** The 2×2 is {12 m, 15 m} × {old inflation radius 12.47 m, corrected radius} (GROK-ADVICE-APPLIED item 10). This file recovers the **12 m / old-radius** cells at the **2.0 m/s rung (@2)** from evidence already on disk — no new seat runs. Two runs occupy this cell, one per pricing-law configuration: **v17 run 2** (cost regulation OFF, the pre-amendment law) and **v19** (cost regulation ON in all three param variants, the amended law). Cell identity (12 m corridor, inflation_radius 12.47 m) is from the pack design/tasking of record; the results JSONs do not carry the inflation value (0 mentions of "inflation" in either file), but both confirm the course in the 0d criterion string: *"transit completes the full course (x 4150 -> 4450) … max |yaw| <= 10 deg AND max |y| <= 3 m."*

**Sources.**
- v17: `~/workspace/proactivity/s2-v17-run2-evidence-dec29/` — `mineloop-s2-results-dec27.json` (run_id `run-1798520558`, status BLOCKED_WEAVE), `bt_navigator.log`, `controller_server.log`.
- v19: `~/workspace/proactivity/s2-v19-evidence-dec29/` — `mineloop-s2-results-dec27.json` (run_id `run-1798523441`, status BLOCKED_WEAVE), logs under `mineloop-s2-v1-dec27/` (`bt_navigator.log`, `controller_server.log`).

**Outcome verification (from the artifacts, not the summary):** v17 @2 = **COMPLETED**, stable = False (max |yaw| 17.214° > 10° bar), stall = null. v19 @2 = **STALLED** at (4300.584, 1.31, +20.45°), stall duration 30.04 s against the 30.0 s bound. Both match the handoff summary.

## The table — 12 m / old radius (12.47 m), @2 = 2.0 m/s

| Metric | v17 run 2 @2 (law OFF) | v19 @2 (law ON) |
|---|---|---|
| Outcome | COMPLETED (not stable) | STALLED at x = 4300.584 (150.6 m of the 300 m course) |
| (1) Lateral deviation \|y\| — mean / max | **0.374 m / 1.091 m** | **0.550 m / 1.310 m** |
| (2) Yaw amplitude — max \|yaw\| (mean \|yaw\|) | **17.214°** (4.789°) | **20.458°** (7.566°) |
| (2) Yaw frequency — cycles (zero-crossing method) | 40.5 cycles · **16.24 /100 s** · **13.54 /100 m** (≈6.2 s period, ≈7.4 m wavelength) | 24.0 cycles · **15.83 /100 s** over full span (19.7 /100 s over moving time) · **15.94 /100 m** (≈6.3 m wavelength) |
| (3) Time | **249.36 s** to completion (series span; BT goal window 275.59 s incl. overhead); 299.14 m travelled (x 4150.0 → 4449.14) | **121.60 s** to stall onset; 151.58 s recorded incl. the 30.04 s stall bound; 150.585 m travelled |
| (4) Stall / zero-velocity events | **0** (no sustained \|v\| ≤ 0.05 m/s episode ≥ 2 s; runner stall = null) | **1** — the terminal stall, t = 121.60 → 151.64 s, 30.04 s, ending frozen at (4300.584, 1.31, 20.45°) |
| (5) Collision warnings @2 | **36** (of 1,290 in the full sweep log) | **52** (of 1,283 in the full sweep log) |
| (6) Initial cost at start pose | **NOT RECOVERABLE FROM BUNDLE** | **NOT RECOVERABLE FROM BUNDLE** |

## Extraction method, per metric

All series metrics come from the @2 entry of `phase0.0d_weave.speeds[]` (the entry with `commanded_speed_mps == 2.0`) in each bundle's `mineloop-s2-results-dec27.json`. Its `series` is a list of `[t_s, x_m, y_m, yaw_deg, v_mps]` samples (v17 @2: 2,098 samples over 249.36 s; v19 @2: 1,305 samples over 151.58 s; ≈8.4 Hz).

1. **Lateral deviation** — mean and max of |y| over all series samples. Max cross-checks exactly against the runner's own recorded `max_abs_y_m` (1.091 / 1.310) in both runs.
2. **Yaw amplitude / frequency** — amplitude = max |yaw| over the series (cross-checks exactly against the runner's `max_abs_yaw_deg`: 17.214 / 20.458). Frequency by **zero-crossings**: sign changes of the yaw series, zeros ignored (last non-zero sign carried); full cycles = crossings / 2, normalised per 100 s of series span and per 100 m of x-travel. A local-extrema count (|extremum| ≥ 2°) was computed as a cross-check and **rejected as the primary method**: at ≈8.4 Hz sampling it is jitter-dominated (212 extrema in v17 vs 81 zero-crossings) and overstates the cycle count. The zero-crossing figures are the graded ones. Note for v19: yaw is frozen during the 30.04 s terminal stall, so its per-100 s rate is quoted both over the full span and over moving time (t < 121.60 s).
3. **Completion / time-to-stall** — series time span (last − first t). For v19, stall onset = span − the runner's recorded `stall.duration_s` (30.04 s), independently confirmed by the zero-velocity scan (metric 4), which finds the episode starting at exactly t = 121.60 s. BT goal windows from `bt_navigator.log` ("Begin navigating" → "Goal succeeded/canceled") are quoted alongside for v17 (275.59 s; the ≈26 s difference is goal setup/teardown overhead outside the recorded series).
4. **Stall / zero-velocity events** — scan of the series v channel: an event is a run of consecutive samples with |v| ≤ 0.05 m/s (the runner's own stall threshold, per its phase_log wording) sustained ≥ 2.0 s. v19's single event reproduces the runner's stall record to the sample (30.04 s, same final pose). v17 @2 has none, consistent with its COMPLETED outcome and null stall field.
5. **Collision warnings** — count of `RegulatedPurePursuitController detected collision ahead!` lines in `controller_server.log` whose epoch timestamp falls inside the @2 goal window from `bt_navigator.log` (v17: 1798519999.249 → 1798520274.839, goal succeeded; v19: 1798522866.959 → 1798523026.930, goal canceled). The first "Begin navigating" goal in each log is the @2 rung (sweep order 2, 3, 4, 5, 6; exactly five navigation goals per log). **Validation:** the five per-rung window counts partition each log's total exactly — v17: 36 + 395 + 193 + 348 + 318 = **1,290** (the known sweep total); v19: 52 + 76 + 370 + 460 + 325 = **1,283** — with zero warnings falling outside any goal window. The @2 counts (36 / 52) are therefore attributable, not estimated.
6. **Initial cost at start pose — NOT RECOVERABLE FROM BUNDLE (both runs).** Neither bundle contains a costmap grid: no map/grid file ships in either bundle, and each results JSON's Phase 0b field audit records the absence explicitly — `snapshot: null`, `snapshot_absent_reason: "io.snapshot() returned None: no costmap grid crossed to the runner…"`, `wall_cell_cost: null`, `centreline_cost: null`. The only cost evidence in the bundles is receipt-based (strip census, obstacle cell cost 254 by receipt), which cannot yield the cost at the start pose. Per GROK-ADVICE-APPLIED item 11, this number is instrumented in future runs instead.

## Reading of the cell (for the 2×2 record)

Same corridor, same radius, same rung — the law change alone did not stabilise @2: v19's run is worse on every graded metric (mean |y| 0.550 vs 0.374 m, max |yaw| 20.458° vs 17.214°, stall vs completion, 52 vs 36 warnings) while the weave *frequency* is essentially unchanged (≈16 cycles/100 m in both) — consistent with the standing diagnosis that the cost-regulation branch never engaged at truck scale (activation distance 0.6 m < inscribed radius 3.75 m), leaving threshold scatter, not a law effect, as the difference between the two runs. The "after" cells (15 m, and 15 m + corrected radius) remain the new runs per item 10.

## Verification grade

**Grade (a)** for metrics 1–5: extracted end-to-end from the artifacts in hand, with three independent cross-checks landing exactly — recomputed max |y| and max |yaw| equal the runner's recorded values in both runs; the v19 zero-velocity scan reproduces the runner's stall record (30.04 s, same final pose); the per-rung warning windows partition both controller-log totals exactly (1,290 / 1,283). Metric 6 is a graded negative finding: NOT RECOVERABLE FROM BUNDLE, evidence cited above.
