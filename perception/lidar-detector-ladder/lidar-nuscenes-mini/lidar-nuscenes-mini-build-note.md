Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# Rung 8 — the second dataset family: our detector, graded on nuScenes-mini

**What this is.** The stacking order's eighth rung. Every detector number the stack owns was graded on KITTI — one sensor (64-beam), one country, one annotation programme. This build runs the **rung 4 fullscale detector, as-is** (the checkpoint file the fullscale build produced, loaded and never retrained) over **nuScenes-mini** — a 32-beam sensor, Boston + Singapore, a different annotation programme — and grades it with the **unchanged Layer 3 accuracy machinery**. The only new code is the adapter between nuScenes' records and the grader's entry format.

**The claim fence.** Until this rung's numbers land on a real run, the detector is **"graded on KITTI"** and nothing more. The detector is not adapted to nuScenes in any way — no fine-tuning, no threshold picked from the new family (the sweep is printed as a diagnostic only). A measurable drop against KITTI is the **prediction**, stated in advance below; its size is the finding, not a failure.

**Files** (this folder):

| file | size | cells | role |
|---|---|---|---|
| `lidar-nuscenes-mini-local.ipynb` | 61,517 B | 22 | local edition (3050, prep-env) |
| `lidar-nuscenes-mini-colab.ipynb` | 59,994 B | 21 | Colab edition (T4) |
| `lidar-nuscenes-mini-build-note.md` | this file | — | the record |

Twin rule, as the family keeps it: **18 core cells byte-identical** between the editions (asserted programmatically at build time); only the wrapper cells differ — Windows/venv setup and work root locally, Colab setup and `/content` on the other side.

## The data, and how the schema was pinned

nuScenes-mini is **account-gated** (nuscenes.org registration + Terms of Use acceptance; licence CC BY-NC-SA 4.0). It was **not downloaded at build time** — see the verification grade below. The adapter was therefore built against the **documented schema, verified from the official devkit source** (read-only fetch of `github.com/nutonomy/nuscenes-devkit`, Nov 27, 2026):

- the thirteen tables and their fields (`nuscenes.py`): annotations carry **no** category field of their own — `category_name` is decorated through `instance → category`, and a `sample_data`'s channel through `calibrated_sensor → sensor`, exactly as the devkit does it; the notebook performs the same decorations;
- the transform path (`get_sample_data`): global → ego (translate by −ego_pose, rotate by the inverse ego quaternion) → sensor (translate by −calibrated_sensor, rotate by its inverse); quaternions are `(w, x, y, z)`;
- the box convention (`data_classes.py` `Box`): `size` is **(width, length, height)**; the footprint's x-extent is the length, y-extent the width — so the internal box is `[x, y, z, dx=length, dy=width, dz=height, yaw]`;
- the point files (`LidarPointCloud.from_file`): `.pcd.bin` is float32 reshaped `(−1, 5)` — (x, y, z, intensity, ring index) — of which the stack consumes the first four;
- the detection class mapping (`category_to_detection_name`), including its explicit exclusion of `personal_mobility`, `stroller` and `wheelchair` from pedestrian.

Mini's published composition: **10 scenes, 404 key frames**, archive ≈ 4 GB. Annotations exist only for key frames; the `sweeps/` tree is never read.

## The class mapping (fenced)

| stack class | nuScenes categories |
|---|---|
| **Car** | `vehicle.car` |
| **Pedestrian** | `human.pedestrian.adult`, `human.pedestrian.child`, `human.pedestrian.construction_worker`, `human.pedestrian.police_officer` |
| **Cyclist** | `vehicle.bicycle`, `vehicle.motorcycle` |
| **Ignore pool** (entered, never scored; a detection landing on one is excused — the Layer 3 taxonomy rule) | `vehicle.truck`, `vehicle.bus.bendy`, `vehicle.bus.rigid`, `vehicle.trailer`, `vehicle.construction`, `vehicle.emergency.ambulance`, `vehicle.emergency.police`, `human.pedestrian.personal_mobility`, `human.pedestrian.stroller`, `human.pedestrian.wheelchair` |
| **Not entered at all** (a detection there is a false alarm) | `movable_object.*`, `static_object.*`, `animal` |

Two taxonomy notes, stated rather than smoothed over: KITTI's Cyclist is the rider-and-bicycle as one box; nuScenes' bicycle/motorcycle boxes follow their own programme's convention — the class correspondence is the devkit's, and the imperfection is part of what the second-family number measures. And the ignore pool is the KITTI Van/Truck/Tram/Person_sitting rule carried across: the same physical object under a different programme's name is not a false alarm.

## The machinery

Byte-identical transplants from the delivered fullscale notebook (extracted by AST segment at build time, not retyped): `_bev_corners`, `_poly_area`, `_signed_area`, `_clip_polygon`, `bev_iou`, `poly_iou`, **`score_frame`** (greedy matching in detection-score order; the ignore pool; IoU bars 0.5/0.7), the `Detector` + `focal_loss` + `decode_boxes` (with CR1 NMS), and `pillarize`. Not carried: the KITTI-side plumbing that fed the grader there (`label_boxes` / `gt_entries`, which decoded prep rows) — the adapter supplies the identical entry format from nuScenes records instead. Inference per frame is the fullscale build's Part B path (pillarize → per-pillar features → decode once at the 0.05 floor, top-k 150); every grade is a threshold applied to that one decode.

**Fences carried into the grade:**

- **Forward-only range.** Labels whose footprint centre falls outside the KITTI point-cloud range (x 0…69.12 m, y ±39.68 m) are excluded from scoring and join the ignore pool — the Layer 3 range fence, unchanged. nuScenes annotates 360°; the detector has never seen behind the car, so roughly the rear half of each scene is out of scope **by construction**. The census counts it (scored-out-of-range is a recorded bucket, per class).
- **No difficulty subset.** KITTI's moderate pass has no nuScenes analogue; only the all-labels grade is computed. The machinery's `moderate` entry flag is carried as `True` to hold the entry contract, and the subset argument is never varied. Visibility tokens are counted in the census, never used as a filter.
- **No `num_lidar_pts` filter.** Annotations are graded regardless of their recorded point count — KITTI's labels are likewise a camera programme's annotations, and the range fence, not a point count, is the stated scope rule.

**The checker** (runs before any inference, in the notebook): (1) every adapted entry of the first frame and a stride across the rest is re-transformed from its raw record by quaternion algebra (`v' = q v q*`, cross-product form — a different code path from the adapter's matrices); centres must agree < 1e-6 m, footprints to IoU > 0.9999 (the F7 bar); (2) the grader against itself — polygon IoU vs box IoU < 1e-9 over 50 random box pairs, identical boxes 1.0, disjoint 0.0, and a hand-built frame through `score_frame` yielding exactly TP 1 / FP 1 / FN 1 / ignored 1; (3) the first point file must be a whole number of 5-float records.

**The checkpoint gate.** The run loads `lidar_detector_fullscale_checkpoint.pt` — searched in this build's work root, then the fullscale folder — and records its identity the family way (file SHA-256 + member digest over the sorted state dict). Absent checkpoint = named stop (`FULLSCALE_CHECKPOINT_NOT_FOUND`); there is no fallback detector, because grading a different detector would change the claim. If the rung 4 summary JSON is placed beside it, the side-by-side and the N2 anchor use its val grade; otherwise the anchor is the 300-frame run of record and the summary says so.

## Predictions — written before any run

For the delivered configuration (all 404 key frames, checkpoint as-is, 0.30 reference, IoU 0.5/0.7, all labels). The notebook grades them into its summary.

- **N1 — the census.** The official archive holds **404 key frames across 10 scenes**; scored in-range labels total **2,500–8,000** (the 360° annotation circle, cut by the forward range fence).
- **N2 — the drop is real.** Car recall at IoU 0.5 lands **at least 0.10 below** the KITTI anchor (rung 4 val if placed, else 0.492). Mechanisms, in expected order: 32 beams against 64, a different intensity/geometry regime, two new cities.
- **N3 — precision stays on the floor.** Car precision at IoU 0.5 **≤ 0.10** and decoded-per-label **≥ 10**: domain shift re-prices the flood, it does not cure it.
- **N4 — the ordering survives.** Recall at IoU 0.5 orders **Car > Cyclist > Pedestrian**.
- **N5 — the strict bar bites harder.** Car recall at IoU 0.7 **≤ 0.25** (300-frame KITTI: 0.169).
- **N6 — every frame scores.** All key frames produce a grade row — the cap-draw design never skips a frame, the standing contrast with the borrowed model's 115-of-300.

## Run instructions (complete, pre-checked)

**Prerequisites — all of them, before starting:**

- **Rung 4 must have run.** The detector graded here is its checkpoint file. No checkpoint, no run — the notebook stops at the gate and says so.
- **A nuscenes.org account** (registration + Terms of Use acceptance) — the mini archive cannot be fetched any other way. Only the **v1.0-mini** archive is needed (≈ 4 GB, `v1.0-mini.tgz`); the CAN bus expansion and the map expansion are **not** used by this build.
- **Disk:** local — ~15 GB free in `C:\content` (archive + extraction + outputs); Colab — the default disk is ample.
- **Time:** inference only, no training — 404 frames; expect minutes to tens of minutes on either machine.

**Getting the data (browser, by hand):**

1. Sign in at nuscenes.org → Download → **v1.0-mini** → download `v1.0-mini.tgz` (≈ 4 GB).
2. Do **not** extract it yourself unless you want to — the notebook accepts the archive as-is, or an extracted folder. Either way works; the layout gate verifies what it finds.

**Local edition (3050):**

1. Put `lidar-nuscenes-mini-local.ipynb` in `C:\content` and open it in Jupyter (the usual way — the notebook is the vehicle).
2. Run the setup cell (section "Local edition — Windows setup") once: it creates `C:\content\lidar_nuscenes_mini` and the shared `prep-env` venv if needed and installs Jupyter, numpy and torch 2.7.1 (cu126) into the venv (idempotent; the ~3 GB torch download happens only the first time — it is already installed from the earlier builds).
3. Place in `C:\content\lidar_nuscenes_mini\`: `v1.0-mini.tgz` (or the extracted dataroot folder), and `lidar_detector_fullscale_checkpoint.pt` copied from `C:\content\lidar_detector_fullscale\`. Optional: `lidar_detector_fullscale_summary.json` beside it (sharpens the side-by-side and the N2 anchor). If the checkpoint is left in the fullscale folder, the notebook finds it there on its own.
4. Relaunch the notebook server **from the venv** — kernel pinned to `prep-env` is not enough on its own (the F3/F6 lesson):

   ```
   cd C:\content
   C:\content\prep-env\Scripts\python.exe -m jupyter notebook
   ```

5. Reopen the notebook from that server and **Run All**.

**Colab edition:**

1. Download the notebook without opening it; Colab → File → Open notebook → Upload → Browse; pick `lidar-nuscenes-mini-colab.ipynb`.
2. Runtime → Change runtime type → **T4 GPU** (check this *before* Run All).
3. In the Files panel, create/open `/content/lidar_nuscenes_mini/` and upload `v1.0-mini.tgz` and `lidar_detector_fullscale_checkpoint.pt` (plus the rung 4 summary JSON if handy). The archive upload is the slow step (~4 GB).
4. **Run All** ("Run anyway" if prompted).
5. When it finishes, **download `lidar_nuscenes_mini_summary.json` promptly** (Files panel → the work-root folder → download) and attach it in chat — Colab reclaims idle runtimes and un-downloaded outputs are lost. The outputs zip (summary + per-frame CSV) is there too if wanted.

**If the run stops with `NUSCENES_LAYOUT_MISMATCH`:** that is the gate doing its job — the archive's layout differs from the documented schema this build was written against. Send the full message back as-is; do not work around it. (One known place it could fire on genuine data: the gate requires exactly one LIDAR_TOP key-frame record per sample, which is the dataset's own construction — if a future mini revision changed that, the message names the sample.)

## Triple-check record (Nov 27 standing rule)

1. **Desk smoke, zero error cells — grade (a) for the seam it covers.** The Colab edition was executed end-to-end by nbconvert on a **synthetic fixture** (a schema-exact dataroot generated for this build: 13 tables, 3 key frames, 19 annotations spanning scored / ignore-pool / unentered / out-of-range / zero-point cases, non-trivial ego poses and a rotated LIDAR_TOP calibration; boxes placed in the sensor frame and reverse-computed to global records by independent quaternion code). Detector weights for the smoke were a seed-7 random-init checkpoint minted by the delivered notebook's own model code (122,187 params — the architecture is the real one; the weights are not, and every smoke grade number is meaningless by construction). Results: **zero error cells**; the notebook's census matched buckets computed independently from the fixture's placed boxes exactly (Car 5 in / 2 out, Pedestrian 3, Cyclist 3, ignore pool 4); checker proof 1 re-derived the transform with worst centre error **8.61e-15 m** and worst IoU **1.000000**; the summary JSON and outputs zip were written; prediction booleans computed and recorded (N1 reads MISSED on a 3-frame fixture, as it must).
2. **Fresh-environment seam test — passed twice, plus the failure path.** The same execution ran in a **second empty directory** with the fixture in **archive form** (`v1.0-mini.tgz` in the work root; the notebook extracted and gated it itself): zero error cells, census exact. A third run with one table deleted stopped with the named message — `NUSCENES_LAYOUT_MISMATCH: missing table file v1.0-mini/sample_annotation.json` — as designed. Every file the run needs is either created by the notebooks or named in the instructions above.
3. **Instruction audit — done against the notebooks' own cells.** Local: the setup cell creates the work root + venv and installs the pins (this build needs no remotezip — nothing range-fetches); the kernel is pinned `prep-env` and the venv-server relaunch is stated in the setup section and above. Colab: T4 stated in the setup section and above, before Run All. Sizes stated from the dataset's published figures (archive ≈ 4 GB; 15 GB local free floor). The one dependency the instructions cannot supply — the nuscenes.org account — is named as a prerequisite, not discovered mid-run.

**The honest grade for the data path is (b): pieces checked, the real-data seam untested.** What is verified end-to-end is adapter + grader + notebook against a fixture that follows the documented schema exactly, with the schema itself read from the devkit's source. What has never touched this code is the **real archive**: a field the devkit decorates differently than documented, a table whose real records carry an unexpected shape, or a mini revision whose layout moved would surface only on the user's run — which is precisely why the layout gate fails loudly and by name. The rung closes to grade (a) both sides when the user's run returns its summary and the desk diff confirms the census (404 / 10) and the checkpoint's member digest against rung 4's record.

## Change records

- **CR1 (build time, fixture corrected — gate unchanged).** The layout gate's first firing was on this build's own fixture: the generator had left the `attribute` table empty, and the gate (every table a non-empty list of token-bearing records) refused it. The fixture was corrected — the real table is populated — and the gate kept as written: it caught a malformed dataroot before any user run could, which is what it is for.

## Limits, stated on the build

- Forward-only grading on a 360° dataset (above) — the rear hemisphere is out of scope by construction, counted, not hidden.
- The bicycle/motorcycle ↔ Cyclist correspondence is the devkit's mapping, not a measured equivalence.
- One dataset family is still one measurement: this rung produces the second-family number for the *detector*; it says nothing about tracking or prediction on nuScenes (no sequence grading is attempted — mini's key frames are 2 Hz samples, and no tracking claim is made).
- Verification grade (b) on the real-data seam until the user's run lands (above).
