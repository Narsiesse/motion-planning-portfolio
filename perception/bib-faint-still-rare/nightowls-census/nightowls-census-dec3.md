# NightOwls Dataset — Census (Dec 3, 2026)

Dataset: **NightOwls: A Pedestrians at Night Dataset** (Neumann et al., ACCV 2018) — University of Oxford (VGG) + Continental + Nanjing UST + MPI Informatics.
Census method: official site + download page read via the search index's crawl of those pages (crawled ~Dec 1, 2026), the ACCV paper (Oxford PDF), and the official About page. **No registration, no form submission, no download was performed.**

## ⚠ Headline finding: the official site is DOWN / domain parked today

- Live fetches on Dec 3, 2026 of both `https://www.nightowls-dataset.org/download/` and `https://nightowls-dataset.org/` return an **Active24 parked-domain page** (Czech hosting placeholder: "Tato doména je již obsazena…"), not the dataset site.
- The search index's copy of the real download page is from **2 days ago**, so the lapse is very recent — but as of today the official download route is **not reachable**. Everything below describes the official pages as last indexed; it could not be re-verified live today.

## 1. Official download route and what it requires

- Route: the Download page of the official site, `https://www.nightowls-dataset.org/download/` — per-split direct download links in two formats (PNG/JSON with Python loader; Caltech Pedestrians-compatible with MATLAB loader), plus an SDK at https://gitlab.com/vgg/nightowlsapi
- **Requirements: none found.** As indexed, the page presents the links directly with their sizes. There is **no form, no account/login, no institutional-email requirement, and no click-through agreement** on the page. The licence (below) is an agree-by-use licence printed on the same page: "Permission is granted to use the data given that you agree: …".
- The page also carries a "Dataset privacy notice" section (heading present in the crawl; its body text was elided in every indexed copy and could not be retrieved — gap noted, not filled in).
- Test-set ground truth is **not** distributed: the test split ships images + image IDs only; scoring is via a central evaluation/submission server.

## 2. Size and counts

Per-split sizes, exactly as printed on the official download page:

| Split | PNG/JSON (Python) | Caltech format (MATLAB) |
|---|---|---|
| Training images | **135 GB** (annotations 32 MB) | 121 GB (annotations 1.2 MB) |
| Validation images | **50 GB** (annotations 10 MB) | 49 GB (annotations 300 kB) |
| Test images | **100 GB** (image IDs 14 MB; no annotations) | 100 GB |
| **Total images** | **≈ 285 GB** | ≈ 270 GB |

Counts (paper / official About page):
- **279k frames in 40 sequences**, recorded at night across **3 countries** (Germany, Netherlands, UK), multiple seasons/weather.
- ~32k frames contain at least one annotated object; the remaining ~247k are background frames.
- Classes: **pedestrian, cyclist, motorbike rider** (objects taller than 50 px), each with bounding box + attributes (occlusion, pose, "difficult") + tracking ID across frames.
- The paper's Table 3 totals ≈ **281k annotated objects** across the splits. (A third-party Hugging Face mirror lists train 130,064 / val 51,848 / test 103,976 images — mirror numbers, labelled as such, not the official count.)

## 3. Licence terms (official download page, all five points)

Freely available to academic **and** non-academic entities for **non-commercial purposes** (academic research, teaching, scientific publications, personal experimentation). Permission is granted given that you agree:

1. The dataset comes "AS IS", without express or implied warranty; the University of Oxford accepts no responsibility for errors or omissions.
2. You include a reference to the NightOwls Dataset in any work that makes use of it (citation: Neumann et al., ACCV 2018).
3. **You do not distribute this dataset or modified versions.** Distributing derivative works is permitted only insofar as they are abstract representations (e.g. models trained on it, or additional annotations that do not directly include the data) and do not allow the dataset to be recovered.
4. **No commercial use** of the dataset or any derivative work (no licensing/selling the data, no use for commercial gain).
5. All rights not expressly granted are reserved by the University of Oxford.

Note: this is a bespoke Oxford licence, **not** a Creative Commons licence. (Third-party mirrors exist — e.g. a resized 384×384 Hugging Face copy and Roboflow subsets labelled "CC BY 4.0" — but point 3 forbids redistribution, so those mirrors are not an official route and their status under the licence is doubtful. Recorded as a fact, not used.)

## 4. What the images are

- **Resolution: 1024 × 640** (official About page metadata; corroborated by survey tables).
- **Colour RGB camera images**, distributed as **PNG** files (Python format) — an "industry-standard camera" per the paper/site. Survey literature uniformly classifies NightOwls as an RGB-camera dataset.
- **No RAW.** Nothing on the official site or in the paper offers RAW/Bayer/sensor data; the distributed product is rendered PNG frames only. (For BIB purposes: NightOwls is a *cooked*-image corpus — same fence as CADC's 8-bit PNG cameras, at higher resolution.)
- Frame rate: the camera's original rate is **16 fps**; the distributed dataset takes **every third frame → ≈ 5.33 fps** (official About page). The paper separately states a 15 fps frame rate with every frame manually annotated — the two figures sit side by side in the sources; the About page's 16 → 5.33 fps describes the distributed frames.

## Sources

- Official download page (sizes, formats, SDK, licence, privacy-notice heading): https://www.nightowls-dataset.org/download/ — via search-index crawl dated ~Dec 1, 2026; live fetch Dec 3, 2026 returns an Active24 parked page.
- Official About page (resolution, frame-rate sampling, volume): https://www.nightowls-dataset.org/about/
- Paper (counts, classes, attributes, evaluation server): https://www.robots.ox.ac.uk/~vedaldi/assets/pubs/neumann18nightowls.pdf
- Oxford Research Archive record: https://ora.ox.ac.uk/objects/uuid:48f374c8-eac3-4a98-8628-92039a76c17b
- SDK: https://gitlab.com/vgg/nightowlsapi
- Third-party mirror (split image counts only, not an official route): https://huggingface.co/datasets/hieupth/nightowls_384

## Gaps / unverified

- The **privacy notice body text** could not be retrieved (elided in indexed copies; live site parked).
- Whether the download links, once the site is reachable again, still serve directly (no gate) is verified only as of the ~Dec 1, 2026 crawl.
- No NightOwls-trained detector weights were part of this census (separate question; the Nov 28, 2026 census already found zero downloadable NightOwls-trained weights — that finding stands untouched).
