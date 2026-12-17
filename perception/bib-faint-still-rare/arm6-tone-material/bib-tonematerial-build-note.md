# BIB Tone & Material — BUILD NOTE: per-channel separation scoreboard + snow-state proxy taxonomy (Arm 6)

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN on the PC.** Built under the Dec 1, 17:22 EST ruling (NOT PAUSE — DO). The run is his to launch from the notebook.
**Governing spec:** `files/edge-case-research-plan-nov27.md` Arm 6 (TONE & MATERIAL) + its addendum fence (ExDark / metamer break) — quoted in the notebook's change-record cell; where any wording below and the spec disagree, the spec wins.
**Deliverable:** `bib-tonematerial.ipynb` (20 cells, 11 code) + `code/bib_tonematerial.py` + the SHA-pinned Arm 1 copy `code/edge-case-gap.py` + `edge-case-freeze-manifest-nov27.csv` (package copy, SHA re-verified below).

---

## Run instructions (read all of this before starting)

**Prerequisites — every one verified by the notebook's setup cells before any stage runs:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\bib-tonematerial\`), containing:
  - `bib-tonematerial.ipynb` (this build)
  - `code\bib_tonematerial.py` · `code\edge-case-gap.py` (Arm 1's build, byte-identical copy — SHA-256 verified in-notebook against the pin `1b92c7a1…c215`)
  - `edge-case-freeze-manifest-nov27.csv` (SHA-256 verified in-notebook against the freeze pin `ebcf5ccb…a6a1`)
  - this build note (reference; the run does not read it)
- **CADC is already on the PC** at `C:\content\cadc` (extracted for Lane 1) — a *verify-at-runtime* prerequisite, **not** a download step. The setup cell spot-checks a sample val drive's `3d_ann.json`, `labeled.zip`, and the per-date `calib.zip`, and stops with a named stop if anything is missing. If CADC ever moves, edit the one `DATA_ROOT` line in the setup cell.
- **Jupyter server = the prep-env python** (the Lane 1 pattern): from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env** (Python 3.12.10). Do not use any other python/kernel.
- **Dependencies:** numpy (present in prep-env) and **Pillow** (the image decoder; the notebook's install cell covers it if missing — `imageio` is accepted as a fallback). No scipy, no torch, **no GPU, no model weights, no downloads.**
- **Time (estimates, labelled as estimates):** machine — Stage 0 census minutes; Stage 1 scoreboard is the long pole (it decodes a camera image for every projected cuboid across ~1,324 val frames; estimate **1–3 h**, per-drive progress printed, safe to stop and re-run the stage); Stage 2 taxonomy re-runs Arm 1's residual extraction per frame (Arm 1's full pass scale; estimate **1–2 h**). **His time ~15 min:** launch each stage, read the printed verdicts, send back the tails + the `run-output` JSONs.

**Steps (notebook route only — run the cells top to bottom, one step per box):**

1. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `FREEZE OK`, `ARM 1 COPY OK`, `CADC OK`, `SETUP OK`.
2. Run the **environment check** cell; run the **install cell only if** it reports PIL MISSING (then Kernel → Restart, re-run from the top).
3. Run the **machinery cell** — it prints the registered channels, bars, CLAHE settings, and proxy states; check them against the pre-registration cell above it.
4. Run **Stage 0 — census**. It must print `CENSUS VERDICT: CENSUS_OK` (14/14 val drives). **If it prints CENSUS_INCOMPLETE, stop — K-TM-1 has fired; send back the census tail.**
5. Run the **census verdict cell** and send back its output.
6. Run **Stage 1 — scoreboard** (long stage). Then run the **scoreboard verdicts cell** and send back its output + `tonematerial-scoreboard.json`.
7. Run **Stage 2 — taxonomy**. Then run the **taxonomy verdicts cell** and send back its output + `tonematerial-taxonomy.json`. **This is the end of the run.** There is no test stage and nothing further to authorize.

**Named stops** (notebook raises `STOP: <NAME>`; the companion exits non-zero with `STOP <NAME>` and the runner cell reports it): `PACKAGE_INCOMPLETE` · `MANIFEST_SHA_MISMATCH` · `GAP_COPY_SHA_MISMATCH` · `CADC_INCOMPLETE` · `DATA_ROOT_NOT_FOUND` · `IMAGE_DECODER_MISSING` · `CENSUS_INCOMPLETE` (K-TM-1).

---

## What was built

**The notebook** (`bib-tonematerial.ipynb`, 20 cells / 11 code), staged in the sibling (bib-sequence / bib-stationarity) pattern:

- **Change-record cell first** — Arm 6 quoted (channel separation, material fingerprints, snow taxonomy, texture; deliverable = per-channel and per-state scorecards with the separating channels/states **named**), the ExDark fence, and the conceded proxy limit printed in full.
- **Pre-registration cell** — measurement definitions fixed before any run (contrast statistic = patch mean per channel; TEXTURE = mean luminance gradient magnitude; road patch = same frame, same size, same range band 0–20 / 20–40 / 40–80 m, shifted 1.5 box-widths toward centre, non-overlapping; separability = direction-free AUC with Cohen's d; "separation exists" = pooled AUC ≥ 0.60; CLAHE clip 2.0, 8×8 tiles), then **TM-P1…TM-P5** and **K-TM-1…K-TM-4** (below).
- **Setup cell** — package/freeze/CADC verification and the partition statement: every stage reads **val only** via the companion's single `val_only()` accessor; train is never read; **no cell or stage enumerates the test partition — there is no test stage.** The animal (test 2019_02_27/0079) is not touched and no animal number exists anywhere in this build.
- **Stage cells** drive `code/bib_tonematerial.py` as a subprocess (the sibling pattern), so printed verdicts + `run-output` JSONs are the record.

**The companion** (`code/bib_tonematerial.py`, stages `smoke / census / scoreboard / taxonomy`):

- **(a) Scoreboard.** Per val frame: Arm 1's `ground_heights` (carried byte-identical) for ground returns; per GT cuboid (Car/Pedestrian/Truck) — LiDAR intensity of in-cuboid points vs ground returns, and the camera patch from Lane 1's projection carried verbatim (`(p − t) @ R`, ≥ 4 corners in front, all 8 cameras tried, one sample per cuboid per frame from the largest projected box — a stated, pre-registered choice). Per class × range band × channel: AUC + Cohen's d of object-patch vs road-patch means; pooled band-stratified AUC per class × channel; the scorecard names every cell at AUC ≥ 0.60 (TM-P1) — or prints the absence as the finding.
- **The one remapping test, fenced.** CLAHE (clip 2.0, 8×8 tiles, bilinear tile blending, implemented in the companion — no external dependency) on the best single real channel (R/G/B/LUM) per class, separability re-measured on the identical patches. **TM-P2 registers |ΔAUC| ≤ 0.03** (the ExDark fence: enhancement cannot create information). **K-TM-2:** a measured gain > +0.03 may not be *claimed* by anyone — including us — until a leakage audit is recorded; CLAHE is applied per patch independently, so a true gain would be a distributional claim needing its own evidence.
- **(b) Taxonomy.** Per drive, proxy features averaged over frames: ground-return LiDAR intensity median + IQR, road-region (camera 0, lower-centre strip) median luminance + texture, snowfall presence (share of points in the 0.3–3.0 m air band). Five registered rules (fresh / packed / crusted / slush / ice — thresholds in the companion's `PROXY_RULES`, printed by the machinery cell before any run). **Exactly one rule may match; zero or ≥ 2 matches → UNCLASSIFIED, never forced (K-TM-4).** Per bucket, Arm 1's residual stream is graded with Stage 3's conventions (2.0 m centroid match, one-to-one greedy by cluster size; recall vs LiDAR-visible in-range Car/Ped cuboids; FP = clusters matching no cuboid). **K-TM-3:** UNCLASSIFIED > 60% of val frames ⇒ the stage reports itself **ungradeable** instead of printing a fake scorecard.
- **Predictions registered:** TM-P1 (≥ 1 class × channel cell at pooled AUC ≥ 0.60); TM-P2 (CLAHE |Δ| ≤ 0.03); TM-P3 (Pedestrian TEXTURE AUC ≥ its LUM AUC — the spec's texture point at a gradeable class); TM-P4 (**fresh** carries the worst FP/frame among classified buckets — basis: Stage 3's measured finding that the residual FP mass is static snow structure); TM-P5 (LiDAR intensity separability lower on slush/ice drives than fresh/packed — reported ungradeable per empty bucket rather than borrowed).

**The ISP fence (stated in the notebook, repeated here because it bounds every camera number):** CADC cameras are **8-bit rendered PNGs — the cooking happened upstream**. Per-channel work on CADC cameras measures what **survives the ISP**. If a channel shows no separation on CADC, that does not prove the raw sensor signal had none; if it shows separation, it survived rendering. That asymmetry is itself one of Arm 6's findings-in-waiting, and the scorecard is read under it.

## The 895 nm measurement — a data requirement, recorded as fact

**CADC has no narrow-band / NIR channel.** Its cameras are rendered RGB PNGs and its LiDAR is a single-intensity return stream. The fur-vs-asphalt ~895 nm separability — Arm 6's target, from the Hyperspectral City V2 metamer break (cloth vs asphalt identical in RGB separating +70% to +1207% in dissimilarity at 497 / 607 / 895 nm) — **cannot be measured from CADC or from any other dataset on disk.** The fur-vs-asphalt pair is unmeasured anywhere in the literature this programme has censused.

**What data WOULD satisfy it (stated as a requirement, not a hold):** either (i) a narrow-band image set centred near **895 nm** (a band inside Hyperspectral City's set) imaging **fur-vs-asphalt pairs** — animal pelts / dark quadruped targets on asphalt and snow-adjacent surfaces, with matched RGB frames of the same scenes so the metamer condition (identical in RGB) is verified, not assumed; or (ii) a **multispectral driving corpus with a ~895 nm band** and dark-animal instances. Neither exists on disk. Stages (a) and (b) above proceed and stand without it; nothing in this build is parked, frozen, or gated on that data arriving.

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (20 cells); all executable code cells py-compile clean; stage invocations audited (census ×1, scoreboard ×1, taxonomy ×1 — **no test stage exists**; "test" appears only in fence text).
- **Companion syntax:** `bib_tonematerial.py` and the carried `edge-case-gap.py` py-compile clean.
- **Pins:** packaged manifest SHA-256 = freeze pin `ebcf5ccb…a6a1`; carried Arm 1 copy SHA-256 = `1b92c7a1…c215`, identical to the graded original in `files/edge-case-gap/` (byte-copy, hash-verified at build time and re-verified by the notebook's setup cell at run time).
- **Synthetic smoke (`--stage smoke`, PASS, ~1 s):**
  - *Planted per-channel contrast:* synthetic object patches differing from road **only in B** → the scoreboard machinery recovers **B as the best channel, AUC 1.000**.
  - *Identical channels:* a distribution against itself → **AUC 0.500** (no phantom separation).
  - *Proxy classifier:* one synthetic feature set per state → **all five buckets land as designed** (fresh / packed / crusted / slush / ice).
  - *UNCLASSIFIED path:* an ambiguous feature set (matches no rule) and a no-match set both land **UNCLASSIFIED** — the never-forced path fires.
  - *Guards:* package pins verify from the smoke stage.
- **Stage 0 census run end-to-end on this VM's real CADC tree** (same layout as the PC's): **CENSUS_OK — 14/14 val drives**, frames and annotation frames agreeing per drive (100/100 … 73/73), **8 cameras + intrinsics parsed per date**, images 1024×1280×3 uint8. Two real seams were found and fixed by this desk run, recorded honestly: (1) the shipped `extrinsics.yaml` carries the matrices as nested `T_LIDAR_CAM00..07` lists (plus partial `T_LIDAR_00CAMERA` entries) — the parser now reads the direct entries authoritatively with the partial ones as fallback; (2) the projection convention is Lane 1's `(p − t) @ R` with an all-cameras search — an earlier draft's `camera_used`-only, direct-transform projection yielded 30/159 cuboids; **the corrected convention yields 2120/2120 Car/Ped/Truck cuboids projecting with a usable road patch on a 10-frame sample of val drive 2018_03_06/0001.**
- **Setup/machinery pattern:** follows the sibling builds' verified shape (same pins, same runner, same send-back discipline).

**Not desk-run** (the seam, stated plainly): Stages 1 and 2 on real CADC — the full scoreboard (every projected cuboid over ~1,324 val frames), the CLAHE re-measurement, the per-drive proxy classification, and the per-state grading. The desk VM holds the data, but those stages are hours of compute whose record belongs to the graded PC run; the machinery is synthetic-verified piece by piece, the census is verified end-to-end on the real corpus, and the projection seam is verified on real frames. The remaining seam is his run.

## Grade

**(b) — pieces checked, the seam between them untested.** Every carried component is verbatim from grade-(a) runs (Arm 1's residual stream — byte-identical, hash-pinned; Lane 1's projection — desk-verified at 2120/2120 on real frames); every new joint (patch statistics, AUC/d, the CLAHE implementation, the proxy rules and their UNCLASSIFIED path) is desk-verified on synthetic inputs as itemised above, and Stage 0 is run end-to-end on the real corpus. The end-to-end seam — Stages 1–2 over the frozen val partition — is his run. It becomes (a) when the run's JSONs land and are graded against TM-P1…TM-P5 and K-TM-1…K-TM-4.

## Limits

- **ISP fence (again, because it is the biggest one):** all camera-channel numbers are post-rendering numbers. They bound what a detector reading CADC-style rendered images could ever use; they do not bound the raw sensor signal.
- **Road patches are a proxy background.** A same-frame, same-band, shifted patch is road-*region*, not verified asphalt — it can contain snow, markings, or another object. Contamination biases separability **down** (toward 0.5), so named separations are conservative; absences are weaker evidence than presences.
- **Proxy states are not snow states.** The taxonomy partitions drives by sensor statistics; two physically different snow states can share a proxy bucket and one physical state can split across buckets. Per-state grades are grades against the proxy partition — the conceded limit is printed by the stage itself, in full, in every output.
- **Drive-level buckets, frame-level weather.** CADC drives are ~100 frames; a drive whose weather changes mid-drive is averaged into one bucket or UNCLASSIFIED. The taxonomy cannot resolve sub-drive state changes.
- **TM-P5's per-bucket intensity grade** depends on which buckets val actually populates; empty buckets report ungradeable rather than borrowing pooled numbers.
- **No animal claim of any kind** is made or measurable by this build: the animal is in the untouched test partition, and Arm 6's fur-vs-asphalt question additionally needs the 895 nm data recorded above.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
