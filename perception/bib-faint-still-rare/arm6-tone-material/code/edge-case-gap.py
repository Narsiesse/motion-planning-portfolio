#!/usr/bin/env python3
"""Arm 1 — GAP: the stack unchanged on CADC, graded; plus the
ground-residual layer graded as a detector in its own right.

Design + predictions: edge-case-gap-build-note.md (written before
this run; misses stand). The detector pipeline below (spec
constants, voxelize with the cap fix, decode, nms, the ORT repair,
run_frame) is carried VERBATIM from lidar-cap-fix.ipynb cells 7-9 —
the stack's machinery of record. Only the frame source changes:
CADC .bin files instead of KITTI odometry .bin files.

Usage:
  python3 edge-case-gap.py --manifest MANIFEST.csv \
      --data-root data/cadc --out-dir OUT [--drives 2019_02_27/0079,...]
"""
import argparse
import csv
import hashlib
import json
import os
import platform
import sys
import time

import numpy as np

T0 = time.perf_counter()
TIMING = {}


def stamp(tag, t):
    TIMING[tag] = round(time.perf_counter() - t, 3)


def say(*a):
    print(*a, flush=True)


# ================================================================
# Carried verbatim from lidar-cap-fix.ipynb (cells 7-9): the spec,
# voxelize (with the cap fix), decode, BEV IoU, NMS, ORT repair.
# ================================================================
POINT_CLOUD_RANGE = [0.0, -39.68, -3.0, 69.12, 39.68, 1.0]  # xmin..zmax
VOXEL_SIZE = [0.16, 0.16, 4.0]
MAX_POINTS_PER_VOXEL = 32
MAX_VOXELS = 10000  # fixed by the published graph's input shape
SAMPLE_SEED = 7  # the cap fix: seed for sampling an
# over-cap frame's occupied pillars down to MAX_VOXELS
GRID_X = int(round((POINT_CLOUD_RANGE[3] - POINT_CLOUD_RANGE[0]) / VOXEL_SIZE[0]))  # 432
GRID_Y = int(round((POINT_CLOUD_RANGE[4] - POINT_CLOUD_RANGE[1]) / VOXEL_SIZE[1]))  # 496
FEATURE_X = GRID_X // 2  # 216
FEATURE_Y = GRID_Y // 2  # 248
CLASS_NAMES = ["Car", "Pedestrian", "Cyclist"]
# (dx, dy, dz, rot) per anchor, reference order: class-major, 0 then 1.57 rad
ANCHORS = np.array([
    [3.9, 1.6, 1.56, 0.0], [3.9, 1.6, 1.56, 1.57],
    [0.8, 0.6, 1.73, 0.0], [0.8, 0.6, 1.73, 1.57],
    [1.76, 0.6, 1.73, 0.0], [1.76, 0.6, 1.73, 1.57],
], dtype=np.float64)
ANCHOR_BOTTOM_HEIGHTS = np.array([-1.78, -0.6, -0.6])  # per class
DIR_OFFSET = 0.78539
DECODE_SCORE_THRESH = 0.1   # the reference postprocess threshold
NMS_THRESH = 0.01           # the reference NMS IoU threshold
REPORT_THRESH = 0.30        # this portfolio's reporting threshold


def _tensor_hashes(graph):
    from onnx import numpy_helper
    return {t.name: hashlib.sha256(numpy_helper.to_array(t).tobytes()).hexdigest()
            for t in graph.initializer}


def repair_model_for_ort(src_path, dst_path):
    import onnx
    from onnx import TensorProto, helper

    model = onnx.load(src_path)
    graph = model.graph
    weights_before = _tensor_hashes(graph)

    # --- fix 1: ReduceMax keepdims stored as a list, must be an int
    n_fixed = 0
    for node in graph.node:
        if node.op_type == "ReduceMax":
            for attr in node.attribute:
                if attr.name == "keepdims" and attr.type == onnx.AttributeProto.INTS:
                    value = int(list(attr.ints)[0])
                    attr.ClearField("ints")
                    attr.type = onnx.AttributeProto.INT
                    attr.i = value
                    n_fixed += 1

    # --- fix 2: PPScatterPlugin -> standard-op scatter
    plugin = [n for n in graph.node if n.op_type == "PPScatterPlugin"]
    assert len(plugin) == 1, f"expected exactly 1 PPScatterPlugin, found {len(plugin)}"
    plugin = plugin[0]
    feat_name, idx_name, num_name = list(plugin.input)   # pillar feats, voxel_idxs, voxel_num
    out_name = list(plugin.output)[0]
    dense_h, dense_w = [int(v) for v in
                        [a for a in plugin.attribute if a.name == "dense_shape"][0].ints]
    V = MAX_VOXELS

    def init(name, arr):
        return helper.make_tensor(name, TensorProto.INT64,
                                  list(np.asarray(arr).shape),
                                  np.asarray(arr, dtype=np.int64).tobytes(), raw=True)

    new_inits = [
        init("scatter_slice_b_starts", [0, 0]), init("scatter_slice_b_ends", [V, 1]),
        init("scatter_slice_y_starts", [0, 2]), init("scatter_slice_y_ends", [V, 3]),
        init("scatter_slice_x_starts", [0, 3]), init("scatter_slice_x_ends", [V, 4]),
        init("scatter_slice_axes", [0, 1]),
        init("scatter_canvas_slice_starts", [0, 0, 0, 0]),
        init("scatter_canvas_slice_ends", [1, dense_h, dense_w, 64]),
        init("scatter_canvas_slice_axes", [0, 1, 2, 3]),
    ]
    canvas = helper.make_tensor("scatter_canvas", TensorProto.FLOAT,
                                [1, dense_h + 1, dense_w, 64],
                                np.zeros(1 * (dense_h + 1) * dense_w * 64,
                                         dtype=np.float32).tobytes(), raw=True)
    new_inits.append(canvas)

    N = helper.make_node
    new_nodes = [
        N("Slice", ["voxel_idxs", "scatter_slice_b_starts", "scatter_slice_b_ends",
                    "scatter_slice_axes"], ["scatter_col_b32"], name="scatter_col_b"),
        N("Slice", ["voxel_idxs", "scatter_slice_y_starts", "scatter_slice_y_ends",
                    "scatter_slice_axes"], ["scatter_col_y32"], name="scatter_col_y"),
        N("Slice", ["voxel_idxs", "scatter_slice_x_starts", "scatter_slice_x_ends",
                    "scatter_slice_axes"], ["scatter_col_x32"], name="scatter_col_x"),
        N("Cast", ["scatter_col_b32"], ["scatter_col_b"], name="scatter_cast_b", to=TensorProto.INT64),
        N("Cast", ["scatter_col_y32"], ["scatter_col_y"], name="scatter_cast_y", to=TensorProto.INT64),
        N("Cast", ["scatter_col_x32"], ["scatter_col_x"], name="scatter_cast_x", to=TensorProto.INT64),
        N("Squeeze", ["scatter_col_b"], ["scatter_idx_b"], name="scatter_sq_b", axes=[1]),
        N("Squeeze", ["scatter_col_y"], ["scatter_idx_y"], name="scatter_sq_y", axes=[1]),
        N("Squeeze", ["scatter_col_x"], ["scatter_idx_x"], name="scatter_sq_x", axes=[1]),
        N("Range", ["scatter_range_start", "scatter_range_end", "scatter_range_step"],
          ["scatter_rows"], name="scatter_range"),
        N("Cast", ["voxel_num"], ["scatter_num64"], name="scatter_cast_num", to=TensorProto.INT64),
        N("Squeeze", ["scatter_num64"], ["scatter_num"], name="scatter_sq_num", axes=[0]),
        N("Less", ["scatter_rows", "scatter_num"], ["scatter_valid"], name="scatter_less"),
        N("Where", ["scatter_valid", "scatter_idx_y", "scatter_spill_row"],
          ["scatter_idx_y_safe"], name="scatter_where_y"),
        N("Unsqueeze", ["scatter_idx_b"], ["scatter_idx_b2"], name="scatter_un_b", axes=[1]),
        N("Unsqueeze", ["scatter_idx_y_safe"], ["scatter_idx_y2"], name="scatter_un_y", axes=[1]),
        N("Unsqueeze", ["scatter_idx_x"], ["scatter_idx_x2"], name="scatter_un_x", axes=[1]),
        N("Concat", ["scatter_idx_b2", "scatter_idx_y2", "scatter_idx_x2"],
          ["scatter_indices"], axis=1, name="scatter_concat"),
        N("ScatterND", ["scatter_canvas", "scatter_indices", feat_name],
          ["scatter_dense_tall"], name="scatter_nd"),
        N("Slice", ["scatter_dense_tall", "scatter_canvas_slice_starts",
                    "scatter_canvas_slice_ends", "scatter_canvas_slice_axes"],
          ["scatter_dense_nhwc"], name="scatter_crop"),
        N("Transpose", ["scatter_dense_nhwc"], [out_name], name="scatter_to_nchw",
          perm=[0, 3, 1, 2]),
    ]
    new_inits += [
        helper.make_tensor("scatter_range_start", TensorProto.INT64, [], [0]),
        helper.make_tensor("scatter_range_end", TensorProto.INT64, [], [V]),
        helper.make_tensor("scatter_range_step", TensorProto.INT64, [], [1]),
        # rows at or beyond voxel_num aim at this spill row (index
        # dense_h, one past the last real row); it is cropped away
        helper.make_tensor("scatter_spill_row", TensorProto.INT64, [V],
                           np.full(V, dense_h, dtype=np.int64).tobytes(), raw=True),
    ]

    nodes = list(graph.node)
    pos = nodes.index(plugin)
    nodes[pos:pos + 1] = new_nodes
    del graph.node[:]
    graph.node.extend(nodes)
    graph.initializer.extend(new_inits)

    weights_after = _tensor_hashes(graph)
    assert all(weights_after[k] == v for k, v in weights_before.items()), \
        "an original initializer changed - repair is not clean"
    onnx.save(model, dst_path)
    return {"keepdims_fixed": n_fixed, "nodes_added": len(new_nodes),
            "initializers_checked": len(weights_before)}


def voxelize(points):
    pcr = np.array(POINT_CLOUD_RANGE, dtype=np.float64)
    vs = np.array(VOXEL_SIZE, dtype=np.float64)
    inside = np.all((points[:, :3] >= pcr[:3]) & (points[:, :3] < pcr[3:]), axis=1)
    pts = points[inside]
    idx = np.floor((pts[:, :3] - pcr[:3]) / vs).astype(np.int64)  # (n,3): x,y,z idx

    order = np.lexsort((idx[:, 0], idx[:, 1], idx[:, 2]))  # group by (z,y,x)
    idx_s, pts_s = idx[order], pts[order]
    keys = (idx_s[:, 2] * GRID_Y + idx_s[:, 1]) * GRID_X + idx_s[:, 0]
    uniq, starts = np.unique(keys, return_index=True)
    n_occupied = len(uniq)
    pillars_dropped = 0
    if n_occupied > MAX_VOXELS:
        # THE CAP FIX (carried verbatim): sample occupied pillars
        # down to exactly MAX_VOXELS, seeded per frame.
        rng = np.random.default_rng(SAMPLE_SEED)
        chosen = np.sort(rng.choice(n_occupied, size=MAX_VOXELS,
                                    replace=False))
        counts = np.diff(np.append(starts, len(pts_s)))
        pillar_of_point = np.repeat(np.arange(n_occupied), counts)
        keep_pts = np.isin(pillar_of_point, chosen)
        idx_s, pts_s = idx_s[keep_pts], pts_s[keep_pts]
        keys = keys[keep_pts]
        uniq, starts = np.unique(keys, return_index=True)
        pillars_dropped = n_occupied - MAX_VOXELS
    n_vox = len(uniq)

    voxels = np.zeros((MAX_VOXELS, MAX_POINTS_PER_VOXEL, 10), dtype=np.float32)
    voxel_idxs = np.zeros((MAX_VOXELS, 4), dtype=np.int32)
    for v, s in enumerate(starts):
        e = starts[v + 1] if v + 1 < len(starts) else len(pts_s)
        members = pts_s[s:e][:MAX_POINTS_PER_VOXEL]
        n = len(members)
        z_i, y_i, x_i = (int(idx_s[s, 2]), int(idx_s[s, 1]), int(idx_s[s, 0]))
        centre = np.array([x_i, y_i, z_i]) * vs + pcr[:3] + vs / 2.0
        feats = np.zeros((n, 10), dtype=np.float64)
        feats[:, 0:4] = members
        feats[:, 4:7] = members[:, :3] - members[:, :3].mean(axis=0)
        feats[:, 7:10] = members[:, :3] - centre[[0, 1, 2]]
        voxels[v, :n] = feats.astype(np.float32)
        voxel_idxs[v] = [0, z_i, y_i, x_i]
    voxel_num = np.array([n_vox], dtype=np.int32)
    cap = {"occupied_pillars": int(n_occupied),
           "pillars_dropped": int(pillars_dropped)}
    return voxels, voxel_idxs, voxel_num, n_vox, cap


def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


def decode(cls_preds, box_preds, dir_preds, score_thresh=DECODE_SCORE_THRESH):
    cls = cls_preds[0].reshape(-1, 6, 3)     # (loc, anchor, class)
    box = box_preds[0].reshape(-1, 6, 7)
    dirp = dir_preds[0].reshape(-1, 6, 2)
    probs = _sigmoid(cls)
    scores = probs.max(axis=2)
    cls_ids = probs.argmax(axis=2)

    loc = np.arange(FEATURE_X * FEATURE_Y)
    col = (loc % FEATURE_X).astype(np.float64)
    row = (loc // FEATURE_X).astype(np.float64)
    xa = POINT_CLOUD_RANGE[0] + col * (POINT_CLOUD_RANGE[3] - POINT_CLOUD_RANGE[0]) / (FEATURE_X - 1)
    ya = POINT_CLOUD_RANGE[1] + row * (POINT_CLOUD_RANGE[4] - POINT_CLOUD_RANGE[1]) / (FEATURE_Y - 1)

    cand = []
    hit_loc, hit_anchor = np.nonzero(scores >= score_thresh)
    for li, ai in zip(hit_loc, hit_anchor):
        a = ANCHORS[ai]
        dxa, dya, dza, ra = a
        za = dza / 2.0 + ANCHOR_BOTTOM_HEIGHTS[ai // 2]
        e = box[li, ai]
        diag = np.hypot(dxa, dya)
        x = e[0] * diag + xa[li]
        y = e[1] * diag + ya[li]
        z = e[2] * dza + za
        dx, dy, dz = np.exp(e[3]) * dxa, np.exp(e[4]) * dya, np.exp(e[5]) * dza
        dir_label = 0 if dirp[li, ai, 0] > dirp[li, ai, 1] else 1
        period = np.pi
        val = (e[6] + ra) - DIR_OFFSET
        dir_rot = val - np.floor(val / (period + 1e-8)) * period
        yaw = dir_rot + DIR_OFFSET + period * dir_label
        cand.append([x, y, z, dx, dy, dz, yaw, int(cls_ids[li, ai]),
                     float(scores[li, ai])])
    return np.array(cand, dtype=np.float64) if cand else np.zeros((0, 9))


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
    """Sutherland-Hodgman: clip convex subject by convex clip polygon."""
    def inside(p, a, b):
        return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0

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


def nms(cand, thresh=NMS_THRESH):
    if len(cand) == 0:
        return cand
    order = np.argsort(-cand[:, 8], kind="stable")
    cand = cand[order]
    reach = 0.5 * np.hypot(cand[:, 3], cand[:, 4])
    keep = []
    suppressed = np.zeros(len(cand), dtype=bool)
    for i in range(len(cand)):
        if suppressed[i]:
            continue
        keep.append(i)
        d = np.abs(cand[:, 0] - cand[i, 0]) + np.abs(cand[:, 1] - cand[i, 1])
        near = np.nonzero((d < reach + reach[i]) & ~suppressed)[0]
        for j in near:
            if j > i and bev_iou(cand[i], cand[j]) >= thresh:
                suppressed[j] = True
    return cand[keep]


# ================================================================
# CADC side — loader, cuboids, ground residual, graders (new code)
# ================================================================
MODEL_BYTES = 19342067
MODEL_SHA256 = ("b48eada794191301b1255a327542b772152fd9a9364"
                "b2c7c184e11e58bcbf517")
SWEPT_THRESH = {"Car": 0.40, "Pedestrian": 0.35, "Cyclist": 0.40}
DET_FOR_CADC = {"Car": "Car", "Pedestrian": "Pedestrian",
                "Bicycle": "Cyclist", "Pedestrian With Object": "Pedestrian"}
RANGE_X = (POINT_CLOUD_RANGE[0], POINT_CLOUD_RANGE[3])
RANGE_Y = (POINT_CLOUD_RANGE[1], POINT_CLOUD_RANGE[4])
BAND_LO, BAND_HI = 0.15, 1.2     # residual height band (m), per build note
GROUND_CELL = 0.8                # ground-estimate BEV cell (m)
CLUSTER_CELL = 0.4               # blind-cluster grid (m)
MIN_CLUSTER_POINTS = 3


def cuboid_box(cub):
    """CADC cuboid -> (x, y, z, dx, dy, dz, yaw) in the detector's box
    convention. Extent along the yaw direction is dimensions.y and
    across is dimensions.x — the pinned Phase 1 convention."""
    p, d = cub["position"], cub["dimensions"]
    return np.array([p["x"], p["y"], p["z"], d["y"], d["x"], d["z"],
                     cub["yaw"]], dtype=np.float64)


def points_in_cuboid(points_xyz, cub):
    """Pinned convention (Phase 1): translate by -position, rotate
    about z by -yaw, half-extents (dim.y, dim.x, dim.z)/2."""
    p = cub["position"]
    rel = points_xyz - np.array([p["x"], p["y"], p["z"]])
    c, s = np.cos(-cub["yaw"]), np.sin(-cub["yaw"])
    xr = rel[:, 0] * c - rel[:, 1] * s
    yr = rel[:, 0] * s + rel[:, 1] * c
    d = cub["dimensions"]
    return ((np.abs(xr) <= d["y"] / 2) & (np.abs(yr) <= d["x"] / 2)
            & (np.abs(rel[:, 2]) <= d["z"] / 2))


def in_range(x, y):
    return (RANGE_X[0] <= x < RANGE_X[1]) and (RANGE_Y[0] <= y < RANGE_Y[1])


def ground_heights(points_xyz):
    """Height above estimated ground for every point, plus a mask of
    points whose ground cell stayed unfilled (excluded downstream)."""
    gx = int(np.ceil((RANGE_X[1] - RANGE_X[0]) / GROUND_CELL))
    gy = int(np.ceil((RANGE_Y[1] - RANGE_Y[0]) / GROUND_CELL))
    sel = ((points_xyz[:, 0] >= RANGE_X[0]) & (points_xyz[:, 0] < RANGE_X[1])
           & (points_xyz[:, 1] >= RANGE_Y[0]) & (points_xyz[:, 1] < RANGE_Y[1]))
    cx = np.clip(((points_xyz[:, 0] - RANGE_X[0]) / GROUND_CELL).astype(int), 0, gx - 1)
    cy = np.clip(((points_xyz[:, 1] - RANGE_Y[0]) / GROUND_CELL).astype(int), 0, gy - 1)
    ground = np.full((gx, gy), np.nan)
    if sel.any():
        order = np.lexsort((points_xyz[:, 2], cy, cx))
        # per-cell 10th percentile via sorted scan
        keys = cx[order] * gy + cy[order]
        zs = points_xyz[order, 2]
        uniq, starts, counts = np.unique(keys, return_index=True,
                                         return_counts=True)
        for u, st, ct in zip(uniq, starts, counts):
            if ct >= 5:
                ground[u // gy, u % gy] = zs[st + int(0.10 * (ct - 1))]
    filled = ~np.isnan(ground)
    # fill empty cells from nearest filled neighbour (dilation passes)
    for _ in range(max(gx, gy)):
        if filled.all():
            break
        padded = np.pad(ground, 1, mode="edge")
        vals = []
        for dx in range(3):
            for dy in range(3):
                vals.append(padded[dx:dx + gx, dy:dy + gy])
        stack = np.stack(vals)
        with np.errstate(all="ignore"):
            mean = np.nanmean(stack, axis=0)
        newly = ~filled & ~np.isnan(mean)
        if not newly.any():
            break
        ground[newly] = mean[newly]
        filled |= newly
    # 3x3 mean smoothing over filled cells
    if filled.any():
        g0 = np.where(filled, ground, 0.0)
        w = filled.astype(np.float64)
        gs = np.zeros_like(ground)
        ws = np.zeros_like(ground)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                gs += np.roll(np.roll(g0, dx, 0), dy, 1)
                ws += np.roll(np.roll(w, dx, 0), dy, 1)
        ground = np.where(filled & (ws > 0), gs / np.maximum(ws, 1e-9), ground)
    cell_ok = filled[cx, cy] & sel
    h = np.where(cell_ok, points_xyz[:, 2] - ground[cx, cy], np.nan)
    return h, cell_ok


def blind_clusters(points_xyz, heights, ok_mask):
    """Connected components (8-neighbour) over CLUSTER_CELL occupancy
    of in-band residual points. Returns list of (centroid_xy, n_pts,
    member_point_indices)."""
    res = ok_mask & (heights >= BAND_LO) & (heights <= BAND_HI)
    idxs = np.nonzero(res)[0]
    if len(idxs) == 0:
        return [], idxs
    cells = {}
    for i in idxs:
        key = (int(points_xyz[i, 0] / CLUSTER_CELL),
               int(points_xyz[i, 1] / CLUSTER_CELL))
        cells.setdefault(key, []).append(i)
    seen = set()
    clusters = []
    for key in cells:
        if key in seen:
            continue
        stack = [key]
        seen.add(key)
        members = []
        while stack:
            k = stack.pop()
            members.extend(cells[k])
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nk = (k[0] + dx, k[1] + dy)
                    if nk in cells and nk not in seen:
                        seen.add(nk)
                        stack.append(nk)
        if len(members) >= MIN_CLUSTER_POINTS:
            pts = points_xyz[members]
            clusters.append((pts[:, :2].mean(axis=0), len(members),
                             np.array(members)))
    return clusters, idxs


def greedy_match_det(det_boxes, det_scores, cub_boxes, gate):
    """One-to-one greedy by descending score. gate: ('iou', t) or
    ('dist', t). Returns (matched_cub_idx set, matched_det_idx set)."""
    order = np.argsort(-det_scores, kind="stable")
    used_c = set()
    used_d = set()
    for di in order:
        best, best_v = None, None
        for ci, cb in enumerate(cub_boxes):
            if ci in used_c:
                continue
            if gate[0] == "iou":
                v = bev_iou(det_boxes[di], cb)
                ok = v >= gate[1]
            else:
                v = -float(np.hypot(det_boxes[di][0] - cb[0],
                                    det_boxes[di][1] - cb[1]))
                ok = -v <= gate[1]
            if ok and (best_v is None or v > best_v):
                best, best_v = ci, v
        if best is not None:
            used_c.add(best)
            used_d.add(int(di))
    return used_c, used_d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--model", default=os.path.expanduser(
        "~/workspace/goals/motion-planning-learning-portfolio/"
        "hidden_files/lidar-sequence-scratch/pointpillar.onnx"))
    ap.add_argument("--drives", default="",
                    help="comma list date/drive to restrict to")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    import onnxruntime as ort
    import onnx as onnx_lib

    # --- model pin check (the stack's pinned artifact) -------------
    data = open(args.model, "rb").read()
    assert len(data) == MODEL_BYTES, f"model bytes {len(data)} != {MODEL_BYTES}"
    got = hashlib.sha256(data).hexdigest()
    assert got == MODEL_SHA256, "model SHA-256 mismatch - not the pinned artifact"
    say("PIN OK pointpillar.onnx", len(data), got[:12])
    ort_path = os.path.join(args.out_dir, "pointpillar_ort.onnx")
    repair_info = repair_model_for_ort(args.model, ort_path)
    say("repair:", repair_info)
    session = ort.InferenceSession(ort_path, providers=["CPUExecutionProvider"])
    say("execution provider:", session.get_providers())

    def run_frame(points):
        voxels, voxel_idxs, voxel_num, n_vox, cap = voxelize(points)
        t = time.perf_counter()
        cls_p, box_p, dir_p = session.run(
            None, {"voxels": voxels, "voxel_idxs": voxel_idxs,
                   "voxel_num": voxel_num})
        infer_s = time.perf_counter() - t
        cand = decode(cls_p, box_p, dir_p)
        kept_all = nms(cand)
        kept = (kept_all[kept_all[:, 8] >= REPORT_THRESH]
                if len(kept_all) else kept_all)
        return kept, infer_s, cap

    # --- frozen test drives ----------------------------------------
    rows = list(csv.DictReader(open(args.manifest)))
    test = [r for r in rows if r["partition"] == "test"]
    if args.drives:
        want = set(args.drives.split(","))
        test = [r for r in test
                if f"{r['date']}/{r['drive']}" in want]
    say(f"test drives in scope: {len(test)}")

    # aggregation: stats[(cadc_class, date)] and totals per class
    def new_stat():
        return {"cub_vis_range": 0, "cub_ann_range": 0, "cub_all": 0,
                "det_tp_iou": 0, "det_tp_dist": 0, "det_tp_swept": 0,
                "res_signal": 0, "res_blind": 0}
    stats = {}
    det_fp = {c: 0 for c in CLASS_NAMES}          # named-class FPs (IoU gate)
    det_n = {c: 0 for c in CLASS_NAMES}
    animal_frames = []
    per_frame_rows = []
    total_frames = 0
    t_det = time.perf_counter()

    for r in test:
        date, drive = r["date"], r["drive"]
        ddir = os.path.join(args.data_root, date, drive)
        ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
        lidar_dir = os.path.join(ddir, "labeled", "lidar_points", "data")
        bins = sorted(os.listdir(lidar_dir))
        assert len(bins) == len(ann), f"{date}/{drive}: bins {len(bins)} != frames {len(ann)}"
        say(f"[{date}/{drive}] {len(ann)} frames")
        for fi, (frame, bname) in enumerate(zip(ann, bins)):
            total_frames += 1
            points = np.fromfile(os.path.join(lidar_dir, bname),
                                 dtype=np.float32).reshape(-1, 4)
            kept, infer_s, cap = run_frame(points)
            heights, ok_mask = ground_heights(points[:, :3])
            clusters, _res_idx = blind_clusters(points[:, :3], heights, ok_mask)
            cubs = frame["cuboids"]
            cboxes = [cuboid_box(c) for c in cubs]
            # cluster centroids as pseudo-boxes for the dist gate
            cl_xy = np.array([c[0] for c in clusters]) if clusters else np.zeros((0, 2))

            # --- frame-level one-to-one matching, flags per cuboid --
            # Targets: LiDAR-visible, in-range cuboids only (the
            # headline population). Matching is done once per frame
            # per gate so one detection can never satisfy two cuboids.
            tgt = [ci for ci, c in enumerate(cubs)
                   if c.get("points_count", 0) > 0
                   and in_range(cboxes[ci][0], cboxes[ci][1])]
            flags = {"iou": set(), "dist": set(), "swept": set(),
                     "any": set(), "blind": set()}
            if len(kept) and tgt:
                mc, _ = greedy_match_det(
                    kept, kept[:, 8], [cboxes[ci] for ci in tgt],
                    ("dist", 2.0))
                flags["any"] = {tgt[i] for i in mc}
            for cname in CLASS_NAMES:
                cid = CLASS_NAMES.index(cname)
                group = [ci for ci in tgt
                         if DET_FOR_CADC.get(cubs[ci]["label"]) == cname]
                if not group:
                    continue
                sel = kept[kept[:, 7] == cid] if len(kept) else kept
                if not len(sel):
                    continue
                gboxes = [cboxes[ci] for ci in group]
                mc, _ = greedy_match_det(sel, sel[:, 8], gboxes, ("iou", 0.5))
                flags["iou"] |= {group[i] for i in mc}
                mc, _ = greedy_match_det(sel, sel[:, 8], gboxes, ("dist", 2.0))
                flags["dist"] |= {group[i] for i in mc}
                sel_s = sel[sel[:, 8] >= SWEPT_THRESH[cname]]
                if len(sel_s):
                    mc, _ = greedy_match_det(sel_s, sel_s[:, 8], gboxes, ("iou", 0.5))
                    flags["swept"] |= {group[i] for i in mc}
            if len(cl_xy) and tgt:
                order = np.argsort([-clusters[i][1] for i in range(len(clusters))])
                used = set()
                for oi in order:
                    d = np.hypot(cl_xy[oi, 0] - np.array([cboxes[ci][0] for ci in tgt]),
                                 cl_xy[oi, 1] - np.array([cboxes[ci][1] for ci in tgt]))
                    j = int(np.argmin(d))
                    if d[j] <= 2.0 and tgt[j] not in used:
                        used.add(tgt[j])
                        flags["blind"].add(tgt[j])

            matched_det_iou_all = set()
            for ci, cub in enumerate(cubs):
                cls = cub["label"]
                key = (cls, date)
                st = stats.setdefault(key, new_stat())
                st["cub_all"] += 1
                cb = cboxes[ci]
                if date == "2019_02_27" and drive == "0079" and cls == "Animals":
                    # case-study recorder: every frame, grades only
                    # where the animal is visible and in range
                    vis_rng = (cub.get("points_count", 0) > 0
                               and in_range(cb[0], cb[1]))
                    a_sig = None
                    if cub.get("points_count", 0) >= 3:
                        inside = points_in_cuboid(points[:, :3], cub)
                        if inside.any():
                            h_in = heights[inside]
                            a_sig = bool(np.sum((h_in >= BAND_LO)
                                                & (h_in <= BAND_HI)) >= 3)
                    animal_frames.append({
                        "frame": fi,
                        "points_count": int(cub.get("points_count", 0)),
                        "in_range": bool(in_range(cb[0], cb[1])),
                        "det_any_hit_2m": (ci in flags["any"]) if vis_rng else None,
                        "res_signal": a_sig if vis_rng else None,
                        "res_blind_hit_2m": (ci in flags["blind"]) if vis_rng else None,
                    })
                if not in_range(cb[0], cb[1]):
                    continue
                st["cub_ann_range"] += 1
                if cub.get("points_count", 0) <= 0:
                    continue
                st["cub_vis_range"] += 1
                # detector grades from the frame-level matching flags
                if ci in flags["iou"]:
                    st["det_tp_iou"] += 1
                if ci in flags["dist"]:
                    st["det_tp_dist"] += 1
                if ci in flags["swept"]:
                    st["det_tp_swept"] += 1
                if ci in flags["any"]:
                    st["any_tp_dist"] = st.get("any_tp_dist", 0) + 1
                # residual signal presence: >=3 of the cuboid's own
                # points in the height band (only possible if the
                # annotation says >=3 points exist)
                sig = None
                if cub.get("points_count", 0) >= 3:
                    inside = points_in_cuboid(points[:, :3], cub)
                    if inside.any():
                        h_in = heights[inside]
                        n_band = int(np.sum((h_in >= BAND_LO) & (h_in <= BAND_HI)))
                        sig = n_band >= 3
                        if sig:
                            st["res_signal"] += 1
                if ci in flags["blind"]:
                    st["res_blind"] += 1
            # detector FPs for named classes (IoU gate, vs all cuboids
            # of the mapped CADC classes)
            for cid, cname in enumerate(CLASS_NAMES):
                sel = kept[kept[:, 7] == cid] if len(kept) else kept
                if not len(sel):
                    continue
                det_n[cname] += len(sel)
                targets = [cboxes[ci] for ci, c in enumerate(cubs)
                           if DET_FOR_CADC.get(c["label"]) == cname
                           and in_range(cboxes[ci][0], cboxes[ci][1])]
                if targets:
                    _, used_d = greedy_match_det(sel, sel[:, 8], targets, ("iou", 0.5))
                    det_fp[cname] += len(sel) - len(used_d)
                else:
                    det_fp[cname] += len(sel)
            # blind-cluster FPs: clusters matching no annotated cuboid
            n_cl_fp = 0
            for cxy, _n, _m in clusters:
                if not any(np.hypot(cxy[0] - cb[0], cxy[1] - cb[1]) <= 2.0
                           for cb in cboxes):
                    n_cl_fp += 1
            per_frame_rows.append({
                "date": date, "drive": drive, "frame": fi,
                "points": int(len(points)),
                "kept_total": int(len(kept)),
                "clusters": len(clusters), "cluster_fp": n_cl_fp,
                "infer_s": round(infer_s, 3),
                "pillars_dropped": cap["pillars_dropped"],
            })
        say(f"[{date}/{drive}] done ({total_frames} frames cumulative)")
    stamp("detector+residual pass", t_det)

    # --- assemble summary -------------------------------------------
    def recall(num, den):
        return round(num / den, 4) if den else None

    per_class = {}
    for (cls, date), st in sorted(stats.items()):
        e = per_class.setdefault(cls, {"by_date": {}})
        e["by_date"][date] = {
            "cuboids_visible_in_range": st["cub_vis_range"],
            "cuboids_annotated_in_range": st["cub_ann_range"],
            "cuboids_all": st["cub_all"],
            "det_recall_iou05": recall(st["det_tp_iou"], st["cub_vis_range"]),
            "det_recall_dist2m": recall(st["det_tp_dist"], st["cub_vis_range"]),
            "det_recall_swept_iou05": recall(st["det_tp_swept"], st["cub_vis_range"]),
            "det_anyclass_recall_dist2m": recall(st.get("any_tp_dist", 0), st["cub_vis_range"]),
            "res_signal_recall": recall(st["res_signal"], st["cub_vis_range"]),
            "res_blind_recall_dist2m": recall(st["res_blind"], st["cub_vis_range"]),
        }
    for cls, e in per_class.items():
        tot = new_stat()
        tot["any_tp_dist"] = 0
        for (c2, _d), st in stats.items():
            if c2 == cls:
                for k in tot:
                    tot[k] += st.get(k, 0)
        e["total"] = {
            "cuboids_visible_in_range": tot["cub_vis_range"],
            "cuboids_annotated_in_range": tot["cub_ann_range"],
            "cuboids_all": tot["cub_all"],
            "det_recall_iou05": recall(tot["det_tp_iou"], tot["cub_vis_range"]),
            "det_recall_dist2m": recall(tot["det_tp_dist"], tot["cub_vis_range"]),
            "det_recall_swept_iou05": recall(tot["det_tp_swept"], tot["cub_vis_range"]),
            "det_anyclass_recall_dist2m": recall(tot.get("any_tp_dist", 0), tot["cub_vis_range"]),
            "res_signal_recall": recall(tot["res_signal"], tot["cub_vis_range"]),
            "res_blind_recall_dist2m": recall(tot["res_blind"], tot["cub_vis_range"]),
        }
    precision = {}
    for cname in CLASS_NAMES:
        tp = sum(st["det_tp_iou"] for (cls, _), st in stats.items()
                 if DET_FOR_CADC.get(cls) == cname)
        precision[cname] = {
            "detections": det_n[cname], "tp_iou05": tp,
            "fp_iou05": det_fp[cname],
            "precision_iou05": recall(tp, tp + det_fp[cname]),
        }
    cl_fp_total = sum(r["cluster_fp"] for r in per_frame_rows)
    summary = {
        "build": "edge-case-gap (Arm 1 GAP)",
        "machine": platform.platform(),
        "python": sys.version.split()[0],
        "onnxruntime": ort.__version__, "onnx": onnx_lib.__version__,
        "model_sha256": got, "repair": repair_info,
        "manifest": os.path.abspath(args.manifest),
        "manifest_sha256": hashlib.sha256(open(args.manifest, "rb").read()).hexdigest(),
        "test_drives": [f"{r['date']}/{r['drive']}" for r in test],
        "frames_graded": total_frames,
        "per_class": per_class,
        "detector_precision_named_classes": precision,
        "blind_clusters_total": int(sum(r["clusters"] for r in per_frame_rows)),
        "blind_cluster_fp_total": int(cl_fp_total),
        "blind_cluster_fp_per_frame": round(cl_fp_total / max(total_frames, 1), 3),
        "animal_case_study_0079": animal_frames,
        "timing_s": TIMING,
        "total_wall_s": round(time.perf_counter() - T0, 1),
    }
    with open(os.path.join(args.out_dir, "edge-case-gap-summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    with open(os.path.join(args.out_dir, "edge-case-gap-per-frame.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(per_frame_rows[0].keys()))
        w.writeheader()
        w.writerows(per_frame_rows)
    say("SUMMARY WRITTEN")
    say(json.dumps({"frames": total_frames,
                    "cluster_fp_per_frame": summary["blind_cluster_fp_per_frame"],
                    "animal_frames_graded": len(animal_frames)}, indent=1))


if __name__ == "__main__":
    main()
