#!/usr/bin/env python3
"""The CADC trip — the rung-4 run-of-record detector, unmodified,
in the winter world, graded under the rung-8 Layer-3 protocol.

Design + predictions: lidar-cadc-trip-build-note.md (written
before this run; misses stand). The grading machinery
(score_frame and the BEV-IoU helpers), the Detector and
decode_boxes below are AST-segment transplants from the
lever-2 / rung-8 notebooks, which carry them byte-identical
from the fullscale build — the family's stated method. The
inference path follows the rung-8 build note: pillarize ->
per-pillar features -> decode once at the 0.05 floor, top-k
150 per class; every grade is a threshold applied to that one
decode. New code here: the CADC adapter (BIB conventions from
the Gap script) and the zip-side frame reader.

Usage:
  python3 lidar-cadc-trip.py \
      --manifest MANIFEST.csv --data-root data/cadc \
      --checkpoint lidar_detector_fullscale_checkpoint.pt \
      --out-dir OUT [--drives 2019_02_27/0079,...]
"""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
import time
import zipfile

import numpy as np

T0 = time.perf_counter()
TIMING = {}


def stamp(tag, t):
    TIMING[tag] = round(time.perf_counter() - t, 3)


def say(*a):
    print(*a, flush=True)


# ================================================================
# The contract — the prep contract, as the lever-2 / rung-8
# notebooks state it (their cell 2). Constants only.
# ================================================================
POINT_CLOUD_RANGE = [0.0, -39.68, -3.0, 69.12, 39.68, 1.0]
VOXEL_SIZE = [0.16, 0.16, 4.0]
GRID_X, GRID_Y = 432, 496
CLASSES = ["Car", "Pedestrian", "Cyclist"]
CLASS_NAMES = CLASSES
xmin, ymin = POINT_CLOUD_RANGE[0], POINT_CLOUD_RANGE[1]
vx, vy = VOXEL_SIZE[0], VOXEL_SIZE[1]
SEED = 7
SAMPLE_SEED = 7
MAX_POINTS_PER_PILLAR = 32  # the sibling cap
MAX_VOXELS = 10000

# --- the checkpoint gate values (rung 4 run of record) -----
CKPT_FILE_SHA256 = ("c37fa8eb54f2b3ada49d3e1880ffad39c0e36906d195a"
                    "3b363a5c6f4ea8e32f9")
CKPT_MEMBER_DIGEST = ("862e2ab8dd4463725a6c4051ac0fe0b47c556c4e"
                      "9548dd1aae1da9d6c400d24d")
MANIFEST_SHA256 = ("ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb678"
                   "3e55387b6f46e36c9a1")

# --- the grade settings: rung 8's, unchanged ----------------
REF_THRESH = 0.30
STACK_PICKS = {"Car": 0.40, "Pedestrian": 0.35, "Cyclist": 0.40}
IOU_BARS = [0.5, 0.7]
GRADE_FLOOR = 0.05   # decode once at this floor (rung-8 note)
GRADE_TOPK = 150     # per class (rung-8 note)


# ================================================================
# The Layer 3 grading machinery — AST-segment transplant from
# the lever-2 notebook (byte-identical there to the fullscale
# build). score_frame: greedy matching in detection-score
# order, the ignore pool, BEV polygon IoU over footprints.
# ================================================================
import numpy as np

# --- the Layer 3 grading machinery, transcribed --------
# The accuracy build's scoring, exactly as the fullscale
# build carried it: BEV polygon IoU over footprint
# corners, greedy matching in detection-score order, an
# ignore pool for entries that are not scored (unscored
# class, out of subset, or out of range). The functions
# below are byte-identical to the fullscale notebook's
# grading cell; the artifact-specific helpers that fed
# them there (label_boxes / gt_entries, which decoded
# prep rows) are not carried - here the adapter supplies
# the same entry format from nuScenes records instead.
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

CLASS_NAMES = CLASSES


# ================================================================
# The detector + decoder — AST-segment transplants from the
# lever-2 notebook (the fullscale build, as shipped).
# ================================================================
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



# ================================================================
# The inference path — the family's, per the rung-8 build note
# ("pillarize -> per-pillar features -> decode once at the
# 0.05 floor, top-k 150"). Pillar grouping and the cap draw
# follow the sibling voxelize (the Gap script carries it
# verbatim from the cap-fix build): same in-range fence, same
# (z, y, x) sort, same seeded draw over the cap. The 9-feature
# layout is the prep contract (column semantics fixed by the
# family's augmentation cell: 0-3 = x, y, z, intensity;
# 4-6 = offsets to the pillar mean; 7-8 = offsets to the
# pillar centre). Per-pillar subsample over the 32-point cap
# uses default_rng(SEED + pillar_index), frame-local — the
# choice stated in the build note, section 2.
# ================================================================
DEVICE = None  # set in main (torch is imported above)


def pillarize(points):
    pcr = np.array(POINT_CLOUD_RANGE, dtype=np.float64)
    vs = np.array(VOXEL_SIZE, dtype=np.float64)
    inside = np.all((points[:, :3] >= pcr[:3])
                    & (points[:, :3] < pcr[3:]), axis=1)
    pts = points[inside].astype(np.float64)
    idx = np.floor((pts[:, :3] - pcr[:3]) / vs).astype(np.int64)
    order = np.lexsort((idx[:, 0], idx[:, 1], idx[:, 2]))
    idx_s, pts_s = idx[order], pts[order]
    keys = (idx_s[:, 2] * GRID_Y + idx_s[:, 1]) * GRID_X \
        + idx_s[:, 0]
    uniq, starts = np.unique(keys, return_index=True)
    counts = np.diff(np.append(starts, len(pts_s)))
    n_occupied = len(uniq)
    pillars_dropped = 0
    if n_occupied > MAX_VOXELS:
        rng = np.random.default_rng(SAMPLE_SEED)
        chosen = np.sort(rng.choice(n_occupied, size=MAX_VOXELS,
                                    replace=False))
        keep = np.zeros(n_occupied, dtype=bool)
        keep[chosen] = True
        point_pillar = np.repeat(np.arange(n_occupied), counts)
        keep_pts = keep[point_pillar]
        idx_s, pts_s = idx_s[keep_pts], pts_s[keep_pts]
        keys = keys[keep_pts]
        uniq, starts = np.unique(keys, return_index=True)
        counts = np.diff(np.append(starts, len(pts_s)))
        pillars_dropped = n_occupied - MAX_VOXELS
    coords = np.stack([idx_s[starts, 1], idx_s[starts, 0]],
                      axis=1).astype(np.int32)  # (row=y, col=x)
    return {
        "coords": coords, "points": pts_s.astype(np.float32),
        "npoints": counts.astype(np.int32),
        "offsets": starts.astype(np.int64),
        "points_in_range": int(inside.sum()),
        "occupied_pillars": int(n_occupied),
        "kept_pillars": int(len(uniq)),
        "pillars_dropped": int(pillars_dropped),
    }


def detect_frame(points, mdl):
    # Returns kept rows in the sibling layout
    # [x, y, z, dx, dy, dz, yaw, cls, score], decoded once at
    # the grade floor.
    pil = pillarize(points)
    coords = pil["coords"]
    if len(coords) == 0:
        return np.zeros((0, 9), dtype=np.float64)
    pts_all = pil["points"]
    feats, pidx = [], []
    for j in range(len(coords)):
        off = int(pil["offsets"][j])
        n = int(pil["npoints"][j])
        p = pts_all[off:off + n].astype(np.float64)
        if n > MAX_POINTS_PER_PILLAR:
            rng = np.random.default_rng(SEED + j)
            sel = np.sort(rng.choice(
                n, MAX_POINTS_PER_PILLAR, replace=False))
            p = p[sel]
        m = p[:, :3].mean(axis=0)
        cx = xmin + (int(coords[j, 1]) + 0.5) * vx
        cy = ymin + (int(coords[j, 0]) + 0.5) * vy
        f = np.empty((len(p), 9), dtype=np.float32)
        f[:, 0:4] = p[:, :4].astype(np.float32)
        f[:, 4] = p[:, 0] - m[0]
        f[:, 5] = p[:, 1] - m[1]
        f[:, 6] = p[:, 2] - m[2]
        f[:, 7] = p[:, 0] - cx
        f[:, 8] = p[:, 1] - cy
        feats.append(f)
        pidx.append(np.full(len(p), j, dtype=np.int64))
    feats_t = torch.from_numpy(np.vstack(feats)).to(DEVICE)
    pidx_t = torch.from_numpy(np.concatenate(pidx)).to(DEVICE)
    coords_t = torch.from_numpy(
        coords.astype(np.int64)).to(DEVICE)
    with torch.no_grad():
        heat, reg = mdl(feats_t, pidx_t, coords_t)
    dec = decode_boxes(heat[0], reg[0],
                       thresh=GRADE_FLOOR, topk=GRADE_TOPK)
    kept = np.zeros((len(dec), 9), dtype=np.float64)
    for i, d in enumerate(dec):
        kept[i, :7] = d["box"]
        kept[i, 7] = CLASSES.index(d["cls"])
        kept[i, 8] = d["score"]
    return kept


# ================================================================
# CADC side — the adapter (BIB conventions, from the Gap
# script) and the Layer-3 entry format. New code.
# ================================================================
SCORED_MAP = {"Car": "Car", "Pedestrian": "Pedestrian",
              "Pedestrian_With_Object": "Pedestrian",
              "Bicycle": "Cyclist"}
ANIMAL_DRIVE = ("2019_02_27", "0079")


def cuboid_box(cub):
    """CADC cuboid -> (x, y, z, dx, dy, dz, yaw). Extent along
    the yaw direction is dimensions.y — the pinned Phase 1
    convention (the Gap script's cuboid_box)."""
    p, d = cub["position"], cub["dimensions"]
    return np.array([p["x"], p["y"], p["z"], d["y"], d["x"],
                     d["z"], cub["yaw"]], dtype=np.float64)


def in_range(x, y):
    return (POINT_CLOUD_RANGE[0] <= x < POINT_CLOUD_RANGE[3]
            and POINT_CLOUD_RANGE[1] <= y < POINT_CLOUD_RANGE[4])


def adapt_frame_cadc(frame):
    """One CADC frame -> (entries, animal). Entries are the
    Layer-3 entry format: scored entries are the mapped
    classes with points_count > 0; everything else (unmapped
    labels, invisible cuboids) enters the ignore pool."""
    entries = []
    animal = None
    for cub in frame["cuboids"]:
        box = cuboid_box(cub)
        cx, cy = float(box[0]), float(box[1])
        rng_ok = bool(in_range(cx, cy))
        label = cub["label"]
        if label == "Animals":
            animal = {"box": box,
                      "centre": np.array([cx, cy]),
                      "points_count": int(cub.get(
                          "points_count", 0)),
                      "in_range": rng_ok}
        mapped = SCORED_MAP.get(label)
        scored = (mapped is not None
                  and int(cub.get("points_count", 0)) > 0)
        entries.append({
            "cls": mapped, "category": label, "box": box,
            "centre": np.array([cx, cy]),
            "foot": _bev_corners(box), "moderate": True,
            "scored": bool(scored), "in_range": rng_ok})
    return entries, animal


def _pr(t):
    p = t["tp"] / (t["tp"] + t["fp"]) if t["tp"] + t["fp"] else 0.0
    r = t["tp"] / (t["tp"] + t["fn"]) if t["tp"] + t["fn"] else 0.0
    return p, r


def grade_at(kept_by_pos, entries_by_pos, thresh, iou,
             positions):
    # The Layer-3 grade over a chosen set of frames (the
    # lever-2 grade cell's logic): threshold the one decode,
    # score_frame per frame, sum.
    totals = {c: {"tp": 0, "fp": 0, "fn": 0, "ignored": 0}
              for c in CLASSES}
    for pos in positions:
        kept = kept_by_pos[pos]
        if len(kept):
            if isinstance(thresh, dict):
                lim = np.array([thresh[CLASSES[int(k)]]
                                for k in kept[:, 7]])
                kept = kept[kept[:, 8] >= lim]
            else:
                kept = kept[kept[:, 8] >= thresh]
        counts, _, _ = score_frame(
            kept, entries_by_pos[pos], iou, "all")
        for c in CLASSES:
            for key in totals[c]:
                totals[c][key] += counts[c][key]
    for c in CLASSES:
        p, r = _pr(totals[c])
        totals[c]["precision"] = round(p, 4)
        totals[c]["recall"] = round(r, 4)
    return totals


def grade_tables(kept_by_pos, entries_by_pos, positions):
    ref = {f"iou{iou}": grade_at(kept_by_pos, entries_by_pos,
                                 REF_THRESH, iou, positions)
           for iou in IOU_BARS}
    picks = {f"iou{iou}": grade_at(kept_by_pos, entries_by_pos,
                                   STACK_PICKS, iou, positions)
             for iou in IOU_BARS}
    return ref, picks


def _filter_thresh(kept, thresh):
    if not len(kept):
        return kept
    if isinstance(thresh, dict):
        lim = np.array([thresh[CLASSES[int(k)]]
                        for k in kept[:, 7]])
        return kept[kept[:, 8] >= lim]
    return kept[kept[:, 8] >= thresh]


def _file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


EXPECTED_TEST = [
    ("2018_03_06", "0006"), ("2018_03_06", "0010"),
    ("2018_03_07", "0004"),
    ("2019_02_27", "0008"), ("2019_02_27", "0009"),
    ("2019_02_27", "0020"), ("2019_02_27", "0031"),
    ("2019_02_27", "0051"), ("2019_02_27", "0058"),
    ("2019_02_27", "0059"), ("2019_02_27", "0066"),
    ("2019_02_27", "0073"), ("2019_02_27", "0076"),
    ("2019_02_27", "0079"),
]


def main():
    global DEVICE
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--drives", default="",
                    help="comma list date/drive to restrict to")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    DEVICE = torch.device("cpu")
    torch.set_num_threads(os.cpu_count() or 1)

    # --- freeze gate: the manifest itself, then the split --
    msha = _file_sha(args.manifest)
    assert msha == MANIFEST_SHA256, (
        f"MANIFEST_SHA_MISMATCH: {msha} != the frozen "
        f"manifest {MANIFEST_SHA256}")
    say("FREEZE OK manifest", msha[:12])
    rows = list(csv.DictReader(open(args.manifest)))
    test = [r for r in rows if r["partition"] == "test"]
    got_split = sorted((r["date"], r["drive"]) for r in test)
    assert got_split == sorted(EXPECTED_TEST), (
        f"TEST_SPLIT_MISMATCH: manifest test rows "
        f"{got_split} != the frozen 14")
    assert sum(int(r["frames"]) for r in test) == 1353, \
        "TEST_FRAME_COUNT_MISMATCH: manifest test frames != 1353"
    if args.drives:
        want = set(args.drives.split(","))
        test = [r for r in test
                if f"{r['date']}/{r['drive']}" in want]
    say(f"test drives in scope: {len(test)}")

    # --- checkpoint gate: THAT detector, no substitute -----
    if not os.path.exists(args.checkpoint):
        say("FULLSCALE_CHECKPOINT_NOT_FOUND: " + args.checkpoint)
        say("NEEDS_CHECKPOINT: the rung 4 run-of-record file "
            "(SHA c37fa8eb...e32f9) is not in the workspace; "
            "the build stops at the gate by design.")
        sys.exit(2)
    fsha = _file_sha(args.checkpoint)
    assert fsha == CKPT_FILE_SHA256, (
        f"CHECKPOINT_SHA_MISMATCH: {fsha} != the rung 4 run "
        f"of record {CKPT_FILE_SHA256} - this build grades "
        f"THAT detector; no substitute is used.")
    say("PIN OK checkpoint file", fsha[:12])
    _sd = torch.load(args.checkpoint, map_location="cpu")
    _h = hashlib.sha256()
    for _name in sorted(_sd):
        _t = _sd[_name]
        _h.update(_name.encode())
        _h.update(str(_t.shape).encode())
        _h.update(str(_t.dtype).encode())
        _h.update(_t.numpy().tobytes())
    digest = _h.hexdigest()
    assert digest == CKPT_MEMBER_DIGEST, (
        f"CHECKPOINT_MEMBER_DIGEST_MISMATCH: {digest} != "
        f"{CKPT_MEMBER_DIGEST}")
    say("PIN OK checkpoint member digest", digest[:12])
    model = Detector()
    model.load_state_dict(_sd, strict=True)
    n_params = sum(p.numel() for p in model.parameters())
    model.to(DEVICE)
    model.eval()
    say(f"checkpoint loaded: {n_params:,} params on {DEVICE}")

    # --- the trip: every test frame, decoded once ----------
    kept_by_pos, entries_by_pos, meta = [], [], []
    animal_rows = []
    per_frame_rows = []
    scored_census = {c: {"in": 0, "out": 0} for c in CLASSES}
    ignore_n = 0
    t_trip = time.perf_counter()
    for r in test:
        date, drive = r["date"], r["drive"]
        ddir = os.path.join(args.data_root, date, drive)
        ann_path = os.path.join(ddir, "3d_ann.json")
        asha = _file_sha(ann_path)
        assert asha == r["ann_sha256"], (
            f"ANN_SHA_MISMATCH {date}/{drive}: {asha} != "
            f"manifest {r['ann_sha256']}")
        ann = json.load(open(ann_path))
        assert len(ann) == int(r["frames"]), (
            f"FRAME_COUNT_MISMATCH {date}/{drive}")
        zip_path = os.path.join(ddir, "labeled.zip")
        zf = zipfile.ZipFile(zip_path)
        bins = sorted(n for n in zf.namelist()
                      if n.startswith(
                          "labeled/lidar_points/data/")
                      and n.endswith(".bin"))
        assert len(bins) == len(ann), (
            f"{date}/{drive}: bins {len(bins)} != frames "
            f"{len(ann)}")
        say(f"[{date}/{drive}] {len(ann)} frames")
        for fi, (frame, bname) in enumerate(zip(ann, bins)):
            points = np.frombuffer(
                zf.read(bname), dtype=np.float32) \
                .reshape(-1, 4).copy()
            kept = detect_frame(points, model)
            entries, animal = adapt_frame_cadc(frame)
            pos = len(meta)
            kept_by_pos.append(kept)
            entries_by_pos.append(entries)
            meta.append((date, drive, fi))
            for e in entries:
                if e["scored"] and e["in_range"]:
                    scored_census[e["cls"]]["in"] += 1
                elif e["scored"]:
                    scored_census[e["cls"]]["out"] += 1
                else:
                    ignore_n += 1
            kept_ref = _filter_thresh(kept, REF_THRESH)
            kept_picks = _filter_thresh(kept, STACK_PICKS)
            a_rec = None
            if (date, drive) == ANIMAL_DRIVE and animal:
                graded = (animal["points_count"] > 0
                          and animal["in_range"])
                rec = {"frame": fi,
                       "points_count": animal["points_count"],
                       "in_range": animal["in_range"],
                       "graded": bool(graded),
                       "hit_ref_2m": None, "hit_picks_2m": None,
                       "nearest_ref_m": None,
                       "nearest_picks_m": None}
                if graded:
                    for tag, kk in (("ref", kept_ref),
                                    ("picks", kept_picks)):
                        if len(kk):
                            d = np.hypot(
                                kk[:, 0] - animal["centre"][0],
                                kk[:, 1] - animal["centre"][1])
                            rec[f"nearest_{tag}_m"] = round(
                                float(d.min()), 3)
                            rec[f"hit_{tag}_2m"] = bool(
                                (d <= 2.0).any())
                        else:
                            rec[f"hit_{tag}_2m"] = False
                animal_rows.append(rec)
                a_rec = rec
            per_frame_rows.append({
                "date": date, "drive": drive, "frame": fi,
                "points": int(len(points)),
                "kept_floor": int(len(kept)),
                "kept_ref": int(len(kept_ref)),
                "kept_picks": int(len(kept_picks)),
                "animal_hit_ref_2m": (
                    a_rec["hit_ref_2m"] if a_rec else None),
                "animal_hit_picks_2m": (
                    a_rec["hit_picks_2m"] if a_rec else None),
            })
        zf.close()
        say(f"[{date}/{drive}] done "
            f"({len(meta)} frames cumulative)")
    stamp("trip pass (inference + adapt)", t_trip)

    # --- grades ---------------------------------------------
    all_pos = list(range(len(meta)))
    t_g = time.perf_counter()
    grade_ref, grade_picks = grade_tables(
        kept_by_pos, entries_by_pos, all_pos)
    per_date = {}
    for date in sorted({m[0] for m in meta}):
        pos_d = [i for i, m in enumerate(meta) if m[0] == date]
        per_date[date] = grade_at(
            kept_by_pos, entries_by_pos, REF_THRESH, 0.5, pos_d)
    stamp("grading", t_g)

    decoded = {
        "floor_total": int(sum(len(k) for k in kept_by_pos)),
        "ref_total": int(sum(
            len(_filter_thresh(k, REF_THRESH))
            for k in kept_by_pos)),
        "picks_total": int(sum(
            len(_filter_thresh(k, STACK_PICKS))
            for k in kept_by_pos)),
        "ref_by_class": {
            c: int(sum(
                int((_filter_thresh(k, REF_THRESH)[:, 7]
                     == CLASSES.index(c)).sum())
                for k in kept_by_pos if len(k)))
            for c in CLASSES},
    }

    graded_animal = [a for a in animal_rows if a["graded"]]
    hits_ref = sum(1 for a in graded_animal if a["hit_ref_2m"])
    hits_picks = sum(1 for a in graded_animal
                     if a["hit_picks_2m"])
    car_r = grade_ref["iou0.5"]["Car"]["recall"]
    ped_r = grade_ref["iou0.5"]["Pedestrian"]["recall"]
    predictions = {
        "T1_car_recall_between": bool(0.30 < car_r < 0.468),
        "T2_ped_recall_le_0.15": bool(ped_r <= 0.15),
        "T3_animal_picks_zero_ref_le_3": bool(
            hits_picks == 0 and hits_ref <= 3),
    }
    prediction_values = {
        "car_recall_ref_iou05": car_r,
        "ped_recall_ref_iou05": ped_r,
        "animal_graded_frames": len(graded_animal),
        "animal_hits_ref_2m": hits_ref,
        "animal_hits_picks_2m": hits_picks,
    }

    summary = {
        "build": "lidar-cadc-trip — the rung-4 detector on the "
                 "frozen CADC test split, Layer-3 protocol",
        "notebook": None,
        "smoke_mode": bool(args.drives),
        "machine": platform.platform(),
        "python": sys.version.split()[0],
        "torch_version": torch.__version__,
        "device": str(DEVICE),
        "checkpoint": {
            "path": os.path.abspath(args.checkpoint),
            "file_sha256": fsha, "member_digest": digest,
            "params": n_params},
        "dataset": {
            "manifest": os.path.abspath(args.manifest),
            "manifest_sha256": msha,
            "test_drives": [f"{d}/{v}" for d, v in
                            sorted(got_split)],
            "frames_graded": len(meta),
            "scored_in_range": scored_census,
            "ignore_pool_entries": ignore_n},
        "ref_thresh": REF_THRESH, "stack_picks": STACK_PICKS,
        "grade_ref": grade_ref, "grade_picks": grade_picks,
        "per_date_ref_iou05": per_date,
        "decoded": decoded,
        "animal_case_study_0079": {
            "frames_total": len(animal_rows),
            "frames_graded": len(graded_animal),
            "hits_ref_2m": hits_ref,
            "hits_picks_2m": hits_picks,
            "per_frame": animal_rows},
        "predictions": predictions,
        "prediction_values": prediction_values,
        "claim_fence": "Frozen CADC test split only (the 14 "
                       "drives of the Nov 27 freeze). This "
                       "detector, this data, the Layer-3 ruler. "
                       "No generalisation beyond those drives "
                       "is claimed.",
        "timing_s": TIMING,
        "total_wall_s": round(time.perf_counter() - T0, 1),
    }
    with open(os.path.join(
            args.out_dir, "lidar-cadc-trip-summary.json"),
            "w") as f:
        json.dump(summary, f, indent=1)
    with open(os.path.join(
            args.out_dir, "lidar-cadc-trip-per-frame.csv"),
            "w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(per_frame_rows[0].keys()))
        w.writeheader()
        w.writerows(per_frame_rows)
    say("SUMMARY WRITTEN")
    for _name, _table in (("REFERENCE (0.30)", grade_ref),
                          ("STACK PICKS", grade_picks)):
        say(f"{_name} — {len(meta)} frames:")
        for _iou in ("iou0.5", "iou0.7"):
            for _c in CLASSES:
                _t = _table[_iou][_c]
                say(f"  {_iou} {_c:11s} TP {_t['tp']:6d} FP "
                    f"{_t['fp']:6d} FN {_t['fn']:6d} ign "
                    f"{_t['ignored']:5d}  P "
                    f"{_t['precision']:.4f}  R {_t['recall']:.4f}")
    say("predictions:", predictions)
    say("prediction values:", prediction_values)


if __name__ == "__main__":
    main()
