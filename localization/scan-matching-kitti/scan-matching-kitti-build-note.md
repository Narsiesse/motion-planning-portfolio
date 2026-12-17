Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — scan-matching on real KITTI scans notebook

Built Nov 25, 2026. Deliverables in this folder (new files
only; the existing `scan-matching/` folder was read for
style and method, never modified):

- `scan-matching-kitti.ipynb` — 20 cells: 11 markdown,
  9 code. Implements **both ICP and NDT** on real data
  (NDT in the bounded 2D form — see Design decisions).
- This build note.
- No explainer — written later, by design, as with the
  other credit builds.

Programme position: same row as the first scan-matching
rep — localization. That rep's declared limit was its
**synthetic data** (a generated 555-point 2D scene,
planted +12.0° / [0.6, −0.4] m transform, exact ground
truth). This rep removes that limit: the matchers run on
real Velodyne scans and are graded against the KITTI
benchmark's ground-truth poses.

## What it is

A CPU-only, Run-all Colab notebook that downloads a
bounded slice of the KITTI odometry benchmark, thins the
scans, and runs two from-scratch matchers over **60
consecutive frame pairs** (sequence 00, frames
1220–1280), four arms in all:

1. **ICP, identity initialisation** — the first rep's
   matcher generalised to 3D: `scipy.spatial.cKDTree`
   nearest neighbours, closed-form Kabsch/SVD step, full
   rigid transform (rotation + translation), iterated
   (cap 50, tolerance 1e-5 on mean pair distance).
2. **ICP, previous-motion initialisation** — same
   matcher, started from the previous pair's estimate.
3. **NDT, identity initialisation** — the first rep's
   NDT carried over in 2D on the ground-plane projection:
   1.5 m cells, per-cell Gaussian (mean + covariance,
   same eigenvalue clamp), Nelder-Mead search over
   **yaw + horizontal translation only**.
4. **NDT, previous-motion initialisation** — same, from
   the previous pair's NDT estimate.

Every estimate is graded against the relative motion
computed from the ground-truth poses: rotation error
(degrees), yaw error, translation error (metres) —
reported as median / p90 / max per arm, plus a failure
count. The final cell grades four predictions written
before the run, writes
`scan_matching_kitti_summary.json`, and zips the outputs
(`scan_matching_kitti_outputs.zip`: summary, per-pair
CSV of all 240 arm-results, two plots).

## Data — provenance, licence, and the fetch

- **Source:** KITTI Vision Benchmark Suite (KITTI /
  Toyota Technological Institute at Chicago), odometry
  benchmark, sequence 00 — from the benchmark's official
  Amazon S3 mirror (`avg-kitti`), the same files the
  KITTI website distributes. No account, no login.
  KITTI data is published for research use; the notebook
  carries the citation (Geiger et al., CVPR 2012).
- **Sizes:** poses archive 1.3 MB and calibration
  archive 0.6 MB, downloaded whole. The Velodyne scans
  for all sequences ship as a single **84.8 GB** zip.
  The notebook does **not** download it: it fetches the
  zip's central directory (~5 MB) and then the 61 needed
  scan files (~2 MB each, ~122 MB total) via HTTP range
  requests against the official archive. The desk run
  exercised this path from an empty directory — it is
  the path a Colab Run-all takes.
- **The window:** frames 1220–1280, chosen from the pose
  file, not by eye. The sequence's opening pairs turn at
  most 0.13° per pair — nearly straight driving, which
  would barely exercise rotation. This window: median
  step 0.52 m, median |yaw| 2.56° per pair, max 3.47°,
  137° of total turning. A first desk run over the
  opening 60 pairs was made and set aside for exactly
  this reason; its numbers are not used anywhere.
- **Frame conversion (the subtle part):** the published
  poses live in the **left camera's** frame. The
  notebook converts them to the Velodyne frame with the
  calibration `Tr` (P_velo = Tr⁻¹ · P_cam · Tr) before
  computing relative motions, and states the convention
  in §4. Grading without that conversion would bill a
  fixed calibration offset to the matchers.
- **Reductions, stated in the notebook:** range filter
  3–50 m horizontal; voxel downsample 0.4 m (centroids)
  → 10,921–13,810 points per scan (mean 12,318) from
  ~125,000 raw. No deskewing — the Velodyne sweeps while
  the car moves, and that distortion is left in and
  named as a limitation.
- **No real site names** appear anywhere in the
  deliverables — sequence numbers and frame numbers
  only.

## Design decisions

- **ICP in full 3D, with one forced adaptation.** The
  Kabsch step generalises directly, so ICP estimates the
  full rigid transform. The adaptation real data forced:
  a **2.0 m correspondence gate** — pairs farther apart
  than that are discarded before the Kabsch step. The
  synthetic scene had full overlap and needed no gate;
  on real scans, an ungated "closest point" is routinely
  a different object or a surface the other scan never
  saw, and it drags the fit.
- **NDT carried over in 2D; 3D NDT named, not faked.**
  The spec allowed NDT only if it adapted cleanly. The
  2D machinery transfers almost unchanged (the projection
  is the adaptation), and the motion's dominant part is
  yaw + horizontal translation. A full 3D NDT is a
  different estimator and its own rep; bolting on a rough
  one would have faked parity with the synthetic build,
  where both matchers covered the same transform. The
  consequence is handled in grading, not hidden: **NDT
  is graded on yaw error and horizontal translation
  error** — what it estimates. Its full-3D rotation-angle
  error is printed too, bracketed by an explanation.
- **Divergence criterion stated in advance:** an ICP
  pair is diverged if its final mean correspondence
  distance exceeds **0.60 m** (converged fitness on this
  data runs ~0.26 m). NDT has no equivalent fitness, so
  its failures are also counted against ground truth
  (rotation > 1° or translation > 0.5 m) under a label
  that says exactly that.
- **Predictions before the run** (house method), graded
  by code in §9 against the run's own numbers — the same
  four predictions graded in the Verification section
  below.

## Findings from the desk run (fixed/checked before delivery)

1. **Nobody diverged — and that is a property of the
   data rate, not of the matchers.** Zero of 60 ICP
   pairs crossed the 0.60 m fitness criterion; worst
   fitness 0.315 m. Between consecutive 10 Hz frames the
   true rotation is ≤ 3.47°, deep inside ICP's basin.
   The synthetic rep's +90° local-minimum failure is not
   contradicted by this; it is simply not reachable from
   a 3.5° cold start. The notebook says so in §9.
2. **NDT beat ICP on the quantities both estimate.**
   Median yaw error: NDT 0.017° vs ICP 0.052°. Median
   horizontal translation error: NDT 0.029 m vs ICP
   0.065 m. The blob representation smooths over exactly
   the per-point noise that point-to-point ICP chases.
   Prediction 3 only claimed "within 2× of ICP"; the
   direction of the surprise is recorded, not edited
   into a cleverer prediction after the fact.
3. **NDT's one GT-referenced "failure" is the grading
   lesson, kept visible.** Pair 1260→1261 scores a
   full-angle rotation error of 1.152° (over the 1°
   blanket threshold) while its yaw error is 0.074° and
   its translation error 0.015 m — among the best pairs
   in the run. The ground-truth motion there carries
   −1.13° of roll, which a yaw-only estimator cannot
   represent by construction. The count stands in the
   summary (1 per NDT arm), explained — not zeroed.
4. **Previous-motion initialisation was a null result.**
   ICP medians moved by ≤ 0.002° / ≤ 0.003 m; the two
   NDT arms agree to within 0.035 m on every pair. At
   10 Hz with smooth motion, identity is already a good
   guess. The arms stay in the notebook because the null
   is the finding — the guess matters when the motion is
   larger, and this data says by how little it matters
   here.
5. **Fitness is a weaker witness on real data.** ICP's
   final mean distance does rank the worst pair worst
   (pair 1241→1242: fitness 0.315 m, translation error
   0.192 m — the run's max on both), but the overall
   correlation with true translation error is only 0.37,
   against the synthetic scene where the failed run's
   0.39 m vs the 0.023 m floor was unmistakable. Real
   fitness conflates alignment error with scene texture
   and overlap; §8 teaches reading it that way.

## Verification performed

- **Notebook structure:** JSON parses; 20 cells; cell
  ids unique; no stored outputs; execution counts null.
- **Compile:** all 9 code cells extracted and
  `py_compile`d clean.
- **Desk run of the notebook's own cells, end-to-end,
  in order, from an empty data directory** on this
  machine (numpy 1.26.4 / scipy 1.11.4 / matplotlib
  3.6.3), with **no adaptations** — including the §2
  range-request fetch from the official mirror (61
  scans in 178 s) and both small archive downloads.
  Results (desk numbers; the algorithm is deterministic,
  so a Colab Run-all reproduces them up to library-version
  drift in Nelder-Mead iteration counts):
  - Thinning: 10,921–13,810 points/scan, mean 12,318.
  - Ground truth over the window: step median 0.52 m,
    |yaw| median 2.56°, max 3.47°, total 137°.
  - **ICP, identity:** rotation error median **0.097°**,
    p90 0.144°, max 0.185°; translation error median
    **0.066 m**, p90 0.109 m, max 0.192 m; diverged **0**.
  - **ICP, previous-motion:** rotation median 0.095°,
    max 0.185°; translation median 0.065 m, max 0.191 m;
    diverged **0**.
  - **NDT, identity (graded on what it estimates):**
    yaw error median **0.017°**, p90 0.048°, max 0.076°;
    horizontal translation median **0.029 m**, p90
    0.050 m, max 0.071 m. (Full-angle rotation error,
    for the record: median 0.258°, max 1.152° — see
    Finding 3.)
  - **NDT, previous-motion:** yaw median 0.016°;
    horizontal translation median 0.029 m, max 0.068 m.
  - Predictions: **P1 HELD** (0.097° < 0.5°, 0.066 m <
    0.25 m), **P2 HELD** (medians within 25% — in fact
    within ~3%), **P3 HELD** (NDT inside 2× of ICP — in
    fact ~3× better), **P4 HELD** (zero diverged).
  - Against the synthetic rep (ICP 0.038° / 0.004 m):
    real data costs ~2.5× on rotation and ~16× on
    translation at the median. That gap is the measured
    price of partial overlap, approximate
    correspondences, moving objects, and an estimated
    (not planted) ground truth.
  - Outputs zip produced and listed: summary JSON,
    per-pair CSV (240 rows), error-distribution plot,
    bird's-eye scan plot (203,069 bytes at the desk).
    Both plots were read back visually: the per-pair
    plot shows NDT's arms consistently under ICP's with
    the 1241 spike visible; the bird's-eye frame shows
    legible street structure.

## Gaps / open seams

- The notebook has **not** run in Colab itself. The desk
  run used the notebook's own cells unmodified and took
  the same download path a Colab Run-all takes, so the
  remaining seam is narrow — Colab's library versions
  and the `/content` path — but it is a seam, and the
  grade reflects it.
- Colab's numpy/scipy versions at run time are unpinned
  (deliberately — the notebook prints them at the gate).
  Nelder-Mead iteration counts could differ slightly
  under a different scipy; the error distributions are
  not expected to move materially.
- One window of one sequence, chosen because it turns:
  60 pairs is a bounded sample, not a benchmark sweep,
  and the notebook says so.
- Named as future work in the notebook, **not** done:
  point-to-plane ICP, scan deskewing, full 3D NDT,
  chained-trajectory drift over the full sequence,
  more sequences.

## Grade

**(b) — pieces checked, seam untested.** Every cell
compiles, and the full notebook executed end-to-end at
the desk on its own code — data fetch included — with
the results above in hand. It becomes (a) when it has
run end-to-end in Colab and its zip comes home.
