# Layer 7 notebook 1 - detector data prep, script run edition.
# The notebook core cells verbatim (BASE + acquisition + encoding +
# prep loop + checker + summary/pack), run directly by prep-env's
# python: no Jupyter kernel involved. Built Nov 26, 2026 after the
# F6 kernel-selection loop on the user's PC.
import sys
print("INTERPRETER:", sys.executable, flush=True)


# ===== notebook cell 3 =====
# Local edition: work root (mirrors Colab's /content).
import os

BASE = r"C:\content\lidar_detector_prep"
os.makedirs(BASE, exist_ok=True)
print("BASE:", BASE)

# ===== notebook cell 5 =====
import hashlib
import os
import time
import urllib.request
import zipfile

import numpy as np

# --- the slice and the pins (the accuracy build's) --------
LABELS_URL = ("https://s3.eu-central-1.amazonaws.com/"
              "avg-kitti/data_object_label_2.zip")
LABELS_BYTES = 5601213
LABELS_SHA256 = ("4efc76220d867e1c31bb980bbf8cbc02599f02a9"
                 "cb4350effa98dbb04aaed880")
VELO_ARCHIVE_URL = ("https://s3.eu-central-1.amazonaws.com/"
                    "avg-kitti/data_object_velodyne.zip")
VELO_ARCHIVE_TOTAL_BYTES = 28750710812
CALIB_ARCHIVE_URL = ("https://s3.eu-central-1.amazonaws.com/"
                     "avg-kitti/data_object_calib.zip")
START_FRAME = 0
N_FRAMES = 300

FRAMES_DIR = os.path.join(BASE, "frames")
LABELS_DIR = os.path.join(BASE, "labels")
CALIB_DIR = os.path.join(BASE, "calib")
for d in (FRAMES_DIR, LABELS_DIR, CALIB_DIR):
    os.makedirs(d, exist_ok=True)
LABELS_ZIP_PATH = os.path.join(BASE, "data_object_label_2.zip")
ARTIFACT_PATH = os.path.join(BASE, "lidar_detector_prep.npz")
MANIFEST_PATH = os.path.join(BASE, "manifest.json")
SUMMARY_PATH = os.path.join(BASE, "lidar_detector_prep_summary.json")
ZIP_PATH = os.path.join(BASE, "lidar_detector_prep_outputs.zip")

TIMING = {}
_t0 = time.time()


def fetch_pinned(url, path, exp_bytes, exp_sha256):
    if not os.path.exists(path):
        print("downloading", url, flush=True)
        urllib.request.urlretrieve(url, path)
    data = open(path, "rb").read()
    assert len(data) == exp_bytes, (
        f"{path}: {len(data)} bytes, expected {exp_bytes} - "
        "download is wrong or truncated; delete it and re-run")
    got = hashlib.sha256(data).hexdigest()
    assert got == exp_sha256, (
        f"{path}: SHA-256 mismatch - file is NOT the pinned "
        "artifact; refusing to use it")
    print("PIN OK", os.path.basename(path), len(data), got[:12],
          flush=True)


fetch_pinned(LABELS_URL, LABELS_ZIP_PATH,
             LABELS_BYTES, LABELS_SHA256)

# --- the labels for the slice, out of the pinned zip -----
with zipfile.ZipFile(LABELS_ZIP_PATH) as z:
    for i in range(START_FRAME, START_FRAME + N_FRAMES):
        name = f"training/label_2/{i:06d}.txt"
        path = os.path.join(LABELS_DIR, f"{i:06d}.txt")
        if not os.path.exists(path):
            with open(path, "wb") as f:
                f.write(z.read(name))  # CRC-checked by the reader
print(f"labels on disk: {N_FRAMES} files", flush=True)

# --- the velodyne + calib slices, via range requests -----
from remotezip import RemoteZip

fetched_bytes = 0
with RemoteZip(VELO_ARCHIVE_URL) as z:
    for i in range(START_FRAME, START_FRAME + N_FRAMES):
        name = f"training/velodyne/{i:06d}.bin"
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
        if (i + 1) % 50 == 0:
            print(f"velodyne: {i + 1}/{N_FRAMES} frames on disk",
                  flush=True)
print(f"velodyne frames on disk: {N_FRAMES} "
      f"({START_FRAME:06d}..{START_FRAME + N_FRAMES - 1:06d})",
      flush=True)
print(f"bytes fetched this run for frames: {fetched_bytes:,}",
      flush=True)
print(f"(the whole archive is {VELO_ARCHIVE_TOTAL_BYTES:,} "
      "bytes; only the slice above was downloaded)", flush=True)

fetched_calib = 0
with RemoteZip(CALIB_ARCHIVE_URL) as z:
    for i in range(START_FRAME, START_FRAME + N_FRAMES):
        name = f"training/calib/{i:06d}.txt"
        exp_size = z.getinfo(name).file_size
        path = os.path.join(CALIB_DIR, f"{i:06d}.txt")
        if os.path.exists(path) and \
                os.path.getsize(path) != exp_size:
            os.remove(path)
        if not os.path.exists(path):
            data = z.read(name)
            assert len(data) == exp_size
            with open(path, "wb") as f:
                f.write(data)
            fetched_calib += len(data)
print(f"calib files on disk: {N_FRAMES} "
      f"({fetched_calib:,} bytes fetched this run)", flush=True)
TIMING["acquire_s"] = time.time() - _t0
print(f"DATA GATE PASSED (acquisition {TIMING['acquire_s']:.1f} s)",
      flush=True)

# ===== notebook cell 7 =====
import numpy as np

# --- the pillar grid: the sibling builds' spec, verbatim --
POINT_CLOUD_RANGE = [0.0, -39.68, -3.0, 69.12, 39.68, 1.0]
VOXEL_SIZE = [0.16, 0.16, 4.0]
MAX_POINTS_PER_VOXEL = 32
MAX_VOXELS = 10000  # the published graph's budget; our budget too
SAMPLE_SEED = 7     # the cap-fix build's seed, same draw
GRID_X = int(round((POINT_CLOUD_RANGE[3] - POINT_CLOUD_RANGE[0])
                   / VOXEL_SIZE[0]))  # 432
GRID_Y = int(round((POINT_CLOUD_RANGE[4] - POINT_CLOUD_RANGE[1])
                   / VOXEL_SIZE[1]))  # 496

CLASSES = ["Car", "Pedestrian", "Cyclist"]
SPLIT_SEED = 7
VAL_FRACTION = 0.2

# regression row layout (per object, float32):
# [row, col, cls_id, ox, oy, z, length, width, height,
#  sin_yaw, cos_yaw, yaw, moderate]
OBJ_ROW, OBJ_COL, OBJ_CLS = 0, 1, 2


def parse_calib(text):
    # R0_rect (3x3) and Tr_velo_to_cam (3x4) from a calib
    # file. Transcribed from the accuracy build.
    d = {}
    for line in text.strip().splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        d[k.strip()] = np.array([float(x) for x in v.split()])
    return d["R0_rect"].reshape(3, 3), d["Tr_velo_to_cam"].reshape(3, 4)


def _roty(t):
    c, s = np.cos(t), np.sin(t)
    return np.array([[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]])


def _cam_corners(h, w, l, loc, ry):
    # The devkit's box: 8 corners in the rectified camera
    # frame, location at the centre of the bottom face.
    # Rows 0..3 are the bottom face, in footprint order.
    # Transcribed from the accuracy build.
    xc = np.array([l / 2, l / 2, -l / 2, -l / 2,
                   l / 2, l / 2, -l / 2, -l / 2])
    yc = np.array([0, 0, 0, 0, -h, -h, -h, -h], dtype=np.float64)
    zc = np.array([w / 2, -w / 2, -w / 2, w / 2,
                   w / 2, -w / 2, -w / 2, w / 2])
    corners = _roty(ry) @ np.vstack([xc, yc, zc])
    return (corners + np.asarray(loc)[:, None]).T  # (8, 3)


def parse_frame_boxes(idx):
    # Every labelled box of one frame as parameters in the
    # velodyne frame. Returns (boxes, n_dontcare); each box:
    # cls, centre (3,), length, width, height, yaw (the
    # length axis's angle in the velodyne ground plane),
    # foot (4,2), moderate, scored, in_range.
    calib_text = open(os.path.join(
        CALIB_DIR, f"{idx:06d}.txt")).read()
    R0, Tr = parse_calib(calib_text)
    R_tr, t_tr = Tr[:, :3], Tr[:, 3]

    def cam_to_velo(pts):
        unrect = (R0.T @ pts.T).T
        return (R_tr.T @ (unrect - t_tr).T).T

    boxes, n_dontcare = [], 0
    text = open(os.path.join(
        LABELS_DIR, f"{idx:06d}.txt")).read()
    for line in text.strip().splitlines():
        if not line.strip():
            continue
        f = line.split()
        cls = f[0]
        if cls == "DontCare":
            n_dontcare += 1
            continue
        truncated, occluded = float(f[1]), int(f[2])
        height_px = float(f[7]) - float(f[5])
        h, w, l = float(f[8]), float(f[9]), float(f[10])
        loc = [float(f[11]), float(f[12]), float(f[13])]
        ry = float(f[14])
        corners = cam_to_velo(_cam_corners(h, w, l, loc, ry))
        foot = corners[:4, :2]
        centre = corners.mean(axis=0)
        foot_centre = foot.mean(axis=0)
        # box parameters from the transformed corners, in
        # fixed corner order (see the spec section): the
        # bottom face's two edge lengths, the vertical edge,
        # and the length axis's ground-plane angle.
        length = float(np.linalg.norm(corners[2] - corners[1]))
        width = float(np.linalg.norm(corners[1] - corners[0]))
        height = float(np.linalg.norm(corners[4] - corners[0]))
        axis = corners[2, :2] - corners[1, :2]
        yaw = float(np.arctan2(axis[1], axis[0]))
        # the derivation must hand the label's own numbers
        # back; a corner-order slip would swap length/width
        # and trip this on any non-square box.
        assert abs(length - l) < 1e-4 and abs(width - w) < 1e-4 \
            and abs(height - h) < 1e-4, (idx, cls, length, l)
        # the range fence is the accuracy build's: applied
        # to the FOOTPRINT (bottom-face) centre, so this
        # build's population is that build's population.
        # The stored centre stays the true 3D centre; the
        # two differ by a centimetre-scale pitch effect
        # (the camera's down axis is not the velodyne's
        # vertical), and one slice label straddles the
        # fence between them - frame 000276's Car, 14 mm
        # apart across x = 69.12 - excluded here, exactly
        # as the accuracy build excluded it.
        in_range = (POINT_CLOUD_RANGE[0] <= foot_centre[0]
                    < POINT_CLOUD_RANGE[3]
                    and POINT_CLOUD_RANGE[1] <= foot_centre[1]
                    < POINT_CLOUD_RANGE[4])
        boxes.append({
            "cls": cls, "centre": centre, "length": length,
            "width": width, "height": height, "yaw": yaw,
            "foot": foot,
            "moderate": bool(height_px >= 25 and occluded <= 1
                             and truncated <= 0.30),
            "scored": cls in CLASSES,
            "in_range": bool(in_range),
        })
    return boxes, n_dontcare


def pillarize(points):
    # The sibling voxelize's grouping and the cap fix's
    # sampling, vectorized: same in-range fence, same key
    # order, same seeded draw over the cap. Returns the kept
    # pillars' (row, col) coords, ALL their stored points
    # (sibling sort order), per-pillar point counts, and
    # the frame's census.
    pcr = np.array(POINT_CLOUD_RANGE, dtype=np.float64)
    vs = np.array(VOXEL_SIZE, dtype=np.float64)
    inside = np.all((points[:, :3] >= pcr[:3])
                    & (points[:, :3] < pcr[3:]), axis=1)
    pts = points[inside].astype(np.float64)
    idx = np.floor((pts[:, :3] - pcr[:3]) / vs).astype(np.int64)
    order = np.lexsort((idx[:, 0], idx[:, 1], idx[:, 2]))
    idx_s, pts_s = idx[order], pts[order]
    keys = (idx_s[:, 2] * GRID_Y + idx_s[:, 1]) * GRID_X + idx_s[:, 0]
    uniq, starts = np.unique(keys, return_index=True)
    counts = np.diff(np.append(starts, len(pts_s)))
    n_occupied = len(uniq)
    pillars_dropped = 0
    if n_occupied > MAX_VOXELS:
        # the cap fix's draw, verbatim in effect: fresh
        # generator, uniform without replacement, pillar
        # order stays the sorted key order.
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
    # every point of every kept pillar is stored, in the
    # sibling sort order; the 32-point feature cap is a
    # feature-build choice for the training notebook, not
    # a prep-time deletion (see the spec section).
    stored = pts_s.astype(np.float32)
    coords = np.stack([idx_s[starts, 1], idx_s[starts, 0]],
                      axis=1).astype(np.int32)  # (row=y, col=x)
    return {
        "coords": coords, "points": stored,
        "npoints": counts.astype(np.int32),
        "offsets": starts.astype(np.int64),
        "points_in_range": int(inside.sum()),
        "points_in_kept_pillars": int(counts.sum()),
        "occupied_pillars": int(n_occupied),
        "kept_pillars": int(len(uniq)),
        "pillars_dropped": int(pillars_dropped),
    }


def encode_frame(boxes):
    # The centre-based targets for one frame's encodable
    # boxes (scored class + in range - the caller filters).
    # Returns (objects (K,13) float32, heat cells (H,4)
    # float32 [row, col, cls_id, value]).
    xmin, ymin = POINT_CLOUD_RANGE[0], POINT_CLOUD_RANGE[1]
    vx, vy = VOXEL_SIZE[0], VOXEL_SIZE[1]
    objs, heat = [], {}
    for b in boxes:
        cls_id = CLASSES.index(b["cls"])
        cx, cy, cz = (float(b["centre"][0]), float(b["centre"][1]),
                      float(b["centre"][2]))
        col = int(np.floor((cx - xmin) / vx))
        row = int(np.floor((cy - ymin) / vy))
        assert 0 <= row < GRID_Y and 0 <= col < GRID_X, (
            "an in-fence label's 3D centre fell off the "
            "grid - a boundary case the fence missed")
        ox = (cx - (xmin + (col + 0.5) * vx)) / vx
        oy = (cy - (ymin + (row + 0.5) * vy)) / vy
        assert -0.5 <= ox < 0.5 and -0.5 <= oy < 0.5
        objs.append([row, col, cls_id, ox, oy, cz,
                     b["length"], b["width"], b["height"],
                     np.sin(b["yaw"]), np.cos(b["yaw"]), b["yaw"],
                     1.0 if b["moderate"] else 0.0])
        radius = int(min(8, max(1, round(
            0.5 * min(b["length"], b["width"]) / vx))))
        sigma = radius / 3.0
        for dr in range(-radius, radius + 1):
            for dc in range(-radius, radius + 1):
                d2 = dr * dr + dc * dc
                if d2 > radius * radius:
                    continue
                v = float(np.exp(-d2 / (2.0 * sigma * sigma)))
                if v < 0.01:
                    continue
                rr, cc = row + dr, col + dc
                if not (0 <= rr < GRID_Y and 0 <= cc < GRID_X):
                    continue
                key = (cls_id, rr, cc)
                if v > heat.get(key, 0.0):
                    heat[key] = v
    objects = (np.array(objs, dtype=np.float32)
               if objs else np.zeros((0, 13), np.float32))
    cells = (np.array([[r, c, k, v] for (k, r, c), v
                       in sorted(heat.items())],
                      dtype=np.float32)
             if heat else np.zeros((0, 4), np.float32))
    return objects, cells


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


print("spec loaded: grid", GRID_Y, "x", GRID_X,
      "| classes", CLASSES, flush=True)

# ===== notebook cell 9 =====
import json
import time

import numpy as np

_t0 = time.time()
frame_ids = list(range(START_FRAME, START_FRAME + N_FRAMES))
rng_split = np.random.default_rng(SPLIT_SEED)
perm = rng_split.permutation(N_FRAMES)
n_val = int(round(N_FRAMES * VAL_FRACTION))
val_pos = set(int(p) for p in perm[:n_val])

all_points, all_coords, all_npoints = [], [], []
all_pframe, all_poff = [], []
all_objects, all_oframe = [], []
all_heat, all_hframe = [], []
per_frame = []
point_cursor = 0
label_totals, encoded_totals = {}, {}
n_dontcare_total = 0
n_sampled_frames = 0

for pos, idx in enumerate(frame_ids):
    pts = np.fromfile(os.path.join(FRAMES_DIR, f"{idx:06d}.bin"),
                      dtype=np.float32).reshape(-1, 4)
    pil = pillarize(pts)
    assert len(pil["points"]) == pil["points_in_kept_pillars"], (
        f"frame {idx:06d}: prep dropped points outside the "
        "pillar sampling - the artifact would not be honest")
    boxes, n_dc = parse_frame_boxes(idx)
    n_dontcare_total += n_dc
    for b in boxes:
        label_totals[b["cls"]] = label_totals.get(b["cls"], 0) + 1
    enc = [b for b in boxes if b["scored"] and b["in_range"]]
    objects, cells = encode_frame(enc)
    for b in enc:
        encoded_totals[b["cls"]] = encoded_totals.get(b["cls"], 0) + 1

    all_points.append(pil["points"])
    all_coords.append(pil["coords"])
    all_npoints.append(pil["npoints"])
    all_pframe.append(np.full(len(pil["coords"]), pos, np.int32))
    all_poff.append(pil["offsets"] + point_cursor)
    point_cursor += len(pil["points"])
    if len(objects):
        all_objects.append(objects)
        all_oframe.append(np.full(len(objects), pos, np.int32))
    if len(cells):
        all_heat.append(cells)
        all_hframe.append(np.full(len(cells), pos, np.int32))
    if pil["pillars_dropped"]:
        n_sampled_frames += 1
    per_frame.append({
        "frame": idx,
        "split": "val" if pos in val_pos else "train",
        "points_in_range": pil["points_in_range"],
        "occupied_pillars": pil["occupied_pillars"],
        "kept_pillars": pil["kept_pillars"],
        "pillars_dropped": pil["pillars_dropped"],
        "points_stored": int(len(pil["points"])),
        "points_dropped_pillar_sampling":
            pil["points_in_range"] - pil["points_in_kept_pillars"],
        "objects": {c: int(sum(1 for b in enc if b["cls"] == c))
                    for c in CLASSES},
    })
    if (pos + 1) % 10 == 0 or pos == 0:
        print(f"prep {pos + 1}/{N_FRAMES} (frame {idx:06d}): "
              f"occupied {pil['occupied_pillars']:,} kept "
              f"{pil['kept_pillars']:,} objects {len(objects)} "
              f"heat cells {len(cells)}", flush=True)

points_arr = np.vstack(all_points).astype(np.float32)
coords_arr = np.vstack(all_coords).astype(np.int32)
npoints_arr = np.concatenate(all_npoints).astype(np.int32)
pframe_arr = np.concatenate(all_pframe).astype(np.int32)
poff_arr = np.concatenate(all_poff).astype(np.int64)
objects_arr = (np.vstack(all_objects).astype(np.float32)
               if all_objects else np.zeros((0, 13), np.float32))
oframe_arr = (np.concatenate(all_oframe).astype(np.int32)
              if all_oframe else np.zeros((0,), np.int32))
heat_arr = (np.vstack(all_heat).astype(np.float32)
            if all_heat else np.zeros((0, 4), np.float32))
hframe_arr = (np.concatenate(all_hframe).astype(np.int32)
              if all_hframe else np.zeros((0,), np.int32))
split_arr = np.array([1 if p in val_pos else 0
                      for p in range(N_FRAMES)], dtype=np.int8)

np.savez_compressed(
    ARTIFACT_PATH,
    frame_ids=np.array(frame_ids, dtype=np.int32),
    split=split_arr,
    points=points_arr, pillar_coords=coords_arr,
    pillar_npoints=npoints_arr, pillar_frame=pframe_arr,
    pillar_offsets=poff_arr,
    objects=objects_arr, objects_frame=oframe_arr,
    heatmap_cells=heat_arr, heatmap_frame=hframe_arr)
artifact_bytes = os.path.getsize(ARTIFACT_PATH)

manifest = {
    "build": "lidar-detector-prep (Layer 7, notebook 1)",
    "slice": {"dataset": "KITTI object training",
              "start_frame": START_FRAME, "n_frames": N_FRAMES},
    "grid": {"point_cloud_range": POINT_CLOUD_RANGE,
             "voxel_size": VOXEL_SIZE, "grid_y_rows": GRID_Y,
             "grid_x_cols": GRID_X, "max_voxels": MAX_VOXELS,
             "max_points_per_voxel": MAX_POINTS_PER_VOXEL,
             "sample_seed": SAMPLE_SEED,
             "sibling_feature_cap_points_per_voxel":
                 MAX_POINTS_PER_VOXEL,
             "point_cap_applied_at_prep": False},
    "classes": CLASSES,
    "split": {"seed": SPLIT_SEED, "val_fraction": VAL_FRACTION,
              "train_frames": [frame_ids[p] for p in range(N_FRAMES)
                               if p not in val_pos],
              "val_frames": [frame_ids[p] for p in range(N_FRAMES)
                             if p in val_pos]},
    "label_totals_all_rows": label_totals,
    "dontcare_rows": n_dontcare_total,
    "encoded_totals": encoded_totals,
    "frames_over_pillar_cap_sampled": n_sampled_frames,
    "artifact_bytes": artifact_bytes,
    "per_frame": per_frame,
}
with open(MANIFEST_PATH, "w") as f:
    json.dump(manifest, f, indent=1)
TIMING["prep_loop_s"] = time.time() - _t0
print(f"artifact written: {artifact_bytes:,} bytes | "
      f"pillars {len(coords_arr):,} | points {len(points_arr):,} | "
      f"objects {len(objects_arr):,} | heat cells {len(heat_arr):,}",
      flush=True)
print(f"encoded totals: {encoded_totals}", flush=True)
print(f"frames over the pillar cap (sampled): "
      f"{n_sampled_frames}/{N_FRAMES}", flush=True)
print(f"prep loop {TIMING['prep_loop_s']:.1f} s", flush=True)

# ===== notebook cell 11 =====
import time

import numpy as np

# bars, stated in the checker section before this cell ran
CENTRE_BAR_M = 0.25
IOU_BAR = 0.90

_t0 = time.time()
z = np.load(ARTIFACT_PATH)
frame_ids_d = [int(x) for x in z["frame_ids"]]
objects_d, oframe_d = z["objects"], z["objects_frame"]
heat_d, hframe_d = z["heatmap_cells"], z["heatmap_frame"]

check_pos = sorted(set(range(0, N_FRAMES, 10)) | {8})
report = {}
worst_centre, worst_iou = 0.0, 1.0
for pos in check_pos:
    idx = frame_ids_d[pos]
    boxes, _ = parse_frame_boxes(idx)
    labels = [b for b in boxes if b["scored"] and b["in_range"]]
    rows = objects_d[oframe_d == pos]
    # heatmap: this frame's cells, re-scattered; every decoded
    # object's centre cell must sit at exactly 1.0.
    cells = heat_d[hframe_d == pos]
    heat_val = {}
    for r, c, k, v in cells:
        key = (int(k), int(r), int(c))
        heat_val[key] = max(heat_val.get(key, 0.0), float(v))
    decoded = []
    for row in rows:
        r, c, k = int(row[0]), int(row[1]), int(row[2])
        assert heat_val.get((k, r, c), 0.0) == 1.0, (
            f"frame {idx:06d}: centre cell of a "
            f"{CLASSES[k]} target is not at heat 1.0")
        # the stored (sin, cos) pair - the form the training
        # loss will read - must agree with the stored yaw.
        assert abs(float(np.hypot(row[9], row[10])) - 1.0) < 1e-5
        _d = (float(np.arctan2(row[9], row[10])) - float(row[11])
              + np.pi) % (2.0 * np.pi) - np.pi
        assert abs(_d) < 1e-4, (
            f"frame {idx:06d}: sin/cos disagree with yaw")
        cx = POINT_CLOUD_RANGE[0] + (c + 0.5 + float(row[3])) \
            * VOXEL_SIZE[0]
        cy = POINT_CLOUD_RANGE[1] + (r + 0.5 + float(row[4])) \
            * VOXEL_SIZE[1]
        decoded.append({
            "cls": CLASSES[k], "centre": np.array([cx, cy]),
            "box": np.array([cx, cy, float(row[5]),
                             float(row[6]), float(row[7]),
                             float(row[8]), float(row[11])]),
        })
    # greedy match per class by centre distance
    used = set()
    for cls in CLASSES:
        lab = [b for b in labels if b["cls"] == cls]
        dec = [d for d in decoded if d["cls"] == cls]
        st = report.setdefault(cls, {"labels": 0, "decoded": 0,
                                     "matched": 0})
        st["labels"] += len(lab)
        st["decoded"] += len(dec)
        pairs = []
        for di, d in enumerate(dec):
            for li, b in enumerate(lab):
                dist = float(np.linalg.norm(
                    d["centre"] - b["centre"][:2]))
                pairs.append((dist, di, li))
        pairs.sort()
        used_d, used_l = set(), set()
        for dist, di, li in pairs:
            if di in used_d or li in used_l:
                continue
            iou = bev_iou(dec[di]["box"], np.array([
                lab[li]["centre"][0], lab[li]["centre"][1],
                lab[li]["centre"][2], lab[li]["length"],
                lab[li]["width"], lab[li]["height"],
                lab[li]["yaw"]]))
            if dist <= CENTRE_BAR_M and iou >= IOU_BAR:
                used_d.add(di)
                used_l.add(li)
                st["matched"] += 1
                worst_centre = max(worst_centre, dist)
                worst_iou = min(worst_iou, iou)
        assert len(used_l) == len(lab) and len(used_d) == len(dec), (
            f"frame {idx:06d} {cls}: {len(lab)} labels, "
            f"{len(dec)} decoded, {len(used_l)} matched - "
            "THE ENCODING DOES NOT ROUND-TRIP")
    print(f"check frame {idx:06d}: labels {len(labels)} "
          f"decoded {len(decoded)} - all matched", flush=True)

TIMING["checker_s"] = time.time() - _t0
for cls in CLASSES:
    st = report[cls]
    st["match_rate"] = st["matched"] / max(st["labels"], 1)
    print(f"{cls}: {st['matched']}/{st['labels']} matched "
          f"(rate {st['match_rate']:.4f})", flush=True)
print(f"worst centre error {worst_centre:.6f} m | "
      f"worst matched IoU {worst_iou:.6f}", flush=True)
print(f"CHECKER PASSED on {len(check_pos)} frames "
      f"({TIMING['checker_s']:.1f} s)", flush=True)

# ===== notebook cell 12 =====
import hashlib
import json
import platform
import sys
import time
import zipfile

import numpy as np

summary = {
    "session": ("Layer 7 notebook 1 - detector data prep: "
                "KITTI object slice pillarized on the sibling "
                "grid, labels encoded as centre-based targets, "
                "checker-decoded back against the labels"),
    "machine": platform.machine() + " / " + platform.system(),
    "python": sys.version.split()[0],
    "numpy": np.__version__,
    "slice": {"start_frame": START_FRAME, "n_frames": N_FRAMES},
    "label_totals_all_rows": label_totals,
    "dontcare_rows": n_dontcare_total,
    "encoded_totals": encoded_totals,
    "frames_over_pillar_cap_sampled": n_sampled_frames,
    "points_stored": int(len(points_arr)),
    "points_dropped_pillar_sampling": int(sum(
        f["points_dropped_pillar_sampling"] for f in per_frame)),
    "points_in_range_total": int(sum(
        f["points_in_range"] for f in per_frame)),
    "pillars_stored": int(len(coords_arr)),
    "heatmap_cells_stored": int(len(heat_arr)),
    "artifact_bytes": artifact_bytes,
    "artifact_sha256": hashlib.sha256(
        open(ARTIFACT_PATH, "rb").read()).hexdigest(),
    "split": {"train": int((split_arr == 0).sum()),
              "val": int((split_arr == 1).sum())},
    "checker": {
        "frames_checked": len(check_pos),
        "centre_bar_m": CENTRE_BAR_M, "iou_bar": IOU_BAR,
        "per_class": report,
        "worst_centre_error_m": worst_centre,
        "worst_matched_iou": worst_iou,
    },
    "timing_s": TIMING,
}
with open(SUMMARY_PATH, "w") as f:
    json.dump(summary, f, indent=1)
with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zz:
    for p in (ARTIFACT_PATH, MANIFEST_PATH, SUMMARY_PATH):
        zz.write(p, os.path.basename(p))
print("ZIP READY:", os.path.basename(ZIP_PATH),
      f"({os.path.getsize(ZIP_PATH):,} bytes)", flush=True)

print("\n--- prediction grades ---", flush=True)
exp_labels = {'Car': 1094, 'Pedestrian': 141, 'Cyclist': 71, 'Van': 100, 'Truck': 42, 'Misc': 38, 'Tram': 32, 'Person_sitting': 14}
exp_encoded = {'Car': 1077, 'Pedestrian': 141, 'Cyclist': 71}
print("D1 gates + census:",
      "HELD" if label_totals == exp_labels
      and encoded_totals == exp_encoded else
      f"MISSED (labels {label_totals}, encoded {encoded_totals})",
      flush=True)
print("D2 cap frames == 185:",
      "HELD" if n_sampled_frames == 185 else
      f"MISSED ({n_sampled_frames})", flush=True)
d3 = all(report[c]["match_rate"] == 1.0 for c in CLASSES) \
    and worst_centre <= 0.01 and worst_iou >= 0.99
print("D3 checker exact:",
      "HELD" if d3 else
      f"MISSED (worst centre {worst_centre:.4f} m, "
      f"worst IoU {worst_iou:.4f})", flush=True)
print("D4 collisions (census count, encoding keeps all): "
      "see build note", flush=True)
print("D5 prep drops nothing:",
      "HELD" if summary["points_stored"]
      == summary["points_in_range_total"]
      - summary["points_dropped_pillar_sampling"] else
      "MISSED (stored != in-range - pillar sampling)",
      flush=True)
print(f"D6 artifact size: {artifact_bytes / 1e6:.1f} MB "
      f"(band 110–180 MB)", flush=True)
print("PREP DONE", flush=True)