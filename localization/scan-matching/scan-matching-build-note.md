# Build note — scan-matching ICP / NDT notebook

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 21, 2026. Deliverables in this folder (new files
only; nothing existing was modified):

- `scan-matching-icp.ipynb` — 16 cells: 7 markdown, 9 code.
  Despite the file name, it implements **both ICP and NDT**
  (see Design decisions — NDT stayed bounded, so it is in).
- `scan-matching-explainer.md` — plain-words study material
  with explain-back questions (questions only, no answers).
- This build note.

Programme position: row 4 of the programme map —
localization. The prior localization evidence is a yard
estimator on taped geometry (worst error 4.21 m → 1.42 m
across v1–v5) and real-data wheel/IMU/GPS fusion. Scan
matching was the missing formal piece; this rep supplies
it at generated-scene scale.

## What it is

A CPU-only, Run-all Colab notebook that builds one
generated 2D scene, samples two scans from it with a
**known** ground-truth transform between them, and asks
two matchers to recover that transform cold (identity
start, no initial guess):

1. **ICP**, from scratch: `scipy.spatial.cKDTree` nearest
   neighbours + a closed-form Kabsch/SVD best-fit step,
   iterated to convergence (cap 100, tolerance 1e-6 on
   mean pair distance).
2. **NDT**, from scratch: the reference scan gridded into
   0.8 m cells, each occupied cell summarised by a mean +
   covariance Gaussian (with the standard eigenvalue clamp,
   thinnest spread ≥ 1% of longest), and the transform
   found by maximising the total `exp(-q/2)` score of the
   moving scan's points under those Gaussians, via
   `scipy.optimize.minimize` (Nelder-Mead).

It reports, for each matcher: recovered rotation and
translation vs ground truth (errors in degrees and
metres), ICP's mean-pair-distance-vs-iteration history
(plotted), and a failure case. The final cell writes
`scan_matching_summary.json` mirroring the printed numbers
and zips all outputs (`scan_matching_outputs.zip`: summary,
scans npz, four plots).

Style follows the `transfer-learning/` rep beside it in
spirit: loud early environment gate (here an import/version
gate — CPU is fine, so the gate checks the libraries exist
rather than demanding a GPU), numbered sections,
plain-language markdown before each code cell, summary
JSON + zip pack at the end.

## Data — provenance, licence, and why generated

- **No download.** The scene is generated in the notebook:
  a room-like outline of 8 line segments (four walls with a
  doorway gap, two interior blocks) plus one circular
  pillar, sampled every ~0.07 m → **555 points**. Seeded
  (`np.random.default_rng(7)`), so every Run all reproduces
  the same scene, and the same numbers on the same library
  versions (NDT iteration counts can drift across SciPy
  versions).
- **Ground truth (planted, exact):** Scan B = Scan A
  rotated **+12.0°** and translated **(+0.60, −0.40) m**,
  plus Gaussian noise, sigma **0.02 m**. Matchers recover
  the B→A transform; the notebook inverts it before scoring
  so the comparison is like-with-like, and states the
  convention in §3.
- **Why generated over a public LiDAR sample:** the task
  allowed either; a generated scene is the only route to an
  *exact* ground-truth transform (a dataset sample's poses
  are themselves estimates), it cannot break when a link
  moves, and it keeps the rep CPU-fast. The cost is stated
  in the notebook wherever a number appears: clean
  geometry, Gaussian noise, full overlap in the nominal
  case — a simplified world, real methods. No licence
  question arises; the data is the notebook's own.
- **No real site names** appear anywhere — the scene is an
  abstract room, not a model of any real place.

## Design decisions

- **ICP + NDT both implemented.** NDT did not balloon: the
  2D grid + Nelder-Mead form is ~70 lines. Covering NDT
  only conceptually was the fallback and was not needed.
- **Failure case = ICP at +90° rotation** (see Findings —
  the originally planned 50° case did not fail).
- **Fair comparison:** both matchers start from identity on
  the same scans and are scored by the same function.
- **Noise floor as the reading frame:** with sigma 0.02 m,
  ICP's mean pair distance cannot reach zero; §6 teaches
  reading the convergence floor (~0.023 m) as the signature
  of a correct alignment.

## Findings from the desk smoke test (fixed before delivery)

Execution at the desk caught two real defects and one
wrong assumption; all three are recorded in the notebook
text where a learner will meet them:

1. **NDT v1 stalled** (rotation error 11.19°): the cost was
   a raw quadratic form with a flat out-of-cell penalty,
   and Nelder-Mead started from zero with its default
   simplex (~0.00025 steps) — it crawled and stopped far
   from the answer. Fix: exponential NDT score
   (`exp(-q/2)` summed, out-of-cell points score 0),
   eigenvalue-clamped covariances, cell size 0.8 m, and an
   explicit wide initial simplex (0.15 rad / 0.25 m).
   Re-run: rotation error 0.062°, translation error
   0.004 m.
2. **The 50° failure case did not fail.** ICP recovered a
   +50° rotation with ~0.01–0.02° error (also +70° in an
   exploratory desk run) — the doorway gap and interior
   blocks give the scene enough distinctive structure.
   The case was moved to **+90°**, where ICP genuinely
   fails (below). A failure case that succeeds teaches the
   wrong lesson, so the notebook says why 90 was chosen.
3. **Point-count text — historical correction, quoted
   only:** an earlier draft of §3 said "~900" points. That
   figure was wrong and survives here only as a quoted
   historical correction — it is not a current result. The
   scene actually samples **555** points, and §3 was
   corrected to the measured number.

## Verification performed

- **Notebook structure:** JSON parses; 16 cells; cell ids
  unique; no stored outputs; execution counts null.
- **Compile:** all 9 code cells extracted and `py_compile`d
  clean.
- **Desk smoke test:** the notebook's own code cells were
  executed end-to-end in order, in a clean directory, on
  this machine (numpy 1.26.4 / scipy 1.11.4 /
  matplotlib 3.6.3), with **no adaptations** — the
  notebook's BASE logic falls back to a local output folder
  when `/content` is absent. Results (desk numbers; the
  Colab run reproduces them because the scene is seeded):
  - Environment gate passed; scene built: 555 points.
  - **ICP nominal:** 20 iterations, mean pair distance
    0.501 m → 0.0230 m; recovered rotation **+11.962°**
    (error **0.038°**), translation **(+0.602, −0.403) m**
    (error **0.004 m**).
  - **NDT nominal:** 49 occupied cells, optimiser 129
    iterations; recovered rotation **+11.938°** (error
    **0.062°**), translation **(+0.600, −0.404) m**
    (error **0.004 m**).
  - **ICP failure case (+90°):** 94 iterations, mean pair
    distance stuck at **0.390 m** (actual 0.3895 m; vs the
    0.023 m nominal floor); recovered rotation **−87.879°**
    (error **177.879°**), translation error **0.308 m** —
    a genuine, measured local-minimum failure. Fix pass
    (Nov 22): §6 now draws its noise from its **own** seeded
    RNG (`rng_fail = np.random.default_rng(7)`, created in
    the §6 cell) instead of the shared stream from §3, so
    §6 reproduces standalone; the digits above are the
    re-derived actuals from a cold desk run after that
    change, and they supersede the previously recorded
    177.8° / 0.309 m / 0.389 m figures (the 94-iteration
    count came out the same).
  - All four plots written; summary JSON printed and
    matching the cell outputs; zip packed with all six
    outputs (230,721 bytes at the desk, fix-pass cold run;
    the size moved only because the failure-case digits in
    the summary and the convergence plot changed).

## Gaps / open seams

- The notebook has **not** run in Colab itself. The desk
  run used the notebook's own cells unmodified, so the
  remaining seam is narrow — Colab's library versions and
  the `/content` path — but it is a seam, and the grade
  reflects it.
- Colab's numpy/scipy versions at run time are unpinned
  (deliberately — the notebook prints them at the gate).
  Nelder-Mead iteration counts could differ slightly under
  a different scipy; the seeded scene and the transforms
  being recovered do not depend on it materially.
- Named as future work in the notebook, **not** done:
  partial-overlap nominal case, 3D, point-to-plane ICP, a
  real LiDAR sample graded against dataset poses.

## Grade

**(b) — pieces checked, seam untested.** Every cell
compiles, and the full notebook executed end-to-end at the
desk on its own code with the results above in hand. It
becomes (a) when it has run end-to-end in Colab and its
zip comes home.

## Completion addendum — Nov 22, 2026

Ran end-to-end in Colab (CPU) and verified at the desk — grade (a). ICP recovered the planted transform to 0.0377 deg / 0.00383 m; NDT to 0.0620 deg / 0.00355 m, matching the desk verification. The +90 deg failure case behaved as documented: ICP settled into a local minimum (recovered -87.88 deg, final pair distance 0.3895 m against the nominal 0.0230 m) — the failure is real and stays in the record. Outputs in run-outputs-nov22/.
