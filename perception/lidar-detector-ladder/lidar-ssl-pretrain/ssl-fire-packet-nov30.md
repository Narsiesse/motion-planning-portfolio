# SSL fire packet — LiDAR SSL pretrain, full run on the A100 pod

*Nov 30, 2026. Companion to `lidar-ssl-pretrain-build-note.md` (the design, dials and §6 checks live there). This packet is the firing sheet for the full run: it rides the **same RunPod pod session as capstone session 3**, on the same volume, after the capstone Run All finishes.*
*Verification grade of this packet: **(b) — pieces checked, seam untested.** The notebook's machinery is grade (a) at desk-smoke scale (build note §6, reproduced digit-for-digit in a fresh folder); the full-geometry GPU seam closes only when this run lands.*

> **Amendment — Nov 30, 23:00 (route changes since this packet was written; the body below stands otherwise).**
> 1. **Fresh pod, not the session-3 pod.** Session 3 finished and the pod was stopped at 17:03. Tomorrow: deploy fresh on the same `capstone` volume (oeaq72umq9, US-MO-1) — A100 PCIe, $2.10/hr (the §5 rate reads $2.20; actual is $2.10). Everything in §4 after the staging lands applies unchanged; ignore "do not stop the pod between the two runs."
> 2. **Staging arrives by Drive parts + gdown, not a Jupyter upload** (the whole-zip upload failed twice, HTTP 500). As executed Nov 30, 23:19: the 8 parts sit in the Drive folder **SSL** (`1A_s53SyQqAuBsF-bhS4JDjknQgmL1Xzw`), shared Anyone-with-the-link / Viewer (verified by API — the multi-file share dialog only flipped part-00, so the folder flip is the one that counts). On the pod terminal: `pip install -q gdown`, then `gdown --folder https://drive.google.com/drive/folders/1A_s53SyQqAuBsF-bhS4JDjknQgmL1Xzw` (parts land in `/workspace/SSL/`), then `cat SSL/ssl-staging.zip.part-* > ssl-staging.zip` and verify SHA-256 = `09f224094ae3a873fd1337a98b30b54caa4ed01b97434cc477975a881c76bc1f` before `unzip`. Part IDs/sizes re-verified against Drive Nov 30, 22:56 — all 8 exact.
> 3. **Order on the pod (agreed Nov 30, 22:57): SSL → twin (pod variant) → capstone session 4.** After the SHA verifies and the zip unzips, the 8 Drive parts get deleted + trash emptied (frees 3.28 GB).

## 1. What the run is

The transfer arm (Arm 8) borrowed a nuScenes-trained detector and adapted it to winter CADC data through a whole dial sequence. This run asks the arm's last, most expensive question: **if no borrowed base matches our weather, can we build a better base ourselves?** The notebook pretrains the detector's own pillar encoder + BEV backbone on **unlabelled** winter LiDAR — the 4,323 CADC train-partition frames, labels never opened — using the BEV-MAE pattern: hide most of the bird's-eye map in blocks (70% of occupied cells, 20% of empty cells) and make the model reconstruct each hidden cell's point density and occupancy. After 30 epochs it exports a full detector checkpoint — the pretrained backbone under the borrowed head, head tensors byte-identical — which the arm's existing fine-tune step (`train_transfer.py --init`) later consumes. **This run does not fine-tune and does not grade detection.** It produces the artefact and grades the pretraining itself (M1, M2 below). The corpus fence is structural: the notebook verifies the freeze manifest's SHA-256 before touching data, builds its corpus from train drives only, and opens no annotation file anywhere.

## 2. Predictions — written before the run; misses stand

These are the build note §4 predictions, unchanged. The desk smoke already graded M1 at miniature scale (HELD) and M2 at miniature scale (**MISSED, standing** — model 1.168 vs baseline 0.886, ratio 1.317 against the 0.80 bar, on 6 held-out frames of the training drive). The full-run grades below are the ones this firing settles.

- **S1 (machinery, full run) — the notebook runs end-to-end; the last epoch's mean train loss is below the first epoch's; one checkpoint is written per epoch (30 files, `ssl-backbone.ep1…ep30.safetensors`); the export merge reproduces the base tensor table exactly: 420 tensors total, 120 vfe+backbone tensors replaced by the trained ones, 300 head tensors byte-identical, and the summary's merge field reads `trained` — not `dry-run`.** Any of these failing is a miss or a named stop (§7), never a quiet pass.
- **S2 (representation, full run) — on the 200 held-out train-tail frames, the model's masked-cell loss is ≤ 0.80 × the corpus-mean baseline's masked-cell loss on the same frames.** If S2 fails, the pretraining learned nothing measurable and S3 is expected to fail with it. The smoke-scale miss stands in the record; the full run (4,123 training frames × 30 epochs, held-out frames from other drives) is the grade that counts.
- **S3 (the arm question — NOT graded by this run) — after the arm's later LP-FT step at the frozen LR 0.0003, graded on val against the arm's non-SSL LP-FT configuration: Car IoU recall delta lands in [−0.02, +0.03]; Pedestrian distance-recall delta lands in [0.00, +0.05].** Basis: published SSL gains live at ~5% label fractions; we hold 4,323 labelled train frames, so the honest prior is the small end of the curve. Both deltas ≤ 0 is a named, reportable outcome: "SSL does not pay at 4,323 labels." This run's job is only to produce the checkpoint S3 grades.
- **S4 (the animal fence) — no animal recovery is expected or claimed from this line.** Any later frozen-test animal hit is reported as a surprise, never as a success criterion.

## 3. Desk staging — owed prep, before the pod session

The pod needs four inputs, and the CADC side must be **LiDAR-only**: the 47 train drives' full `labeled.zip` files total 59.5 GB, but the notebook only ever opens `lidar_points` bins — ≈ 3.2 GB. The staging tree below mirrors the notebook's default paths exactly, so on the pod one symlink (§4) makes the notebook run **unmodified, with no environment variables and no cell edits**. Run at the desk:

```bash
cd ~/workspace/goals/motion-planning-learning-portfolio
python3 - <<'EOF'
import csv, os, shutil, zipfile
rows = list(csv.DictReader(open('hidden_files/edge-case-freeze-manifest-nov27.csv')))
train = [(r['date'], r['drive']) for r in rows if r['partition'] == 'train']
assert len(train) == 47, len(train)
S = os.path.join('ssl-staging', 'ssl')
for date, drive in train:
    src = os.path.join('data/cadc', date, drive, 'labeled.zip')
    dst = os.path.join(S, 'data/cadc', date, drive, 'labeled.zip')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with zipfile.ZipFile(src) as zin, \
         zipfile.ZipFile(dst, 'w', zipfile.ZIP_STORED) as zout:
        for i in zin.infolist():
            if 'lidar_points' in i.filename and i.filename.endswith('.bin'):
                zout.writestr(i.filename, zin.read(i.filename))
os.makedirs(os.path.join(S, 'hidden_files',
            'edge-case-transfer-scratch/weights'), exist_ok=True)
shutil.copy('hidden_files/edge-case-freeze-manifest-nov27.csv',
            os.path.join(S, 'hidden_files/'))
shutil.copy('hidden_files/edge-case-transfer-scratch/weights/model.safetensors',
            os.path.join(S, 'hidden_files',
                         'edge-case-transfer-scratch/weights/'))
shutil.copy('files/showpiece-staging/map-builds/lidar-ssl-pretrain/'
            'lidar-ssl-pretrain.ipynb', os.path.join(S, 'lidar-ssl-pretrain.ipynb'))
print('staging tree built:', S)
EOF
```

```bash
cd ~/workspace/goals/motion-planning-learning-portfolio/ssl-staging && zip -r -q ../ssl-staging.zip ssl && cd .. && ls -la ssl-staging.zip
```

Expected: `ssl-staging.zip` ≈ 3.2 GB, containing `ssl/lidar-ssl-pretrain.ipynb`, `ssl/data/cadc/<date>/<drive>/labeled.zip` (47 LiDAR-only zips, internal paths unchanged), `ssl/hidden_files/edge-case-freeze-manifest-nov27.csv` (8,522 B), and `ssl/hidden_files/edge-case-transfer-scratch/weights/model.safetensors` (24,404,688 B).

## 4. Pod setup — line by line, after the capstone run finishes

Setting: the capstone session-3 pod is still running, volume `capstone` (oeaq72umq9, US-MO-1) mounted at `/workspace`, capstone kernel **Idle** and its outputs zip downloaded. **Do not stop the pod between the two runs** — that is the point of riding the same session. The staging upload (step 1) may be done while the capstone is still cooking; it does not disturb it. Do not open or run the SSL notebook until the capstone kernel is Idle.

1. In the pod's Jupyter file browser, upload `ssl-staging.zip` to `/workspace`.
2. Open the pod terminal and run:

```bash
cd /workspace && unzip -q ssl-staging.zip && ls /workspace/ssl
```

Expected: `data`, `hidden_files`, `lidar-ssl-pretrain.ipynb`.

3. Point the notebook's built-in default paths at the staging tree — one symlink, the same trick as the capstone's `/content`:

```bash
mkdir -p $HOME/workspace/goals && ln -s /workspace/ssl $HOME/workspace/goals/motion-planning-learning-portfolio && ls $HOME/workspace/goals/motion-planning-learning-portfolio/data/cadc
```

> **EXECUTION NOTE Nov 30, 23:37 (as run on the pod):** the link line actually sent in chat was a wrong variant (`…/motion-planning-learning-portfolio/files` as the link name, after `mkdir -p` of the portfolio dir itself), so the notebook's manifest read missed (`GOAL_ROOT/hidden_files/…` not found) and the run stopped at cell 2 — caught by photo, no training time spent. The line above is the correct one: the symlink IS the portfolio dir. If the wrong variant was created, remove it (`rm` the `files` symlink and the empty dirs) and run the line above, then verify `ls …/data/cadc` and `ls …/hidden_files/` before Run All.

Expected: the three CADC date folders (`2018_03_06`, `2018_03_07`, `2019_02_27`).

4. Verify the seat before spending a run on it:

```bash
python3 -c "import torch, safetensors, numpy; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
```

Expected: a torch 2.x version, `True`, and an NVIDIA A100 name. If `safetensors` fails to import, run `pip install safetensors` and repeat the check. If CUDA reads `False`, stop — redeploy on a GPU pod (§7).

5. In the Jupyter file browser, open `/workspace/ssl/lidar-ssl-pretrain.ipynb` (kernel: **Python 3**).
6. **Run All.** The first cells must print, in order:
   - `MODE: full | OUT_DIR: lidar-ssl-pretrain-out`
   - `freeze manifest SHA-256 verified: ebcf5ccbbbfff3ff …`
   - the census: train 47 drives / 4,323 frames, and `corpus = train partition only`
   - `frame index: 4323 | train 4123 | held-out (train tail, M2 only) 200`

   If any line differs, stop and report the exact line — do not let it run on (§7).
7. Leave it. An epoch line prints as each epoch lands: `epoch N/30: loss … (…s) — checkpoint written`. A silent notebook is a stopped notebook (§7).
8. When the final cell prints `DONE — summary written to lidar-ssl-pretrain-out`, download the outputs (§6), **then** stop the pod.

## 5. Runtime and cost

- **Runtime: ≈ 1–3 hours on the A100** — an estimate, not a measurement (basis: 4,323 frames × 30 epochs ≈ 130k frame-passes; the build note's bracket, scaled from BEV-MAE's published cost and the desk smoke's machinery pace). The per-epoch wall times in the summary replace this estimate with a measurement after epoch 1.
- **Cost: ≈ $2.20–$6.60** at the session's $2.20/hr A100 rate (the campaign record rounds this to ~$2–6). No separate deposit: it rides the capstone session's pod and balance.

## 6. What to send back, and what grading checks

Send back one file: **`lidar-ssl-pretrain-summary.json`**, from `/workspace/ssl/lidar-ssl-pretrain-out/` on the volume (download it through the Jupyter file browser, the Copy Download Link route if the drawer download fails silently, as in capstone session 2). The second output, **`ssl-detector-init.safetensors`** (~24 MB), **stays on the volume** — it is the fine-tune artefact, and the summary carries its SHA-256, so the file is pinned without moving it. The 30 per-epoch backbone checkpoints stay on the volume too.

Grading reads the summary and checks:

- `mode` = `full` and `device` = `cuda` (a `cpu` device line means the run went to the wrong seat — §7).
- Corpus block: 47 drives, 4,323 frames indexed, 4,123 trained, 200 held out, `labels_opened` = false.
- Dials block matches the shipped settings exactly: mask 0.70 / empty 0.20 / block 4 / epochs 30 / LR 1e-3 / batch 8 / seed 20261127. Any difference means a dial moved without a record.
- **S1:** `M1_machinery.held` true; `tensors_total` 420, `tensors_replaced` 120, `head_identical` true, `merge` = `trained`; history holds 30 epochs.
- **S2:** `M2_representation.ratio` against the 0.80 bar; held or missed, the grade stands as printed.
- Runtime: the 30 `wall_s` values sum to the run's measured cost, replacing the §5 bracket.
- S3 stays marked "awaiting the arm's LP/LP-FT runs" — it grades later, on val, in the arm's step. S4 stands as the fence.

## 7. Named stops and failure signatures

The notebook stops itself, by name — never work around a named stop; report it exactly as printed.

- **`FREEZE_MANIFEST_MISMATCH`** (freeze gate, before any data is touched) — the staged manifest's digest differs from the frozen record `ebcf5ccb…a1`. The split on the pod is not the frozen split. Re-stage; do not edit the expected digest.
- **`TRAIN_CORPUS_SHAPE_MISMATCH`** — the manifest's partitions do not give 47 drives / 4,323 train frames. Same response: re-stage, report.
- **`CADC_DRIVE_NOT_FOUND: <date>/<drive>`** — a train drive has neither an extracted folder nor a `labeled.zip` in the staging tree. The staging build or the upload is incomplete.
- **`CORPUS_FRAME_COUNT_MISMATCH`** — the staged bins index to a count other than 4,323. Staging incomplete or corrupt.
- **`MERGE_SHAPE_MISMATCH: <tensor>`** (export cell) — a trained tensor's shape disagrees with the base checkpoint's table.
- **Merge reads `dry-run` in a full run** — the export did **not** use the trained backbone (its shapes failed the base table). Treat the run as failed even if every cell completed; send the summary back as the evidence.
- **CUDA `False` at step 4, or a first-epoch wall time in the thousands of seconds** — the notebook falls back to CPU silently; on CPU this run is days, not hours. Stop the run, redeploy on an A100 pod, refire.
- **Output stalls with no new epoch line** — a silent notebook is a stopped notebook. Per-epoch checkpoints preserve everything but the interrupted epoch; there is **no automatic resume** — the honest default at this scale is a re-run from scratch, and the stall itself is reported with the last epoch line printed.

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## GRADE — Dec 1, 2026, 03:05 EST (Beulah, from the returned summary, filed byte-exact beside this packet)

- File checks: mode `full` ✓ · device `cuda` ✓ · corpus 47 drives / 4,323 indexed / 4,123 trained / 200 held out / `labels_opened` false ✓ · dials exact (0.70 / 0.20 / 4 / 30 / 1e-3 / 8 / seed 20261127) ✓ · epoch losses match his in-run photos digit-for-digit (ep1 0.8380, ep10 0.6842, ep17 0.6484) ✓.
- **S1 (machinery) — HELD.** 30 epochs, loss 0.8380 → 0.6170, one checkpoint per epoch; merge `trained`, 420 tensors total, 120 replaced, head byte-identical.
- **S2 (representation) — HELD.** Held-out train-tail masked-cell loss: model 0.5665 vs corpus-mean baseline 1.0061 → ratio **0.5631** against the 0.80 bar. The desk-smoke miss (1.317, 6 frames) stands in the record; per §2 the full run is the grade that counts.
- **S3 — open by design**, awaiting the arm's LP/LP-FT runs on val at the frozen LR 0.0003. **S4 fence stands** — no animal recovery claimed.
- Measured runtime: 11,336 s ≈ **3.15 h** of training wall time (replaces the §5 bracket).
- Artefact: `ssl-detector-init.safetensors` stays on the volume, SHA-256 `b72bbee7fe3d0e9f5655d91297544b54f325f73674ddb954af476a3cd7ec78d8`.

**SSL pretraining CLOSED, grade (a)** — ran end-to-end on the A100 pod, output in hand, graded against the pre-registered predictions.
