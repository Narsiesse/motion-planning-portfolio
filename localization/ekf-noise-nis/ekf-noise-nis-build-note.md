Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — EKF noise estimation + NIS extension notebook

Built Nov 25, 2026. Deliverables, all NEW files in this
folder (`map-builds/ekf-noise-nis/`); the original `ekf/`
folder was read for reference and not modified:

- `ekf-noise-nis.ipynb` — 16 cells: 9 markdown, 7 code.
- `ekf-noise-nis-build-note.md` — this file.
- No explainer / explain-back file — that comes later, by
  design.

## What it is

The extension the credit-use review ranked first (Nov 24,
2026): it kills the original EKF build's named limitation —
"the filter is handed the *true* noise sigmas for `R`…
in a real deployment those values would have to be
estimated." Same world, same sensors, same filter math as
`map-builds/ekf/`; two filters run over the same seeded
readings:

1. **Reference filter** — the original configuration,
   handed the true sigmas (`sigma_a = 1.0`). Its job is to
   reproduce the original build's headline number and act
   as the yardstick.
2. **Estimating filter** — handed none of the truth. It
   estimates the measurement-noise covariance `R` online
   by **innovation-based covariance matching**
   (Mehra-style, diagonal only), and its process noise is a
   fixed, stated guess.

Both filters are also scored by **NIS** (normalized
innovation squared) at every update — the consistency
check the original build did not run — against the
chi-square 95% bound for 2 dof (5.991).

## Design

- **World, identical on purpose:** constant-velocity
  model, state `[x, y, vx, vy]`; synthetic 25 s truth
  (6 m/s straight east 7.5 s → quarter-circle turn,
  radius 15 m → straight north; 251 steps at dt = 0.1 s);
  lidar x/y every step (σ 0.40 m per axis), radar
  range/bearing every 3rd step (σ 0.60 m / 0.015 rad),
  sensor at the origin; `numpy.random.default_rng(7)`,
  same draw order as the original build. The scenario code
  cell is the original's, verbatim in everything that
  touches the numbers.
- **Filter class:** the original's, with one plumbing
  change that alters no math — each update also returns
  `S`, the innovation covariance it used, which NIS and
  covariance matching both need.
- **Estimating filter's starting guesses** (deliberately
  wrong, in both directions, stated in the notebook):
  lidar σ 0.15 m (truth 0.40 — over-trusting); radar range
  σ 1.50 m (truth 0.60 — under-trusting); radar bearing
  σ 0.050 rad (truth 0.015 — under-trusting).
- **What is estimated vs guessed, named:** `R` is
  estimated online, per channel, diagonal only —
  `R̂ = mean(y²) − mean(diag(H P Hᵀ))` over a sliding
  window of the last 40 updates per sensor, with a
  10-update warm-up (the velocity-unknown initialization
  transient is not sensor noise), a 15-sample minimum
  before first adaptation, and sigma clamps (lidar
  [0.05, 2.0] m; range [0.05, 5.0] m; bearing
  [0.001, 0.20] rad). `Q` is **not** estimated: the
  estimating filter's `sigma_a = 0.5 m/s²` is a fixed
  guess (the reference uses 1.0), stated as a guess in
  the notebook.
- **Predictions before the run** (house method — a
  markdown cell ahead of the results, graded in the
  notebook's closing section): (1) reference reproduces
  0.3474 m exactly; (2) estimating RMSE lands between the
  reference and raw lidar, closer to the reference;
  (3) final estimated sigmas within ±25% of truth;
  (4) reference NIS short of 95% in-bounds (turn
  mismatch), estimating filter closer to 95%.

## Data — provenance and licence

No external dataset, no download. Data is generated
in-notebook from the same formulas and seed as the
original build, for the same stated reason: the rep's
scores — RMSE, NIS, and now the noise estimates
themselves — need a truth that is exact, including the
true sigmas the estimates are graded against. No licence
applies.

## Verification performed

- **Notebook structure:** JSON parses; 16 cells; cell ids
  unique; no stored outputs; execution counts null. The
  opening markdown cell's first line is the standing
  assistance line, byte-identical to this note's first
  line.
- **Compile:** all 7 code cells extracted and
  `py_compile`d clean.
- **Desk run** (scratch in `/tmp`, not kept as a
  deliverable): the notebook's own code cells executed
  end-to-end, verbatim and in order, in one process, using
  the notebook's own local output-folder fallback
  (Python 3.12.3, NumPy 1.26.4, Matplotlib 3.6.3 — the
  same versions as the original build's desk check). The
  final notebook was re-run after its closing section was
  written; metrics were identical across both runs.
  Results:
  - Environment gate passed; both filters ran all 251
    steps, 84 radar updates each; tracks finite.
  - **Reproduction check PASSED:** reference EKF RMSE
    0.3474049950543125 m vs the original build's
    0.3474049950543123 m — abs diff 1.7e-16 m (last-bit
    float noise). Raw lidar 0.535304376156825 m and raw
    radar converted 1.0464784788701893 m also match the
    original build. Same world, confirmed by the numbers.
  - **Headline finding — the estimating filter loses,
    and the loss is the result.** Estimating EKF position
    RMSE **2.046 m**, vs reference 0.347 m and raw lidar
    0.535 m: it loses to *no filter at all* over the full
    run. Mechanism, measured not guessed: on the
    straights the estimator works (first-straight mean
    error 0.188 m, better than the reference there; lidar
    sigma estimates ≈0.39 m by step 40 against the 0.40 m
    truth). In the turn, the constant-velocity model's
    innovations grow from *model error*, covariance
    matching reads the growth as sensor noise, the lidar
    sigma estimate climbs through 1.2 m and pins at the
    2.0 m clamp, and the filter coasts on its wrong model
    — error peaks at **5.54 m** just after the turn and
    averages ≈1.5 m afterwards while the 40-update window
    forgets. A distrust → drift → bigger innovations →
    more distrust feedback loop, with the window as its
    memory. This is the property the notebook names in
    advance ("covariance matching cannot tell sensor noise
    from model error"), demonstrated at full strength.
    Reported as found; **not tuned away.**
  - **NIS:** reference — lidar 0.924, radar 0.929,
    combined 0.925 in-bounds (mean 2.22): short of the
    nominal 0.95, as predicted, the turn's mismatch
    priced in. Estimating — lidar 0.733, radar 0.833,
    combined 0.758 (mean 4.56): *less* consistent than
    the reference, the opposite of prediction 4 — once
    the filter has drifted metres off, its innovations
    dwarf even the inflated `S`.
  - **Estimated sigmas, final vs truth:** lidar x
    0.499 m (+25%), lidar y 0.308 m (−23%), radar range
    0.537 m (−10%), radar bearing 0.0382 rad (+155%).
    Prediction 3 held for range, marginally for lidar,
    missed for bearing — and the end values flatter the
    path, which passed through the clamps mid-run.
  - **Predictions graded:** (1) held exactly; (2) missed
    — mechanism held on the straights, broke in the
    turn; (3) partial; (4) half held (reference), half
    missed (estimating). All four grades are recorded in
    the notebook's closing section.
  - Outputs written and zipped by the notebook itself
    (`ekf_noise_nis_outputs.zip`: metrics.json,
    tracks.npz, nis_and_error.png, summary.json). The
    two-panel plot was read back visually: error-over-time
    shows the estimating filter's turn excursion and slow
    recovery; the NIS panel shows its radar NIS spiking
    to ≈24 inside the turn against the 5.991 bound.

## Gaps / open seams

- The notebook has **not yet run in Colab**. The desk run
  executed every cell verbatim in a plain Python process
  with the local output-folder fallback; the first Colab
  Run-all is the remaining seam, and with the seed fixed
  it should reproduce the desk numbers digit-for-digit.
- One scenario, one seed, diagonal `R` only, `Q` a fixed
  guess, and an estimator with **no protection against
  model mismatch** in a scenario that deliberately
  contains it — all named in the notebook.
- Next steps, named in the notebook and **not** done
  here: gate the adaptation (freeze `R` during sustained
  NIS excursions — treat them as model trouble, not
  noise); cap the per-step change in `R`; or move to a
  constant-turn-rate model so the innovations stop lying
  to the estimator. Each is a separate rep if directed,
  never a silent patch to this one.

## Grade

**(b) — pieces checked, seam untested.** Every cell
compiles, and the full cell sequence ran end-to-end at
the desk on the notebook's own code — twice, with
identical metrics — producing both tracks, all four
RMSEs, the NIS tables, the estimated-sigma history, the
plot, the summary JSON, and the zip. It becomes (a) when
it has run end-to-end in Colab, as delivered, and its zip
comes home with the same seed-7 numbers.
