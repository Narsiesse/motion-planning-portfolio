#!/usr/bin/env python
r"""lidar-detector-fulltrain-run.py - script vehicle for
Layer 7 notebook 3 (full train + Layer 3 grade).

Generated from lidar-detector-fulltrain-colab.ipynb: the
core cells verbatim, in order (the Colab environment
cell is replaced by the plain BASE setup below). Run
with an interpreter that has torch + numpy:

  Colab:  python -u lidar-detector-fulltrain-run.py
  PC:     C:\content\prep-env\Scripts\python.exe -u lidar-detector-fulltrain-run.py

BASE defaults to ./lidar_detector_fulltrain next to this
script; override with the LDF_BASE environment variable.
The prep artifact (lidar_detector_prep.npz) must sit in
BASE. Training checkpoints after every epoch into BASE;
a re-run resumes (FT_NO_RESUME=1 forces a fresh start;
FT_EPOCH_CAP=N stops after N epochs - the desk's
partial-run mechanism, not the delivered configuration).
"""
import os

BASE = os.environ.get(
    "LDF_BASE",
    os.path.join(os.path.dirname(os.path.abspath(
        __file__)), "lidar_detector_fulltrain"))
os.makedirs(BASE, exist_ok=True)
print("BASE:", BASE, flush=True)


# %% ---- notebook cell (markdown) ----
# # Layer 7, notebook 3 — our detector: full train + Layer 3 grade
#
# The pillars stack so far grades a **borrowed** detector:
# the published PointPillars model, repaired and measured by
# the sibling builds. Layer 7 trains a detector of our own.
# Notebook 1 (data prep) built and checker-proved the
# training targets; notebook 2 defined the model and
# smoke-trained it for 6 epochs at loose bars. **This
# notebook trains the same model properly — 40 epochs, a
# cosine learning-rate schedule, seeded y-flip
# augmentation — and grades it with the Layer 3 accuracy
# machinery**: the accuracy build's greedy score-order
# matching and BEV polygon IoU, per-class precision and
# recall at IoU 0.5 and 0.7 on the prep split's 60
# validation frames, at the stack's 0.30 reference
# threshold, plus a threshold sweep whose operating points
# are picked by the sweep build's pre-stated rule. No
# anchors, no borrowed weights — a small centre-based
# detector:
#
# pillars → per-point features → pseudo-image → small CNN
# → two heads: a per-class **heatmap** (Car / Pedestrian /
# Cyclist) and **box regression** at centre cells (offset,
# height, size, yaw as sin/cos).
#
# **Scope fence — read before the numbers.** The grade in
# this notebook is a real accuracy grade, and it is fenced
# to its population: the 60 validation frames of the prep
# split (Car 189, Pedestrian 28, Cyclist 16 labels), ground
# truth taken from the prep artifact's encoded rows — the
# decode notebook 1's checker proved exact against the
# label files. The borrowed PointPillars numbers quoted in
# the grading section were measured on a *different*
# population (the 115 cap-surviving frames of the same
# slice) and are carried as a different-population
# reference only — never a head-to-head claim, in either
# direction. One machinery difference runs in our
# disfavour and is stated where it applies: this
# population has no unscored-class ignore pool, so false
# positives here are counted harsher than the borrowed
# record's were.
#
# For each frame the model sees only the prepped pillars —
# never the labels. Training writes a checkpoint after
# every epoch and resumes from it if re-run: on a home
# machine this run takes hours, and an interruption should
# cost an epoch, not the run.

# %% ---- notebook cell (markdown) ----
# ## The data — the prep artifact, gated
#
# Everything comes from notebook 1's artifact,
# `lidar_detector_prep.npz`: the 300-frame KITTI object
# slice pillarized on the sibling grid (496 rows × 432
# cols, 0.16 m pillars, range x 0…69.12 m, y ±39.68 m),
# the seeded split (**240 train / 60 validation**, seed 7),
# per-object regression rows, and sparse Gaussian heatmap
# cells. Prep proved those targets round-trip back into
# the labels exactly; this notebook trusts the artifact
# only after re-checking its **member digest** — a hash
# over every stored array — against the digest recorded
# when the prep closed on three machines. A wrong or
# corrupt artifact stops the notebook at the gate.
#
# **The 32-point cap is applied here**, exactly as in
# notebook 2: a pillar with more than 32 stored points
# keeps a seeded uniform subsample of 32 (seed per pillar,
# reproducible); a pillar with fewer keeps them all. Each
# kept point gets the standard 9 features: x, y, z,
# intensity, offset to the pillar's point mean (3), offset
# to the pillar centre (2). The cap's cost is measured and
# printed — it is a tensor-shape choice, not a silent
# deletion.
#
# Targets per frame: the dense heatmap is the scatter
# (max-merge) of the stored sparse cells; the regression
# target at each object's centre cell is
# [offset x, offset y, z, log length, log width,
# log height, sin yaw, cos yaw] from its prep row. The
# grading ground truth at the end of the notebook is
# decoded from these same rows — the artifact *is* the
# answer key, and notebook 1's checker is the proof.

# %% ---- notebook cell (code) ----
import hashlib
import os
import time

import numpy as np
import torch

# --- the grid and the classes: the prep contract -------
POINT_CLOUD_RANGE = [0.0, -39.68, -3.0, 69.12, 39.68, 1.0]
VOXEL_SIZE = [0.16, 0.16, 4.0]
GRID_X, GRID_Y = 432, 496
CLASSES = ["Car", "Pedestrian", "Cyclist"]
N_FRAMES = 300

# --- this build's choices, stated once -----------------
SEED = 7
MAX_POINTS_PER_PILLAR = 32  # the sibling cap, HERE
EXPECTED_MEMBER_DIGEST = (
    "736e4ce90d3a3273223c39895d2af25f40c2122dae6579be"
    "0bdc3468bb66677d")

ARTIFACT_PATH = os.path.join(BASE, "lidar_detector_prep.npz")
FINAL_CKPT_PATH = os.path.join(
    BASE, "lidar_detector_fulltrain_checkpoint.pt")
LAST_CKPT_PATH = os.path.join(
    BASE, "lidar_detector_fulltrain_last.pt")
SUMMARY_PATH = os.path.join(
    BASE, "lidar_detector_fulltrain_summary.json")
ZIP_PATH = os.path.join(
    BASE, "lidar_detector_fulltrain_outputs.zip")

DEVICE = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu")
TIMING = {}

# --- the artifact gate: member digest or stop ----------
_t0 = time.time()
assert os.path.exists(ARTIFACT_PATH), (
    "prep artifact not found at " + ARTIFACT_PATH +
    " - place lidar_detector_prep.npz there (notebook 1's "
    "output) and re-run")
z = np.load(ARTIFACT_PATH)
_h = hashlib.sha256()
for _k in sorted(z.files):
    _a = z[_k]
    _h.update(_k.encode())
    _h.update(str(_a.shape).encode())
    _h.update(str(_a.dtype).encode())
    _h.update(_a.tobytes())
MEMBER_DIGEST = _h.hexdigest()
assert MEMBER_DIGEST == EXPECTED_MEMBER_DIGEST, (
    "artifact member digest mismatch: " + MEMBER_DIGEST +
    " - this is not the dataset notebook 1 closed with")
print("ARTIFACT GATE PASSED: member digest", MEMBER_DIGEST,
      flush=True)

frame_ids = [int(x) for x in z["frame_ids"]]
split = z["split"]
train_pos = [p for p in range(N_FRAMES) if split[p] == 0]
val_pos = [p for p in range(N_FRAMES) if split[p] == 1]
assert len(train_pos) == 240 and len(val_pos) == 60


def frame_slices(index_arr):
    # prep appended every store in frame order, so each
    # frame's rows are one contiguous slice.
    starts = np.searchsorted(
        index_arr, np.arange(N_FRAMES + 1))
    return [(int(starts[p]), int(starts[p + 1]))
            for p in range(N_FRAMES)]


PIL_SL = frame_slices(z["pillar_frame"])
OBJ_SL = frame_slices(z["objects_frame"])
HEAT_SL = frame_slices(z["heatmap_frame"])

points = z["points"]
pcoords = z["pillar_coords"]
pnpoints = z["pillar_npoints"]
poffsets = z["pillar_offsets"]
objects = z["objects"]
heat_cells = z["heatmap_cells"]
assert objects.shape[1] == 13, objects.shape  # incl. moderate flag

val_counts = {c: 0 for c in CLASSES}
train_counts = {c: 0 for c in CLASSES}
_train_set = set(train_pos)
for _pos in range(N_FRAMES):
    _s, _e = OBJ_SL[_pos]
    _tgt = train_counts if _pos in _train_set else val_counts
    for _r in objects[_s:_e]:
        _tgt[CLASSES[int(_r[2])]] += 1
TIMING["load_s"] = time.time() - _t0
print(f"artifact loaded: {len(points):,} points, "
      f"{len(pcoords):,} pillars, {len(objects):,} objects",
      flush=True)
print(f"split: {len(train_pos)} train / {len(val_pos)} "
      f"validation frames", flush=True)
print(f"train labels: {train_counts}", flush=True)
print(f"validation labels: {val_counts}", flush=True)
print(f"device: {DEVICE} | torch {torch.__version__}",
      flush=True)
# %% ---- notebook cell (code) ----
import time

import numpy as np

# --- feature build: cap + 9 features per kept point ----
# A pillar over the cap keeps a seeded uniform subsample
# (seed from the pillar's global index - the same draw on
# every machine). Means and centres are computed over the
# KEPT points, so the features describe what the model
# actually receives.
xmin, ymin = POINT_CLOUD_RANGE[0], POINT_CLOUD_RANGE[1]
vx, vy = VOXEL_SIZE[0], VOXEL_SIZE[1]

_t0 = time.time()
FEATS, PIDX, COORDS = {}, {}, {}
total_stored = 0
total_kept = 0
for pos in range(N_FRAMES):
    s, e = PIL_SL[pos]
    coords = pcoords[s:e]
    feats, pidx = [], []
    for j in range(e - s):
        off = int(poffsets[s + j])
        n = int(pnpoints[s + j])
        pts = points[off:off + n]
        total_stored += n
        if n > MAX_POINTS_PER_PILLAR:
            rng = np.random.default_rng(SEED * 1000003 + s + j)
            sel = np.sort(rng.choice(
                n, MAX_POINTS_PER_PILLAR, replace=False))
            pts = pts[sel]
        total_kept += len(pts)
        m = pts[:, :3].mean(axis=0)
        cx = xmin + (int(coords[j, 1]) + 0.5) * vx
        cy = ymin + (int(coords[j, 0]) + 0.5) * vy
        f = np.empty((len(pts), 9), dtype=np.float32)
        f[:, 0:4] = pts
        f[:, 4] = pts[:, 0] - m[0]
        f[:, 5] = pts[:, 1] - m[1]
        f[:, 6] = pts[:, 2] - m[2]
        f[:, 7] = pts[:, 0] - cx
        f[:, 8] = pts[:, 1] - cy
        feats.append(f)
        pidx.append(np.full(len(pts), j, dtype=np.int64))
    FEATS[pos] = np.vstack(feats)
    PIDX[pos] = np.concatenate(pidx)
    COORDS[pos] = coords
    if (pos + 1) % 60 == 0 or pos == 0:
        print(f"features {pos + 1}/{N_FRAMES} frames",
              flush=True)
TIMING["feature_build_s"] = time.time() - _t0
print(f"feature build: {total_kept:,} of {total_stored:,} "
      f"stored points kept - the 32-point cap removed "
      f"{total_stored - total_kept:,} "
      f"({100.0 * (total_stored - total_kept) / total_stored:.1f}%)",
      flush=True)
print(f"feature build {TIMING['feature_build_s']:.1f} s",
      flush=True)


def heat_target(pos):
    # the dense target is exactly the max-scatter of the
    # stored sparse cells (prep's contract).
    s, e = HEAT_SL[pos]
    t = np.zeros((3, GRID_Y, GRID_X), dtype=np.float32)
    cells = heat_cells[s:e]
    if len(cells):
        idx = (cells[:, 2].astype(np.int64) * GRID_Y
               + cells[:, 0].astype(np.int64)) * GRID_X \
            + cells[:, 1].astype(np.int64)
        np.maximum.at(t.ravel(), idx, cells[:, 3])
    return t


def reg_targets(pos):
    # (cells (K,3) [cls, row, col], reg (K,8)) from the
    # frame's prep object rows.
    s, e = OBJ_SL[pos]
    rows = objects[s:e]
    reg = np.stack([rows[:, 3], rows[:, 4], rows[:, 5],
                    np.log(rows[:, 6]), np.log(rows[:, 7]),
                    np.log(rows[:, 8]), rows[:, 9], rows[:, 10]],
                   axis=1).astype(np.float32)
    cells = np.stack([rows[:, 2], rows[:, 0], rows[:, 1]],
                     axis=1).astype(np.int64)
    return cells, reg
# %% ---- notebook cell (code) ----
import numpy as np

# --- BEV IoU: the prep notebook's, verbatim -------------
# --- BEV IoU: the sibling pipeline's, transcribed --------
def _bev_corners(box):
    x, y, dx, dy, yaw = box[0], box[1], box[3], box[4], box[6]
    local = np.array([[dx / 2, dy / 2], [dx / 2, -dy / 2],
                      [-dx / 2, -dy / 2], [-dx / 2, dy / 2]])
    c, s = np.cos(yaw), np.sin(yaw)
    rot = np.array([[c, -s], [s, c]])
    return local @ rot.T + np.array([x, y])


def _poly_area(poly):
    if len(poly) < 3:
        return 0.0
    p = np.asarray(poly)
    return 0.5 * abs(np.dot(p[:, 0], np.roll(p[:, 1], 1)) -
                     np.dot(p[:, 1], np.roll(p[:, 0], 1)))


def _signed_area(p):
    p = np.asarray(p, dtype=np.float64)
    return 0.5 * (np.dot(p[:, 0], np.roll(p[:, 1], -1)) -
                  np.dot(p[:, 1], np.roll(p[:, 0], -1)))


def _clip_polygon(subject, clip):
    # Sutherland-Hodgman: clip convex subject by convex clip.
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) \
            - (b[1] - a[1]) * (p[0] - a[0]) >= 0

    def intersect(p1, p2, a, b):
        d1 = (b[0] - a[0]) * (p1[1] - a[1]) - (b[1] - a[1]) * (p1[0] - a[0])
        d2 = (b[0] - a[0]) * (p2[1] - a[1]) - (b[1] - a[1]) * (p2[0] - a[0])
        t = d1 / (d1 - d2) if (d1 - d2) != 0 else 0.0
        return p1 + t * (p2 - p1)

    out = [np.array(p, dtype=np.float64) for p in subject]
    clip_arr = np.asarray(clip, dtype=np.float64)
    if _poly_area(clip_arr) == 0 or not out:
        return out
    if _signed_area(clip_arr) < 0:
        clip_arr = clip_arr[::-1]
    clip = [np.array(p, dtype=np.float64) for p in clip_arr]
    for i in range(len(clip)):
        a, b = clip[i], clip[(i + 1) % len(clip)]
        if not out:
            break
        new = []
        prev = out[-1]
        for cur in out:
            if inside(cur, a, b):
                if not inside(prev, a, b):
                    new.append(intersect(prev, cur, a, b))
                new.append(cur)
            elif inside(prev, a, b):
                new.append(intersect(prev, cur, a, b))
            prev = cur
        out = new
    return out


def bev_iou(a, b):
    ca, cb = _bev_corners(a), _bev_corners(b)
    inter = _poly_area(_clip_polygon(ca, cb))
    if inter <= 0:
        return 0.0
    union = a[3] * a[4] + b[3] * b[4] - inter
    return inter / max(union, 1e-8)

# --- the labels of a frame, from its prep rows ---------
def label_boxes(pos):
    # the same decode the prep checker applied to the
    # stored rows - the artifact IS the labels, proved
    # exact by notebook 1.
    s, e = OBJ_SL[pos]
    out = []
    for row in objects[s:e]:
        cx = xmin + (row[1] + 0.5 + row[3]) * vx
        cy = ymin + (row[0] + 0.5 + row[4]) * vy
        out.append({"cls": CLASSES[int(row[2])],
                    "centre": np.array([cx, cy]),
                    "box": np.array([cx, cy, row[5], row[6],
                                     row[7], row[8], row[11]])})
    return out


def match_class(dec, lab, centre_bar, iou_bar):
    # prep's greedy match, per class: pairs by centre
    # distance, a pair counts only inside BOTH bars.
    pairs = []
    for di, d in enumerate(dec):
        for li, b in enumerate(lab):
            dist = float(np.linalg.norm(
                d["centre"] - b["centre"]))
            pairs.append((dist, di, li))
    pairs.sort()
    used_d, used_l, dists = set(), set(), []
    for dist, di, li in pairs:
        if di in used_d or li in used_l:
            continue
        if dist <= centre_bar and \
                bev_iou(dec[di]["box"], lab[li]["box"]) \
                >= iou_bar:
            used_d.add(di)
            used_l.add(li)
            dists.append(dist)
    return len(dists), dists

def poly_iou(ca, cb):
    # IoU of two BEV polygons (corner loops) - the
    # accuracy build's, over this cell's clipper. The
    # accuracy build unit-checked it against bev_iou
    # above (agreement < 1e-9); those checks are its
    # record, carried with the code.
    inter = _poly_area(_clip_polygon(ca, cb))
    if inter <= 0:
        return 0.0
    union = _poly_area(ca) + _poly_area(cb) - inter
    return inter / max(union, 1e-8)


# --- the grading ground truth: the artifact's rows -----
def gt_entries(pos):
    # Layer 3 entry format, built from the frame's prep
    # rows (label_boxes' decode, plus the moderate flag
    # from column 12). Prep encoded only the three scored
    # classes, fenced to in-range footprint centres, so
    # every entry here is scored and in range - and there
    # is NO unscored-class ignore pool (a box on a Van
    # cannot be excused: prep never encoded Vans). That
    # makes this grading's FP counts harsher than the
    # accuracy build's, not softer. Stated, not hidden.
    s, e = OBJ_SL[pos]
    entries = []
    for row in objects[s:e]:
        cx = xmin + (row[1] + 0.5 + row[3]) * vx
        cy = ymin + (row[0] + 0.5 + row[4]) * vy
        box = np.array([cx, cy, row[5], row[6], row[7],
                        row[8], row[11]])
        entries.append({
            "cls": CLASSES[int(row[2])],
            "foot": _bev_corners(box),
            "centre": np.array([cx, cy]),
            "moderate": bool(row[12] > 0.5),
            "scored": True,
            "in_range": True,
        })
    return entries


CLASS_NAMES = CLASSES


def score_frame(kept, entries, iou_thresh, subset):
    # The accuracy build's scoring, transcribed: greedy
    # in detection-score order; a box claims the
    # still-unclaimed same-class label with the highest
    # IoU; a detection excused by an out-of-subset label
    # is ignored, not a false alarm. kept rows are the
    # sibling layout [x, y, z, dx, dy, dz, yaw, cls,
    # score]. subset: "all" or "moderate".
    def is_scored(e):
        return (e["scored"] and e["in_range"]
                and (subset == "all" or e["moderate"]))

    scored_idx = [i for i, e in enumerate(entries)
                  if is_scored(e)]
    ignore_idx = [i for i, e in enumerate(entries)
                  if not is_scored(e)]
    counts = {c: {"tp": 0, "fp": 0, "fn": 0, "ignored": 0}
              for c in CLASSES}
    gt_out = {i: "fn" for i in scored_idx}
    for i in ignore_idx:
        gt_out[i] = "ignored"
    det_out = [None] * len(kept)
    claimed = set()
    order = (np.argsort(-kept[:, 8], kind="stable")
             if len(kept) else [])
    for d in order:
        d = int(d)
        cls = CLASS_NAMES[int(kept[d, 7])]
        corners = _bev_corners(kept[d])
        best_iou, best_i = 0.0, -1
        for i in scored_idx:
            if i in claimed or entries[i]["cls"] != cls:
                continue
            v = poly_iou(corners, entries[i]["foot"])
            if v > best_iou:
                best_iou, best_i = v, i
        if best_i >= 0 and best_iou >= iou_thresh:
            claimed.add(best_i)
            gt_out[best_i] = "tp"
            counts[cls]["tp"] += 1
            det_out[d] = "tp"
            continue
        excused = any(
            poly_iou(corners, entries[i]["foot"]) >= iou_thresh
            for i in ignore_idx)
        if excused:
            counts[cls]["ignored"] += 1
            det_out[d] = "ignored"
        else:
            counts[cls]["fp"] += 1
            det_out[d] = "fp"
    for i in scored_idx:
        if gt_out[i] == "fn":
            counts[entries[i]["cls"]]["fn"] += 1
    return counts, det_out, gt_out


print("grading machinery loaded: bev_iou, poly_iou, "
      "gt_entries, score_frame", flush=True)

# %% ---- notebook cell (markdown) ----
# ## The model — notebook 2's, unchanged — and what this notebook changes
#
# One frame in, two maps out, everything at the prep
# grid's full 496 × 432 resolution:
#
# - **Pillar encoder.** The flat per-point features run
#   through a 2-layer MLP (9 → 32 → 32); each pillar's
#   feature is the max over its points. Pillars scatter
#   into a 32-channel pseudo-image at their (row, col).
# - **Backbone.** Three stride-2 convolution blocks
#   (32 → 48 → 64 channels, GroupNorm, ReLU) take the
#   pseudo-image down to 62 × 54; a 1×1 convolution reduces
#   to 32 channels and the map is bilinearly upsampled
#   back to full resolution.
# - **Heads (1×1 convolutions).** Heatmap: 3 channels, one
#   per class, trained with the penalty-reduced focal loss
#   against the prep heatmap targets — with notebook 2's
#   stated deviation from the textbook form kept, on
#   purpose: the loss's negative term is normalized by the
#   cell count, not by the positive count, because at ~4
#   positives per 640k cells the textbook normalization
#   lets the negatives drag the whole map to zero
#   (notebook 2's finding F1, measured in prototyping; the
#   one-frame test isolated the normalization as the
#   brake). Regression: 8 channels — sub-cell offset, z,
#   log length / width / height, sin yaw, cos yaw —
#   trained with L1 at object centre cells only.
#
# 122k parameters. No anchors, no pretrained weights,
# nothing borrowed: if it learns, the learning is this
# pipeline's.
#
# **What notebook 3 changes** (the build note carries the
# change records; the code comments carry them too):
#
# - **CR1 — decoder NMS.** Notebook 2's decoder flooded:
#   8,966 boxes on 60 frames, one object growing several
#   near-duplicate peaks. `decode_boxes` now suppresses,
#   per class, any candidate whose footprint overlaps an
#   already-kept same-class box at BEV IoU ≥ 0.5. Peaks,
#   top-k and box assembly are otherwise notebook 2's.
# - **CR2 — y-flip augmentation.** Each training frame is
#   mirrored across the x axis with probability 0.5,
#   seeded per (epoch, frame). The transform is *proved*
#   on a real frame in its own cell before training uses
#   it.
# - **CR3 — schedule.** 40 epochs; Adam, LR 3e-3 cosine-
#   decayed to 3e-4.
# - **CR4 — per-epoch checkpoint, resumable.** An
#   interruption costs an epoch, not the run.
#
# Decoding is the inverse of prep's encoding: local-max
# peaks of the sigmoid heatmap above a stated score
# threshold, suppression, regression read at the peak
# cells, boxes rebuilt with prep's own centre formula —
# and graded below with the accuracy build's machinery,
# transcribed into the machinery cell (its IoU block is
# the prep notebook's, verbatim).

# %% ---- notebook cell (code) ----
import torch
import torch.nn as nn
import torch.nn.functional as F


class Detector(nn.Module):
    def __init__(self):
        super().__init__()
        self.pfn = nn.Sequential(
            nn.Linear(9, 32), nn.ReLU(),
            nn.Linear(32, 32), nn.ReLU())

        def block(cin, cout):
            return nn.Sequential(
                nn.Conv2d(cin, cout, 3, stride=2, padding=1),
                nn.GroupNorm(4, cout), nn.ReLU(),
                nn.Conv2d(cout, cout, 3, padding=1),
                nn.GroupNorm(4, cout), nn.ReLU())

        self.b1 = block(32, 32)   # 496x432 -> 248x216
        self.b2 = block(32, 48)   # -> 124x108
        self.b3 = block(48, 64)   # -> 62x54
        self.reduce = nn.Conv2d(64, 32, 1)
        self.heat_head = nn.Conv2d(32, 3, 1)
        self.reg_head = nn.Conv2d(32, 8, 1)
        nn.init.constant_(self.heat_head.bias, -2.19)

    def forward(self, feats, pidx, coords):
        h = self.pfn(feats)
        pf = torch.full((len(coords), 32), -1e9,
                        dtype=h.dtype, device=h.device)
        pf.scatter_reduce_(
            0, pidx.unsqueeze(1).expand(-1, 32), h,
            reduce="amax", include_self=True)
        img = torch.zeros(1, 32, GRID_Y, GRID_X,
                          dtype=h.dtype, device=h.device)
        img[0, :, coords[:, 0], coords[:, 1]] = pf.t()
        x = self.b3(self.b2(self.b1(img)))
        x = self.reduce(x)
        x = F.interpolate(x, size=(GRID_Y, GRID_X),
                          mode="bilinear",
                          align_corners=False)
        return self.heat_head(x), self.reg_head(x)


def focal_loss(logits, target):
    # penalty-reduced focal loss with BALANCED
    # normalization: the positive term is averaged over
    # the positive cells, the negative term over all
    # cells. The textbook CenterNet form averages both
    # over the positives - with ~4 positives against
    # ~640k cells per frame, that lets the negative mass
    # drag the whole map down to p ~ 0.03 and nothing
    # ever decodes. Measured in prototyping (the
    # one-frame test proved the pathway sound under both
    # forms and isolated the normalization as the brake);
    # the full story is in the build note. Exact-1.0
    # cells are positives; every other cell is a
    # negative, weighted down near a splat.
    p = torch.sigmoid(logits)
    pos = target == 1.0
    n_pos = int(pos.sum())
    neg_w = (1 - target) ** 4
    ll = torch.log(p.clamp_min(1e-6))
    l1 = torch.log((1 - p).clamp_min(1e-6))
    pos_term = (ll * (1 - p) ** 2 * pos).sum()
    neg_term = (l1 * p ** 2 * neg_w * (~pos)).sum()
    loss = -(pos_term / max(n_pos, 1)
             + neg_term / target.numel())
    return loss, n_pos


SCORE_THRESH = 0.25
TOPK_PER_CLASS = 50
NMS_IOU = 0.5


def decode_boxes(heat_logits, reg, thresh=SCORE_THRESH,
                 topk=TOPK_PER_CLASS, nms_iou=NMS_IOU):
    # local-max peaks of the sigmoid heatmap, regression
    # read at the peak cells, boxes rebuilt with prep's
    # centre formula - then, NEW IN NOTEBOOK 3 (change
    # record CR1), per-class BEV-IoU non-maximum
    # suppression: candidates are taken in score order
    # and a candidate is suppressed when its footprint
    # overlaps an already-kept same-class box at IoU >=
    # nms_iou. The smoke decoder had no suppression and
    # flooded (8,966 boxes on 60 frames): one object
    # grows several near-duplicate peaks around its
    # centre, and every one decoded. nms_iou = 0
    # disables suppression.
    p = torch.sigmoid(heat_logits)
    pooled = F.max_pool2d(p.unsqueeze(0), 3, stride=1,
                          padding=1)[0]
    keep = (p == pooled) & (p >= thresh)
    out = []
    for k in range(3):
        idx = torch.nonzero(keep[k])
        if len(idx) == 0:
            continue
        scores = p[k][keep[k]]
        order = torch.argsort(
            scores, descending=True)[:topk]
        kept_boxes = []
        for oi in order:
            r, c = int(idx[oi, 0]), int(idx[oi, 1])
            rv = reg[:, r, c]
            cx = xmin + (c + 0.5 + float(rv[0])) * vx
            cy = ymin + (r + 0.5 + float(rv[1])) * vy
            box = np.array([
                cx, cy, float(rv[2]),
                float(torch.exp(rv[3])),
                float(torch.exp(rv[4])),
                float(torch.exp(rv[5])),
                float(torch.atan2(rv[6], rv[7]))])
            if nms_iou > 0 and any(
                    bev_iou(box, kb) >= nms_iou
                    for kb in kept_boxes):
                continue
            kept_boxes.append(box)
            out.append({
                "cls": CLASSES[k],
                "score": float(scores[oi]),
                "centre": np.array([cx, cy]),
                "box": box})
    return out


print("model code loaded: Detector, focal_loss, "
      "decode_boxes (with NMS, CR1)", flush=True)
# %% ---- notebook cell (code) ----
import numpy as np

# --- augmentation: the seeded y-flip (change record CR2)
# Mirror the frame across the x axis (y -> -y; the range
# is symmetric, +/-39.68 m). Grid rows run along y, so:
# pillar rows mirror, point y and both y-offsets in the
# features negate, the heatmap target's rows flip, and
# at each object cell the sub-cell y offset and the
# yaw's sine negate (yaw negates; cosine unchanged).
# The draw is seeded per (epoch, frame) in the training
# cell, so every machine flips the same frames.


def flip_frame(feats, coords, heat_t, cells, reg_t):
    feats = feats.copy()
    feats[:, 1] = -feats[:, 1]   # point y
    feats[:, 5] = -feats[:, 5]   # y offset to pillar mean
    feats[:, 8] = -feats[:, 8]   # y offset to pillar centre
    coords = coords.copy()
    coords[:, 0] = (GRID_Y - 1) - coords[:, 0]
    heat_t = np.ascontiguousarray(heat_t[:, ::-1, :])
    cells = cells.copy()
    reg_t = reg_t.copy()
    if len(cells):
        cells[:, 1] = (GRID_Y - 1) - cells[:, 1]
        reg_t[:, 1] = -reg_t[:, 1]   # sub-cell y offset
        reg_t[:, 6] = -reg_t[:, 6]   # sin(yaw)
    return feats, coords, heat_t, cells, reg_t


# --- the proof, run before any training ----------------
# On the first train frame with at least two objects:
# (1) the flipped dense heatmap equals the scatter of
# the flipped sparse cells, exactly; (2) boxes decoded
# from the flipped regression rows match the geometric
# flip of the frame's label boxes (centre < 1e-5 m,
# IoU > 0.999999). A wrong transform fails loudly here,
# not silently in the trained weights.
_proof_pos = next(p for p in train_pos
                  if OBJ_SL[p][1] - OBJ_SL[p][0] >= 2)
_cells0, _reg0 = reg_targets(_proof_pos)
_lab0 = label_boxes(_proof_pos)
_fcells = _cells0.copy()
_fcells[:, 1] = (GRID_Y - 1) - _fcells[:, 1]
_freg = _reg0.copy()
_freg[:, 1] = -_freg[:, 1]
_freg[:, 6] = -_freg[:, 6]

_s, _e = HEAT_SL[_proof_pos]
_hcells = heat_cells[_s:_e].copy()
_hcells[:, 0] = (GRID_Y - 1) - _hcells[:, 0]
_scatter = np.zeros((3, GRID_Y, GRID_X), dtype=np.float32)
if len(_hcells):
    _idx = (_hcells[:, 2].astype(np.int64) * GRID_Y
            + _hcells[:, 0].astype(np.int64)) * GRID_X \
        + _hcells[:, 1].astype(np.int64)
    np.maximum.at(_scatter.ravel(), _idx, _hcells[:, 3])
assert np.array_equal(
    _scatter, heat_target(_proof_pos)[:, ::-1, :]), \
    "flipped heatmap != scatter of flipped cells"
print("augmentation proof 1/2: flipped heatmap is the "
      "scatter of the flipped cells, exactly", flush=True)

_worst_c, _worst_iou = 0.0, 1.0
for _j, _lb in enumerate(_lab0):
    _k = int(_fcells[_j, 0])
    assert _k == CLASSES.index(_lb["cls"])
    _rv = _freg[_j]
    _cx = xmin + (_fcells[_j, 2] + 0.5 + _rv[0]) * vx
    _cy = ymin + (_fcells[_j, 1] + 0.5 + _rv[1]) * vy
    _box = np.array([_cx, _cy, _rv[2], np.exp(_rv[3]),
                     np.exp(_rv[4]), np.exp(_rv[5]),
                     np.arctan2(_rv[6], _rv[7])])
    _want = _lb["box"].copy()
    _want[1] = -_want[1]
    _want[6] = -_want[6]
    _d = float(np.linalg.norm(_box[:2] - _want[:2]))
    _iou = bev_iou(_box, _want)
    _worst_c = max(_worst_c, _d)
    _worst_iou = min(_worst_iou, _iou)
assert _worst_c < 1e-5 and _worst_iou > 0.9999, (
    _worst_c, _worst_iou)
print(f"augmentation proof 2/2: flipped targets decode "
      f"to the geometric flip of the labels (worst "
      f"centre {_worst_c:.2e} m, worst IoU "
      f"{_worst_iou:.6f}) on frame "
      f"{frame_ids[_proof_pos]:06d}", flush=True)
print("AUGMENTATION PROOF PASSED", flush=True)

# %% ---- notebook cell (markdown) ----
# ## Predictions — written before the run
#
# Stated for the delivered configuration (40 epochs, all
# 240 train frames, cosine LR 3e-3 → 3e-4, y-flip
# augmentation at p = 0.5, NMS decoder, seed 7), graded at
# the 0.30 reference, headline all-labels, unless a
# prediction says otherwise. The run grades them; misses
# stand.
#
# - **F1 — the curve.** The final epoch's mean total loss
#   is ≤ 45% of epoch 1's.
# - **F2 — the flood is fixed.** Total decoded boxes on
#   the 60 val frames at the 0.30 reference ≤ 1,500 (the
#   smoke decoder, no NMS, at 0.25: 8,966).
# - **F3 — Car, the honest middle.** At IoU 0.5: recall in
#   0.55–0.85 and precision in 0.25–0.60.
# - **F4 — the strict bar bites.** Car recall at IoU 0.7
#   ≤ 0.45.
# - **F5 — the sweep rule fires its fallback.** The
#   recall floors (Car 0.95, Pedestrian 0.70, Cyclist
#   0.90) were priced for the borrowed detector. No swept
#   threshold meets any class's floor, so the rule keeps
#   0.30 for all three classes.
# - **F6 — Pedestrian stays the wound.** Set from the
#   smoke run (3 of 28 matched), not from hope: at IoU
#   0.5, Pedestrian TP ≤ 8 of 28 and precision ≤ 0.20.
# - **F7 — Cyclist, small numbers.** At IoU 0.5: recall in
#   0.19–0.50 (3–8 of 16 labels).
# - **F8 — the ordering survives.** At IoU 0.5, recall
#   orders Car > Cyclist > Pedestrian.

# %% ---- notebook cell (code) ----
import os
import time

import numpy as np
import torch

# --- the full-train configuration (CR3) ----------------
EPOCHS = 40
LR = 3e-3
LR_MIN = 3e-4
AUG_FLIP_P = 0.5
# FT_EPOCH_CAP is the desk's partial-run mechanism only:
# it stops the loop early so a slower machine can prove
# the curve and the grading path on a true prefix of
# this run. Unset (the delivered configuration), the
# full 40 epochs run.
EPOCH_CAP = int(os.environ.get("FT_EPOCH_CAP", "0"))
EPOCHS_TO_RUN = EPOCH_CAP if EPOCH_CAP > 0 else EPOCHS
# FT_NO_RESUME=1 forces a fresh start; otherwise a
# per-epoch checkpoint in BASE resumes where it stopped
# (CR4 - on the 3050 this run takes hours, and an
# interruption must cost an epoch, not the run).
NO_RESUME = os.environ.get("FT_NO_RESUME", "") == "1"

torch.manual_seed(SEED)
np.random.seed(SEED)
model = Detector().to(DEVICE)
n_params = sum(p.numel() for p in model.parameters())
opt = torch.optim.Adam(model.parameters(), lr=LR)
sched = torch.optim.lr_scheduler.CosineAnnealingLR(
    opt, T_max=EPOCHS, eta_min=LR_MIN)

EPOCH_LOSSES = []
start_epoch = 0
if not NO_RESUME and os.path.exists(LAST_CKPT_PATH):
    _blob = torch.load(LAST_CKPT_PATH, map_location="cpu",
                       weights_only=False)
    model.load_state_dict(_blob["state_dict"])
    opt.load_state_dict(_blob["optimizer"])
    sched.load_state_dict(_blob["scheduler"])
    EPOCH_LOSSES = _blob["epoch_losses"]
    start_epoch = int(_blob["epoch"])
    torch.set_rng_state(_blob["torch_rng"])
    print(f"RESUMED from {LAST_CKPT_PATH}: "
          f"{start_epoch} epochs already done", flush=True)
print(f"model: {n_params:,} parameters | {EPOCHS} epochs "
      f"configured, running to {EPOCHS_TO_RUN} | "
      f"{len(train_pos)} frames | lr {LR} cosine -> "
      f"{LR_MIN} | y-flip p={AUG_FLIP_P} | device "
      f"{DEVICE}", flush=True)

_t0 = time.time()
for epoch in range(start_epoch, EPOCHS_TO_RUN):
    order = np.random.default_rng(
        SEED + epoch).permutation(train_pos)
    tot = hl = rl = 0.0
    for step, pos in enumerate(order):
        pos = int(pos)
        feats = FEATS[pos]
        coords = COORDS[pos]
        heat_t = heat_target(pos)
        cells, reg_t = reg_targets(pos)
        rng_aug = np.random.default_rng(
            SEED * 7919 + epoch * 104729 + pos)
        if rng_aug.random() < AUG_FLIP_P:
            feats, coords, heat_t, cells, reg_t = \
                flip_frame(feats, coords, heat_t, cells,
                           reg_t)
        feats_t = torch.from_numpy(
            np.ascontiguousarray(feats)).to(DEVICE)
        pidx = torch.from_numpy(PIDX[pos]).to(DEVICE)
        coords_t = torch.from_numpy(
            coords.astype(np.int64)).to(DEVICE)
        heat_t_t = torch.from_numpy(heat_t).to(DEVICE)
        heat, reg = model(feats_t, pidx, coords_t)
        fl, _n_pos = focal_loss(heat[0], heat_t_t)
        if len(cells):
            pred = reg[0, :, cells[:, 1], cells[:, 2]].t()
            l1 = F.l1_loss(
                pred, torch.from_numpy(reg_t).to(DEVICE))
        else:
            l1 = torch.zeros((), device=DEVICE)
        loss = fl + l1
        opt.zero_grad()
        loss.backward()
        opt.step()
        tot += float(loss)
        hl += float(fl)
        rl += float(l1)
        if (step + 1) % 40 == 0:
            print(f"epoch {epoch + 1}/{EPOCHS} step "
                  f"{step + 1}/{len(order)}: running total "
                  f"{tot / (step + 1):.4f} (heat "
                  f"{hl / (step + 1):.4f}, reg "
                  f"{rl / (step + 1):.4f})", flush=True)
    sched.step()
    n = len(order)
    EPOCH_LOSSES.append({"epoch": epoch + 1,
                         "total": tot / n, "heat": hl / n,
                         "reg": rl / n,
                         "lr": float(sched.get_last_lr()[0])})
    torch.save({
        "state_dict": model.state_dict(),
        "optimizer": opt.state_dict(),
        "scheduler": sched.state_dict(),
        "epoch": epoch + 1,
        "epoch_losses": EPOCH_LOSSES,
        "torch_rng": torch.get_rng_state(),
    }, LAST_CKPT_PATH)
    print(f"EPOCH {epoch + 1}/{EPOCHS} DONE: total "
          f"{tot / n:.4f} heat {hl / n:.4f} reg "
          f"{rl / n:.4f} lr "
          f"{sched.get_last_lr()[0]:.2e} | checkpoint "
          f"saved ({time.time() - _t0:.0f} s elapsed)",
          flush=True)
TIMING["train_s"] = time.time() - _t0
TRAINED_EPOCHS = len(EPOCH_LOSSES)
FULL_RUN = TRAINED_EPOCHS >= EPOCHS
print(f"training {TIMING['train_s']:.1f} s | "
      f"{TRAINED_EPOCHS} epochs on the clock | full "
      f"40-epoch run: {FULL_RUN}", flush=True)

# %% ---- notebook cell (code) ----
import time

import numpy as np
import torch

# --- the Layer 3 grade ----------------------------------
# Decode each val frame ONCE, at a low floor with room
# for the sweep; every grading below is a threshold
# applied to that one decode. Matching, IoU and the
# ignore rules are the accuracy build's (the machinery
# cell). Two scorings, as there: headline "all" labels
# and the KITTI moderate subset.
GRADE_FLOOR = 0.05
GRADE_TOPK = 150
REF_THRESH = 0.30
SWEEP_THRESHOLDS = [round(0.05 * i, 2)
                    for i in range(1, 20)]
RECALL_FLOORS = {"Car": 0.95, "Pedestrian": 0.70,
                 "Cyclist": 0.90}
IOU_BARS = [0.5, 0.7]
SUBSETS = ["all", "moderate"]

_t0 = time.time()
model.eval()
VAL_KEPT = {}
VAL_ENTRIES = {}
with torch.no_grad():
    for pos in val_pos:
        feats = torch.from_numpy(FEATS[pos]).to(DEVICE)
        pidx = torch.from_numpy(PIDX[pos]).to(DEVICE)
        coords = torch.from_numpy(
            COORDS[pos].astype(np.int64)).to(DEVICE)
        heat, reg = model(feats, pidx, coords)
        dec = decode_boxes(heat[0], reg[0],
                           thresh=GRADE_FLOOR,
                           topk=GRADE_TOPK)
        kept = np.zeros((len(dec), 9), dtype=np.float64)
        for i, d in enumerate(dec):
            kept[i, :7] = d["box"]
            kept[i, 7] = CLASSES.index(d["cls"])
            kept[i, 8] = d["score"]
        VAL_KEPT[pos] = kept
        VAL_ENTRIES[pos] = gt_entries(pos)
        print(f"grade decode frame "
              f"{frame_ids[pos]:06d}: {len(dec)} boxes "
              f"at floor {GRADE_FLOOR}", flush=True)
TIMING["decode_s"] = time.time() - _t0


def _pr(t):
    p = t["tp"] / (t["tp"] + t["fp"]) \
        if t["tp"] + t["fp"] else 0.0
    r = t["tp"] / (t["tp"] + t["fn"]) \
        if t["tp"] + t["fn"] else 0.0
    return p, r


def grade_at(thresh, iou, subset):
    # thresh: a scalar, or a per-class dict (the picks).
    totals = {c: {"tp": 0, "fp": 0, "fn": 0, "ignored": 0}
              for c in CLASSES}
    for pos in val_pos:
        kept = VAL_KEPT[pos]
        if len(kept):
            if isinstance(thresh, dict):
                lim = np.array([thresh[CLASSES[int(k)]]
                                for k in kept[:, 7]])
                kept = kept[kept[:, 8] >= lim]
            else:
                kept = kept[kept[:, 8] >= thresh]
        counts, _, _ = score_frame(
            kept, VAL_ENTRIES[pos], iou, subset)
        for c in CLASSES:
            for key in totals[c]:
                totals[c][key] += counts[c][key]
    for c in CLASSES:
        p, r = _pr(totals[c])
        totals[c]["precision"] = p
        totals[c]["recall"] = r
    return totals


# the reference grade: 0.30, both IoU bars, both subsets
GRADE_TABLE = {}
for _iou in IOU_BARS:
    for _subset in SUBSETS:
        _t = grade_at(REF_THRESH, _iou, _subset)
        for _c in CLASSES:
            GRADE_TABLE[(_iou, _subset, _c)] = _t[_c]
REF_DECODED_TOTAL = int(sum(
    int((VAL_KEPT[p][:, 8] >= REF_THRESH).sum())
    if len(VAL_KEPT[p]) else 0 for p in val_pos))
print(f"\nREFERENCE GRADE at {REF_THRESH} "
      f"({REF_DECODED_TOTAL} decoded boxes on "
      f"{len(val_pos)} val frames):", flush=True)
for _subset in SUBSETS:
    for _iou in IOU_BARS:
        for _c in CLASSES:
            _t = GRADE_TABLE[(_iou, _subset, _c)]
            print(f"  {_subset:8s} IoU {_iou} {_c:11s} "
                  f"TP {_t['tp']:4d} FP {_t['fp']:4d} "
                  f"FN {_t['fn']:4d} ign "
                  f"{_t['ignored']:4d}  P "
                  f"{_t['precision']:.3f}  R "
                  f"{_t['recall']:.3f}", flush=True)

# our own sweep, at the headline scoring (IoU 0.5, all)
SWEEP_TABLE = {c: [] for c in CLASSES}
for _t in SWEEP_THRESHOLDS:
    _tot = grade_at(_t, 0.5, "all")
    for _c in CLASSES:
        SWEEP_TABLE[_c].append({
            "thresh": _t,
            "precision": _tot[_c]["precision"],
            "recall": _tot[_c]["recall"],
            "tp": _tot[_c]["tp"], "fp": _tot[_c]["fp"],
            "fn": _tot[_c]["fn"]})
print("\nSWEEP (IoU 0.5, all labels):", flush=True)
for _c in CLASSES:
    _line = "  ".join(
        f"{r['thresh']:.2f}:{r['precision']:.2f}/"
        f"{r['recall']:.2f}" for r in SWEEP_TABLE[_c])
    print(f"  {_c:11s} P/R  {_line}", flush=True)

# the picks, by the sweep build's rule, stated there
# before its run and carried here unchanged: the
# operating point is the HIGHEST swept threshold whose
# recall is still at or above the class floor; if no
# threshold above 0.30 meets the floor, keep 0.30.
PICKS = {}
for _c in CLASSES:
    _floor = RECALL_FLOORS[_c]
    _ok = [r["thresh"] for r in SWEEP_TABLE[_c]
           if r["recall"] >= _floor and r["thresh"] > 0.30]
    PICKS[_c] = max(_ok) if _ok else REF_THRESH
PICK_GRADE = {}
_pick_totals = {}
for _iou in IOU_BARS:
    _pt = grade_at(PICKS, _iou, "all")
    for _c in CLASSES:
        _pick_totals[(_iou, _c)] = _pt[_c]
for _c in CLASSES:
    PICK_GRADE[_c] = {
        "thresh": PICKS[_c],
        "floor": RECALL_FLOORS[_c],
        "p05": _pick_totals[(0.5, _c)]["precision"],
        "r05": _pick_totals[(0.5, _c)]["recall"],
        "p07": _pick_totals[(0.7, _c)]["precision"],
        "r07": _pick_totals[(0.7, _c)]["recall"]}
    print(f"PICK {_c}: threshold {PICKS[_c]:.2f} "
          f"(floor R {RECALL_FLOORS[_c]:.2f}) -> IoU 0.5 "
          f"P {PICK_GRADE[_c]['p05']:.3f} / R "
          f"{PICK_GRADE[_c]['r05']:.3f} | IoU 0.7 P "
          f"{PICK_GRADE[_c]['p07']:.3f} / R "
          f"{PICK_GRADE[_c]['r07']:.3f}", flush=True)
TIMING["grade_s"] = time.time() - _t0
print(f"grade {TIMING['grade_s']:.1f} s", flush=True)

# %% ---- notebook cell (code) ----
# --- summary, checkpoints, hashes ----------------------
# The final checkpoint is saved as a raw state-dict
# file; its identity is the pair (file SHA-256, member
# digest over the sorted tensor names + shapes + dtypes
# + bytes) - the prep build's lesson: record both. The
# per-epoch resumable checkpoint is hashed too.
import hashlib
import json
import zipfile

torch.save(model.state_dict(), FINAL_CKPT_PATH)


def _file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


file_sha = _file_sha(FINAL_CKPT_PATH)
sd = torch.load(FINAL_CKPT_PATH, map_location="cpu")
m = hashlib.sha256()
for name in sorted(sd):
    t = sd[name]
    m.update(name.encode())
    m.update(str(t.shape).encode())
    m.update(str(t.dtype).encode())
    m.update(t.numpy().tobytes())
member_digest = m.hexdigest()
last_sha = (_file_sha(LAST_CKPT_PATH)
            if os.path.exists(LAST_CKPT_PATH) else None)


def _t(iou, subset, cls):
    return GRADE_TABLE[(iou, subset, cls)]


pred_grades = {
    "F1_loss_curve": bool(
        EPOCH_LOSSES[-1]["total"]
        <= 0.45 * EPOCH_LOSSES[0]["total"]),
    "F2_flood_fixed": bool(REF_DECODED_TOTAL <= 1500),
    "F3_car_band": bool(
        0.55 <= _t(0.5, "all", "Car")["recall"] <= 0.85
        and 0.25 <= _t(0.5, "all", "Car")["precision"]
        <= 0.60),
    "F4_car_iou07": bool(
        _t(0.7, "all", "Car")["recall"] <= 0.45),
    "F5_sweep_fallback": bool(
        all(PICKS[c] == REF_THRESH for c in CLASSES)),
    "F6_pedestrian_weak": bool(
        _t(0.5, "all", "Pedestrian")["tp"] <= 8
        and _t(0.5, "all", "Pedestrian")["precision"]
        <= 0.20),
    "F7_cyclist_band": bool(
        0.19 <= _t(0.5, "all", "Cyclist")["recall"]
        <= 0.50),
    "F8_ordering": bool(
        _t(0.5, "all", "Car")["recall"]
        > _t(0.5, "all", "Cyclist")["recall"]
        > _t(0.5, "all", "Pedestrian")["recall"]),
}

grade_out = {}
for (_iou, _subset, _c), _t2 in GRADE_TABLE.items():
    grade_out[f"iou{_iou}_{_subset}_{_c}"] = {
        k: _t2[k] for k in ("tp", "fp", "fn", "ignored",
                            "precision", "recall")}

summary = {
    "notebook": "lidar-detector-fulltrain (Layer 7, "
                "notebook 3: full train + Layer 3 grade)",
    "artifact_member_digest": MEMBER_DIGEST,
    "device": str(DEVICE),
    "torch_version": torch.__version__,
    "params": n_params,
    "epochs_configured": EPOCHS,
    "epochs_trained": TRAINED_EPOCHS,
    "full_run": FULL_RUN,
    "predictions_graded_on": (
        "the full 40-epoch run" if FULL_RUN else
        f"a PARTIAL {TRAINED_EPOCHS}-epoch prefix of "
        "the run - the formal grades land on the full "
        "run"),
    "lr": LR, "lr_min": LR_MIN, "seed": SEED,
    "aug_flip_p": AUG_FLIP_P,
    "cap_points_kept": int(total_kept),
    "points_total": int(total_stored),
    "epoch_means": EPOCH_LOSSES,
    "ref_thresh": REF_THRESH,
    "ref_decoded_total": REF_DECODED_TOTAL,
    "grade_at_ref": grade_out,
    "sweep": SWEEP_TABLE,
    "picks": PICK_GRADE,
    "prediction_grades": pred_grades,
    "timings_s": TIMING,
    "checkpoint_file": os.path.basename(FINAL_CKPT_PATH),
    "checkpoint_sha256": file_sha,
    "checkpoint_member_digest": member_digest,
    "last_checkpoint_file": os.path.basename(
        LAST_CKPT_PATH),
    "last_checkpoint_sha256": last_sha,
    "borrowed_reference_only": (
        "PointPillars record on ITS population (115 "
        "cap-surviving frames of the same slice, IoU "
        "0.5, all labels, sweep picks): Car P 0.701 / "
        "R 0.962 at 0.40; Pedestrian P 0.274 / R 0.708 "
        "at 0.35; Cyclist P 0.500 / R 0.917 at 0.40. "
        "Different population - reference only, never "
        "a head-to-head claim."),
    "claim_fence": (
        "Our detector, graded with the Layer 3 machinery "
        "on the prep split's 60 validation frames (233 "
        "labels). BEV IoU; ground truth is the "
        "artifact's encoded labels (checker-proved "
        "exact); no unscored-class ignore pool exists "
        "in this population, so FP counts run harsher "
        "than the borrowed record's."),
}
with open(SUMMARY_PATH, "w") as f:
    json.dump(summary, f, indent=2)

with zipfile.ZipFile(ZIP_PATH, "w",
                     zipfile.ZIP_DEFLATED) as z:
    z.write(SUMMARY_PATH, os.path.basename(SUMMARY_PATH))
    z.write(FINAL_CKPT_PATH,
            os.path.basename(FINAL_CKPT_PATH))

print("checkpoint sha256:", file_sha, flush=True)
print("checkpoint member digest:", member_digest,
      flush=True)
print("prediction grades:", pred_grades, flush=True)
print("outputs zip:", ZIP_PATH, flush=True)
print("FULL TRAIN DONE" if FULL_RUN else
      f"FULL TRAIN - PARTIAL PREFIX DONE "
      f"({TRAINED_EPOCHS}/{EPOCHS} epochs; grades above "
      f"are the prefix model's, labelled as such)",
      flush=True)
