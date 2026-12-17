# BIB Route Memory — BUILD NOTE: snowbank / free-space measurement by same-route differencing (Arm 4, Boreas half)

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN on real data.** Built under the Dec 1, 2026, 17:22 EST ruling (NOT PAUSE — DO). The run is his to launch from the notebook, after the download below — the Boreas data is not on his PC yet, and downloading it is a separate directed step, not part of any notebook stage.
**Governing spec:** `files/edge-case-research-plan-nov27.md`, Arm 4 — "ROUTE MEMORY — CADC+ (74 clear↔snow same-road pairs) + Boreas (350+ km repeated route, CC BY 4.0): clear pass as prior, snow pass differenced. Deliverable: snowbank / free-space measurement by differencing — the unworked half of route memory."
**Deliverable:** `bib-routememory.ipynb` (21 cells, 11 code) + `code/bib_routememory.py`.

---

## Run instructions (read all of this before starting)

**Prerequisites — every one stated here, verified by the notebook's setup/census cells before any grade runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\bib-routememory\`), containing `bib-routememory.ipynb` and `code\bib_routememory.py`. Nothing else is needed beside it.
- **Boreas data at `C:\content\boreas\`** — the three spec sequences below, **lidar + applanix + calib only** (see Download spec). This is a download step, done once, outside the notebook. If Boreas ever lands elsewhere, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python** (the Lane 1 pattern): from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10). Do not use any other python/kernel.
- **Dependencies:** numpy only (present in prep-env). **No GPU, no model weights, no scipy.**
- **AWS CLI** on the PC — needed only for the one-time download step, never by the notebook stages.
- **Disk:** see the download spec — plan on **~90 GB free** on the drive holding `C:\content` (spec download ~30–60 GB at the sourced per-sequence lidar range, plus accumulated-cloud working room).
  **CORRECTION (Dec 3, 2026):** the spec download (lidar+applanix+calib only, 3 sequences) totals 165,322,466,655 B = 165.32 GB and needs ~165 GB free (~200 GB safe) — source: files/boreas-census-dec3.md (live S3 listing, Dec 3, 2026). The figure above is superseded.
- **Time:** download is the long pole (tens of GB; connection-bound, no honest estimate). Machine time after that: census ~minutes; grade stage is the heavy one (three full-sequence accumulations; expect tens of minutes to a few hours, unattended — it prints as it goes but is not checkpointed per sequence in v1, stated as a limit below). His time ~15 min: launch each stage, read the printed verdicts, send back the tails + the `run-output` JSONs. The final stage is a separate decision, not part of a default run.

**Steps (notebook route only — run the cells top to bottom, one at a time):**

1. Download the three sequences per the Download spec below (terminal, AWS CLI — once).
2. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `SETUP OK` and report 3 of 3 spec sequences on disk.
3. Run the **environment check** cell; run the **install cell only if** it reports numpy MISSING (then Kernel → Restart, re-run from the top).
4. Do **not** run the download cell — it is off by default and refuses; it exists so the spec and its fence live in the notebook. Skip it.
5. Run the **machinery cell** — it prints the pre-registered constants and bars; check them against this note's prediction table.
6. Run **Stage 0 — census**. Send back the printed tail. It must verdict `CENSUS OK` before anything else runs.
7. Run the **census verdict cell** and check the pose match rates (bar ≥ 0.90 per sequence).
8. Run the **grade stage** — control pair + snow pair differencing, RM verdicts, kill verdicts. Send back its printed tail.
9. Run the **verdicts cell** and send back its output + the `run-output` JSONs. **This is the default end of the run.**
10. The **final stage** (per-segment snowbank profile CSV) stays unrun unless no kill fired, a selection froze, and he separately authorizes the single run by creating `DIRECTOR_FINAL_AUTHORIZED.txt` in the `run-output` folder. The stage enforces all three fences itself and runs exactly once.

**Named stops** (notebook raises `STOP: <NAME>`; the companion exits non-zero with `STOP <NAME>` and the runner cell reports it): `PACKAGE_INCOMPLETE` · `CENSUS_NOT_FOUND` · `CENSUS_NOT_OK` · `POSES_MISSING` · `LIDAR_MISSING` · `NO_WORLD_POINTS` · `SELECTION_NOT_FOUND` · `KILL_FIRED` · `FINAL_NOT_AUTHORIZED` · `FINAL_ALREADY_TOUCHED`. A census verdict of `NO_DATA` or `POSES_FAIL` is a printed verdict, not a crash: it means the download/pose fence is doing its job.

---

## Download spec (precise; every size labelled with its source or UNVERIFIED)

**Which sequences** — the minimal same-route set. All original Boreas sequences drive the one repeated route (the Glen Shields route near UTIAS; Boreas paper), so any clear/snow pair is a same-road pair by construction:

| Role | Sequence | Condition | Source for the condition label |
|---|---|---|---|
| Clear A (prior / headline) | `boreas-2021-04-08-12-44` | Sunny | Sensors 2025, 25, 7436 (sequence used as the sunny case); third-party sequence table (GitHub, yashphalle) lists it as Clear |
| Clear B (control pair) | `boreas-2020-12-18-13-44` | Sunny | Sensors 2025, 25, 7436 (sequence used in sunny weather to build the localisation map) |
| Snow | `boreas-2021-01-26-11-22` | Heavily snowing | Sensors 2025, 25, 7436 ("heavily snowing weather") |

**What to download per sequence:** `lidar/` + `applanix/` + `calib/` only. **Exclude `camera/` and `radar/`** — this arm differences lidar; the excluded sensors are the difference between the spec total below and a 90–150+ GB per-sequence full download.

**Sizes — read the labels:**

- Full sequence, all sensors: **90–150+ GB each** — source: the FiftyOne/Hugging Face Boreas card's curation note ("44 Boreas + 60 Boreas-RT sequences, each 90-150+ GB raw"). This build does **not** download full sequences.
- Per-sequence by sensor — source: pyboreas download documentation as summarised by DeepWiki (generated from the `utiasASRL/pyboreas` repo; a secondary source, labelled as such): **lidar ~10–20 GB**, camera ~2–5 GB, radar ~1–3 GB, applanix <100 MB, calibration <10 MB.
  **CORRECTION (Dec 3, 2026):** verified lidar sizes are Clear A boreas-2021-04-08-12-44 = 44,780,893,392 B, Clear B boreas-2020-12-18-13-44 = 48,440,643,216 B, Snow boreas-2021-01-26-11-22 = 71,225,980,056 B (spec totals incl. applanix+calib: 44,996,892,452 B = 45.00 GB; 48,675,603,933 B = 48.68 GB; 71,649,970,270 B = 71.65 GB) — source: files/boreas-census-dec3.md (live S3 listing, Dec 3, 2026). The figure above is superseded.
- **Spec total (3 sequences × lidar + applanix + calib): ~30–60 GB**, computed from the per-sensor ranges above — the arithmetic is shown so the figure's provenance is the ranges, not a published total. No source publishes an exact per-sequence byte size for these three sequences; exact sizes are therefore **UNVERIFIED** beyond the ranges above, and the census reports the true on-disk bytes as its first act.
  **CORRECTION (Dec 3, 2026):** verified spec total = 165,322,466,655 B = 165.32 GB (Clear A 44,996,892,452 B = 45.00 GB; Clear B 48,675,603,933 B = 48.68 GB; Snow 71,649,970,270 B = 71.65 GB) — source: files/boreas-census-dec3.md (live S3 listing, Dec 3, 2026). The figure above is superseded.
- **Disk needed: ~90 GB free** (spec total's top end, plus accumulated-cloud and voxel working room) — a planning figure derived from the ranges above, labelled as such.
  **CORRECTION (Dec 3, 2026):** needs ~165 GB free (~200 GB safe); fits neither the PC's ~38–42 GB free nor a 100 GB volume — source: files/boreas-census-dec3.md (live S3 listing, Dec 3, 2026). The figure above is superseded.

**Route (AWS Open Data, public bucket `s3://boreas`; pattern from the pyboreas README):** install the AWS CLI, then per sequence, from `C:\content\boreas`:

```
aws s3 sync s3://boreas/boreas-2021-04-08-12-44 boreas-2021-04-08-12-44 --exclude "*" --include "lidar/*" --include "applanix/*" --include "calib/*"
aws s3 sync s3://boreas/boreas-2020-12-18-13-44 boreas-2020-12-18-13-44 --exclude "*" --include "lidar/*" --include "applanix/*" --include "calib/*"
aws s3 sync s3://boreas/boreas-2021-01-26-11-22 boreas-2021-01-26-11-22 --exclude "*" --include "lidar/*" --include "applanix/*" --include "calib/*"
```

(An AWS account is optional per the pyboreas instructions; anonymous access uses `--no-sign-request`. The Boreas site's download page can also generate per-sequence commands — same bucket, same result.) **Where they land:** `C:\content\boreas\boreas-YYYY-MM-DD-HH-MM\` — exactly where the notebook's `DATA_ROOT` points.

---

## Web census (Dec 1, 2026 — sources read, not remembered)

- **Licence: CC BY 4.0 — VERIFIED.** AWS Open Data Registry listing for Boreas: "License: CC BY 4.0". The pyboreas repo carries `DATA_LICENSE.md` (CC BY 4.0; attribution = cite the Boreas paper). The research plan's CC BY 4.0 label stands. (One contrary signal, resolved: a third-party FiftyOne/Hugging Face repackaging card lists the licence as "Unknown" — that card's own text says its author found no licence in the *repackaging's* materials; the publisher's registry entry and the devkit's licence file are the primary sources and both say CC BY 4.0.)
- **Route/sequence structure — VERIFIED.** Boreas (Burnett et al., IJRR 2023; arXiv:2203.10168): one repeated route driven over one year (Nov 2020–Nov 2021), **44 public sequences, 350+ km total**, conditions spanning sun, cloud, rain, night, and falling snow. Sequences are self-contained folders named `boreas-YYYY-MM-DD-HH-MM`, each holding its own sensor data, ground-truth poses, and calibration. (Boreas-RT — 60 sequences, 643 km, 9 routes — is a different, newer dataset and is **not** used by this build.)
- **Sensors — VERIFIED** (paper + pyboreas data reference): 128-beam Velodyne Alpha-Prime lidar at ~10 Hz (`.bin`, float32, 6 fields/point: x, y, z, intensity, ring, time; 200k+ points/scan), 5MP FLIR Blackfly S camera, 360° Navtech scanning radar, Applanix POS LV GNSS-INS.
- **Pose source — VERIFIED.** Per sequence, `applanix/` ships `lidar_poses.csv` (plus camera/radar pose files, `gps_post_process.csv` at 200 Hz, `imu.csv`): columns `t, x, y, z, vx, vy, vz, r, p, y, wz, wy, wx`, positions in ENU metres, one pose per lidar frame matched by timestamp. The paper reports centimetre-accurate post-processed ground-truth poses. The census still verifies what is actually on disk — a shipped format is a claim until the files are read.
- **Sizes:** see the Download spec — ranges sourced, exact per-sequence bytes UNVERIFIED (no source publishes them), census reports true bytes.
- **Annotations:** the repeated-route sequences carry no 3D object labels (the separate `boreas-objects-v1` recording does, sunny only). This arm needs none — differencing grades geometry against the clear pass, not against boxes.

## The CADC+ half — stated plainly, as an external fact

Waterloo/WISE has published no download route for CADC+: its CADC+ page carries Overview, Poster, and References only — no download link, form, or file listing (re-verified Nov 27, 2026, 20:33 UTC, and recorded in the BIB status record). That is a fact about the publisher's page. It is not a hold, a park, or a freeze on this arm, and nothing in this build waits on it: the Boreas half above is the arm's complete, gradeable build. If a CADC+ route is ever published, the same differencing machinery applies to its 74 clear↔snow pairs unchanged — a future run, not a missing piece of this one.

---

## What was built

**The notebook** (`bib-routememory.ipynb`, 21 cells / 11 code), in the sibling (Sequence) pattern:

- **Change-record cell first** — the spec's job quoted, the mechanism in plain words, then the truck picture (the clear pass as the empty-yard tape measurement; the poses as the marks both measurements are taken from).
- **Pre-registration cell** — predictions **RM-P1…RM-P4** and kills **K-RM-1…K-RM-3** with numeric bands, written before any run (table below).
- **Setup / environment / install cells** — package check, Boreas presence report (a report, not a stop — the census owns the verdict), numpy only.
- **Guarded download cell** — off by default; prints the spec; refuses unless its switch is flipped **and** `DIRECTOR_DOWNLOAD_AUTHORIZED.txt` exists in the package folder; shells nothing itself.
- **Stage cells** drive `code/bib_routememory.py` as a subprocess (the sibling stage pattern), so printed verdicts are the record.
- **Guarded final stage** — the sibling lock pattern: frozen selection + no kill fired + separate director authorization, touch marker written before any sequence data is read, exactly one run.

**The companion** (`code/bib_routememory.py`, stages `smoke / census / grade / final`):

- **Accumulation** — per sequence, every 5th lidar frame's points (every 4th point kept, range ≤ 60 m) transformed to the world ENU frame by the timestamp-matched Applanix lidar pose (R = Rz(yaw)·Ry(pitch)·Rx(roll) from `lidar_poses.csv`). Pose match = nearest pose row within 0.2 s.
- **Differencing** — occupancy voxelised at 0.5 m. NEW = in the later pass, not the prior; LOST = the reverse (lost free space). NEW voxels are classified against the **prior pass's own trajectory**: lane-centre (lateral ≤ 2 m), margin (2–12 m, height −0.5…+2.5 m above local trajectory height — the snowbank candidates), or outside the corridor bands. Per 50 m route segment: snowbank-candidate volume, max candidate height, and (in the pair totals) lane-centre NEW volume — the error signature, reported, never hidden inside the margin number.
- **The control pair** — clear A → clear B differenced with byte-identical machinery; its margin NEW volume is the **false-change floor**, frozen into the selection file beside the configuration and printed in the final summary. Pose-error sensitivity is therefore a measured number from the run itself, not an assumption; the synthetic jitter measurement (desk checks) states the mechanism's scale in advance.
- **Kills, wired as printed verdicts** — K-RM-1 (control margin NEW ≥ snow margin NEW → no selection, final locked), K-RM-2 (margin share < 40%), K-RM-3 (pose failure — carried by the census verdict; the grade stage refuses any census verdict other than CENSUS OK).

**Pre-registered predictions and kills** (identical in the notebook and the companion's constants):

| ID | Bar |
|---|---|
| RM-P1 | Control NEW volume ≤ 5% of clear corridor occupied volume AND ≤ 25% of snow NEW volume |
| RM-P2 | ≥ 60% of snow NEW volume in the margin band (lateral 2–12 m) |
| RM-P3 | Snow margin NEW volume ≥ 3× control margin NEW volume (the floor) |
| RM-P4 | ≥ 50% of snowbank-bearing segments with max candidate height in 0.2–1.5 m |
| K-RM-1 | Control margin NEW ≥ snow margin NEW → arm stops, no selection, final locked |
| K-RM-2 | Margin share < 40% → the "change" is lane-centre error; stop |
| K-RM-3 | Any spec sequence missing readable Applanix lidar poses or pose match < 0.90 → grade does not run |

**Stated interpretation choices** (each also stated where it applies in the code): accumulation subsamples frames/points for tractability (the same subsampling for every pass, so the differencing is like-for-like; absolute volumes are accumulated-cloud volumes at that sampling, and the *ratios* — RM-P1/P2/P3 — are the graded quantities); segment assignment and lateral distance use the nearest pose point of the prior pass (a polyline approximation, honest at 50 m segment scale); the height band is read against the local trajectory height, not a fitted ground surface — a bank on a slope reads against the road's own height at that point, which is the comparison the claim needs.

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (21 cells); all **11 code cells parse clean**; stage invocations audited (census ×1, grade ×1, final ×1 — the final call exists only in the guarded cell; the download cell invokes nothing).
- **Companion syntax:** `bib_routememory.py` py-compiles clean.
- **Synthetic smoke (`--stage smoke`, PASS):**
  - *Known bank recovered:* a synthetic roadside slab (40 m long, ~0.8 m tall, lateral 4.5 m) inserted into the snow pass only is recovered as **20.00 m³** of NEW margin volume with margin share ≥ 0.8 — localised to the margins, as RM-P2 requires.
  - *Control pair:* an independently re-jittered copy of the clear pass (no bank) produces **4.63 m³** NEW volume against the snow pair's 20.00 m³ — near-zero next to the signal, and printed as the floor.
  - *Pose-jitter sensitivity:* the snow pass shifted by 0.3 m inflates NEW volume to **37.62 m³** — larger than the true bank. This is the pose-limited floor made visible on synthetic data, and it is why RM-P1/K-RM-1 exist: if real poses behave like the jitter case, the control pair fires the kill before any snow claim is read. An identical-pass difference is exactly **0.000 m³**.
  - *Final-stage guard:* with no selection frozen, the final stage fires `SELECTION_NOT_FOUND`.
  - Two synthetic-design faults were caught and fixed during the smoke's own development (single-return ground columns flipping z-voxels under resampling noise; a too-small inserted bank swamped by that floor) — the machinery was not changed to make the smoke pass; the synthetic scene was made honest (multi-return ground, route-scale bank), and the floor it exposed is reported above, not tuned away.
- **Census on absent data (desk):** pointed at a non-existent root, the census writes its record and verdicts `NO_DATA` with the download instruction — the expected first-run state on his PC before the download.
- **Full seam on a synthetic fake Boreas tree (desk):** three miniature sequences in the true on-disk layout (`.bin` frames, `applanix/lidar_poses.csv` with the shipped column layout) run end-to-end: census verdicts `CENSUS OK` (pose match 1.0, route length recovered); grade prints all four RM verdicts and all three kill verdicts and freezes a selection (on the fake tree RM-P2 and RM-P4 pass; **RM-P1 and RM-P3 miss** — the fake ground is a sparse single-return grid, so its control floor is honestly large; the misses stand as a synthetic artefact, recorded here, not as a real-data result); the final stage refuses with `FINAL_NOT_AUTHORIZED`, runs once with the authorization file (profile CSV: 5 segments, max bank height 0.75 m per segment, floor printed in the summary), then refuses a second run with `FINAL_ALREADY_TOUCHED`.
- **Setup/machinery cells executed against the real package** (desk adaptation: `DATA_ROOT` pointed at the fake tree, same layout): package check passes, 3 of 3 sequences reported, constants/bars print matches this note, census stage runs through the notebook's own runner.

**Not desk-run** (the seam, stated plainly): everything on real Boreas data — the download itself, the census on the real sequences, the accumulation over real 128-beam frames, the differencing verdicts, and the guarded final stage. The machinery is synthetic-verified piece by piece and the pipeline end-to-end on a synthetic tree in the real layout; the seam to real Boreas data is his run.

## Grade

**(b) — pieces checked, the seam between them untested.** Every stage is desk-verified on synthetic inputs as itemised above, including the differencing recovering a known inserted bank at the corridor margins, the control pair flooring the measurement, and a pose-jitter case that demonstrates the failure mode the kills are wired to catch. The end-to-end seam on real Boreas data — download, census, verdicts against RM-P1…RM-P4 and K-RM-1…K-RM-3 — is his run. It becomes (a) when the run's summaries land and are graded against the pre-registered bars.

## Limits

- **Pose-limited, by construction and by measurement:** the Applanix poses are centimetre-grade per the paper, but voxel differencing at 0.5 m amplifies any residual misalignment into false change (synthetic: 0.3 m shift → false change larger than a route-scale bank). The control pair is the only honest answer this build gives to that limit: every snow number ships with its floor, and K-RM-1 stops the arm if the floor wins.
- **Weather labels are sequence-level**, taken from the sources cited in the census — a "heavily snowing" sequence can include clearer stretches, and the snow pass's banks reflect the whole winter state of the roadside, not one storm. The claim is a route-state measurement, not a per-storm one.
- **Falling-snow points** in the snow pass are transient returns; at accumulation scale most never share a voxel across frames, but a dense snowfall segment can add NEW voxels anywhere, including the lane — RM-P2's margin share and the lane-centre total are how that contamination would show itself.
- **Volumes are accumulated-cloud volumes** at the registered subsampling (frame stride 5, point stride 4), identical across passes; ratios are graded, absolute volumes are reported at that sampling and labelled with it in the selection file.
- **The grade stage is not checkpointed per sequence in v1** — a killed grade run restarts the accumulation. Census is cheap; grade is the long stage. Named here rather than discovered mid-run.
- **CADC+ is absent for a publisher-side reason** (no download route published), stated in its own section above — the Boreas result, whatever it grades, is a one-dataset result and is claimed as exactly that.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

---

## Completion — Dec 3, 2026 (build completion pass)

- **What was written:** dated correction lines only, at the three stale size places: (1) the run-instructions "Disk:" bullet, (2) the per-sensor sizes bullet, (3) the spec-total bullet and the "Disk needed: ~90 GB free" bullet. Verified figures carried from `files/boreas-census-dec3.md` (live S3 listing, Dec 3, 2026): Clear A 44,996,892,452 B (45.00 GB); Clear B 48,675,603,933 B (48.68 GB); Snow 71,649,970,270 B (71.65 GB); TOTAL 165,322,466,655 B = 165.32 GB; needs ~165 GB free (~200 GB safe); fits neither the PC's ~38–42 GB free nor a 100 GB volume. The original figures were NOT rewritten or deleted — each correction line states the figure above it is superseded.
- **Code untouched:** `code/bib_routememory.py` and `bib-routememory.ipynb` were not modified in this pass. The synthetic smoke already PASSes in this note's own record above (known bank recovered 20.00 m³; control floor 4.63 m³; final-stage guards fire) — that record stands as-is.
- **Verification grade:** (b) — unchanged from this note's Grade section; this pass changed documentation figures only, verified against the census file read at the desk.
- **Automation-standard status:** unchanged — this package predates the run_all.py standard applied to the Dec 3 conversions; its notebook stage route (prep-env Jupyter, subprocess stages, named stops) is as recorded above. No run_all.py was added in this correction-only pass.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
