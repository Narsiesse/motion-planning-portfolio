# Korean Boar Census — Dec 1, 2026

**Question (his, from the Feed clipping):** South Korea's National Institute of Biological Resources trained a boar detector on ~12,000 images for night drone patrol. Can we find some? The NIBR set itself is not public. Two public Hugging Face sets carry the Korean-wildlife trail — this census verifies what they actually contain, from the files themselves.

**Method:** both sets downloaded in full to this folder's `downloads/` (requests-based fetch after the environment's httpx decoder failed; a proxy drop mid-download was resumed from size-verified partials). Every check below ran on the downloaded files. Grade **(a)** — ran end-to-end here on the real files.

## Download reconciliation

| Set | Listed | Repo metadata (sum of file sizes) | Downloaded | Verdict |
|---|---|---|---|---|
| im-wali/korean_wild_dataset_test | 537 MB | 536,812,820 B / 3,009 files | 536,812,820 B / 3,009 files, 0 bad | **MATCH** |
| milorenus/mesdwaeji-1 | 56.6 MB | 56,551,868 B / 777 files | 56,551,868 B / 777 files, 0 bad | **MATCH** |

## Set 1 — im-wali/korean_wild_dataset_test

An AI Hub (aihub.or.kr) camera-trap export: 1,000 images, each with a YOLO `.txt` and a rich per-image JSON. Despite the name this set is attached to, **it contains no boar at all** — see check (c).

- **(a) Inventory — MATCH against `dataset_info.json`, MISMATCH against the web listing.** On disk: train 800 images + 800 label txts + 800 JSONs; validation 200 + 200 + 200 — exactly the counts `dataset_info.json` claims. The Hugging Face listing showed a *test* folder; there is none on disk — the splits are train and validation only. Pairing is perfect: every image has its txt and its JSON, no orphans either way.
- **(b) Label integrity — MATCH, with one flattening MISMATCH between layers.** All 1,000 YOLO txts parse: 1,000 boxes, every one class 0, 0 bad lines, 0 out-of-range, 0 empty files — exactly one box per image. All 1,000 per-image JSONs parse; all 1,008 JSON bounding boxes sit inside their image bounds. `metadata.jsonl` parses 1,001/1,001 lines and its 1,000 real records join the disk images 1,000/1,000 (the 1,001st record is uploader debris: a `.ipynb_checkpoints` copy of the first image, with an empty label). The flattening: the JSONs carry **1,008 annotations across two species**, the YOLO/metadata layer carries **1,000 boxes in one class** — the second animal in 8 frames, and the species distinction everywhere, is lost in the YOLO export.
- **(c) Classes — the headline: boar count 0.** JSON `category_name` counts: **inermis 1,006** — *Hydropotes inermis*, the water deer (고라니; the JSONs give family 사슴과, deer) — and **pygargus 2** — *Capreolus pygargus*, roe deer (노루). No class named or described as boar (멧돼지) exists anywhere in the set. The single YOLO class is named `inermis` in `sample.yaml`.
- **(d) Night / IR — direct from the files' own fields: 100% night, 100% IR.** Every per-image JSON states `day: "night"` (1,000/1,000) and `type: "IR"` (1,000/1,000). No sampling or inference needed.
- **(e) Dimensions — MATCH.** 1920×1080 for all 1,000 images; the JSON width/height fields and a PIL header pass over every file agree, 0 failures.
- **(f) Box sizes (class 0, YOLO):** median box = **4.02%** of frame area; **646/1,000 (64.6%) under 5%**; 0 under 1%; min 1.12%, max 37.2%. Small-in-frame animals, as a distant camera-trap subject should be.
- **(g) Licence — MISMATCH: the repo contradicts itself three ways.** README card metadata: **apache-2.0**. `dataset_info.json`: **"CC BY 4.0"**. Every per-image JSON's own licence field (1,000/1,000): **"Attribution-NonCommercial-ShareAlike License"** (CC BY-NC-SA 2.0, URL in the file). Recorded as stated, all three; the licence embedded in the data files themselves is the most restrictive of the three.
- **(h) PIL spot check — MATCH.** 40/40 sampled images open, verify, and load; the full 1,000-file header pass also ran clean.

## Set 2 — milorenus/mesdwaeji-1 (멧돼지-1, "wild boar-1")

A Roboflow-export YOLO set (filenames carry `.rf.` hashes; `report.txt` names the parent `DCON.v1i.yolov8`). This is the set that actually contains boar.

- **(a) Inventory — MATCH.** 387 images, each with exactly one paired label txt: train 267, val 76, test 44. Pairing perfect in all three splits, no orphans.
- **(b) Label integrity — MATCH on form, with a provenance caveat.** All 387 txts parse: 758 boxes, 0 bad lines, 0 out-of-range boxes, class ids all within `data.yaml`'s two names, 0 empty files. Caveat from the repo's own `report.txt`: *"Creation method: Labeling with pretrained model"* (2025-08-22) — the labels are machine-generated, not human-verified, by the set's own account. Cross-class twins are rare: only 9 of 700 boar boxes have an `Animal` box at IoU ≥ 0.9 in the same image.
- **(c) Classes — boar headline: 700 boxes in 385 of 387 images.** Class 0 `wild-boar`: **700 boxes**. Class 1 `Animal`: 58 boxes in 43 images (a generic catch-all riding along from the parent set).
- **(d) Night / IR — NOT DETERMINABLE from metadata; proxy says daylight colour.** The set has no day/night field anywhere and its filenames carry no time information. Proxy method (labelled as such): a seeded sample of 120 images, mean HSV saturation per image; saturation < 0.05 counts as grayscale-consistent (IR/night-style). Result: **1/120 grayscale-consistent**; median mean saturation 0.236; median brightness ≈117/255. By that proxy the set is overwhelmingly colour, daylight-style imagery — not a night set.
- **(e) Dimensions:** 640×640 for all 387 images (PIL header pass, 0 failures).
- **(f) Boar box sizes:** median box = **17.8%** of frame area — close-range animals; 98/700 (14.0%) under 5%; 2/700 (0.3%) under 1%; min 0.61%, max 99.5% (one boar filling essentially the whole frame).
- **(g) Licence — as stated: "other".** The README front matter declares `license: other` and the repo contains no licence file and no further terms. Recorded exactly; the terms are unspecified by the source.
- **(h) PIL spot check — MATCH.** 40/40 sampled images open, verify, and load; full 387-file header pass clean.

## BIB-fit verdict

Neither public set is the thing the clipping promised — the NIBR drone-boar imagery (aerial, thermal, ~12,000 frames) remains unreleased, and nothing here is drone or road data. What exists splits in two: **mesdwaeji-1** holds the only real boar labels (700 boxes), but it is small, 640×640, machine-labelled by its own report's admission, licence-unspecified, and — by the saturation proxy — a daylight colour set of close-range animals (median box nearly a fifth of the frame): the wrong shape for BIB's cell, usable at most as a boar-appearance prior, never as faint/night evidence. **korean_wild_dataset_test** is the mirror image: no boar in it at all, but 1,000 human-labelled, 1920×1080, 100%-night, 100%-IR frames of a small deer standing in the dark, two-thirds of its boxes under 5% of frame area — structurally the closest public cousin yet to "faint, still, rare at night," wearing the wrong species and a self-contradictory licence whose in-data terms are non-commercial. The verified-absence finding stands and sharpens: there is no labelled night boar corpus in public — there is a night *deer* corpus, and a daylight boar one, and the two have never been the same dataset.

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*
