#!/usr/bin/env python
r"""lidar-detector-train-run.py - script vehicle for
Layer 7 notebook 2 (model + smoke train).

Generated from lidar-detector-train-colab.ipynb: the
core cells verbatim, in order (the Colab environment
cell is replaced by the plain BASE setup below). Run
with an interpreter that has torch + numpy:

  Colab:  python -u lidar-detector-train-run.py
  PC:     C:\content\prep-env\Scripts\python.exe -u lidar-detector-train-run.py

BASE defaults to ./lidar_detector_train next to this
script; override with the LDT_BASE environment
variable. The prep artifact (lidar_detector_prep.npz)
must sit in BASE.
"""
import os

BASE = os.environ.get(
    "LDT_BASE",
    os.path.join(os.path.dirname(os.path.abspath(
        __file__)), "lidar_detector_train"))
os.makedirs(BASE, exist_ok=True)
print("BASE:", BASE, flush=True)


# %% ---- notebook cell (markdown) ----
# # Layer 7, notebook 2 — our detector: model + smoke train
#
# The pillars stack so far grades a **borrowed** detector:
# the published PointPillars model, repaired and measured by
# the sibling builds. Layer 7 trains a detector of our own.
# Notebook 1 (data prep) built and checker-proved the
# training targets; **this notebook defines the model and
# smoke-trains it** on those targets. No anchors, no
# borrowed weights — a small centre-based detector:
#
# pillars → per-point features → pseudo-image → small CNN
# → two heads: a per-class **heatmap** (Car / Pedestrian /
# Cyclist) and **box regression** at centre cells (offset,
# height, size, yaw as sin/cos).
#
# **Scope fence — read before the numbers.** This is a
# SMOKE TRAIN: a few epochs on the prep slice's 240 training
# frames, just enough to prove the training pipeline learns
# — the loss falls, the model decodes to boxes, and those
# boxes are sanity-graded against the validation labels at
# loose smoke bars stated in advance. **It is not a
# competitive detector and no accuracy claim is made here.**
# The full train and the Layer 3 accuracy grade are later
# notebooks. Smoke train proves the training pipeline
# learns; nothing more is claimed.
#
# For each frame the model sees only the prepped pillars —
# never the labels — and the grade at the end compares its
# decoded boxes against the validation split's labels,
# which the prep notebook's checker proved decode exactly
# from the artifact this notebook loads.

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
# **The 32-point cap is applied here.** Prep deliberately
# stored *all* points of every kept pillar and deferred
# the sibling pipeline's 32-points-per-pillar feature cap
# to this notebook. Feature build applies it: a pillar
# with more than 32 stored points keeps a seeded uniform
# subsample of 32 (seed per pillar, reproducible); a
# pillar with fewer keeps them all. Each kept point gets
# the standard 9 features: x, y, z, intensity, offset to
# the pillar's point mean (3), offset to the pillar centre
# (2). The cap's cost is measured and printed — it is a
# tensor-shape choice, not a silent deletion.
#
# Targets per frame: the dense heatmap is the scatter
# (max-merge) of the stored sparse cells; the regression
# target at each object's centre cell is
# [offset x, offset y, z, log length, log width,
# log height, sin yaw, cos yaw] from its prep row.

# %% ---- notebook cell ----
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
CKPT_PATH = os.path.join(BASE, "lidar_detector_train_smoke.pt")
SUMMARY_PATH = os.path.join(
    BASE, "lidar_detector_train_summary.json")
ZIP_PATH = os.path.join(
    BASE, "lidar_detector_train_outputs.zip")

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

# %% ---- notebook cell ----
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

# %% ---- notebook cell (markdown) ----
# ## The model — small, centre-based, ours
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
#   against the prep heatmap targets — with one stated
#   deviation from the textbook form: the loss's negative
#   term is normalized by the cell count, not by the
#   positive count, because at ~4 positives per 640k cells
#   the textbook normalization lets the negatives drag the
#   whole map to zero (measured in prototyping; the build
#   note carries the evidence). Regression: 8 channels —
#   sub-cell offset, z, log length / width / height,
#   sin yaw, cos yaw — trained with L1 at object centre
#   cells only.
#
# 122k parameters. No anchors, no pretrained weights,
# nothing borrowed: if it learns, the learning is this
# pipeline's. Decoding is the inverse of prep's encoding:
# local-max peaks of the sigmoid heatmap above a stated
# score threshold, regression read at the peak cells,
# boxes rebuilt with prep's own centre formula — and
# graded with prep's own BEV IoU machinery, transcribed
# verbatim below (and diff-checked against the prep
# notebook at build time).

# %% ---- notebook cell ----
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

# %% ---- notebook cell ----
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


def decode_boxes(heat_logits, reg, thresh=SCORE_THRESH,
                 topk=TOPK_PER_CLASS):
    # local-max peaks of the sigmoid heatmap, regression
    # read at the peak cells, boxes rebuilt with prep's
    # centre formula.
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
        for oi in order:
            r, c = int(idx[oi, 0]), int(idx[oi, 1])
            rv = reg[:, r, c]
            cx = xmin + (c + 0.5 + float(rv[0])) * vx
            cy = ymin + (r + 0.5 + float(rv[1])) * vy
            out.append({
                "cls": CLASSES[k],
                "score": float(scores[oi]),
                "centre": np.array([cx, cy]),
                "box": np.array([
                    cx, cy, float(rv[2]),
                    float(torch.exp(rv[3])),
                    float(torch.exp(rv[4])),
                    float(torch.exp(rv[5])),
                    float(torch.atan2(rv[6], rv[7]))])})
    return out


print("model code loaded: Detector, focal_loss, "
      "decode_boxes", flush=True)

# %% ---- notebook cell (markdown) ----
# ## Predictions — written before the run
#
# Stated for the delivered configuration (6 epochs, all
# 240 train frames, LR 3e-3, balanced focal normalization,
# seed 7). The desk run grades them; misses stand.
#
# - **T1 — the loss falls.** Epoch-6 mean total loss
#   ≤ 50% of the epoch-1 mean.
# - **T2 — the regression head learns too.** Epoch-6 mean
#   regression L1 ≤ 85% of the epoch-1 mean.
# - **T3 — the model decodes.** At score threshold 0.25,
#   at least 45 of the 60 val frames yield at least one
#   decoded box, and the total decoded count lands
#   between 150 and 3,000.
# - **T4 — Cars are found, at smoke bars.** At least 20%
#   of the 189 val Car labels are matched (centre within
#   2.0 m AND BEV IoU ≥ 0.25).
# - **T5 — the ordering follows the data.** The Car
#   matched fraction exceeds both the Pedestrian and the
#   Cyclist matched fractions (train label counts run
#   roughly 888 / 113 / 55).
# - **T6 — the small classes are not invisible.**
#   Pedestrian + Cyclist matched labels total at least 3.
# - **T7 — it fits the desk.** The full notebook run
#   (features + training + grading) finishes in
#   ≤ 75 minutes on the desk CPU.

# %% ---- notebook cell ----
import time

import numpy as np
import torch

EPOCHS = 6
LR = 3e-3

torch.manual_seed(SEED)
np.random.seed(SEED)
model = Detector().to(DEVICE)
n_params = sum(p.numel() for p in model.parameters())
opt = torch.optim.Adam(model.parameters(), lr=LR)
print(f"model: {n_params:,} parameters | {EPOCHS} epochs "
      f"x {len(train_pos)} frames | lr {LR} | device "
      f"{DEVICE}", flush=True)

EPOCH_LOSSES = []
_t0 = time.time()
for epoch in range(EPOCHS):
    order = np.random.default_rng(
        SEED + epoch).permutation(train_pos)
    tot = hl = rl = 0.0
    for step, pos in enumerate(order):
        pos = int(pos)
        feats = torch.from_numpy(FEATS[pos]).to(DEVICE)
        pidx = torch.from_numpy(PIDX[pos]).to(DEVICE)
        coords = torch.from_numpy(
            COORDS[pos].astype(np.int64)).to(DEVICE)
        heat_t = torch.from_numpy(
            heat_target(pos)).to(DEVICE)
        cells, reg_t = reg_targets(pos)
        heat, reg = model(feats, pidx, coords)
        fl, _n_pos = focal_loss(heat[0], heat_t)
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
    n = len(order)
    EPOCH_LOSSES.append({"epoch": epoch + 1,
                         "total": tot / n, "heat": hl / n,
                         "reg": rl / n})
    print(f"EPOCH {epoch + 1}/{EPOCHS} DONE: total "
          f"{tot / n:.4f} heat {hl / n:.4f} reg "
          f"{rl / n:.4f} ({time.time() - _t0:.0f} s "
          f"elapsed)", flush=True)
TIMING["train_s"] = time.time() - _t0
print(f"training {TIMING['train_s']:.1f} s", flush=True)

# %% ---- notebook cell ----
import time

import numpy as np
import torch

# --- the smoke grade ------------------------------------
# Loose bars, stated in the predictions section before
# training ran: a decoded box smoke-matches a label of
# the same class at centre distance <= 2.0 m AND BEV IoU
# >= 0.25. These are NOT the Layer 3 accuracy bars - a
# smoke match says "the model found roughly this object",
# nothing more.
SMOKE_CENTRE_BAR_M = 2.0
SMOKE_IOU_BAR = 0.25

_t0 = time.time()
model.eval()
GRADE = {c: {"labels": 0, "decoded": 0, "matched": 0,
             "dists": []} for c in CLASSES}
frames_with_boxes = 0
total_decoded = 0
with torch.no_grad():
    for pos in val_pos:
        feats = torch.from_numpy(FEATS[pos]).to(DEVICE)
        pidx = torch.from_numpy(PIDX[pos]).to(DEVICE)
        coords = torch.from_numpy(
            COORDS[pos].astype(np.int64)).to(DEVICE)
        heat, reg = model(feats, pidx, coords)
        dec = decode_boxes(heat[0], reg[0])
        lab = label_boxes(pos)
        total_decoded += len(dec)
        if dec:
            frames_with_boxes += 1
        for cls in CLASSES:
            dl = [d for d in dec if d["cls"] == cls]
            ll = [b for b in lab if b["cls"] == cls]
            st = GRADE[cls]
            st["labels"] += len(ll)
            st["decoded"] += len(dl)
            m, dists = match_class(
                dl, ll, SMOKE_CENTRE_BAR_M, SMOKE_IOU_BAR)
            st["matched"] += m
            st["dists"] += dists
        print(f"grade frame {frame_ids[pos]:06d}: "
              f"{len(lab)} labels, {len(dec)} decoded",
              flush=True)
TIMING["grade_s"] = time.time() - _t0
for cls in CLASSES:
    st = GRADE[cls]
    st["median_centre_m"] = (
        float(np.median(st["dists"])) if st["dists"]
        else None)
    st["match_frac_of_labels"] = (
        st["matched"] / max(st["labels"], 1))
    print(f"SMOKE GRADE {cls}: labels {st['labels']} "
          f"decoded {st['decoded']} matched "
          f"{st['matched']} "
          f"({st['match_frac_of_labels']:.3f} of labels) "
          f"median centre "
          f"{st['median_centre_m']}", flush=True)
print(f"frames with >= 1 decoded box: "
      f"{frames_with_boxes}/{len(val_pos)} | total "
      f"decoded {total_decoded}", flush=True)
print(f"grade {TIMING['grade_s']:.1f} s", flush=True)

# %% ---- notebook cell ----
# --- summary, checkpoint, hashes ----------------------
# The checkpoint is saved as a raw state-dict file; its
# identity is the pair (file SHA-256, member digest over
# the sorted tensor names + shapes + dtypes + bytes) -
# the prep build's lesson: record both.
import hashlib
import json
import zipfile

ckpt_path = os.path.join(
    BASE, "lidar_detector_train_checkpoint.pt")
torch.save(model.state_dict(), ckpt_path)

h = hashlib.sha256()
with open(ckpt_path, "rb") as f:
    for chunk in iter(lambda: f.read(1 << 20), b""):
        h.update(chunk)
file_sha = h.hexdigest()

sd = torch.load(ckpt_path, map_location="cpu")
m = hashlib.sha256()
for name in sorted(sd):
    t = sd[name]
    m.update(name.encode())
    m.update(str(t.shape).encode())
    m.update(str(t.dtype).encode())
    m.update(t.numpy().tobytes())
member_digest = m.hexdigest()

first_ep, last_ep = EPOCH_LOSSES[0], EPOCH_LOSSES[-1]
pred_grades = {
    "T1_loss_halves": bool(
        last_ep["total"] <= 0.50 * first_ep["total"]),
    "T2_reg_improves": bool(
        last_ep["reg"] <= 0.85 * first_ep["reg"]),
    "T3_decodes": bool(
        frames_with_boxes >= 45
        and 150 <= total_decoded <= 3000),
    "T4_car_20pct": bool(
        GRADE["Car"]["matched"]
        >= 0.20 * GRADE["Car"]["labels"]),
    "T5_ordering": bool(
        GRADE["Car"]["match_frac_of_labels"]
        > GRADE["Pedestrian"]["match_frac_of_labels"]
        and GRADE["Car"]["match_frac_of_labels"]
        > GRADE["Cyclist"]["match_frac_of_labels"]),
    "T6_small_classes": bool(
        GRADE["Pedestrian"]["matched"]
        + GRADE["Cyclist"]["matched"] >= 3),
}

grade_out = {
    c: {k: GRADE[c][k] for k in (
        "labels", "decoded", "matched",
        "median_centre_m", "match_frac_of_labels")}
    for c in CLASSES}
grade_out["frames_with_any"] = frames_with_boxes
grade_out["decoded_total"] = total_decoded

summary = {
    "notebook": "lidar-detector-train (Layer 7, "
                "notebook 2: model + smoke train)",
    "artifact_member_digest": MEMBER_DIGEST,
    "device": str(DEVICE),
    "torch_version": torch.__version__,
    "params": n_params,
    "epochs": EPOCHS, "lr": LR, "seed": SEED,
    "cap_points_kept": int(total_kept),
    "points_total": int(total_stored),
    "epoch_means": EPOCH_LOSSES,
    "grade": grade_out,
    "prediction_grades": pred_grades,
    "timings_s": TIMING,
    "checkpoint_file": os.path.basename(ckpt_path),
    "checkpoint_sha256": file_sha,
    "checkpoint_member_digest": member_digest,
    "claim_fence": "Smoke train: proves the training "
                   "pipeline learns. Not a competitive "
                   "detector; no accuracy claim.",
}
out_json = os.path.join(
    BASE, "lidar_detector_train_summary.json")
with open(out_json, "w") as f:
    json.dump(summary, f, indent=2)

zip_path = os.path.join(
    BASE, "lidar_detector_train_outputs.zip")
with zipfile.ZipFile(zip_path, "w",
                     zipfile.ZIP_DEFLATED) as z:
    z.write(out_json, os.path.basename(out_json))
    z.write(ckpt_path, os.path.basename(ckpt_path))

print("checkpoint sha256:", file_sha, flush=True)
print("checkpoint member digest:", member_digest,
      flush=True)
print("prediction grades:", pred_grades, flush=True)
print("outputs zip:", zip_path, flush=True)
print("SMOKE TRAIN DONE", flush=True)
