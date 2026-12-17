Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Build note — Copy-paste augmentation for the small classes

Built Nov 27, 2026. Deliverables, in this folder (new files
only; the sibling builds were read, never modified):

- `lidar-copypaste-local.ipynb` — the 3050 edition:
  kernelspec pinned to `prep-env`, root
  `C:\content\lidar_detector_copypaste`, torch 2.7.1+cu126
  in the shared `prep-env`
- `lidar-copypaste-colab.ipynb` — the Colab twin:
  `/content/lidar_detector_copypaste`, T4 GPU
- `lidar-copypaste-build-note.md` — this file
- No `.py` run vehicle — notebooks only, per the standing
  delivery rule.

**The twin rule:** the two editions share every core cell
byte-identical (census, spec, paste plan, prep, checker,
load/gate, feature build, grading machinery, model +
decoder, augmentation + proof, training, grade, summary) —
diffed programmatically at build time. Only the
environment wrapper cells differ (setup + work root +
data-source plumbing).

## What this build is

The composed run's finding, carried since Nov 26: every
improvement in the stack compounds for Car and barely
moves Pedestrian and Cyclist — the small classes are
starved of examples (the 300-frame slice carried 141
Pedestrian and 71 Cyclist labels against 1,077 Cars).
Rung 4 attacked the starvation with scale (all 7,481
frames). This build attacks it with the other classic
lever: **copy-paste augmentation**. During training-data
preparation, labelled Pedestrian and Cyclist instances —
the LiDAR points inside the ground-truth box, plus the
label — are copied from donor frames and pasted into
other training frames at plausible road positions, so
the detector trains on many more small-class instances
than the labels alone provide.

**The one knob is the pasting. Everything else is the
fullscale recipe exactly:** the same census and frozen
contiguous block split (first ~60% train / next ~20%
val / last ~20% test), the same pillarization and
encoding, the same model (122,187 parameters), the
balanced focal normalization (notebook 2's finding F1 —
the textbook form does not come back), CR1 decoder NMS
at BEV IoU 0.5, CR2 seeded y-flip augmentation, CR3 40
epochs with cosine LR 3e-3 → 3e-4, CR4 per-epoch
checkpoint + resume, the augmentation proof gate at the
F7-fixed IoU bar of 0.9999, and the Layer 3 grading
machinery on val **and** the frozen test split, at IoU
0.5 and 0.7, at the 0.30 reference and the stack's sweep
thresholds. Any difference in the grades is the pasting's
doing, or noise the side-by-side makes visible.

## The pasting, exactly

- **Donors** come only from **train-split** frames: a
  scored, in-range Pedestrian or Cyclist box holding at
  least **5 LiDAR points** inside the box. (A donor with
  fewer points teaches a heat target with almost no
  evidence under it.) Donor points are stored in
  box-local coordinates (x along the length axis, y
  along the width, z above the box's bottom face,
  intensity carried).
- **Targets** are only **train-split** frames. Val and
  test frames are never pasted into and never donate —
  the grading populations are byte-for-byte the rung 4
  populations, so the comparison is like-for-like.
- **Dose (v1):** up to **2 pastes per train frame** —
  one Pedestrian attempt and one Cyclist attempt —
  donors drawn with replacement from the class pool.
  The dose is a stated choice, and it is the first knob
  to revisit if the grades say the dose is wrong.
- **Placement:** the instance keeps its donor yaw
  (KITTI frames share the ego-forward convention, so a
  donor's yaw is already a plausible road yaw). A
  candidate position is drawn uniformly from x in
  [3, 55] m, y in [−30, 30] m, up to 20 candidates per
  attempt, and accepted only if **all four footprint
  corners sit inside the point-cloud range**, the
  footprint's BEV IoU against **every** existing box in
  the target frame (any class, scored or not) and every
  already-placed paste is exactly **0.0** (footprints
  disjoint), and the local ground is measurable: at
  least 10 target-frame points within 1.5 m of the
  position, whose 10th-percentile z becomes the ground.
  The whole instance must also fit inside the range
  fence's z band (ground at or above −3.0 m and ground
  + height at or below +1.0 m), so a "ground" measured
  on a roof or wall — which would float the instance
  and let the pillarizer's fence drop every one of its
  points — rejects the candidate (CR-CP1, below). The
  instance is set down on that ground — its points
  keep their height above the donor box's bottom face.
  Failed attempts are counted by reason, never silent.
- **Everything is seeded and recorded.** One RNG stream
  (seed 7) draws the whole plan in frame order, so every
  machine pastes identically. Every pasted instance is
  logged (`lidar_copypaste_paste_log.json`: donor frame,
  donor box index, target frame, class, placement,
  ground, point count), the log's SHA-256 rides in the
  manifest and the summary, and the donor point sets are
  kept in a sidecar (`lidar_copypaste_donor_points.npz`)
  so the prep loop reads them from disk.

**Fences, on the build itself:**

- **Car is NOT pasted in v1.** Car is not the starved
  class (its val recall is the stack's headline, not its
  wound); pasting it would confound the one-knob design.
- **No placement realism beyond the stated rules** is
  claimed: pasted instances do not occlude or get
  occluded the way a real road user would, their point
  density is their donor's (a near donor pasted far
  stays dense), and nothing checks the placement
  against the frame's image. These are named limits of
  v1, not discoveries to make later.
- **Accuracy on sequence 00 stays not computed** — this
  build has no Part B; it is a Part A detector build,
  graded on the frozen split only.

## The baseline, and the anchor rule

The summary grades this build **side-by-side against a
baseline** in the same fields. The baseline resolves at
run time, in this order:

1. **The rung 4 fullscale summary**, if
   `lidar_detector_fullscale_summary.json` is present in
   the fullscale work root — the like-for-like baseline:
   same frames, same split, same recipe, no pasting.
   Its checkpoint member digest is recorded beside the
   numbers.
2. **The fulltrain run of record** (the 300-frame
   full train on the 3050), as pinned constants: val at
   0.30, IoU 0.5, all labels — Car P 0.0156 / R 0.492,
   Pedestrian P 0.00044 / R 0.0357, Cyclist P 0.00062 /
   R 0.0625; Car IoU 0.7 R 0.169; decoded-per-label
   42.1 (9,812 decoded over 233 val labels). **This
   anchor is a different val population** (a seeded
   60-frame slice, not the contiguous block), so against
   it the comparison is indicative, not like-for-like —
   the summary names which anchor was used, always.

No rung 4 number is invented anywhere in this build:
where the rung 4 summary is absent, the fallback above
is what prints.

## The rung 4 data/feature gate

The notebook is built to run **after** rung 4 (its data
store is the expensive part of section 1 — ~29 GB of
velodyne fetched per-frame). Two reuse routes, both
identity-checked, neither assumed:

- **Data:** the census harvests velodyne and calib from
  the fullscale work root's own layout (`frames/` +
  `calib/`) before range-fetching anything, exactly as
  it harvests the prep build's folders. What the
  fullscale run already fetched is copied, not
  re-downloaded.
- **Features:** the sibling feature build seeds each
  pillar's 32-point cap draw by the pillar's **global**
  index — so a frame's features are reusable only if
  its pillar slice starts at the same global index as
  in the fullscale artifact **and** the slice's pillar
  coords, point counts and offsets are exactly equal
  **and** the fullscale feature file's own stored
  coords match. Frames failing any leg are computed
  fresh (with pasting applied, where the frame carries
  pastes). The summary records how many frames took
  each route. The gate's one stated assumption: point
  *values* are not re-compared — they are a
  deterministic function of the same CRC-verified frame
  files both builds fetched from the pinned archive,
  and the grouping arrays (which are compared exactly)
  pin everything else about the slice. If the fullscale
  store is absent or its frame list differs, the route
  is "computed" for every frame and the run is the
  fullscale run's cost all over again — stated, not
  hidden.

Hard stops are named, in family style: a missing or
mismatched artifact at the section 2 gate stops with
the remedy in the message; a labels zip that fails its
SHA-256 pin is refused by name.

## Predictions — written before any run of this build

Stated for the delivered configuration (all available
frames, block split ~60/20/20, 40 epochs, cosine
3e-3 → 3e-4, y-flip p = 0.5, NMS decoder, seed 7, paste
dose as specified above), graded at the 0.30 reference,
headline all-labels, **against whichever baseline the
anchor rule resolves** (the bands below were set against
the fulltrain run-of-record anchor, the only baseline
in hand at build time; against a rung 4 baseline the
same relative form is graded):

- **CP1 — Pedestrian rises.** Val recall at IoU 0.5
  rises at least **+0.02 absolute** over baseline
  (fulltrain anchor 0.0357 → ≥ 0.057). Mechanism: the
  class's training instances multiply several-fold;
  even a crude placement distribution teaches the
  heatmap that small warm columns exist.
- **CP2 — Cyclist rises.** Val recall at IoU 0.5 rises
  at least **+0.02 absolute** over baseline (anchor
  0.0625 → ≥ 0.083). Same mechanism; the class starts
  higher and has fewer donors, so the same absolute
  bar is the honest one.
- **CP3 — Car does not drift.** Val recall at IoU 0.5
  stays within **±0.05** of baseline. Car is untouched
  by the pasting; a drift beyond the band would mean
  the pasted instances disturbed the shared
  representation — a finding against the build, not a
  tuning note.
- **CP4 — the flood does not grow teeth.** Decoded-per-
  label on val at 0.30 worsens by no more than **+25%
  relative** to baseline (anchor 42.1 → ≤ 52.6). Paste
  targets add positives; if the model answers by
  firing more everywhere, precision was bought with
  flood and the trade is named here in advance as a
  failure.
- **CP5 — the dose lands.** Pasted instances total at
  least **1.0× the train split's labelled Pedestrian +
  Cyclist count** (the augmentation at least doubles
  the small-class instance supply). A plan that quietly
  placed almost nothing would make CP1/CP2 untestable;
  this grades the delivery, not the hope.

The summary cell grades CP1–CP5; misses stand.

## Run instructions (complete, first set)

**Prerequisites, both editions:** rung 4 should be
**finished** before this run starts — the data/feature
gate reads its store, and a half-written fullscale
artifact simply fails the gate's identity checks (the
run then computes everything itself, at full cost; it
never reads a half state as fact). The pinned label zip
(`data_object_label_2.zip`, 5,601,213 bytes) is accepted
from the work root, from the search roots, or via the
`CP_LABELS_ZIP` environment variable; otherwise the
notebook downloads it from the pinned URL and verifies
the SHA-256 either way.

- **Local (3050):**
  1. Put `lidar-copypaste-local.ipynb` in `C:\content`
     (download it from the shelf without opening it).
  2. Open a Jupyter server from `C:\content` and run
     the notebook's **setup cell once** — it creates
     `C:\content\lidar_detector_copypaste` and the
     shared `prep-env` venv if needed and installs
     Jupyter, numpy, remotezip and torch 2.7.1 (cu126)
     into the venv (idempotent; the ~3 GB torch
     download happens only the first time ever).
  3. Stop that server (Ctrl+C, then `y`) and relaunch
     it **from the venv** — the F3/F6 lesson: the
     server must be the venv's own Python, not the
     system one:
     `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`
     from `C:\content`.
  4. Reopen the notebook from that server, confirm the
     kernel reads **prep-env**, and **Run All**.
  5. Disk: ~50 GB free on C: is the floor if the
     fullscale store is absent (this build then fetches
     ~29 GB of velodyne itself); with the fullscale
     store present the downloads collapse to copies,
     but this build still writes its own artifact,
     features and checkpoints — keep the same floor.
     Training checkpoints after every epoch: an
     interruption costs an epoch, not the run.
  6. When it finishes, attach
     `lidar_copypaste_summary.json` (in
     `C:\content\lidar_detector_copypaste\`) in chat.
- **Colab:**
  1. Download the notebook **without opening it**, then
     Colab → File → Upload notebook.
  2. Set the runtime to **T4 GPU** (Runtime → Change
     runtime type → T4 GPU) **before** Run All — a CPU
     runtime makes the 40-epoch train a multi-day run.
  3. If the rung 4 Colab run finished in this same
     runtime, its store is already at
     `/content/lidar_detector_fullscale` and the gates
     engage; if that session ended, either re-upload
     rung 4's outputs folder contents to that path or
     let section 1 fetch the data itself (~29 GB by
     range request — budget the session for it). The
     label zip can be placed at
     `/content/data_object_label_2.zip` (accepted by its
     pin) or left for the notebook to download.
  4. **Run All** ("Run anyway" if prompted).
  5. Download `lidar_copypaste_summary.json` from
     `/content/lidar_detector_copypaste/` **promptly**
     when the run finishes — Colab reclaims idle
     runtimes and un-downloaded outputs are lost (the
     Nov 27 lesson).

## Desk verification — the triple check (Nov 27, 2026)

**1. Desk smoke — PASSED, zero error cells.** The
Colab edition was copied to a desk smoke vehicle with
exactly three plumbing changes (BASE pointed at a
scratch folder, `SEARCH_ROOTS` emptied, `FULLSCALE_BASE`
pointed at the fullscale build's own desk smoke-base —
the delivered notebooks were not touched). Environment:
`CP_SMOKE=1` (census limited to the first 40 labelled
frames), `FT_EPOCH_CAP=2`, labels zip supplied by the
pinned path. VM CPU (torch 2.7.1+cpu), kernel from the
desk venv.

- Census: **40/40 frames with all three modalities**,
  **0 bytes fetched** — every frame harvested from the
  fullscale store's `frames/` + `calib/` layout. Split
  24 train / 8 val / 8 test.
- Paste plan: donor pool Pedestrian 11 / Cyclist 4
  (from 15 labelled train small-class instances);
  **47 pastes placed (24 Pedestrian / 23 Cyclist) into
  all 24 train frames — dose 3.13× the labelled
  supply**; 1 placement failure counted by reason, 0
  pool-empty. (Two defects were found on the first
  smoke pass and fixed — CR-CP1.)
- Prep: artifact 19,194,451 bytes; encoded totals
  Car 107 / Pedestrian 37 / Cyclist 29 (labels +
  pastes); the prep assert held on every frame.
- Checker: **PASSED on all 40 frames** (the stride is
  1 at this scale) — worst centre error 0.000000 m,
  worst matched IoU 1.000000. **PASTE CHECKER PASSED
  on all 47 pasted instances**: every one rebuilt from
  its donor file, footprint in range, decoded row
  matched, and every surviving point found in the
  artifact's stored points.
- Gate + features: artifact gate passed against the
  manifest (member digest `51d5a0dc…`); paste log
  loaded and consistent with the manifest. Feature
  gate engaged (store present, frame lists identical)
  and **reused 0 of 40** — the correct outcome here,
  recorded plainly: pastes land from train position 0,
  a pasted frame's pillar count changes, and every
  later frame's global slice start shifts with it, so
  leg (b) of the gate fails downstream by construction.
  Expect the same at full scale: **the gate is a
  correctness device (it reuses only what it proves
  identical, and here it proved nothing reusable), not
  a speed device. The route that actually saves the
  run is the data harvest above.**
- Train: 2 epochs on 24 frames, loss total
  **0.9225 → 0.6405**; 122,187 params (matches the
  recipe ✓). Val + test both graded; summary written
  with `smoke_mode: true`; outputs zip written.
- Baseline: resolved to the **rung 4 fullscale
  summary** (its desk-smoke instance; its checkpoint
  member digest `734e1161…` matches the fullscale
  build's own smoke record). CP grades at smoke scale
  read CP4 True / CP5 True, CP1/CP2/CP3 False — **that
  is expected and is not a prediction result**: CP1–CP5
  are written against the full 40-epoch runs and grade
  there, exactly as the fullscale build's S-grades
  read False at smoke scale.

**2. Fresh-environment seam — PASSED, three parts.**
(a) The Colab edition in an **empty directory**, no
fullscale store anywhere, labels supplied by the pin
env var, all 40 frames' velodyne + calib **fetched by
the notebook itself** by range request (~4 minutes at
desk network speed): end-to-end, **zero error cells**.
The baseline fell back to the **fulltrain anchor**
(`baseline_source: fulltrain_run_of_record_anchor`),
the feature route read "absent" → all 40 computed,
and the seeded paste plan reproduced **identically**
(47 pastes, same class split, from independently
fetched data — the plan is route-independent). The
first complete pass of this seam died in the summary
cell on the anchor `KeyError` — CR-CP2, fixed, re-run
clean; an earlier attempt was interrupted mid-training
by a desk service teardown (not a notebook failure)
and is counted neither way. (b) **Gate failure path:**
a truncated vehicle (setup + gate cells only) in an
empty directory stopped at the section 2 gate with
its named message — "copypaste artifact not found …
run section 1 of this notebook first" — and no other
error. (c) **Pin failure path:** a corrupted copy of
the labels zip supplied by env var was refused by
name — "SHA-256 mismatch — file is NOT the pinned
artifact; refusing to use it" — before any data was
touched.

**3. Instruction audit — DONE.** The run instructions
above were checked against the delivered notebooks'
own cells programmatically: the local setup cell
creates `C:\content\lidar_detector_copypaste` and the
`prep-env` venv and installs the pinned torch /
remotezip; the local setup text carries the
venv-server relaunch command verbatim; the local
kernelspec is pinned to `prep-env`; the Colab setup
text states **T4 GPU before Run All**; the census cell
implements all three label-zip routes (work root,
search roots, `CP_LABELS_ZIP`) behind the SHA-256 pin
and the fullscale-store harvest; the gate cell's paths
are the copypaste artifact / checkpoint names the
summary cell writes; the summary filename in the
instructions (`lidar_copypaste_summary.json`) is the
file the notebook produces. Prerequisites (rung 4
first, disk floor, download volume) are stated up
front in the note and in both editions' setup text.

## Change records

- **CR-CP1 — floating placements (found by the desk
  smoke, fixed before delivery).** The first smoke run
  placed 48 pastes, and the pasted-instance checker leg
  then exposed two defects, one in the leg and one in
  the plan. (a) In the leg, a paste whose rebuilt
  points all fall outside the range fence produced an
  empty expected set whose pillar mask was built as a
  float array — `IndexError`, not a verdict. The mask
  is now built with `dtype=bool`, and an empty expected
  set is an assertion with a named message. (b) The
  real defect was upstream: the ground rule accepted a
  "ground" of +1.35 m — the 10th-percentile z of a disc
  whose returns came off a roof or wall, not the road —
  and set a 1.82 m instance down on it, entirely above
  the range fence's +1.0 m z ceiling. The pillarizer
  dropped every point; the frame gained a heat target
  with no evidence under it, the exact failure
  `MIN_DONOR_POINTS` exists to prevent, one level down.
  Fix: a placement candidate is now rejected unless
  the whole instance fits the fence's z band (ground
  ≥ −3.0 m, ground + height ≤ +1.0 m). The delivered
  notebooks carry both fixes; the smoke was re-run
  from an empty work root after them.

- **CR-CP2 — the fallback anchor crashed the summary
  (found by the desk seam test, fixed before
  delivery).** The first empty-directory seam run
  resolved the baseline to the fulltrain anchor — the
  path the desk smoke never takes — and died in the
  summary cell with a `KeyError`: the side-by-side
  asks the anchor for IoU 0.7 recall on every class,
  but the anchor records IoU 0.7 for Car only. Fix:
  the baseline accessor returns `None` for an entry
  the anchor does not carry, so the side-by-side shows
  the value as absent rather than inventing one or
  crashing on it. The delivered notebooks carry the
  fix; the seam run was re-run after it.

## Known limits

- The full run is **unrun** at delivery: census at full
  7,481-frame scale, the paste plan at full scale, the
  40-epoch train and the val+test grade have executed
  only at desk-smoke scale. The grade below rises per
  side when the user's runs land and their summaries
  diff against each other and against the baseline.
- Placement realism is v1-crude by design (see the
  fences): no occlusion modelling, donor density kept,
  no image-side check. If CP1/CP2 land and CP4 holds,
  placement quality is the next knob — after the dose
  question is answered by evidence, per the standing
  method (one knob at a time).
- The feature-reuse gate's one assumption is stated in
  its section above.
- Against the fulltrain anchor, CP1–CP4 compare across
  different val populations; only the rung 4 baseline
  makes them like-for-like. The summary always names
  the anchor it used.

## Grade

**(b) — pieces checked, seam proven on smoke, full
run unrun.** Every stage executed end-to-end at desk
smoke scale on **both** data routes (fullscale-store
harvest and self-fetch), the pasted-instance checker
proved all 47 smoke pastes point-for-point, the two
failure paths stop with their named messages, and the
19 shared cells (title + 18 core) are byte-identical
across the two editions. The grade rises to (a) per
side when the user's 3050 and Colab runs land and
their summaries diff against each other and against
the resolved baseline.
