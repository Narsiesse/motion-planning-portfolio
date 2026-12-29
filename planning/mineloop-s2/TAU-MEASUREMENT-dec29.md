# τ measurement — the MineLoop S2 loop delay, from the v19 and v17 bundles

Desk measurement, Dec 29, 2026. Desk programme item 1 of
YAW-SOLVES-RESEARCH-dec29.md §4: measure the control-loop delay τ by
cross-correlating commanded vs achieved yaw rate over the recorded
series, and extract the actual control-period distribution. The answer
gates S1's sizing, S3's credibility, and the whole delay frame of §2
of that document.

**Verification grade: (a)** — ran here, output in hand (scripts
`/tmp/tau_analysis.py`, `/tmp/tau_robust.py`; numbers below are their
printed output). One qualification, stated up front: the *commanded*
series is reconstructed, not recorded (see §1), so τ is a
reconstruction-grade estimate of the total loop lag, not a direct
instrument reading. The robustness checks in §4 bound how much that
matters.

## 1. Data inventory — what the bundles do and do not contain

Both bundles are the runner's results JSON
(`mineloop-s2-results-dec27.json`) plus Nav2/Gazebo logs. For the
phase-0d weave runs, each speed entry carries exactly one time series:

- **`series`** — ground-truth odom sampled by the runner whenever
  ≥0.09 s of sim time elapsed since the previous sample. Schema, from
  the runner source (`mineloop-s2-patch-v19-dec29/run_mineloop_s2.py`,
  the append at ~line 2557): `[t_rel_s, x_m, y_m, yaw_deg, v_meas_mps]`.
  Sample counts — v19: @2 1305, @3 1012, @4 1607, @5 363, @6 257.
  v17 run 2: @2 2098, @3 430, @4 1099, @5 299, @6 260.
- **`phase0.0c_plan_gate.caution_plan.path`** — the recorded plan over
  exactly the weave course (x 4150→4450): 153 points (v19, |y| ≤
  0.370 m) / 152 points (v17, y = 0.000 throughout — a perfectly
  straight plan). This is the path geometry the controller was
  following, and it is what makes command reconstruction possible.

What is **not** in either bundle:

- **No cmd_vel / commanded-ω series for the weave runs.** The runner
  records a command series only for the zone runs (2a/2b), which are
  absent here. No `/joint_states`, no `/plan` per-cycle, no TF timing.
- **No controller cycle timestamps.** The controller_server logs carry
  no per-cycle period data (§3).

So the prescribed fallback was used: the commanded yaw rate is
**reconstructed exactly as RPP computes it** — carrot at lookahead
distance Ld = clamp(1.5·v, 5.4, 18.0) m along the recorded plan,
curvature κ = 2·(lateral offset of carrot in the robot frame)/|d|²,
ω_cmd = v_meas·κ — evaluated on the recorded poses. Achieved yaw rate
is d(yaw)/dt from the same series.

## 2. Method

Per speed entry: take the longest contiguous moving block (v > 0.3
m/s, first 3 s dropped); resample ω_cmd and ω_ach onto a uniform
20 Hz grid by interpolation; normalised cross-correlation over lags
−1…+4 s; report the lag of peak correlation and r at the peak. Two
independent corroborations: (i) the median delay between sign changes
(zero crossings) of ω_cmd and ω_ach; (ii) FFT cross-spectrum phase at
the dominant weave frequency. The @5/@6 entries are spawn-pin
segments with essentially no motion and yield no analysable block —
excluded, as expected.

## 3. Control-period distribution

The bundle cannot give the controller's internal cycle times (not
recorded). What it does give:

- **Recorded odom sampling interval (sim time), all weave series,
  both bundles:** median **0.120 s**, p5 0.100 s, p95 0.160 s, max
  0.22–0.26 s. The runner's gate was ≥0.09 s, so the effective
  observation cadence is ≈8.3 Hz with jitter to ~0.16 s — slightly
  slower than the controller's nominal 10 Hz.
- **Controller log timing evidence:** v19's controller_server.log
  contains **zero** "missed its desired rate" warnings. v17's
  contains **10**, every one reading "Current loop rate is inf Hz" —
  the known activation-transient artifact, clustered at phase
  boundaries, not sustained deadline misses. There is no evidence in
  either log of the VM chronically missing its 100 ms cycles.
- Nominal sampling contribution to τ at 10 Hz is ~0.05 s (half-period
  average). Even taking the full recorded 0.12 s cadence, sampling is
  a minor slice of the τ measured below — **the bulk of the lag is
  not sampling**. It lives downstream (Gazebo steering slew + vehicle
  yaw dynamics) and/or upstream (pose/TF age). This bundle cannot
  split those; the /joint_states recording owed in the next pack is
  the instrument that can.

## 4. Results

| run | outcome | τ (xcorr peak) | r | zero-crossing median | weave freq |
|---|---|---|---|---|---|
| **v19 @2** | STALLED | **+0.65 s** | 0.46 | 0.65 s (block 3.1–119.3 s, v̄ 1.2 m/s) | 0.077 Hz (T≈13 s) |
| **v17 @2** | COMPLETED | **+0.70 s** | 0.43 | 0.55 s (block 122.9–249.4 s, v̄ 1.17 m/s) | 0.055 Hz |
| v19 @3 | STALLED | +0.65 s | 0.26 | 0.48 s | 0.060 Hz |
| v19 @4 | COMPLETED | +0.75 s | 0.48 | 0.85 s | 0.272 Hz |
| v17 @3 | STALLED | +0.80 s | 0.56 | 0.85 s | 0.273 Hz |
| v17 @4 | STALLED | +0.70 s | 0.48 | 0.60 s | 0.114 Hz |

The two @2 correlation curves are near-identical in shape: r ≈ −0.37
at negative lags, ≈ +0.05 at lag 0, a broad peak at +0.6…+0.8 s, decay
to ~0 at +2.2 s, and a second hump at +3.4–4.0 s (the next weave
cycle). FFT phase agrees where the weave frequency is high enough to
avoid phase wrap (v19 @4: +0.80 s; v17 @3: +0.78 s); at the @2
frequencies the phase wraps and those FFT numbers are not used.

Robustness (both @2 runs):

- **Split-half:** v19 halves give 0.65 / 0.70 s; v17 halves 0.60 /
  0.75 s. The estimate is stable within each run.
- **Sensitivity to the speed used in reconstruction:** using the
  commanded rung speed (2.0) instead of v_meas moves the peak to
  0.75 / 0.80 s — same band.
- **Sensitivity to plan choice:** replacing v19's recorded plan with
  the straight y = 0 line changes nothing (0.65 s).
- **Null test:** v19's reconstructed command cross-correlated against
  v17's achieved yaw rate (different runs) shows no peak — max
  r = 0.10 at an unrelated lag, r = −0.11 at +0.7 s. The +0.65–0.70 s
  peak is in the data, not in the method.

Corroboration of the frame itself: §2 of the research predicts the
loop crosses unity gain at f = 2.197/(2πT) ≈ 0.078 Hz for T = 4.5 s.
v19 @2's measured weave spectral peak is **0.077 Hz**.

## 5. Verdict

**τ ≈ 0.7 s (cross-correlation +0.65 s in v19 @2 and +0.70 s in
v17 @2, r ≈ 0.45; cross-rung range 0.65–0.80 s; zero-crossing
medians 0.55–0.65 s at @2). τ is NOT ≪ 0.5 s — the delay frame is
confirmed.** At @2's lookahead time T ≈ 4.5 s, the 45°-margin bound
is τ ≈ 0.74 s: the loop is running essentially **at** that bound,
with no excess margin — exactly the low-margin band the research
predicted from the cycle's bounded-but-growing shape, and far inside
the zero-margin edge (0.52·T ≈ 2.3 s), which is why the cycle grows
slowly instead of diverging. Consequences, in the research's terms:

- **S1 (lookahead lengthening) is sized correctly and stays the
  lead lever:** T → ~9–11 s raises the 45°-margin τ tolerance to
  ~1.5–1.8 s, roughly 2× the measured τ.
- **S3 (10 → 20 Hz) is demoted by this measurement:** sampling is
  ≤~0.1 s of the 0.7 s; halving it buys almost no margin. The VM
  also shows no deadline-miss evidence to fix.
- **S2/S4 do not take the lead** — the delay account survives its
  measurement test, so the coupling hypothesis stays second. (S2's
  own desk regression is still owed and unaffected.)
- The remaining open question is the **split** of the 0.7 s
  (actuator/vehicle vs pose latency). That needs the next pack's
  /joint_states + cmd_vel recording; nothing in these bundles can
  answer it, and this report does not pretend otherwise.
