# FLIR census notebook v1 — build note (Dec 1, 2026)

**Deliverable:** `flir-census-v1.ipynb` (17 cells: 9 markdown, 8 code) in this folder.
**Governing plan:** Part 2 of `files/showpiece-staging/map-builds/dataset-fix-censuses-nov30.md` (§2.2, checks 1–7, in the plan's order). Built for after his shift, per his Dec 1 instruction ("get it ready for after the shift").

## What it does

Runs on his PC in `C:\content` under the prep-env Jupyter (stdlib only: `zipfile`, `hashlib`, `json`, `struct` + support modules — no downloads, no installs). Target: `C:\content\FLIR_ADAS_v2.zip` (~11.8 GB), **read-only** — it reads the central directory and streams only the annotation JSONs and up to 6 thermal TIFF headers; the archive is never extracted.

Each check carries its expected answer in a markdown cell before its code cell, plus a consolidated predictions cell up front:

1. **MD5 re-check** vs `3150533D3A712C598AA110D5513A1671` (streamed hash; the long pole, minutes on 11.8 GB).
2. **Inventory** from the central directory: counts by top-level folder and extension; annotation JSONs listed; thermal/RGB/video arms confirmed present.
3. **Class census** from the parsed COCO JSONs, per split. Headline: dog prediction stated in advance, **178 train / 12 val**; class count (15) read from the COCO `categories` arrays; car train ≈ 36,642 for scale. Dog is counts, never a rate.
4. **Night-frame share** only from a genuine per-frame day/night field in the archive's own metadata (COCO image records, tags, or a metadata JSON). Otherwise the verdict is **NOT DETERMINABLE** — no split manufactured from file or folder names.
5. **Channel check:** streams sample thermal TIFF headers and reads BitsPerSample directly, closing the published 14-bit-TIFF vs 16-bit-container discrepancy by measurement. Prediction on record: it reads 16.
6. **Baseline support** (§2.3 go/no-go read off check 3; no training).
7. **Writes `flir_census_summary.json`** beside the notebook and prints a one-block census record with a MATCH / MISMATCH / NOT DETERMINABLE verdict per check.

The fence is stated in the first cell and restated in the summary: **thermal is UNGRADEABLE on CADC; FLIR is a published-ceiling reference only; no FLIR number enters a frozen-test grade or a BIB arm grade.**

## Verification — VRG

- **Grade (a) for the notebook logic, ran here end-to-end.** The notebook's actual code cells were executed in order against synthetic archives mimicking the FLIR layout (fake COCO JSONs with known counts, a non-COCO Conservator file, hand-built TIFFs with real IFD structure). Three runs, 20 assertions, **all pass**: faithful archive (dog exactly 178/12, 15 declared classes, 16-bit TIFFs, no day/night field) → MATCH / MATCH / MATCH / NOT DETERMINABLE / MATCH / MATCH; same archive against the production MD5 → check 1 correctly **MISMATCH**; variant archive (dog 5/2, 14-bit TIFFs, a real `day_night` field) → check 3 MISMATCH, check 4 MATCH with the exact expected night share (5/16), check 5 measures 14.
- **Defect found and fixed by the smoke test:** the first build derived the class list from classes *with annotations*; the published "15 classes" is the COCO `categories` declaration. Fixed — class count now reads the categories arrays, annotation counts unchanged. The smoke archive (only 6 classes annotated) is what caught it.
- **Grade (b) for the artifact as a whole.** The seam against the real 11.8 GB archive is untested until he runs it: real FLIR member names and folder layout, real COCO JSON sizes in memory, and real TIFF IFD placement (the parser follows the header's IFD offset wherever it points, but that is proven only against synthetic IFDs). Two config values (`FLIR_CENSUS_ZIP`, `FLIR_CENSUS_MD5`) can be overridden by environment variable — that is how the identical notebook was smoke-tested; on his PC neither is set and the production defaults apply.

## Where the build differs from the plan's letter

- **Plan check 7** asks for a one-page census record filed beside the plan. The notebook produces the machine record (`flir_census_summary.json` + the printed record block); the prose one-pager is written from that JSON after his run, not by the notebook.
- **Plan check 2** ("confirm both annotation formats present"): Conservator files are detected **by filename only** and never parsed; COCO is confirmed structurally in check 3. If FLIR's Conservator files are named without the word "conservator", the format confirmation rests on check 3's COCO parse plus the check-2 file listing.
- **Plan check 5** ("sample stills and video frames, record per-format counts"): the sample is up to 6 thermal TIFFs spanning the archive's thermal TIFF list (stills and video folders as they appear), and format counts come from the central directory. JPEG headers are not sampled — the 8-bit cooked depth is not the disputed number.

## Run instructions (PC session)

1. Put `flir-census-v1.ipynb` in `C:\content`, beside `FLIR_ADAS_v2.zip`.
2. Start the prep-env Jupyter server from `C:\content` the usual way, open the notebook.
3. Run All. Expected wall time ≈ 1–1.5 h, nearly all unattended (check 1's hash is most of it).
4. Send back `flir_census_summary.json` (written beside the notebook) — the census gets graded and filed from it.

*“Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.”*

---

## RUN RECORD + CHANGE RECORD — Dec 1, 2026 (his PC run, summary filed as flir-census-summary-dec1.json)

Run executed end-to-end on the real archive in minutes (MD5 pass: 16.6 s). Verdicts as printed: check 1 MATCH · check 2 MATCH · check 3 MISMATCH · check 4 NOT DETERMINABLE · check 5 MATCH · check 6 MISMATCH.

**Diagnosis (Beulah, from the summary JSON): the fired gates were findings, in two parts.**

1. **Stale prediction (the plan's, carried into the notebook):** the expected answers (15 classes; dog 178 train / 12 val; car ≈36,642) were FLIR ADAS **v1** figures. The v2 archive declares the full 80-category COCO vocabulary, of which 16 classes carry annotations. Dog in v2 stills: **train 4 / val 0** (plus 42 in the video-test arm). Deer: train 8 / val 0. The 178/12 dog is gone from v2 — the data-poverty point stands, harder.
2. **Notebook defect (extraction seam):** the aggregation counts are correct and internally consistent (member counts reconcile exactly: 46,447 total by folder and by extension; image records 21,060 + 2,229 + 7,498 = 30,787 scanned), but the headline fields feeding checks 3 and 6 (dog.train, car_train, person counts) were extracted as 0 from a different path than the counts dict. Printed "dog train 0 / val 0" is wrong — measured is 4 / 0. Check 6's printed conclusion ("splits do NOT support the baseline") is **false as stated**: corrected counts are person train 85,485 / val 7,693 and car train 144,904 / val 14,418 — the person+car baseline IS supported. Dog remains counts-only per the fence.

**Corrected census results (from the counts, grade (a) as a run):** MD5 MATCH · inventory MATCH (46,447 members; thermal/rgb/video arms all present) · classes: 80 declared / 16 annotated · dog 4/0 stills (+42 video) · deer 8/0 · person 85,485/7,693 · car 144,904/14,418 (train counts aggregate the rgb+thermal arms — same scenes in two modalities) · night share NOT DETERMINABLE (no per-frame field in 30,787 records) · channel: stills thermal TIFFs 16-bit (video arm also carries 8-bit TIFFs) — the 14-vs-16 published dispute resolves to 16 for the stills pre-AGC channel.

**Fix queued (needs his approval, per the patch rule):** flir-census v2 — headline verdict fields read from the same counts dict the aggregator writes; expectations updated to v2-stated values with the v1 figures kept as the recorded stale prediction. Re-run is minutes.

---

## PATCH RECORD — flir-census-v2 (Dec 1, 2026)

**Deliverable:** `flir-census-v2.ipynb` (18 cells: 10 markdown, 8 code) in this folder. V1 is untouched and stays as the record. His approval for the patch was given Dec 1 ("Fix").

**Root cause, precisely.** Check 3's aggregator keys the `counts` dict by the category names read verbatim from the archive's COCO `categories` arrays — in FLIR ADAS v2 those are lowercase COCO names ("car", "person", "dog", "deer"). The headline extractions then read the counts with capitalized FLIR v1 names: check 3 used `counts["train"].get("Dog", 0)` and `.get("Car", 0)`; check 6 used `.get("Person", 0)` / `.get("Car", 0)` — the naming carried in the setup cell's (unused) `EXPECTED_CLASSES` constant from the Nov 28 v1 record. `Counter.get(name, 0)` swallowed every miss silently, so the verdict fields came out 0 while the counts table in the same summary held the real numbers. **Why the v1 smoke test did not catch it, stated plainly:** the synthetic fixtures' COCO categories were authored with the same capitalized v1 names as the lookups — fixture and code shared the stale assumption, so they agreed with each other and both disagreed with the real archive. The seam only opens when the archive's names differ in case from the lookup names; no fixture modelled that. It should have been caught: one fixture built from a real v2 file's categories array (lowercase) would have exposed it immediately.

**What v2 changes.**
1. **One extraction path.** A single case-insensitive reader, `count_of`, is defined in the setup cell; every verdict field in checks 3 and 6 (dog stills + video-test arm, deer, person, car) is read through it from the same `counts` structure the aggregator fills. The capitalized-name lookups are gone.
2. **Expectations updated to the v2 archive as measured** (stated in the Predictions cell): 80 classes declared / 16 annotated; dog 4 train / 0 val stills, 42 video-test; deer 8 / 0; person 85,485 / 7,693; car 144,904 / 14,418. The v1 figures (15 classes; dog 178/12; car ≈36,642) are preserved as the recorded stale prediction in a change-record markdown cell at the top of the notebook — not overwritten.
3. **Check 6's go/no-go** now rests on person+car volume only; dog is reported as counts and is not part of the gate. Check 6's summary entry also carries the person/car/dog figures themselves.
4. Checks 1, 2, 4, 5 are unchanged in behaviour (check 2's expected-answer text updated to the measured six-COCO-file reality). Stdlib only, read-only against the zip, same output file `flir_census_summary.json`. Assistance line byte-identical (verified programmatically against v1).

**Verification — VRG.**
- **Grade (a) for the patch logic, ran here end-to-end.** The v2 notebook's actual code cells were executed in order against synthetic archives, 33 assertions, **all pass**, across four runs:
  - *Faithful archive* (the real archive's exact 80 lowercase categories and exact per-split counts, 16-bit TIFFs, no day/night field): verdicts MATCH / MATCH / MATCH / NOT DETERMINABLE / MATCH / MATCH; every headline field equals the real counts (dog 4/0, video 42, deer 8/0, person 85,485/7,693, car 144,904/14,418); the written summary JSON confirms the same.
  - *Same archive against the production MD5:* check 1 correctly **MISMATCH**, check 3 still MATCH (check-1 behaviour preserved).
  - *Regression archive (new — the case that would have caught the defect):* lowercase COCO names, small non-zero counts (dog 7/3, car 123/67, person 45/9, dog video 5). Every verdict field and check 6's printed detail equal the aggregated counts exactly; check 3's verdict still **MISMATCH**es because the numbers differ from the predictions — the gate fires on values, the extraction is faithful.
  - *Defect reproduction:* v1 run against the regression archive reproduces the original seam on demand — counts hold dog 7 / car 123 while v1's headline fields read 0 and check 6 prints "person train 0 / val 0".
- **Grade (b) for the v2 artifact as a whole.** The seam against the real 11.8 GB archive re-closes only when he re-runs v2 on the PC (minutes, per the v1 run's timing). Until then the real-archive verdict fields rest on the v1 run's counts, which are grade (a) as a run and internally consistent.

**Run instructions (PC session):** same as v1 — put `flir-census-v2.ipynb` in `C:\content` beside the zip, prep-env Jupyter, Run All, send back `flir_census_summary.json`. Expected verdicts if the archive is unchanged: MATCH / MATCH / MATCH / NOT DETERMINABLE / MATCH / MATCH.

*“Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.”*

## CLOSURE — Dec 1, 2026, 14:53 EST (v2 re-run on his PC, photo-verified)

FLIR CENSUS RECORD from flir-census-v2.ipynb, all lines as predicted: check 1 MD5 MATCH · check 2 inventory MATCH (46,447 members) · check 3 classes MATCH (80 declared / 16 annotated; dog train 4 / val 0, video-test 42) · check 4 night NOT DETERMINABLE · check 5 channel MATCH (BitsPerSample [8, 16], stills 16-bit) · check 6 baseline MATCH (person 85,485 / 7,693; car 144,904 / 14,418 — splits support the baseline as designed). Headline fields now equal the aggregator's counts on the real archive — the extraction seam is closed where it opened. **FLIR census COMPLETE, grade (a).** Note: v2 writes the same summary filename (flir_census_summary.json) by design; the v1 summaries are preserved on the desk side (flir-census-summary-dec1.json + the v1 re-run copy he sent 14:49 EST).
