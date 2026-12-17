# BIB Risk Map — BUILD NOTE: hotspot prior over a known route (place as data)

**Date:** Dec 1, 2026. **Status: BUILT, desk-checked, NOT RUN by him.** Built under the Dec 1, 17:22 EST ruling (NOT PAUSE — DO; every parked/frozen status deleted).
**Governing spec:** `files/edge-case-research-plan-nov27.md` Arm 7 (read in full) + response ladder `files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md` §R13.6 / §R13.3 / §R13.2.
**Deliverable:** `bib-riskmap.ipynb` (19 cells, 10 code) + `code/bib_riskmap.py` + `LICENCE-AWW.md` + `ontario-route-observations-template.csv`, in this folder.

---

## Run instructions (read all of this before starting)

**Prerequisites:**

- The **whole package folder** sits on the PC as ONE folder (suggested `C:\content\bib-riskmap\`), containing `bib-riskmap.ipynb`, `code\bib_riskmap.py`, `LICENCE-AWW.md`, `ontario-route-observations-template.csv`, this build note (reference), and a `data\` subfolder built in step 1.
- **Python with numpy** — the prep-env Jupyter pattern from the sibling builds: from the package folder, `C:\content\prep-env\Scripts\python.exe -m jupyter notebook`, kernel **prep-env**. No GPU, no other dependencies, no downloads inside the notebook.
- **Time:** machine ~1 minute total (52k records, pure numpy/stdlib). His time ~10 min.

**Steps (one at a time):**

1. **Download the dataset (once, ~2.7 MB total, 9 files)** into `data\`, keeping the exact filenames. Source: Government of Alberta, *Alberta Wildlife Watch animal carcass records*, Open Government Licence – Alberta. Base URL pattern: `https://open.alberta.ca/dataset/3fe2eb9a-1398-4198-be6a-cd0a940385e7/resource/<resource-id>/download/open-data-aww-<year>.csv`
   - `open-data-aww-2017.csv` — resource `21c14221-1c0c-4ab7-bccf-3a2eb76fd410` — 144,255 bytes — SHA-256 `77ed9cea…a8911`
   - `open-data-aww-2018.csv` — resource `da9738f2-b36e-444b-b780-a1429a475fb9` — 197,669 bytes — SHA-256 `9791a3d1…ca970`
   - `open-data-aww-2019.csv` — resource `0ed71feb-35c2-4205-b04b-75eeb6b67e83` — 250,875 bytes — SHA-256 `44defcf4…eca81`
   - `open-data-aww-2020.csv` — resource `a6d70c3b-a26b-4761-9f46-b89336690c0e` — 309,978 bytes — SHA-256 `b928cb07…ffc20`
   - `open-data-aww-2021.csv` — resource `ee2e4e32-a8ee-4d5b-a3af-0ff277e559f9` — 360,018 bytes — SHA-256 `22541027…7a214`
   - `open-data-aww-2022.csv` — resource `b9c3a074-fbc4-4bbe-9dfa-3b1f7d5d0e1e` — 351,760 bytes — SHA-256 `661ed425…8c25`
   - `open-data-aww-2023.csv` — resource `c62f1038-9758-465e-b436-176056185396` — 385,286 bytes — SHA-256 `3b273a23…63c`
   - `open-data-aww-2024.csv` — resource `a39a177b-7521-4177-a896-b1acab8bbcb2` — 342,253 bytes — SHA-256 `ab87e0f4…7571`
   - `open-data-aww-2025.csv` — resource `a1ddc795-3cc5-42dc-b710-fb8d476fd413` — 390,506 bytes — SHA-256 `d3995b22…ebe9`
   (2016 is also published; this build does not use it — pre-registered exclusion, partial ramp-up year.)
2. Open the notebook in the prep-env Jupyter server; run the **setup cell** — it must print `PACKAGE OK`, `LICENCE OK`, `DATA OK`, `SETUP OK`.
3. Run the **environment check** cell (numpy must read OK).
4. Run the **machinery cell** — check the printed corridor, bars, and bands against this note.
5. Run **Stage 0 — census**, then the **census verdict** cell. Send back the printed tail.
6. Run **Stage 1 — build**, then **Stage 2 — grade**, then the **verdicts** cell. Send back the verdicts output + the `run-output` JSONs/CSVs.
7. Run the **Ontario stage** (reports TEMPLATE ONLY until his observations file exists — that is the expected output, not an error), then the **send-back** cell.

**Named stops** (setup raises `STOP: <NAME>`; the companion exits non-zero and the runner cell reports it): `PACKAGE_INCOMPLETE` · `LICENCE_MISSING` · `DATA_NOT_FOUND` (missing files or missing years) · `YEAR_LEAKAGE` (held year in the train split — voids the grade) · `ONTARIO_SCHEMA` · `STAGE_FAILED`.

---

## Data census (Dec 1, 2026 — sources read, not guessed)

**Alberta Wildlife Watch (AWW) — PRIMARY, picked.** Government of Alberta open data (dataset page read on open.canada.ca / open.alberta.ca, Dec 1, 2026). Annual CSVs 2016–2025, one direct-download file per year, no account, no request process. **Licence: Open Government Licence – Alberta** — one licence for the whole dataset (attribution text in `LICENCE-AWW.md`). Fields (verified on the pulled files): exactly five — `Month Observed, Year Observed, Species, Latitude, Longitude`. Sample pulled at build time: all ten annual files, 2,748,912 bytes total, 52,285 records; **geocoded share 100%**; species led by White-Tailed Deer (15,908), Mule Deer (13,001), Coyote (3,952), Moose (3,507). No hour field, no highway field — corridor assignment is spatial, and the darkness tier is calendar-level (stated in the notebook, not papered over).

**California CROS — rejected as primary.** Largest US system (>345,000 observations; median locational accuracy ~13 m; species ID ~97% — Road Ecology Center / CROSPlan pages read). But bulk access is account-gated: registered users download *their own* observations as CSV/JSON; the full point set moves through CROSPlan planning areas or by contacting the Center to collaborate. Contributors retain copyright in their work/images, released under a Creative Commons 3.0 attribution licence — attribution is per-contributor, not one dataset licence. US data, gated route, fragmented licence: a good second source, not the primary.

**iNaturalist roadkill projects — rejected as primary.** Route exists (iNaturalist API; GBIF export), but the licence is **per observation**: only research-grade observations licensed CC0 / CC BY / CC BY-NC are exported to GBIF (weekly), the default observation licence is CC BY-NC, photos are licensed separately and may be all-rights-reserved, and coordinates can be obscured. Any bulk pull is a licence-filtering exercise with silent holes where observers chose restrictive terms — the opposite of AWW's single clean licence. Coverage is also observer-driven (where people walk/drive with the app), not route-systematic.

**Pick + reasons:** AWW wins on all three pre-registered criteria — licence (single dataset-wide open licence vs gated/per-observation), availability (anonymous direct CSVs, all years, today), geocoded point quality (100% of 52,285 records carry lat/lon) — and it is Canadian and truck-route relevant. The expected pick survived verification.

## Corridor pick (from the data, not from fame)

Desk census projected all 52,285 records onto candidate Alberta corridors (0.5 km buffer). Alberta Highway 3, **Lethbridge → Crowsnest Pass (Coleman)**, won by density: **777 records inside the corridor (646 train 2017–2024, 131 held-out 2025) over 138.3 km** — vs Highway 2 Calgary–Edmonton 431, Highway 16 Edmonton–Hinton 226, Highway 1 Calgary–Banff 87 at the same buffer. Corridor species: Mule Deer 358, White-Tailed Deer 250, Striped Skunk 38 — the plan's collision geometry (deer class + the small dark quadruped family) on one road. Corridor month peak: November (134) — the §R13.3 calendar shows up in the raw counts before any modelling.

## What was built

- **Prior** (train 2017–2024 only; split guard raises on any held-year contamination): per 1 km segment, score = train density × severity (1 + large-animal share; large = deer/moose/elk). Month priors shrink month density toward the annual prior (weight n/(n+20)). **Tiers actually computed:** Tier-1 density, Tier-1 species severity, Tier-1 seasonal multiplier + the §R13.3 calendar (night 20:00–09:00 window, May–Jun + Nov–Dec peaks) applied in the behaviour table. **Not computed, stated:** per-record hour×darkness (AWW has no hour field), forest/edge, traffic volume, fence ends, all Tier-2 layers — none of those fields exist in AWW.
- **Rung-0 behaviour table** (the consumer output): Band A (top decile) → **70 km/h** at night in peak season — stopping 84.2 m human/dry (**41.4 m bought** vs 90 km/h), impact at 30 m machine detection 56.6 km/h (**25.9 km/h removed**), **18.7 points of energy share removed** on top of the 90 km/h machine row. Band B (next 15%) → 80 km/h (21.7 m bought, 12.5 km/h removed). Band C → 90 km/h, no change. All conversions from §R13.2's named assumptions (human delay 1.9 s, machine 0.7 s, dry 4.0 m/s²), reproduced by the smoke stage.
- **Grade** (held-out 2025, pre-registered): RM7-P1 capture ≥ 33% (headline) · RM7-P2 AUC ∈ [0.70, 0.90] · RM7-P3 month-conditioned ≥ annual · RM7-P4 November share ≥ 1.5× uniform. Kills K-RM7-1 (< 20% capture), K-RM7-2 (leakage), K-RM7-3 (< 50 held points) wired as verdicts.
- **Ontario placeholder:** `ontario-route-observations-template.csv` (date, time, lat, lon, route_km_description, species_class, state [alive/dead/on-road], source) + a notebook stage that ingests `ontario-route-observations.csv` when it exists and merges it as a dot layer at weight **0.5, labelled "driver observation, uncalibrated"** — never pooled silently with agency records. **Ontario paragraph, plain:** Ontario publishes no public point-level wildlife-collision data — ORSAR releases aggregate tables only — so the Ontario layer cannot start from a provincial download the way the Alberta layer did; it starts from his own route observations (his drives, 511, citizen pins), accumulated one row at a time in the template. That is a fact about the province's data, not a hold on the arm — the Alberta build above stands as the arm's graded deliverable.

## Desk checks actually run (Dec 1, 2026)

- **Notebook validity + syntax:** `nbformat.validate` passes (19 cells); all **10 code cells py-compile clean**; companion py-compiles clean.
- **Synthetic smoke (`--stage smoke`, PASS):** response-currency conversions reproduce §R13.2 (51.0 m @ 50 km/h, 66.4 m @ 60, 125.6 m @ 90 human/dry; 30 m machine impact from 90 km/h = 82.5 km/h at 84% energy; from 70 km/h = 56.6 km/h, 65% energy remaining); planted hotspot segments 60–62 recovered inside the top decile of a synthetic corridor; split partition year-disjoint by construction and the leakage guard path exercised; corridor projection sanity (first waypoint at ~0 distance).
- **Schema census on the real pulled sample (census, not a grade):** 52,285 records, 5 fields, years 2016–2025, geocoded share 1.000; corridor counts as above; per-file size + SHA-256 recorded in the run instructions and in `census.json` at run time.
- **Fresh-environment seam test (PASS):** the package was copied to an empty folder with only the step-1 data files added, and **the notebook itself was executed end-to-end there** — setup, census, build, grade, Ontario, send-back all ran; outputs written. Desk preview of the grade on this sample (the record is his run; a diff is a finding): capture **0.618** (P1 PASS), AUC **0.888** (P2 PASS, near the band top — see limits), month-conditioned capture **0.512 < annual (P3 FAIL — stands: the shrunk month priors dilute the annual ranking on this corridor)**, November share **0.168** (P4 PASS), no kills fired.

## Limits (named on the build)

- **Reporting effort is the standing suspicion:** AWW records are found carcasses reported by crews and the public; the same routes get driven the same way every year, so spatial persistence (and the AUC near 0.89) partly measures reporting routine, not only animal risk. RM7-P2's band top exists for exactly this reason.
- **Carcasses ≠ collisions, and both undercount:** reported crashes undercount kills ~5–10× (plan, Arm 7) — the map is a floor, not a ceiling. Scavenger removal and off-road deaths are invisible to it.
- **The corridor polyline is a town-to-town approximation** of Highway 3; real curves between waypoints can leave the 0.5 km buffer, dropping records conservatively rather than misassigning them.
- **No hour field** in AWW: the darkness overlap is calendar-level (§R13.3), never per-record. AWW segment scores say *where and which month*, not *which hour*.
- The Rung-0 speeds are a prior attached to a segment, priced by §R13.2's physics — not a driving instruction for any specific night, load, or road state.

## Grade

**(b) — pieces checked, the seam between them untested (by him).** The machinery is synthetic-verified, the response-currency conversions reproduce the governing table, the schema census ran on the real pulled sample, and the notebook executed end-to-end on that sample in a fresh folder at build time. It becomes (a) when his run's `run-output` lands and is graded against RM7-P1…P4 and K-RM7-1…K-RM7-3 — including the desk preview's P3 failure, which stands until his run says otherwise.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.
