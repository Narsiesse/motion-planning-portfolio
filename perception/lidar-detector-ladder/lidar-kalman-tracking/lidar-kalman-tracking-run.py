# ===== cell 3 =====
import subprocess
import sys

# The detector stack is two standard wheels, pinned exactly
# as in the sibling lidar-3d build; remotezip is the data
# fetch tool for section 3.
subprocess.run([sys.executable, "-m", "pip", "install", "--quiet",
                "onnxruntime==1.32.0", "onnx==1.23.2",
                "remotezip==0.12.6"], check=True)

import numpy as np
import onnx
import onnxruntime as ort

print("python:      ", sys.version.split()[0])
print("numpy:       ", np.__version__)
print("onnx:        ", onnx.__version__)
print("onnxruntime: ", ort.__version__)
print("providers available:", ort.get_available_providers())
print("ENVIRONMENT GATE PASSED")

# ===== cell 5 =====
import time

_FETCH_T0 = time.perf_counter()

import hashlib
import os
import urllib.request

BASE = r"C:\content\lidar_kalman_tracking"
FRAMES_DIR = os.path.join(BASE, "frames")
os.makedirs(FRAMES_DIR, exist_ok=True)
MODEL_PATH = os.path.join(BASE, "pointpillar.onnx")
MODEL_ORT_PATH = os.path.join(BASE, "pointpillar_ort.onnx")
XCHECK_PATH = os.path.join(BASE, "000008_xcheck.bin")

MODEL_URL = ("https://media.githubusercontent.com/media/"
             "NVIDIA-AI-IOT/CUDA-PointPillars/main/model/"
             "pointpillar.onnx")
MODEL_BYTES = 19342067
MODEL_SHA256 = ("b48eada794191301b1255a327542b772152fd9a9364"
                "b2c7c184e11e58bcbf517")

XCHECK_URL = ("https://raw.githubusercontent.com/open-mmlab/"
              "mmdetection3d/v1.4.0/demo/data/kitti/000008.bin")
XCHECK_BYTES = 275808
XCHECK_SHA256 = ("3b9de6cc966534900f6a1bdc93b21772e47a334e"
                 "b2ef18082021956520d902d1")

# The sequence archive: ~85 GB whole; we fetch slices only.
ARCHIVE_URL = ("https://s3.eu-central-1.amazonaws.com/"
               "avg-kitti/data_odometry_velodyne.zip")
ARCHIVE_TOTAL_BYTES = 84786535790
SEQUENCE = "00"
START_FRAME = 0
N_FRAMES = 200


def fetch_pinned(url, path, exp_bytes, exp_sha256):
    if not os.path.exists(path):
        print("downloading", url)
        urllib.request.urlretrieve(url, path)
    data = open(path, "rb").read()
    assert len(data) == exp_bytes, (
        f"{path}: {len(data)} bytes, expected {exp_bytes} - "
        "download is wrong or truncated; delete it and re-run")
    got = hashlib.sha256(data).hexdigest()
    assert got == exp_sha256, (
        f"{path}: SHA-256 mismatch - file is NOT the pinned "
        "artifact; refusing to use it")
    print("PIN OK", os.path.basename(path), len(data), got[:12])


fetch_pinned(MODEL_URL, MODEL_PATH, MODEL_BYTES, MODEL_SHA256)
fetch_pinned(XCHECK_URL, XCHECK_PATH, XCHECK_BYTES, XCHECK_SHA256)

# --- the sequence slice, via range requests ----------------
from remotezip import RemoteZip

fetched_bytes = 0
frame_paths = []
with RemoteZip(ARCHIVE_URL) as z:
    for i in range(START_FRAME, START_FRAME + N_FRAMES):
        name = (f"dataset/sequences/{SEQUENCE}/velodyne/"
                f"{i:06d}.bin")
        exp_size = z.getinfo(name).file_size
        path = os.path.join(FRAMES_DIR, f"{i:06d}.bin")
        if os.path.exists(path) and \
                os.path.getsize(path) != exp_size:
            os.remove(path)  # truncated cache entry: re-fetch
        if not os.path.exists(path):
            data = z.read(name)  # CRC-checked by the zip reader
            assert len(data) == exp_size
            with open(path, "wb") as f:
                f.write(data)
            fetched_bytes += len(data)
        frame_paths.append(path)

print(f"sequence frames on disk: {len(frame_paths)} "
      f"({SEQUENCE} {START_FRAME:06d}.."
      f"{START_FRAME + N_FRAMES - 1:06d})")
print(f"bytes fetched this run for frames: {fetched_bytes:,}")
print(f"(the whole archive is {ARCHIVE_TOTAL_BYTES:,} bytes; "
      "only the slice above was downloaded)")
print("DATA GATE PASSED")
# --- poses + calibration: two small archives, whole -------
import zipfile

MIRROR = "https://s3.eu-central-1.amazonaws.com/avg-kitti"
POSES_ZIP = os.path.join(BASE, "data_odometry_poses.zip")
CALIB_ZIP = os.path.join(BASE, "data_odometry_calib.zip")
for _url, _path in [
        (f"{MIRROR}/data_odometry_poses.zip", POSES_ZIP),
        (f"{MIRROR}/data_odometry_calib.zip", CALIB_ZIP)]:
    if not os.path.exists(_path):
        print("downloading", _url)
        urllib.request.urlretrieve(_url, _path)
    print("on disk:", os.path.basename(_path),
          os.path.getsize(_path), "bytes")
with zipfile.ZipFile(POSES_ZIP) as z:
    z.extract(f"dataset/poses/{SEQUENCE}.txt", BASE)
with zipfile.ZipFile(CALIB_ZIP) as z:
    z.extract(f"dataset/sequences/{SEQUENCE}/calib.txt", BASE)
POSES_TXT = os.path.join(BASE, "dataset", "poses",
                         f"{SEQUENCE}.txt")
CALIB_TXT = os.path.join(BASE, "dataset", "sequences",
                         SEQUENCE, "calib.txt")
print("poses + calibration extracted:",
      os.path.relpath(POSES_TXT, BASE), "|",
      os.path.relpath(CALIB_TXT, BASE))
FETCH_WALL_S = time.perf_counter() - _FETCH_T0
print(f"ACQUISITION (load) STAGE: {FETCH_WALL_S:.1f}s wall - model, cross-check frame, sequence slice, poses, calibration")


# ===== cell 7 =====
# ---------------------------------------------------------------
# Spec constants - from the model's own published config
# (CUDA-PointPillars: cfgs/kitti_models/pointpillar.yaml + src/main.cpp)
# ---------------------------------------------------------------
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
          ["scatter_indices"], name="scatter_concat", axis=1),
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

# ===== cell 8 =====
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
        # THE CAP FIX - this build's one change. The sequence
        # build refused a frame like this (raised, recorded
        # it skipped, moved on). Here the occupied pillars
        # are sampled down to exactly MAX_VOXELS: a uniform
        # draw without replacement, from a generator seeded
        # with SAMPLE_SEED, created fresh for this frame -
        # so the choice is reproducible frame by frame and
        # the sample is an unbiased thinning of the same
        # scene. Unselected pillars' points are dropped;
        # selected pillars keep every point they had, and
        # the pillar order stays the sorted key order.
        # Frames at or under the cap never reach this branch
        # and never touch the generator: their tensors are
        # built by the identical code path as before.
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
    # ensure the clip polygon is CCW so 'inside' (left of edge) is the interior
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
    # cheap axis-aligned bounds for a fast reject before polygon IoU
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

# ===== cell 9 =====
# Repair the pinned model and open the session.
repair_info = repair_model_for_ort(MODEL_PATH, MODEL_ORT_PATH)
print("repair:", repair_info)
print("(all original weight tensors verified byte-identical)")

_available = ort.get_available_providers()
_provider = (["CUDAExecutionProvider"]
             if "CUDAExecutionProvider" in _available
             else ["CPUExecutionProvider"])
session = ort.InferenceSession(MODEL_ORT_PATH, providers=_provider)
print("execution provider:", session.get_providers())
print("model inputs: ", [(i.name, i.shape) for i in session.get_inputs()])
print("model outputs:", [(o.name, o.shape) for o in session.get_outputs()])


def run_frame(path):
    """One frame through the whole pipeline.

    Returns (row, kept, points): the per-frame record, the
    boxes kept at the reporting threshold (rows of
    x, y, z, dx, dy, dz, yaw, class_id, score), and the raw
    cloud for plotting. The record carries the cap fix's
    two extra fields: how many pillars the frame actually
    occupied, and how many the sampling dropped (0 for any
    frame at or under the cap).
    """
    import time
    points = np.fromfile(path, dtype=np.float32).reshape(-1, 4)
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
    row = {"points": int(len(points)), "voxels": int(n_vox),
           "occupied_pillars": cap["occupied_pillars"],
           "pillars_dropped": cap["pillars_dropped"],
           "inference_s": round(infer_s, 3),
           "candidates": int(len(cand)),
           "after_nms": int(len(kept_all)),
           "kept_total": int(len(kept))}
    for cid, name in enumerate(CLASS_NAMES):
        row[f"kept_{name.lower()}"] = (
            int(sum(kept[:, 7] == cid)) if len(kept) else 0)
    return row, kept, points


print("PIPELINE READY")

# ===== cell 11 =====
xrow, xkept, xpoints = run_frame(XCHECK_PATH)
print("cross-check row:", xrow)
assert xrow["points"] == 17238, xrow
assert xrow["voxels"] == 3947, xrow
assert xrow["candidates"] == 262, xrow
assert xrow["after_nms"] == 24, xrow
assert xrow["kept_total"] == 11, xrow
assert (xrow["kept_car"], xrow["kept_pedestrian"],
        xrow["kept_cyclist"]) == (10, 1, 0), xrow
print("CROSS-CHECK PASSED - the sequence pipeline reproduces "
      "the sibling build exactly on its frame")

# ===== cell 13 =====
# The baseline on record, embedded so this notebook stands
# alone: per-frame kept counts (total, Car, Pedestrian,
# Cyclist) from the sequence build's Colab run of record -
# lidar-sequence/colab-outputs-nov25/lidar_sequence_outputs.zip,
# per_frame.csv. The sequence build's desk run reproduced
# every one of these counts exactly. Frames missing from
# BASELINE_KEPT are the 22 the sequence build skipped.
BASELINE_SKIPPED = [88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109]
BASELINE_KEPT = {
    0: (6, 6, 0, 0), 1: (10, 9, 0, 1), 2: (11, 9, 2, 0), 3: (7, 7, 0, 0),
    4: (9, 8, 1, 0), 5: (10, 9, 0, 1), 6: (11, 10, 1, 0), 7: (10, 9, 0, 1),
    8: (10, 10, 0, 0), 9: (11, 10, 0, 1), 10: (9, 9, 0, 0), 11: (10, 10, 0, 0),
    12: (10, 9, 0, 1), 13: (10, 9, 1, 0), 14: (11, 9, 1, 1), 15: (10, 9, 1, 0),
    16: (9, 8, 0, 1), 17: (10, 9, 0, 1), 18: (9, 9, 0, 0), 19: (10, 9, 1, 0),
    20: (11, 10, 0, 1), 21: (9, 9, 0, 0), 22: (12, 8, 4, 0), 23: (11, 10, 0, 1),
    24: (9, 8, 0, 1), 25: (11, 10, 0, 1), 26: (11, 9, 0, 2), 27: (11, 11, 0, 0),
    28: (10, 9, 0, 1), 29: (11, 11, 0, 0), 30: (9, 8, 0, 1), 31: (10, 9, 0, 1),
    32: (11, 11, 0, 0), 33: (9, 8, 0, 1), 34: (11, 10, 0, 1), 35: (10, 10, 0, 0),
    36: (9, 9, 0, 0), 37: (11, 10, 0, 1), 38: (11, 11, 0, 0), 39: (12, 12, 0, 0),
    40: (9, 9, 0, 0), 41: (11, 10, 0, 1), 42: (11, 9, 2, 0), 43: (10, 9, 1, 0),
    44: (11, 11, 0, 0), 45: (14, 13, 0, 1), 46: (11, 10, 1, 0), 47: (10, 10, 0, 0),
    48: (10, 10, 0, 0), 49: (11, 10, 1, 0), 50: (11, 10, 1, 0), 51: (12, 11, 1, 0),
    52: (11, 10, 0, 1), 53: (10, 10, 0, 0), 54: (11, 11, 0, 0), 55: (12, 10, 2, 0),
    56: (11, 11, 0, 0), 57: (11, 11, 0, 0), 58: (15, 12, 0, 3), 59: (11, 11, 0, 0),
    60: (14, 13, 0, 1), 61: (13, 12, 0, 1), 62: (12, 11, 1, 0), 63: (13, 12, 0, 1),
    64: (13, 12, 1, 0), 65: (14, 14, 0, 0), 66: (12, 11, 0, 1), 67: (12, 12, 0, 0),
    68: (12, 12, 0, 0), 69: (13, 13, 0, 0), 70: (11, 11, 0, 0), 71: (11, 11, 0, 0),
    72: (12, 11, 1, 0), 73: (13, 11, 0, 2), 74: (15, 13, 0, 2), 75: (13, 13, 0, 0),
    76: (12, 12, 0, 0), 77: (12, 12, 0, 0), 78: (13, 13, 0, 0), 79: (11, 11, 0, 0),
    80: (11, 11, 0, 0), 81: (11, 11, 0, 0), 82: (13, 12, 0, 1), 83: (12, 12, 0, 0),
    84: (13, 12, 0, 1), 85: (13, 12, 0, 1), 86: (14, 13, 0, 1), 87: (15, 14, 1, 0),
    110: (15, 14, 0, 1), 111: (15, 14, 0, 1), 112: (14, 14, 0, 0), 113: (13, 12, 1, 0),
    114: (11, 10, 1, 0), 115: (12, 10, 0, 2), 116: (12, 11, 1, 0), 117: (12, 10, 1, 1),
    118: (10, 10, 0, 0), 119: (10, 9, 1, 0), 120: (13, 10, 1, 2), 121: (10, 7, 1, 2),
    122: (11, 8, 1, 2), 123: (11, 10, 1, 0), 124: (10, 9, 1, 0), 125: (10, 9, 1, 0),
    126: (9, 6, 1, 2), 127: (7, 6, 1, 0), 128: (10, 8, 1, 1), 129: (8, 6, 2, 0),
    130: (9, 7, 2, 0), 131: (12, 9, 3, 0), 132: (8, 7, 1, 0), 133: (8, 7, 1, 0),
    134: (9, 8, 1, 0), 135: (7, 7, 0, 0), 136: (8, 7, 1, 0), 137: (10, 7, 2, 1),
    138: (9, 6, 2, 1), 139: (10, 6, 3, 1), 140: (7, 4, 2, 1), 141: (10, 5, 2, 3),
    142: (6, 3, 3, 0), 143: (10, 7, 1, 2), 144: (8, 5, 3, 0), 145: (9, 8, 1, 0),
    146: (10, 6, 2, 2), 147: (7, 5, 1, 1), 148: (8, 7, 0, 1), 149: (7, 6, 0, 1),
    150: (6, 6, 0, 0), 151: (4, 4, 0, 0), 152: (5, 4, 0, 1), 153: (4, 4, 0, 0),
    154: (5, 5, 0, 0), 155: (6, 5, 0, 1), 156: (5, 5, 0, 0), 157: (6, 5, 0, 1),
    158: (8, 7, 1, 0), 159: (9, 7, 1, 1), 160: (11, 7, 3, 1), 161: (9, 8, 1, 0),
    162: (9, 9, 0, 0), 163: (10, 8, 2, 0), 164: (9, 8, 0, 1), 165: (11, 8, 2, 1),
    166: (13, 9, 1, 3), 167: (12, 8, 1, 3), 168: (14, 10, 2, 2), 169: (12, 9, 1, 2),
    170: (10, 9, 1, 0), 171: (11, 8, 3, 0), 172: (12, 9, 2, 1), 173: (8, 7, 1, 0),
    174: (9, 8, 0, 1), 175: (9, 8, 1, 0), 176: (9, 8, 1, 0), 177: (9, 9, 0, 0),
    178: (10, 9, 1, 0), 179: (9, 8, 0, 1), 180: (6, 6, 0, 0), 181: (6, 6, 0, 0),
    182: (5, 5, 0, 0), 183: (7, 5, 2, 0), 184: (6, 5, 1, 0), 185: (13, 9, 2, 2),
    186: (8, 8, 0, 0), 187: (9, 8, 1, 0), 188: (8, 6, 1, 1), 189: (7, 6, 1, 0),
    190: (8, 8, 0, 0), 191: (11, 9, 1, 1), 192: (10, 9, 0, 1), 193: (11, 10, 1, 0),
    194: (12, 11, 1, 0), 195: (11, 11, 0, 0), 196: (15, 14, 1, 0), 197: (13, 13, 0, 0),
    198: (13, 11, 2, 0), 199: (13, 11, 2, 0),
}

_tot = tuple(sum(v[j] for v in BASELINE_KEPT.values())
             for j in range(4))
assert len(BASELINE_KEPT) == 178, len(BASELINE_KEPT)
assert len(BASELINE_SKIPPED) == 22, len(BASELINE_SKIPPED)
assert _tot == (1829, 1625, 113, 91), _tot
assert not set(BASELINE_SKIPPED) & set(BASELINE_KEPT)
print("BASELINE LOADED: 178 frames ran in the sequence "
      "build (1829 kept: 1625 Car, 113 Pedestrian, "
      "91 Cyclist); 22 frames were skipped at the cap "
      f"({min(BASELINE_SKIPPED)}..{max(BASELINE_SKIPPED)})")


# The 22 dense frames' counts, from the same run of record
# (cap-fix per_frame.csv; its desk run agrees on all 200
# frames - re-verified at this build's census).
DENSE_KEPT = {
    88: (11, 11, 0, 0), 89: (15, 13, 2, 0), 90: (14, 12, 2, 0), 91: (18, 14, 0, 4),
    92: (14, 14, 0, 0), 93: (14, 13, 1, 0), 94: (14, 14, 0, 0), 95: (16, 14, 0, 2),
    96: (16, 15, 1, 0), 97: (16, 14, 1, 1), 98: (16, 16, 0, 0), 99: (15, 14, 1, 0),
    100: (13, 13, 0, 0), 101: (15, 14, 1, 0), 102: (15, 15, 0, 0), 103: (15, 15, 0, 0),
    104: (17, 16, 1, 0), 105: (17, 16, 1, 0), 106: (15, 15, 0, 0), 107: (17, 17, 0, 0),
    108: (16, 16, 0, 0), 109: (16, 15, 0, 1),
}

RECORD_KEPT = dict(BASELINE_KEPT)
RECORD_KEPT.update(DENSE_KEPT)
_tot_all = tuple(sum(v[j] for v in RECORD_KEPT.values())
                 for j in range(4))
assert len(RECORD_KEPT) == 200, len(RECORD_KEPT)
assert _tot_all == (2164, 1941, 124, 99), _tot_all
print("RECORD ON RECORD LOADED: the cap-fix record for all "
      "200 frames (2164 kept: 1941 Car, 124 Pedestrian, "
      "99 Cyclist) - the run below must reproduce it exactly")


# ===== cell 15 =====
import time

TIMING = {"stages_s": {}}
rows = []
frame_kept = {}       # frame_index -> kept boxes at >= 0.30
t_start = time.perf_counter()
for k, path in enumerate(frame_paths):
    idx = START_FRAME + k
    base = {"frame": f"seq{SEQUENCE}_{idx:06d}",
            "frame_index": idx, "source": "odometry_seq" + SEQUENCE}
    row, kept, points = run_frame(path)
    base.update(row)
    base["status"] = ("ok_sampled" if row["pillars_dropped"] > 0
                      else "ok")
    if row["pillars_dropped"] > 0:
        print(f"frame {idx:06d}: SAMPLED - "
              f"{row['occupied_pillars']} occupied pillars, "
              f"{row['pillars_dropped']} dropped by the cap fix, "
              f"kept {row['kept_total']}", flush=True)
    frame_kept[idx] = kept
    rows.append(base)
    if (k + 1) % 25 == 0 or k + 1 == len(frame_paths):
        print(f"{k + 1}/{len(frame_paths)} frames, "
              f"{time.perf_counter() - t_start:.0f}s elapsed",
              flush=True)

run_wall_s = time.perf_counter() - t_start
TIMING["stages_s"]["detect"] = run_wall_s
n_sampled = sum(1 for r in rows if r["status"] == "ok_sampled")
print(f"DETECT DONE: {len(rows)} frames run, {n_sampled} sampled "
      f"at the cap, 0 skipped, {run_wall_s:.0f}s wall", flush=True)

# --- the record must reproduce the cap-fix record ---------
RECORD_DIFF = []
for idx, exp in RECORD_KEPT.items():
    r = rows[idx - START_FRAME]
    mine = (r["kept_total"], r["kept_car"],
            r["kept_pedestrian"], r["kept_cyclist"])
    if mine != exp:
        RECORD_DIFF.append((idx, exp, mine))
print(f"record comparison: 200 frames checked, "
      f"{len(RECORD_DIFF)} differ")
for idx, exp, mine in RECORD_DIFF[:10]:
    print(f"  frame {idx:06d}: record {exp}, this run {mine}")
assert not RECORD_DIFF, RECORD_DIFF[:5]
tot = {name.lower(): sum(r[f"kept_{name.lower()}"] for r in rows)
       for name in CLASS_NAMES}
assert (tot["car"], tot["pedestrian"], tot["cyclist"]) == \
    (1941, 124, 99), tot
print(f"RECORD REPRODUCED - totals {tot} match the cap-fix "
      "record exactly, frame by frame")

# --- store the record for reuse ----------------------------
import json as _json
with open(os.path.join(BASE, "detections.json"), "w") as f:
    _json.dump({str(i): frame_kept[i].tolist()
                for i in sorted(frame_kept)}, f)
print("wrote", os.path.join(BASE, "detections.json"))


# ===== cell 17 =====
# ---------------------------------------------------------------
# Poses: the scan-matching build's parsing, carried over.
# Published poses live in the left camera's frame; the
# calibration Tr (Velodyne -> camera) converts by
# conjugation, P_velo = Tr^-1 . P_cam . Tr, so every pose
# below carries Velodyne-frame points into the fixed world
# frame (frame 000000's Velodyne frame).
# ---------------------------------------------------------------
def load_Tr():
    for line in open(CALIB_TXT):
        if line.startswith("Tr:"):
            v = np.array([float(x) for x in line.split()[1:]])
            T = np.eye(4)
            T[:3, :] = v.reshape(3, 4)
            return T
    raise RuntimeError("Tr not found in calib.txt")


def load_gt_velo(n, start):
    Tr = load_Tr()
    Tr_inv = np.linalg.inv(Tr)
    poses = []
    for j, line in enumerate(open(POSES_TXT)):
        if j < start:
            continue
        v = np.array([float(x) for x in line.split()])
        P = np.eye(4)
        P[:3, :] = v.reshape(3, 4)
        poses.append(Tr_inv @ P @ Tr)  # camera -> velodyne frame
        if len(poses) == n:
            break
    return poses


poses_velo = load_gt_velo(N_FRAMES, START_FRAME)
assert len(poses_velo) == N_FRAMES, len(poses_velo)

# the scale of the problem arm A works under: how far the
# ego-vehicle itself travels between consecutive frames
_rel = [np.linalg.inv(poses_velo[i + 1]) @ poses_velo[i]
        for i in range(N_FRAMES - 1)]
_ego_steps = np.array([np.linalg.norm(T[:3, 3]) for T in _rel])
print(f"poses loaded: {len(poses_velo)} "
      f"(frames {START_FRAME:06d}.."
      f"{START_FRAME + N_FRAMES - 1:06d}), camera frame -> "
      "velodyne frame via Tr")
print(f"ego travel per frame step: median "
      f"{np.median(_ego_steps):.2f} m, max "
      f"{_ego_steps.max():.2f} m - this is what arm A's "
      f"{2.0:.1f} m gate must absorb before any object moves")


def to_world_xy(frame_index, kept):
    """BEV centres of one frame's kept boxes, in the world
    frame. kept rows are (x, y, z, ...) in that frame's
    Velodyne coordinates; poses_velo carries them home."""
    if len(kept) == 0:
        return np.zeros((0, 2))
    P = poses_velo[frame_index - START_FRAME]
    world = kept[:, :3] @ P[:3, :3].T + P[:3, 3]
    return world[:, :2]


print("FRAME BOOKKEEPING READY - world frame is frame "
      "000000's Velodyne frame")

# ===== cell 19 =====
# ---------------------------------------------------------------
# The tracker - section 6 is the spec; this is only the spec
# written as code. Greedy nearest-first association per class
# on BEV centre distance, birth on unmatched detection, death
# after MAX_MISSES consecutive misses or at a data gap.
# ---------------------------------------------------------------
ASSOC_GATE_M = 2.0   # BEV centre-distance gate, metres
MAX_MISSES = 3       # consecutive unmatched frames before death


class Track:
    _next_id = 0

    def __init__(self, class_id, centre, frame_index):
        self.track_id = Track._next_id
        Track._next_id += 1
        self.class_id = class_id
        self.centre = centre            # (x, y) of last match
        self.first_frame = frame_index
        self.last_frame = frame_index   # last MATCHED frame
        self.frames_observed = 1
        self.misses = 0                 # consecutive misses
        self.death_reason = None        # None while open

    def record(self):
        return {"track_id": self.track_id,
                "class": CLASS_NAMES[self.class_id],
                "first_frame": self.first_frame,
                "last_frame": self.last_frame,
                "frames_observed": self.frames_observed,
                "span_frames": self.last_frame - self.first_frame + 1,
                "death_reason": self.death_reason}


def associate(open_tracks, kept, frame_index):
    '''One frame of tracking.

    open_tracks: list of Track still eligible to match.
    kept: this frame's kept boxes (rows of x, y, z, dx, dy,
    dz, yaw, class_id, score), in run_frame's order.
    Returns (assignments, still_open): assignments[i] is the
    track id given to kept[i]; still_open is the updated
    list of tracks that remain eligible after this frame
    (matched tracks, surviving missed tracks, newborns).
    Closed tracks are appended to the global `closed` list
    by the caller via the returned `died` list.
    '''
    centres = kept[:, :2] if len(kept) else np.zeros((0, 2))
    cls_ids = kept[:, 7].astype(int) if len(kept) else []
    assignments = [None] * len(kept)

    # candidate pairs within the gate, per class
    pairs = []  # (distance, track_id, det_index, track)
    for t in open_tracks:
        for j in range(len(kept)):
            if cls_ids[j] != t.class_id:
                continue
            d = float(np.hypot(*(centres[j] - t.centre)))
            if d <= ASSOC_GATE_M:
                pairs.append((d, t.track_id, j, t))
    pairs.sort(key=lambda p: (p[0], p[1], p[2]))

    used_tracks, used_dets = set(), set()
    for d, tid, j, t in pairs:
        if tid in used_tracks or j in used_dets:
            continue
        used_tracks.add(tid)
        used_dets.add(j)
        assignments[j] = tid
        t.centre = centres[j].copy()
        t.last_frame = frame_index
        t.frames_observed += 1
        t.misses = 0

    died = []
    still_open = []
    for t in open_tracks:
        if t.track_id in used_tracks:
            still_open.append(t)
        else:
            t.misses += 1
            if t.misses >= MAX_MISSES:
                t.death_reason = "lost"
                died.append(t)
            else:
                still_open.append(t)

    # births: unmatched detections start new tracks
    for j in range(len(kept)):
        if assignments[j] is None:
            t = Track(int(cls_ids[j]), centres[j].copy(),
                      frame_index)
            assignments[j] = t.track_id
            still_open.append(t)
    return assignments, still_open, died


def close_all(open_tracks, reason):
    for t in open_tracks:
        t.death_reason = reason
    return list(open_tracks)


print(f"TRACKER READY - gate {ASSOC_GATE_M} m, "
      f"death after {MAX_MISSES} consecutive misses, "
      "gap closes all tracks")


# ===== cell 20 =====
# ---------------------------------------------------------------
# Arms B and C - the world-frame tracker. associate_world
# mirrors the baseline associate() line for line: same pair
# construction, same sort, same greedy assignment, same
# miss/death bookkeeping, same birth order. The ONLY
# differences are the coordinates the detections arrive in
# (world frame, section 6) and the position a track
# presents for matching (last sighting for arm B, the
# two-point constant-velocity prediction for arm C).
# ---------------------------------------------------------------
class WorldTrack:
    _next_id = 0

    def __init__(self, class_id, centre_xy, frame_index):
        self.track_id = WorldTrack._next_id
        WorldTrack._next_id += 1
        self.class_id = class_id
        self.last_centre = np.asarray(centre_xy,
                                      dtype=np.float64)
        self.prev_centre = None   # sighting before the last
        self.prev_frame = None
        self.first_frame = frame_index
        self.last_frame = frame_index   # last MATCHED frame
        self.frames_observed = 1
        self.misses = 0                 # consecutive misses
        self.death_reason = None        # None while open

    def match_position(self, frame_index, predict):
        """Where this track presents itself for matching at
        frame_index: its last world centre (arm B), or its
        constant-velocity prediction from the last two
        sightings (arm C). One sighting -> no velocity ->
        last position, as in arm B."""
        if predict and self.prev_centre is not None:
            dt = self.last_frame - self.prev_frame
            v = (self.last_centre - self.prev_centre) / dt
            return self.last_centre + v * (frame_index
                                           - self.last_frame)
        return self.last_centre

    def record(self):
        return {"track_id": self.track_id,
                "class": CLASS_NAMES[self.class_id],
                "first_frame": self.first_frame,
                "last_frame": self.last_frame,
                "frames_observed": self.frames_observed,
                "span_frames": self.last_frame
                               - self.first_frame + 1,
                "death_reason": self.death_reason}


def associate_world(open_tracks, det_xy, cls_ids, frame_index,
                    predict):
    """One frame of world-frame tracking. det_xy: this
    frame's detections as world-frame BEV centres, in
    run_frame's order; cls_ids: their class ids. Returns
    (assignments, still_open, died), as the baseline
    associate() does."""
    assignments = [None] * len(det_xy)

    pairs = []  # (distance, track_id, det_index, track)
    for t in open_tracks:
        mp = t.match_position(frame_index, predict)
        for j in range(len(det_xy)):
            if cls_ids[j] != t.class_id:
                continue
            d = float(np.hypot(*(det_xy[j] - mp)))
            if d <= ASSOC_GATE_M:
                pairs.append((d, t.track_id, j, t))
    pairs.sort(key=lambda p: (p[0], p[1], p[2]))

    used_tracks, used_dets = set(), set()
    for d, tid, j, t in pairs:
        if tid in used_tracks or j in used_dets:
            continue
        used_tracks.add(tid)
        used_dets.add(j)
        assignments[j] = tid
        t.prev_centre = t.last_centre
        t.prev_frame = t.last_frame
        t.last_centre = det_xy[j].copy()
        t.last_frame = frame_index
        t.frames_observed += 1
        t.misses = 0

    died = []
    still_open = []
    for t in open_tracks:
        if t.track_id in used_tracks:
            still_open.append(t)
        else:
            t.misses += 1
            if t.misses >= MAX_MISSES:
                t.death_reason = "lost"
                died.append(t)
            else:
                still_open.append(t)

    for j in range(len(det_xy)):
        if assignments[j] is None:
            t = WorldTrack(int(cls_ids[j]), det_xy[j].copy(),
                           frame_index)
            assignments[j] = t.track_id
            still_open.append(t)
    return assignments, still_open, died


def close_all_world(open_tracks, reason):
    for t in open_tracks:
        t.death_reason = reason
    return list(open_tracks)

print("WORLD TRACKER READY - arm B: world frame, last position")


# ===== cell 21 =====
# ---------------------------------------------------------------
# Arm C - the Kalman track. associate_kalman mirrors
# associate_world line for line: same pair construction, same
# sort, same greedy assignment, same miss/death bookkeeping,
# same birth order. The ONLY differences are the position a
# track presents (its Kalman prediction for this frame) and
# what a match does to the track (a Kalman update instead of
# a centre copy). An unmatched track coasts: its state stays
# at the prediction and its covariance grows, so a track
# reappearing after a dropout is met where the filter
# expects it, not where it was last seen.
#
# The filter is the EKF build's constant-velocity
# formulation, reused: state [x, y, vx, vy] in the world
# frame, dt = 0.1 s (the odometry stream runs at 10 Hz),
# discrete white-noise-acceleration Q with sigma_a =
# 1.0 m/s^2 (the EKF rep's tuning knob, unchanged), a linear
# position update (the EKF's lidar update - H picks the
# position out of the state; the measurement here is
# linear, so the filter is a plain Kalman filter, no
# Jacobian), R from sigma_R = 0.30 m per axis (the
# prediction build measured ~0.1-0.3 m of centre jitter per
# sighting), and the EKF's initialisation: position from
# the first sighting, velocity 0, velocity variance 25
# (m/s)^2 in P - the filter is told it does not know the
# velocity yet. Ego-motion is applied exactly as in arm B:
# detections are carried into the fixed world frame by the
# ground-truth poses before the filter ever sees them, so
# the state the filter carries is the object's own motion.
# ---------------------------------------------------------------
DT_S = 0.1           # odometry frame period, seconds
SIGMA_A = 1.0        # m/s^2, the EKF rep's process-noise knob
SIGMA_R = 0.30       # m per axis, detector centre noise

_F = np.array([[1, 0, DT_S, 0],
               [0, 1, 0, DT_S],
               [0, 0, 1, 0],
               [0, 0, 0, 1]], dtype=np.float64)
_Q = (SIGMA_A ** 2) * np.array(
    [[DT_S ** 4 / 4, 0, DT_S ** 3 / 2, 0],
     [0, DT_S ** 4 / 4, 0, DT_S ** 3 / 2],
     [DT_S ** 3 / 2, 0, DT_S ** 2, 0],
     [0, DT_S ** 3 / 2, 0, DT_S ** 2]], dtype=np.float64)
_H = np.array([[1, 0, 0, 0],
               [0, 1, 0, 0]], dtype=np.float64)
_R = (SIGMA_R ** 2) * np.eye(2)
_I4 = np.eye(4)


class KalTrack:
    _next_id = 0

    def __init__(self, class_id, centre_xy, frame_index):
        self.track_id = KalTrack._next_id
        KalTrack._next_id += 1
        self.class_id = class_id
        c = np.asarray(centre_xy, dtype=np.float64)
        self.state = np.array([c[0], c[1], 0.0, 0.0])
        self.P = np.diag([SIGMA_R ** 2, SIGMA_R ** 2,
                          25.0, 25.0])
        self.last_centre = c.copy()
        self.first_frame = frame_index
        self.last_frame = frame_index   # last MATCHED frame
        self.frames_observed = 1
        self.misses = 0                 # consecutive misses
        self.death_reason = None        # None while open

    def predict(self):
        """Advance the filter one frame: the constant-
        velocity step. Called once per frame per open
        track, before matching; a track born this frame is
        first predicted next frame."""
        self.state = _F @ self.state
        self.P = _F @ self.P @ _F.T + _Q

    def match_position(self):
        """Where this track presents itself for matching:
        the filter's predicted position for this frame."""
        return self.state[:2]

    def update(self, centre_xy):
        """The linear Kalman correction on a matched
        detection centre (the EKF's lidar update)."""
        z = np.asarray(centre_xy, dtype=np.float64)
        y = z - _H @ self.state
        S = _H @ self.P @ _H.T + _R
        K = self.P @ _H.T @ np.linalg.inv(S)
        self.state = self.state + K @ y
        self.P = (_I4 - K @ _H) @ self.P
        self.last_centre = z.copy()

    def record(self):
        return {"track_id": self.track_id,
                "class": CLASS_NAMES[self.class_id],
                "first_frame": self.first_frame,
                "last_frame": self.last_frame,
                "frames_observed": self.frames_observed,
                "span_frames": self.last_frame
                               - self.first_frame + 1,
                "death_reason": self.death_reason}


def associate_kalman(open_tracks, det_xy, cls_ids, frame_index):
    """One frame of Kalman tracking. Mirrors
    associate_world: det_xy are this frame's detections as
    world-frame BEV centres, in run_frame's order; cls_ids
    their class ids. Every open track is predicted forward
    one frame first; matching then gates on the predicted
    position inside the same 2.0 m gate. Returns
    (assignments, still_open, died), as associate_world
    does."""
    assignments = [None] * len(det_xy)

    for t in open_tracks:
        t.predict()

    pairs = []  # (distance, track_id, det_index, track)
    for t in open_tracks:
        mp = t.match_position()
        for j in range(len(det_xy)):
            if cls_ids[j] != t.class_id:
                continue
            d = float(np.hypot(*(det_xy[j] - mp)))
            if d <= ASSOC_GATE_M:
                pairs.append((d, t.track_id, j, t))
    pairs.sort(key=lambda p: (p[0], p[1], p[2]))

    used_tracks, used_dets = set(), set()
    for d, tid, j, t in pairs:
        if tid in used_tracks or j in used_dets:
            continue
        used_tracks.add(tid)
        used_dets.add(j)
        assignments[j] = tid
        t.update(det_xy[j])
        t.last_frame = frame_index
        t.frames_observed += 1
        t.misses = 0

    died = []
    still_open = []
    for t in open_tracks:
        if t.track_id in used_tracks:
            still_open.append(t)
        else:
            t.misses += 1
            if t.misses >= MAX_MISSES:
                t.death_reason = "lost"
                died.append(t)
            else:
                still_open.append(t)

    for j in range(len(det_xy)):
        if assignments[j] is None:
            t = KalTrack(int(cls_ids[j]), det_xy[j].copy(),
                         frame_index)
            assignments[j] = t.track_id
            still_open.append(t)
    return assignments, still_open, died


def close_all_kalman(open_tracks, reason):
    for t in open_tracks:
        t.death_reason = reason
    return list(open_tracks)


print(f"KALMAN TRACKER READY - CV state [x, y, vx, vy], "
      f"dt {DT_S} s, sigma_a {SIGMA_A} m/s^2, "
      f"sigma_R {SIGMA_R} m, gate {ASSOC_GATE_M} m, "
      f"death after {MAX_MISSES} consecutive misses")


# ===== cell 23 =====
# ---------------------------------------------------------------
# The threshold stage - this build's first new machinery.
# The sweep build's picks, applied per class to the stored
# record's scores. Both arms consume the one stream below.
# ---------------------------------------------------------------
PICKS = {"Car": 0.40, "Pedestrian": 0.35, "Cyclist": 0.40}
_PICK_ARR = np.array([PICKS[n] for n in CLASS_NAMES])

_t0 = time.perf_counter()
frame_stream = {}     # frame_index -> thresholded boxes
for idx in sorted(frame_kept):
    kept = frame_kept[idx]
    if len(kept):
        mask = kept[:, 8] >= _PICK_ARR[kept[:, 7].astype(int)]
        frame_stream[idx] = kept[mask]
    else:
        frame_stream[idx] = kept
TIMING["stages_s"]["threshold"] = time.perf_counter() - _t0

stream_tot = {}
record_tot = {}
for cid, name in enumerate(CLASS_NAMES):
    stream_tot[name.lower()] = int(sum(
        sum(f[:, 7] == cid) if len(f) else 0
        for f in frame_stream.values()))
    record_tot[name.lower()] = int(sum(
        sum(f[:, 7] == cid) if len(f) else 0
        for f in frame_kept.values()))
for name in CLASS_NAMES:
    r, s = record_tot[name.lower()], stream_tot[name.lower()]
    print(f"threshold stage: {name} {r} -> {s} "
          f"({(r - s) / r:.3f} removed)", flush=True)




# ===== cell 24 =====
# ---------------------------------------------------------------
# The arm runners - this build's second new machinery. This
# record has no skip set: every frame ran, so no track ever
# dies `gap`; the runners are the tracking-fix build's
# run_arm with the gap branch absent because the data has
# no gap.
# ---------------------------------------------------------------
def run_arm_a():
    Track._next_id = 0
    open_tracks, closed = [], []
    for idx in range(START_FRAME, START_FRAME + N_FRAMES):
        _, open_tracks, died = associate(
            open_tracks, frame_stream[idx], idx)
        closed += died
    closed += close_all(open_tracks, "end_of_run")
    return closed


def run_arm_b():
    WorldTrack._next_id = 0
    open_tracks, closed = [], []
    assignments_b = {}
    for idx in range(START_FRAME, START_FRAME + N_FRAMES):
        kept = frame_stream[idx]
        cls_ids = (kept[:, 7].astype(int) if len(kept)
                   else np.zeros(0, dtype=int))
        a, open_tracks, died = associate_world(
            open_tracks, to_world_xy(idx, kept), cls_ids, idx,
            False)
        assignments_b[idx] = a
        closed += died
    closed += close_all_world(open_tracks, "end_of_run")
    return closed, assignments_b


_t0 = time.perf_counter()
tracks_a = run_arm_a()
TIMING["stages_s"]["match_a"] = time.perf_counter() - _t0
_t0 = time.perf_counter()
tracks_b, frame_assignments_b = run_arm_b()
TIMING["stages_s"]["match_b"] = time.perf_counter() - _t0
print(f"arms done: A {len(tracks_a)} tracks, "
      f"B {len(tracks_b)} tracks", flush=True)


# ===== cell 25 =====
# ---------------------------------------------------------------
# Arm C runner - this build's second new machinery. Mirrors
# run_arm_b line for line; only the tracker differs.
# ---------------------------------------------------------------
def run_arm_c():
    KalTrack._next_id = 0
    open_tracks, closed = [], []
    for idx in range(START_FRAME, START_FRAME + N_FRAMES):
        kept = frame_stream[idx]
        cls_ids = (kept[:, 7].astype(int) if len(kept)
                   else np.zeros(0, dtype=int))
        _, open_tracks, died = associate_kalman(
            open_tracks, to_world_xy(idx, kept), cls_ids, idx)
        closed += died
    closed += close_all_kalman(open_tracks, "end_of_run")
    return closed


_t0 = time.perf_counter()
tracks_c = run_arm_c()
TIMING["stages_s"]["match_c"] = time.perf_counter() - _t0
print(f"arm C done: {len(tracks_c)} tracks", flush=True)


# ===== cell 26 =====
import json
import statistics

def pct(vals, q):
    s = sorted(vals)
    return s[min(len(s) - 1, int(np.ceil(q * len(s))) - 1)]


# --- per-arm track statistics (the tracking builds' shape) -
_t0 = time.perf_counter()


def track_stats_for(track_list, dets):
    out = {}
    for name in CLASS_NAMES:
        ts = [t for t in track_list
              if t.class_id == CLASS_NAMES.index(name)]
        lengths = [t.frames_observed for t in ts]
        d = dets[name.lower()]
        in_long = sum(t.frames_observed for t in ts
                      if t.frames_observed >= 5)
        out[name.lower()] = {
            "detections": d,
            "unique_tracks": len(ts),
            "length_median": (statistics.median(lengths)
                              if lengths else None),
            "length_p90": pct(lengths, 0.90) if lengths else None,
            "length_max": max(lengths) if lengths else None,
            "share_detections_in_tracks_ge5": (
                round(in_long / d, 3) if d else None),
            "deaths": {r: sum(1 for t in ts
                              if t.death_reason == r)
                       for r in ("lost", "gap", "end_of_run")},
        }
    return out


arm_stats_a = track_stats_for(tracks_a, stream_tot)
arm_stats_b = track_stats_for(tracks_b, stream_tot)
arm_stats_c = track_stats_for(tracks_c, stream_tot)
TIMING["stages_s"]["score"] = time.perf_counter() - _t0
for arm, st in (("A", arm_stats_a), ("B", arm_stats_b),
                ("C", arm_stats_c)):
    print(f"arm {arm}: {json.dumps(st, indent=1)}",
          flush=True)

# --- the controls must reproduce the composed run ---------
# Every field of arms A and B, every class, against the
# composed run of record (lidar-composed desk run, Nov 26,
# 2026; its Colab run matched it). If this check fails, the
# arm C comparison means nothing - the notebook says so
# here rather than discovering it downstream.
CONTROL_A = {'car': {'detections': 1725, 'unique_tracks': 181, 'length_median': 1, 'length_p90': 38, 'length_max': 74, 'share_detections_in_tracks_ge5': 0.899, 'deaths': {'lost': 168, 'gap': 0, 'end_of_run': 13}}, 'pedestrian': {'detections': 70, 'unique_tracks': 47, 'length_median': 1, 'length_p90': 3, 'length_max': 5, 'share_detections_in_tracks_ge5': 0.143, 'deaths': {'lost': 46, 'gap': 0, 'end_of_run': 1}}, 'cyclist': {'detections': 47, 'unique_tracks': 34, 'length_median': 1.0, 'length_p90': 2, 'length_max': 5, 'share_detections_in_tracks_ge5': 0.106, 'deaths': {'lost': 34, 'gap': 0, 'end_of_run': 0}}}
CONTROL_B = {'car': {'detections': 1725, 'unique_tracks': 99, 'length_median': 5, 'length_p90': 53, 'length_max': 75, 'share_detections_in_tracks_ge5': 0.966, 'deaths': {'lost': 87, 'gap': 0, 'end_of_run': 12}}, 'pedestrian': {'detections': 70, 'unique_tracks': 46, 'length_median': 1.0, 'length_p90': 3, 'length_max': 7, 'share_detections_in_tracks_ge5': 0.171, 'deaths': {'lost': 45, 'gap': 0, 'end_of_run': 1}}, 'cyclist': {'detections': 47, 'unique_tracks': 36, 'length_median': 1.0, 'length_p90': 2, 'length_max': 3, 'share_detections_in_tracks_ge5': 0.0, 'deaths': {'lost': 36, 'gap': 0, 'end_of_run': 0}}}


def _stats_equal(got, exp):
    diffs = []
    for cls in exp:
        for field in exp[cls]:
            if field == "deaths":
                for r in exp[cls]["deaths"]:
                    if got[cls]["deaths"][r] != \
                            exp[cls]["deaths"][r]:
                        diffs.append((cls, "deaths", r,
                                      got[cls]["deaths"][r],
                                      exp[cls]["deaths"][r]))
            else:
                g, e = got[cls][field], exp[cls][field]
                if isinstance(e, float):
                    same = g is not None and abs(g - e) < 1e-9
                else:
                    same = g == e
                if not same:
                    diffs.append((cls, field, g, e))
    return diffs


CONTROL_DIFFS = (_stats_equal(arm_stats_a, CONTROL_A)
                 + _stats_equal(arm_stats_b, CONTROL_B))
if CONTROL_DIFFS:
    print("CONTROL MISMATCH - arms A/B do NOT reproduce "
          "the composed run:")
    for d in CONTROL_DIFFS:
        print("  ", d)
else:
    print("CONTROLS REPRODUCED - arms A and B match the "
          "composed run of record on every field, every "
          "class")


# ===== cell 28 =====
import csv
import json
import platform
import statistics
import zipfile

# ---------------- timing table ------------------------------
stage_frames = {"detect": N_FRAMES, "threshold": N_FRAMES,
                "match_a": N_FRAMES, "match_b": N_FRAMES,
                "match_c": N_FRAMES, "score": N_FRAMES}
timing = {
    "machine": (f"{platform.platform()} | "
                f"{os.cpu_count()} vCPU | provider "
                f"{session.get_providers()} | python "
                f"{sys.version.split()[0]} | numpy "
                f"{np.__version__} | onnxruntime "
                f"{ort.__version__}"),
    "acquisition_load_s": round(FETCH_WALL_S, 1),
    "stages_ms_per_frame": {
        k: round(1000.0 * v / stage_frames[k], 2)
        for k, v in TIMING["stages_s"].items()},
    "detect_inference_median_s": round(statistics.median(
        [r["inference_s"] for r in rows]), 3),
}
print("timing:")
print(json.dumps(timing, indent=1), flush=True)

# ---------------- prediction grades --------------------------
tot_b = sum(s["unique_tracks"] for s in arm_stats_b.values())
tot_c = sum(s["unique_tracks"] for s in arm_stats_c.values())
lost_b_car = arm_stats_b["car"]["deaths"]["lost"]
lost_c_car = arm_stats_c["car"]["deaths"]["lost"]
lost_b_ped = arm_stats_b["pedestrian"]["deaths"]["lost"]
lost_c_ped = arm_stats_c["pedestrian"]["deaths"]["lost"]
lost_b_cyc = arm_stats_b["cyclist"]["deaths"]["lost"]
lost_c_cyc = arm_stats_c["cyclist"]["deaths"]["lost"]

grades = []
grades.append(("K1 gate: cross-check exact and the record "
               "reproduces cap-fix on all 200 frames",
               xrow["candidates"] == 262
               and xrow["after_nms"] == 24
               and xrow["kept_total"] == 11
               and not RECORD_DIFF))
grades.append(("K2 controls: arms A and B reproduce the "
               "composed run exactly, every field",
               not CONTROL_DIFFS))
grades.append(("K3 headline: arm C Car lost deaths below "
               "arm B's 87, in the 70..86 band",
               70 <= lost_c_car <= 86))
grades.append(("K4 no payback: arm C total tracks in "
               "160..185 and Car tracks <= 99",
               160 <= tot_c <= 185
               and arm_stats_c["car"]["unique_tracks"] <= 99))
grades.append(("K5 tail holds: arm C Car share in tracks "
               ">=5 >= 0.966 and median Car length >= 5",
               arm_stats_c["car"][
                   "share_detections_in_tracks_ge5"] >= 0.966
               and arm_stats_c["car"]["length_median"] >= 5))
grades.append(("K6 small classes unmoved: arm C Pedestrian "
               "lost within +/-3 of 45, Cyclist within "
               "+/-3 of 36",
               abs(lost_c_ped - 45) <= 3
               and abs(lost_c_cyc - 36) <= 3))
for name, held in grades:
    print(("HELD  " if held else "MISSED"), "-", name,
          flush=True)

# ---------------- per-frame table ----------------------------
for r in rows:
    idx = r["frame_index"]
    kept = frame_stream[idx]
    r["stream_total"] = int(len(kept))
    for name in CLASS_NAMES:
        r[f"stream_{name.lower()}"] = (
            int(sum(kept[:, 7] == CLASS_NAMES.index(name)))
            if len(kept) else 0)
csv_path = os.path.join(BASE, "per_frame.csv")
with open(csv_path, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("wrote", csv_path)

for arm, tl in (("a", tracks_a), ("b", tracks_b),
                ("c", tracks_c)):
    p = os.path.join(BASE, f"tracks_arm_{arm}.csv")
    recs = [t.record() for t in tl]
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(recs[0].keys()))
        w.writeheader()
        w.writerows(recs)
    print("wrote", p)

# ---------------- plot: track lengths by arm ------------------
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=True)
for ax, tl, ttl in ((axes[0], tracks_a, "arm A - thresholds "
                     "+ plain matcher"),
                    (axes[1], tracks_b, "arm B - thresholds "
                     "+ ego-comp matcher"),
                    (axes[2], tracks_c, "arm C - thresholds "
                     "+ ego-comp + Kalman")):
    lens = [min(t.frames_observed, 30) for t in tl]
    ax.hist(lens, bins=range(1, 32), color="#4477aa",
            edgecolor="white", linewidth=0.4)
    ax.set_title(ttl, fontsize=10)
    ax.set_xlabel("observed track length (30 = 30+)")
axes[0].set_ylabel("tracks")
fig.tight_layout()
plot_path = os.path.join(BASE, "track_lengths_by_arm.png")
fig.savefig(plot_path, dpi=110)
print("wrote", plot_path)

# ---------------- metrics + pack ------------------------------
metrics = {
    "session": "LiDAR Kalman tracking - per-track "
               "constant-velocity Kalman filter in the "
               "matcher, on the composed run's cap-fix "
               "record (swept thresholds), KITTI odometry "
               "sequence 00. Rung 3 of the stacking order: "
               "does a filtered velocity fix what raw "
               "two-point velocity broke in the "
               "tracking-fix build's arm C?",
    "detector": "PointPillars, OpenPCDet-trained KITTI "
                "checkpoint exported to ONNX by NVIDIA's "
                "CUDA-PointPillars project; repaired graph "
                "as in the sibling lidar-3d build; nothing "
                "trained in this notebook",
    "model_sha256": MODEL_SHA256,
    "model_repair": repair_info,
    "archive": ARCHIVE_URL,
    "sequence": SEQUENCE,
    "frame_range": [START_FRAME, START_FRAME + N_FRAMES - 1],
    "cross_check": xrow,
    "record": {
        "source": "regenerated through the cap-fix "
                  "pipeline in this run; asserted against "
                  "the cap-fix record of record "
                  "(lidar-cap-fix desk + Colab runs, "
                  "identical on all 200 frames)",
        "frames": len(rows),
        "frames_sampled_at_cap": n_sampled,
        "totals_at_0.30": tot,
        "frames_differing_from_record": len(RECORD_DIFF),
        "stored_as": "detections.json",
    },
    "composition": {
        "thresholds": PICKS,
        "matcher_gate_m": ASSOC_GATE_M,
        "max_misses": MAX_MISSES,
        "stream_totals_at_picks": stream_tot,
    },
    "kalman": {
        "state": "[x, y, vx, vy] in the fixed world frame "
                 "(frame 000000's Velodyne frame)",
        "dt_s": DT_S,
        "process_noise": "discrete white-noise "
                         "acceleration, sigma_a = 1.0 m/s^2 "
                         "(the EKF build's convention)",
        "measurement_noise": "sigma_R = 0.30 m per axis, "
                             "linear position update (the "
                             "EKF build's lidar update)",
        "init": "position from first sighting, velocity "
                "0, P = diag(sigma_R^2, sigma_R^2, 25, 25) "
                "(the EKF build's initialisation)",
        "coast": "unmatched tracks keep the predicted "
                 "state; death window unchanged (3 "
                 "consecutive misses)",
    },
    "arm_a_thresholds_plain_matcher": arm_stats_a,
    "arm_b_thresholds_egocomp_matcher": arm_stats_b,
    "arm_c_thresholds_egocomp_kalman": arm_stats_c,
    "controls_reproduction": {
        "target": "lidar-composed desk run of record "
                  "(Nov 26, 2026), arms A and B, every "
                  "field, every class",
        "diffs": [list(d) for d in CONTROL_DIFFS],
        "reproduced_exactly": not CONTROL_DIFFS,
    },
    "timing": timing,
    "prediction_grades": {name: bool(held)
                          for name, held in grades},
    "run_wall_s_detect_loop": round(run_wall_s, 1),
    "provider": session.get_providers(),
    "versions": {
        "python": sys.version.split()[0],
        "onnxruntime": ort.__version__,
        "onnx": onnx.__version__,
        "numpy": np.__version__,
    },
    "honest_scope": "Structural grading only: sequence "
                    "00 ships without labels, so no "
                    "precision or recall is computed or "
                    "claimed for any arm; the accuracy "
                    "build beside this one is where "
                    "correctness lives in this stack. The "
                    "matcher arms use ground-truth poses "
                    "(an oracle): ego-motion is known "
                    "exactly, so arm C measures the "
                    "matcher's ceiling with the filter fed "
                    "exact ego-motion. The dense stretch "
                    "(frames 88-109) is read through the "
                    "cap fix's seeded sampling, so its "
                    "detections are unbiased estimates, "
                    "not full-pillar readings. Track counts "
                    "are counts of the stated mechanisms, "
                    "not ground-truth object counts; ID "
                    "switches are possible and uncounted "
                    "in every arm. No persistence filter "
                    "is applied in this build - the "
                    "composed run's arm B filter "
                    "accounting stands as its own record.",
}
metrics_path = os.path.join(BASE, "metrics.json")
with open(metrics_path, "w") as f:
    json.dump(metrics, f, indent=1)
print("wrote", metrics_path)

zip_path = os.path.join(BASE,
                        "lidar_kalman_tracking_outputs.zip")
with zipfile.ZipFile(zip_path, "w",
                     zipfile.ZIP_DEFLATED) as z:
    for fn in ("metrics.json", "per_frame.csv",
               "detections.json", "tracks_arm_a.csv",
               "tracks_arm_b.csv", "tracks_arm_c.csv",
               "track_lengths_by_arm.png"):
        z.write(os.path.join(BASE, fn), fn)
print("wrote", zip_path)
print("DONE")
