# Dataset-Fix Censuses — AODRaw (desk census) + FLIR Thermal (PC-session census plan)

Nov 30, 2026. Two desk-research deliverables for the BIB dataset-fix programme (Arm 9, Seat 2 — the least-processed-signal seat).

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

How this was checked: Part 1 re-read the two primary sources today (the AODRaw repo README and the RAWild repo README, both on GitHub, Nov 30, 2026) and carries forward the published numbers from the Nov 28 photon census (`files/edge-case-transfer/edge-case-photon-census-nov28.md`, §2 + §L2.6), where the AODRaw paper (arXiv:2411.15678) was read in full. Anything not confirmed from a primary source is marked **UNVERIFIED**. Part 2 is a plan, grounded in the Nov 28 censuses (§R9 of `edge-case-transfer-published-recipes-nov28.md`, §1.4 of `edge-case-prior-art-audit-nov28.md`); the data itself sits on Narsiesse's PC and cannot be read from the desk.

---

# PART 1 — AODRaw census

## 1.1 Headline

AODRaw is a real, downloadable, true-sensor-RAW object-detection dataset — and at full size it is **far too big for any disk we currently have**. The dataset's own repo prices its directories: the original images are **435 GB**, the downsampled RAW working set is **223 GB**, the sliced RAW set is **439 GB**. The download decision is therefore a storage decision first and a dataset decision second (§1.6).

## 1.2 What it is — verified from the repo and paper

- **True sensor RAW.** Images ship as `.ARW` files (Sony's RAW format) paired 1:1 with `.JPG` sRGB renders of the same captures — the RAW-vs-cooked pair is the dataset's whole design. RAWild's dial sheet records AODRaw as **14-bit** RAW. Fence carried from the photon census: the paper as read **never names the capture camera and never states which ISP rendered the paired sRGB** (a later third-party paper attributes a Sony α7 III — mention-grade only). The `.ARW` extension is visible in the repo itself; the camera model is not confirmed by any primary source.
- **Scale.** 7,785 images at 6000×4000, 135,601 annotated instances, 62 categories. Split 5,445 train / 2,340 test (7:3 per condition), 94,949 / 40,652 instances.
- **Conditions.** 9 combined light×weather conditions: daylight / low-light × clear / rain / fog (with co-occurring combinations). **6,504 of 7,785 images (83.5%) are adverse-condition.** Low-light is a named, tagged axis in the annotation files (each image carries a condition `tag`). There is **no winter/snow condition** and the scenes are an **indoor + outdoor mix, not driving-only** — this is an adverse-conditions benchmark, not a road dataset.
- **Classes.** 62 categories in COCO format. **Person is verified present** (it is category id 0 in the repo README's own annotation example). **No animal class appears in the paper or repo as read** (photon census, paper read in full Nov 28); the full 62-category list was not re-enumerated in this pass — the annotations file (§1.4) settles it definitively and is the cheap closing check before any download decision is treated as final. Pedestrian-side use is real; animal-side use is not on offer from this dataset.
- **One cooking step, stated honestly:** the paper's own benchmark protocol demosaics the Bayer RAW to 3 channels and applies gamma correction "for faster convergence" — even the RAW benchmark cooks one step. Any BIB run borrowing the protocol states this when it borrows it.

## 1.3 Size — verified from the repo README's own directory table

| Directory | Contents | Resolution | Images | Size (repo-stated) |
|---|---|---|---|---|
| `images` | Original RAW (.ARW) + sRGB (.JPG) pairs | 6000×4000 | 7,785 | **435 GB** |
| `images_downsampled_raw` | Downsampled RAW (the paper's default eval form) | 2000×1333 | 7,785 | **223 GB** |
| `images_downsampled_srgb` | Downsampled sRGB | 2000×1333 | 7,785 | **4.3 GB** |
| `images_slice_raw` | Sliced RAW patches | 1280×1280 | 71,782 | **439 GB** |
| `images_slice_srgb` | Sliced sRGB patches | 1280×1280 | 71,782 | **23 GB** |
| `annotations` | COCO JSONs (full, downsample, slice variants) | — | — | small (MBs) |

The repo's own guidance: directories can be stored selectively, and the downsampled/sliced forms can be regenerated from `images` with the shipped scripts — i.e. the 435 GB original is the master, everything else is derivable from it, and the downsampled RAW (223 GB) is the form the published benchmark actually grades at default settings.

## 1.4 How to obtain it — three routes, verified as routes

1. **Official repo (github.com/lzyhha/AODRaw).** Image directories download via **Baidu Pan or TeraBox** (no Google Drive link for the image directories); the **annotations** are additionally on Google Drive. Baidu Pan from Canada typically requires a Baidu account and is slow without one — route friction is real and priced into §1.6.
2. **The RAWild MultiRAW bundle (Google Drive) — the known shelf, verified.** The RAWild repo (github.com/I2WM/RAWild, read today) links a Drive folder `RAWild_Mutiraw`, and its data root is documented to contain `AODRaw_dataset` alongside `PASCAL_RAW`, `LOD_BMVC2021`, and `ROD_dataset` — AODRaw in the common loader layout RAWild's configs (`aodraw.py`, ResNet-50 and Swin-T) consume directly. The folder is public (listing read today). **The bundle's total size and the exact form of its repackaged AODRaw (full .ARW vs a processed working form) are UNVERIFIED** — the Drive listing shows folder names, not byte counts, and the README does not state them.
3. **Hugging Face mirror (`xinzwang/aodraw-raw`, gated agreement click-through).** Downsampled AODRaw as RAW `.npy` + sRGB JPEG in parquet, with the downsample annotations; card states CC BY-NC-SA 4.0, non-commercial. **Its total size is UNVERIFIED** (behind the agreement gate; not read today).

## 1.5 Licence — verified

- **AODRaw itself: CC BY-NC-SA 4.0, non-commercial use only.** The repo README's License section states the release is under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International licence for NonCommercial use only (the sentence is worded about "the code"; the repo carries a LICENSE file, and both HF cards catalogue the dataset itself as CC BY-NC-SA 4.0 — three concordant sources). BIB's non-commercial research use is inside these terms; redistribution of the data is not (share-alike + non-commercial), publication of our own code/models trained on it follows the ProbEn practice recorded for FLIR: release code and models, never the data.
- **RAWild's own terms (repo licence table, read today):** code **MIT**; detection checkpoints **CC BY-NC-SA 4.0**; the repackaged MultiRAW data is listed as **"Not stated"** — the bundle does not re-licence AODRaw; the original CC BY-NC-SA 4.0 terms are the ones that govern in substance.

## 1.6 Published numbers already on record (photon census, denominators attached)

From the AODRaw paper (Cascade R-CNN + ConvNeXt-T), carried from `edge-case-photon-census-nov28.md` §2/§L2.6 — do not cite without the denominator:

- sRGB detector row (AP overall / normal / low-light / rain / fog): **34.0 / 37.0 / 31.5 / 32.9 / 27.2** — the **sRGB 37.0 AP normal → 31.5 low-light** fall is the cooked pipeline's night price.
- The paper's RAW method row: **34.8 / 37.7 / 32.1 / 36.1 / 28.4**.
- **Gains against the sRGB detector: +0.6 low-light / +3.2 rain / +1.2 fog / +0.8 overall.** (The paper's own headline gains, +0.8 / +4.8 / +1.2, are measured against the weaker sRGB-pretrained→RAW-fine-tuned row — both statements are true; the record keeps the denominator attached.)
- RAWild's posted results on AODRaw (repo table, re-read today): AP50 **0.3623** (ResNet-50) / **0.4394** (Swin-T) — the buildable shelf's number to reproduce before improvising.
- Read plainly, as the photon census concluded: the RAW advantage in the best primary source is real, condition-dependent, and **single-digit** — largest in rain (+3.2), smallest in plain low light (+0.6). Any Seat 2 prediction gets written at that scale.

## 1.7 The download decision — priced, for Narsiesse to make

Storage facts (Nov 29 record): his PC had **~139 GB free** after the CADC cleanup; the RunPod `capstone` volume is **100 GB** and is reserved for the capstone/SSL chain. Against those numbers:

| Option | Size | Fits? | What it buys |
|---|---|---|---|
| Original `images` | 435 GB | **No** — not the PC, not the pod volume | The master; needed only to regenerate other forms or run the slice protocol |
| Downsampled RAW | 223 GB | **No** — not as the PC stands | The benchmark's own default working set (RAW half) |
| Sliced RAW | 439 GB | **No** | The alternative slicing protocol only |
| Downsampled sRGB alone | 4.3 GB | Yes | The cooked half only — a baseline, **not** the RAW-vs-cooked ablation |
| RAWild MultiRAW bundle | **UNVERIFIED** | Unknown until measured | AODRaw in RAWild's loader layout + ROD/LOD/PASCAL RAW in the same pull |
| HF downsampled mirror | **UNVERIFIED** | Unknown until measured | Downsampled RAW + sRGB, no Baidu/TeraBox friction |

**The exact decision:** do **not** start any AODRaw download yet. Two five-minute measurements come first (desk work, no download): (1) the HF mirror's file sizes, readable after the free agreement click on the dataset page; (2) the MultiRAW bundle's size, readable via the Drive folder's storage details or a size tool. Then the decision is one of:

- **If either working set is ≲ 100 GB:** download that one to `C:\content` beside the FLIR zip; no new hardware; Seat 2 has its data.
- **If both are larger:** the honest price of AODRaw is a **~1 TB external drive (~$100–130 CAD class)** to hold the 223 GB downsampled RAW (the benchmark's own form — not a compromise) plus the 4.3 GB sRGB half, living on the PC desk, not the pod.
- **The 435 GB original is not recommended at any current storage size** — nothing in Seat 2's design needs the slicing protocol, and the downsampled form is derivable benchmark-native data, not a lesser copy.

No download was started by this census. The decision, and the storage spend if it goes that way, is Narsiesse's.

## 1.8 UNVERIFIED list (Part 1)

- MultiRAW bundle total size; the repackaged form of AODRaw inside it.
- HF mirror total size.
- The full 62-category list (person verified; no animal class found in paper/repo as read — the annotations JSON closes this).
- Capture camera model (Sony α7 III is third-party mention-grade; the paper does not name it).
- Per-condition cell counts from the paper's Table 2 (totals verified: 7,785 images, 6,504 adverse; the cell-by-cell split was not re-extracted in this pass).

---

# PART 2 — FLIR thermal census PLAN (runs when a PC session opens)

Status of the data: `FLIR_ADAS_v2.zip` is **already downloaded on Narsiesse's PC in `C:\content`**, MD5-verified Nov 29, 2026. Nothing in this part needs a download, a registration, or a decision — it needs one PC session. This plan is the census that runs the moment that session opens, in order, with each check's expected answer written down in advance so a mismatch is a finding, not a surprise.

## 2.1 Already established — Nov 28 census facts (cited, not re-derived)

From §R9 of the published-recipes file (FLIR's own page + spec table read Nov 28, 2026) and §1.4 of the prior-art audit:

- Archive: `FLIR_ADAS_v2.zip`, **≈ 11.8 GB**; publisher MD5 **`3150533D3A712C598AA110D5513A1671`** (plus a 12-part checksum list); an independent Nov 21, 2026 verification reported 12/12 parts matching; **Narsiesse's own copy MD5-verified Nov 29**.
- Contents: **26,442 fully annotated frames, 520,000 bounding boxes, 15 classes** — Person, Bike, Car, Motorcycle, Bus, Train, Truck, Traffic light, Fire Hydrant, Street Sign, **Dog**, Skateboard, Stroller, Scooter, Other Vehicle. Still sets: 9,711 thermal + 9,233 RGB train/val images; video: 7,498 frames at 24 Hz with 1:1 thermal/visible match. Annotations in MS-COCO and Conservator JSON. Sensor: Tau 2, 640×512.
- **The dog class is the corpus's only animal class: 178 train + 12 validation annotations** (vs 36,642 train cars). The published record's behaviour is the finding: the ESANN 2021 benchmark deletes the class in print ("we choose not to use this label"), and the one printed dog AP anywhere is **0** (2019 fusion study, thermal-trained model tested on night RGB). At n=12 validation instances the class is a count, never a rate.
- Channels: thermal ships **uncooked beside cooked** — the FLIR spec table says **14-bit TIFF (no AGC)** beside 8-bit JPEG (AGC); FLIR's current v2 page describes **16-bit pre-AGC frames** included for stills and video. The two published wordings differ (14-bit TIFF vs 16-bit container) — recorded Nov 28 as a labelled discrepancy, not averaged. **The census closes it against the actual files (check 5).**
- Licence: **CC BY-NC-SA 4.0 — non-commercial research/education** (EU Connected Automated Driving catalogue + ProbEn, ECCV 2022, two concordant secondary sources; the binding text is what the registration flow presented). BIB's use is inside it. **No pretrained models are included** — the dataset is data only.
- Published ceiling (what "good" looks like on this corpus): N-AGC (ICCV Workshop 2025) — a learned 16-bit→8-bit tone mapper lifts FLIR **person AP50 75.33 → 90.1** and **car 77.23 → 86.3** against the standard AGC path; a staged GroundingDINO LoRA fine-tune posted on HF reaches AP **0.4318** (staged) vs 0.4137 (single fused run, posted as a failed experiment).

## 2.2 The census — checks in order

1. **Zip integrity re-check.** Confirm the file in `C:\content` is `FLIR_ADAS_v2.zip`, size ≈ 11.8 GB; recompute MD5 and match against `3150533D3A712C598AA110D5513A1671`. (Nov 29 verified it once; this is the standing re-confirmation before any work stands on the data — minutes, unattended.)
2. **Inventory without full extraction.** List the archive tree: still train/val folders, video folders, annotation files. Confirm both annotation formats (COCO + Conservator JSON) are present and the thermal/RGB/video arms all exist. Extract annotations and metadata only at this stage — images stay zipped until a check needs them.
3. **Class census from the actual annotation files.** Parse the COCO JSONs; count annotations per class per split. Expected answers, written in advance: 15 classes; **dog = 178 train / 12 val** (the Nov 28 figure — if the files disagree, the files win and the record gets corrected); person and car counts for scale (car train expected ≈ 36,642). Output: one counts table, filed with the census.
4. **Night-frame share.** Establish the day/night composition from whatever scene/time metadata the archive itself carries. If the archive carries no per-frame day/night field, record the night share as **not determinable from the data itself** and carry FLIR's published composition only as a labelled external figure — do not manufacture a split. (This is the one census question whose answer may honestly be "the data doesn't say.")
5. **Channel check — close the 14-bit vs 16-bit discrepancy.** Sample-open a small set of stills and video frames: record, per format present, the file counts and the actual bit depth of the uncooked thermal channel (14-bit TIFF vs 16-bit pre-AGC container), beside the 8-bit AGC JPEGs and the 8-bit RGB JPEGs. Expected: an uncooked thermal channel exists beside every cooked one; its container/bit depth as measured replaces both published wordings in our record.
6. **Baseline design confirmation (no training in the census).** Confirm the splits support the baseline in §2.3: train/val stills with COCO boxes for person + car at volume, dog present as counts. If check 3's counts match the record, the baseline is buildable as designed.
7. **Write the census record.** One page: integrity result, inventory, counts table, night-share answer (or its honest absence), channel verdict, baseline go/no-go. Filed beside this plan.

## 2.3 The simple baseline the data supports

A small detector (YOLO-class, or the posted staged-LoRA route) trained and graded **on FLIR's own train/val splits**, person + car as the graded classes, dog reported as counts only (n=12 val is ungradeable as a rate — the ESANN lesson, applied to ourselves). Two numbers come out:

- **Our cooked-path number** (8-bit AGC JPEG input) to stand beside the published standard-AGC ceiling: person AP50 75.33 / car 77.23.
- **The one BIB-shaped measurement FLIR supports:** the same detector fed the **uncooked pre-AGC channel** through a simple fixed tone map vs the cooked JPEG — the thermal cousin of the AODRaw RAW-vs-cooked ablation, on a corpus where a warm body makes its own photons. The published learned-tone-map ceiling for that comparison is person AP50 90.1 / car 86.3 (N-AGC); a fixed tone map will land below it, and the gap between the two is itself the measurement of what the cooking costs.

## 2.4 The fence — stated plainly

**Thermal is UNGRADEABLE on CADC. CADC has no thermal channel.** No FLIR number — ours or published — ever enters a frozen-test grade, a BIB arm grade, or a claim about the CADC cell. FLIR is a **published-ceiling reference**: it prices what thermal detection achieves on its own benchmark, it is a possible future fine-tune target on its own benchmark only, and its dog class is an exhibit about data poverty (178/12, deleted from the field's own benchmark), not a gradeable animal result. That is its whole job in the programme, and it is enough.

## 2.5 Estimated PC-session time

- Checks 1–2 (hash + inventory): ~10–15 min, nearly all unattended machine time.
- Checks 3–5 (annotation parse, night-share determination, channel sampling): ~30–45 min scripted, run at the desk in advance so the PC session is execution, not authoring.
- Check 7 (census record): ~15 min.
- **Total: ≈ 1 to 1.5 hours of PC-session time**, most of it the scripts running while other work proceeds. The §2.3 baseline itself is **not** in this estimate — it is a separate build (hours on the RTX 3050), proposed only after the census record exists.

---

## Sources

Part 1, read Nov 30, 2026: github.com/lzyhha/AODRaw (README incl. directory-size table, download table, licence section); github.com/I2WM/RAWild (README incl. resources table, data-root contents, licence table, posted results); the `RAWild_Mutiraw` Drive folder listing (names only, no sizes); huggingface.co/datasets/xinzwang/aodraw-raw (card). Carried from Nov 28, 2026: Li et al., AODRaw, arXiv:2411.15678 (full text) via `edge-case-photon-census-nov28.md` §2 + §L2.6; RAWild, arXiv:2605.05941.
Part 2, all Nov 28, 2026: `edge-case-transfer-published-recipes-nov28.md` §R9 (FLIR page/spec/terms) and §R12 (pre-AGC wording discrepancy; N-AGC numbers); `edge-case-prior-art-audit-nov28.md` §1.4 (dog class 178/12; ESANN 2021, arXiv:1909.13551); HF card `Ariazhao006/groundingdino-lora-flir-checkpoints` (staged AP figures).
