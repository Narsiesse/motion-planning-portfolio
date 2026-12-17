# Lane 1 — camera-only PC staging report

*Nov 30, 2026. Companion to `lidar-fencebreak-lane1-build-note.md` and
`lidar-fencebreak-lane1-gpu-addendum.md`. Purpose: the Lane 1 GPU run on
the user's PC stopped because the CADC tree does not exist at
`C:\content\cadc` (`Test-Path` returned False; every stage stopped on its
named stop). This staging is the camera-only subset of the frozen CADC
corpus that the Lane 1 script actually opens, laid out exactly as the
script expects its `--data-root`, so it can be placed at
`C:\content\cadc` and the run re-fired with no other change.*

*Verification grade of this staging: **(a)** — built from the frozen
corpus on this machine, every staged member CRC-verified against its
source, 45 members byte-compared, the script's own path logic re-walked
against the staged tree, and the script's drawcheck and smoke stages run
end-to-end against the staged tree (results in §5).*

## 1. What the script opens — read from `fencebreak_lane1_gpu.py`

The script reads **inside `labeled.zip` directly** (zipfile member reads);
no extracted folders are used or needed. Under `--data-root` it opens
exactly three kinds of path:

| Path | What is read |
|---|---|
| `<date>/<drive>/labeled.zip` | only members `labeled/image_{cam:02d}/data/{frame:010d}.png`, cam 00–07, frame = annotation frame index |
| `<date>/<drive>/3d_ann.json` | the whole file (cuboid annotations) |
| `<date>/calib.zip` | only members `calib/extrinsics.yaml` and `calib/00.yaml` … `calib/07.yaml` |

Which images are opened is decided by the script's own projection
geometry (cuboids from `3d_ann.json` projected through the per-date
calib; a camera image is opened only when a graded cuboid projects
visibly into it):

- **drawcheck** — 2018_03_06/0001 only: camera 00 at the frame with the
  most Car cuboids (frame 37).
- **smoke** — 2018_03_06/0001, frames 0–4: every (frame, camera) holding
  a projected Car/Pedestrian cuboid, plus camera 00 for all five frames
  (40 images).
- **val (Step 0)** — for each of the 14 val drives: every (frame, camera)
  holding a projected Car or Pedestrian cuboid. (Truck cuboids are
  projected for the geometry record but their images are never opened;
  the teacher runs only on the Car/Pedestrian key set.)
- **test0079 (Step 1)** — 2019_02_27/0079 only: the frames carrying the
  animal cuboid with `points_count >= 1` (the 26 visible frames), and
  within them only the cameras the animal projects into — see Finding
  F1 below for the label caveat on this stage.

Nothing else under the data root is touched: no LiDAR members, no
timestamps, no novatel data. The freeze manifest is passed separately
(`--manifest`) and already lives on the PC at
`C:\content\edge-case-freeze-manifest-nov27.csv`; it is not part of this
tree.

## 2. Finding F1 — the script's animal label does not match the frozen data (report, not a fix)

The frozen `3d_ann.json` for 0079 (SHA-256 verified against the freeze
manifest: `e4ac894183b9…`) labels the animal **`Animals`** (plural) —
84 cuboids, 140 total points, exactly **26 frames with
points_count >= 1**, matching the design's
`ANIMAL_VISIBLE_FRAMES_EXPECTED = 26` and the programme's record. The
programme's own CADC-trip grader maps `label == "Animals"` for its case
study. Both Lane 1 scripts, however, test `label == "Animal"`
(singular) in `stage_test0079` and in `frame_projections`.

Consequence, stated plainly: run as written against the frozen data,
Step 1 computes zero animal frames and stops **`ANIMAL_NOT_FOUND`**
before reading any test image (the marker is written first, per the
guard — so a fire-as-written would also spend the single touch's
marker; **do not fire test0079 until this is resolved**). The val,
smoke, and drawcheck stages are unaffected (their labels — Car,
Pedestrian, Pedestrian_With_Object, Truck — match the data verbatim).

This staging therefore carries 0079's images under the **design's
intent**: the 26 visible frames × the cameras the animal projects into
(64 images, computed from the frozen annotations + calib with the
script's own projection code, the true `Animals` label, and no test
image opened or decoded by the builder). If the label is corrected by a
recorded one-word change, the data is already in place; if it is not
corrected, the staged 0079 zip is simply never read. The script and
notebook were **not** modified by this staging task.

## 3. What was built

Tree at `lane1-pc-staging/cadc/` (goal root), mirroring the data-root
layout:

- 15 drive folders (14 val + 0079), each holding a **trimmed
  `labeled.zip`** — identical internal member paths, containing only the
  image members the script opens for that drive — and a byte-identical
  copy of `3d_ann.json`.
- 3 per-date **`calib.zip`** files (2018_03_06, 2018_03_07, 2019_02_27),
  each trimmed to the 9 members the script reads.
- The key sets were computed with the script's own functions
  (`load_calib`, `load_annotations`, `frame_projections`,
  `project_box`) imported unmodified — the staging contains what the
  script's geometry says it will open, not a hand-derived approximation.
  The val total, **9,929 images**, reproduces the build note's
  independently counted Step 0 denominator exactly.

### Census

| Drive | Partition | Frames | Images staged | Staged zip | Source zip |
|---|---|---:|---:|---:|---:|
| 2018_03_06/0001 | val | 100 | 781 | 1,279.5 MB | 1,359.7 MB |
| 2018_03_06/0005 | val | 100 | 800 | 1,297.8 MB | 1,348.5 MB |
| 2018_03_07/0006 | val | 100 | 800 | 1,327.4 MB | 1,374.5 MB |
| 2019_02_27/0016 | val | 100 | 768 | 1,293.4 MB | 1,406.9 MB |
| 2019_02_27/0022 | val | 100 | 800 | 1,367.0 MB | 1,423.6 MB |
| 2019_02_27/0025 | val | 100 | 800 | 1,336.4 MB | 1,393.0 MB |
| 2019_02_27/0037 | val | 58 | 380 | 692.1 MB | 872.1 MB |
| 2019_02_27/0040 | val | 100 | 794 | 1,299.0 MB | 1,365.3 MB |
| 2019_02_27/0043 | val | 100 | 726 | 1,210.5 MB | 1,389.4 MB |
| 2019_02_27/0044 | val | 100 | 760 | 1,269.1 MB | 1,395.8 MB |
| 2019_02_27/0049 | val | 100 | 587 | 933.0 MB | 1,327.5 MB |
| 2019_02_27/0050 | val | 73 | 560 | 888.0 MB | 966.5 MB |
| 2019_02_27/0072 | val | 97 | 776 | 1,238.5 MB | 1,292.2 MB |
| 2019_02_27/0080 | val | 96 | 597 | 962.9 MB | 1,286.9 MB |
| 2019_02_27/0079 | test | 84 | 64 | 107.5 MB | 1,204.8 MB |
| **Total** | | **1,437** | **9,993** | | |

- **Total staging size: 16,549,564,843 bytes (≈ 16.55 GB)** — the 15
  trimmed zips, 15 `3d_ann.json` files (≈ 1.4–30 MB each), and 3 calib
  zips (10,214–10,219 B each).
- Annotation files: 15 (one per drive, byte-identical to the frozen
  corpus copies). Calib: 3 files × 9 members.

### What was excluded

Per source `labeled.zip` (worked example, drive 0001; the pattern is
the same for all 15): all `labeled/lidar_points/*` members (103 files,
≈ 70 MB per drive, ≈ 1.05 GB across the 15), all
`labeled/novatel/*` members, every `timestamps.txt`, and every camera
image the script never opens — 1,463 of 11,392 val camera-frames and
608 of 672 test camera-frames. The 15 source zips total 19.41 GB; the
staging is 16.55 GB including annotations. The honest summary: the
saving versus copying whole zips is ≈ 2.9 GB, because the Step 0
denominator genuinely covers most val camera-frames — CADC val drives
are dense urban scenes with a graded cuboid projecting into nearly
every camera. The LiDAR exclusion is total, as designed: Lane 1 never
opens a point bin.

## 4. The shape the PC must end up with

```
C:\content\cadc\
  2018_03_06\
    calib.zip
    0001\labeled.zip + 3d_ann.json
    0005\labeled.zip + 3d_ann.json
  2018_03_07\
    calib.zip
    0006\labeled.zip + 3d_ann.json
  2019_02_27\
    calib.zip
    0016, 0022, 0025, 0037, 0040, 0043, 0044, 0049, 0050, 0072, 0080\
      labeled.zip + 3d_ann.json   (each drive in its own folder)
    0079\labeled.zip + 3d_ann.json
```

That is the whole requirement: the notebook's existing default
`--data-root C:\content\cadc` then resolves every path the script
constructs. No extracted `labeled\` folders, no other drives, no other
files.

## 5. Verification — what was run against this staging

1. **Path walk (grade a).** An independent checker re-ran the script's
   own path logic per drive — from the staged annotations and staged
   calib, and separately from the source inputs — and asserted: the
   required image key sets are identical from both sides; every required
   member is present in the staged zip; the staged zip contains nothing
   else; every staged `3d_ann.json` is byte-identical to source; every
   staged calib parses through the script's own `load_calib` (8 cameras
   + extrinsics per date). **All 15 drives + 3 calibs passed.**
2. **Content integrity (grade a).** Every one of the **9,993 staged
   image members** was CRC- and size-compared against its source member
   — all match. On top of that, **45 members** (first/middle/last of
   each drive, spanning all 15 drives) were read out of both zips and
   **byte-compared — all identical**.
3. **Drawcheck stage, live (grade a).** The shipped GPU script (a copy,
   run from a scratch folder so no build file was touched) ran
   `--stage drawcheck` against the staged tree: `frame 37 (187 Car
   cuboids), 43 boxes on camera 00` — the same frame the full-corpus
   desk drawcheck selected, proving staged calib + annotations + image
   reads compose correctly.
4. **Smoke stage, live (grade a).** The same script copy ran
   `--stage smoke` against the staged tree with the desk MegaDetector
   environment (PytorchWildlife 1.3.1, torch 2.7.1+cpu; teacher loaded
   from the pinned weights, SHA-256
   `daa6cd5d2e3fd52754889cd9c702f73c0349a8388318952e6eaf83e0667543e4`):
   **40 images, 38 detections at 0.2, 1,852 cuboids projected, 34 found
   at IoU 0.3** — identical on every graded count to the desk smoke run
   against the full corpus earlier today (38 / 1,852 / 34; only the
   wall time differs, 358.7 s vs 385.2 s). The staged tree is
   behaviourally indistinguishable from the full corpus for this
   script.
5. **Test-split discipline.** No test image was opened, decoded, or run
   through any model by this task. 0079's staged members were selected
   from annotations + calib geometry only and copied as opaque zip
   members; their contents were verified by CRC against the source zip,
   never by decoding. The run's own guard (val PASS + single-touch
   marker) still governs any use — and see Finding F1 before any
   test0079 fire.

## 6. Limits

- The staging answers the missing-data stop only. The PC environment
  fix (torch/torchaudio/torchvision aligned to 2.7.1+cu126 /
  0.22.1+cu126) is separate and already done on the PC.
- Finding F1 stands open: as written, Step 1 stops `ANIMAL_NOT_FOUND`
  on the frozen data. Resolving it is a script change and a decision
  for the director; this staging neither makes nor hides it.
- Transfer to the PC is not part of this task; nothing was uploaded
  anywhere. The tree is ≈ 16.55 GB.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## 7. Transfer pack (built Nov 30, 2026 — not yet uploaded)

The staging tree was packed for the move to the PC as a single
**uncompressed tar** with the top-level folder `cadc` (extract at
`C:\content` and the tree lands at `C:\content\cadc`, the shape §4
requires):

- Tar: `lane1-cadc.tar` (goal root), **16,549,601,280 bytes**,
  SHA-256 `48e2e1a95ad37f5a670f0eb4e1ce188f41fc98387f3996bf474b663bb8201f56`.
- Split into **40 parts** of 400 MB (419,430,400 B) in `lane1-parts/`:
  `lane1-cadc.tar.part-00` … `lane1-cadc.tar.part-38` at 419,430,400 B
  each, `lane1-cadc.tar.part-39` at 191,815,680 B.
- **Reassembly verified:** `cat lane1-parts/lane1-cadc.tar.part-* |
  sha256sum` = `48e2e1a95ad37f5a670f0eb4e1ce188f41fc98387f3996bf474b663bb8201f56`
  — identical to the tar's own hash.
- Nothing has been uploaded; the upload starts on the director's order.
  The label fix (Finding F1) was applied and verified before this pack
  was built — see the change record in the GPU addendum — but the pack
  carries data only; the fixed script travels separately.
