#!/usr/bin/env python3
"""BIB SEQUENCE — frame stacking over the residual stream (time as data).

Design + pre-registered predictions: ../bib-sequence-design-note.md
(written before any measurement; misses stand). The mechanism: pool
Arm 1's residual points from a window of W consecutive frames into ONE
accumulated cloud — ego-motion compensated — and cluster/grade once,
on the pooled cloud. Persistence (Arm 2 / Stage 3) thresholds first
and accumulates decisions; Sequence accumulates points first and
thresholds second, so sub-threshold evidence (1-2 points/frame, never
a per-frame cluster) can concentrate into a detection.

Machinery provenance (one source of truth per piece):
  - Residual extraction: Arm 1's edge-case-gap.py, carried byte-
    identical beside this file and imported unmodified (ground
    estimate + height band [0.15, 1.2] m + per-frame blind clusters).
  - Grading protocol: Stage 3's, unchanged (LiDAR-visible cuboids in
    the forward range, 2.0 m centroid match, per-class distance
    recall, FP/frame, precision against any-cuboid matching; raw CADC
    labels, exactly as Stage 3 graded, so the frontier comparison is
    apples-to-apples). greedy_claims is carried verbatim from
    bib-stage3.py.
  - NEW here: the pose census + pose sources (NovAtel INSPVAX logs
    CADC ships in labeled.zip; scan-matching ICP fallback), the
    pooling pass, the aggregate-only (SQ-2) and frames-to-first-
    detection (SQ-4) counters, the dominance test (K-SQ-2).

FENCES (hard, in code):
  - Selection/grading on the frozen VAL partition only. The test
    stage refuses without a frozen val selection AND a separate
    director authorization file, writes TEST_TOUCHED.json before
    reading any test frame, and touches test exactly once.
  - The animal is an n=1 case study: per-frame COUNTS within the
    single 0079 encounter, never a rate.
  - Manifest SHA-256 pinned to the Nov 27 freeze.

Stages:
  --stage smoke    synthetic unit tests + fixture end-to-end (no
                   real data; safe anywhere).
  --stage census   pose census on val (Stationarity step 0, shared):
                   NovAtel poses graded against ST-4's drift bar,
                   ICP fallback if they fail; writes census.json and
                   caches the winning poses.
  --stage select   extract val residual streams (checkpointed),
                   grade the pre-registered pooled grid, print the
                   SQ verdicts and kill verdicts, freeze
                   sequence-selection.json iff SQ-1 passes.
  --stage test     the conditional single test touch (SQ-3), behind
                   both guards above.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import os
import pickle
import platform
import sys
import time
import warnings
import zipfile

import numpy as np

T0 = time.perf_counter()

# --- pins and pre-registered constants (design note S3/S4/S5) -------
MANIFEST_SHA_PIN = ("ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f"
                    "46e36c9a1")
GAP_COPY_SHA_PIN = ("1b92c7a1ee919119b96f5df6b63ea19d2ea8545dda3ce298a"
                    "7704c1ef9a9c215")
MATCH_DIST = 2.0            # grading gate (project convention)
GRID_W_COMP = (3, 5)        # compensated windows (design S3, v1 grid)
GRID_W_VAR = (2, 3)         # pose-free short-window variant (design S2)
VARIANT_CELL = 3.0          # variant smear-tolerant cluster cell (m):
                            # between the measured per-frame cuboid
                            # displacement p50 2.74 m and p90 4.55 m
ST4_DRIFT_BAR = 0.30        # m, median 5-frame-window drift (ST-4)
SQ1_MAX_FP_PER_FRAME = 20.0
SQ1_MIN_PRECISION = 0.10
SQ1_MIN_RECALL_SUM = 1.20
SQ2_MIN_AGGREGATE_SHARE = 0.10
SQ3_MIN_ANIMAL_HITS = 5
SQ3_DENSE_WINDOW = (27, 39)
SQ4_MAX_MEDIAN_LATENCY = 3
STATIC_GATE = 5.0           # sensor-frame chaining gate (Arm 2 conv.)
STATIC_MIN_OBS = 5          # long-dwell: >=5 observations ...
STATIC_MIN_SPAN = 4         # ... spanning >=4 frame gaps (5-frame win)

# Stage 3's frozen val grid (bib-stage3 desk-run/stage3-val-grid.json,
# grade (a) record) — the frontier K-SQ-2 tests dominance against.
STAGE3_GRID = [
    {"gate": 3.0, "k": 2, "min_pts": 3, "recall_sum": 1.4063,
     "precision": 0.0777, "fp_per_frame": 80.824},
    {"gate": 3.0, "k": 2, "min_pts": 6, "recall_sum": 1.2126,
     "precision": 0.102, "fp_per_frame": 50.792},
    {"gate": 3.0, "k": 3, "min_pts": 3, "recall_sum": 1.2302,
     "precision": 0.0825, "fp_per_frame": 65.091},
    {"gate": 3.0, "k": 3, "min_pts": 6, "recall_sum": 1.0619,
     "precision": 0.1099, "fp_per_frame": 40.384},
    {"gate": 5.0, "k": 2, "min_pts": 3, "recall_sum": 1.5147,
     "precision": 0.0766, "fp_per_frame": 89.616},
    {"gate": 5.0, "k": 2, "min_pts": 6, "recall_sum": 1.3281,
     "precision": 0.1018, "fp_per_frame": 56.823},
    {"gate": 5.0, "k": 3, "min_pts": 3, "recall_sum": 1.3978,
     "precision": 0.0793, "fp_per_frame": 78.904},
    {"gate": 5.0, "k": 3, "min_pts": 6, "recall_sum": 1.2145,
     "precision": 0.1056, "fp_per_frame": 49.517},
]


def say(*a):
    print(*a, flush=True)


class StopError(Exception):
    """A named stop: the build refuses, by design, with this code."""
    def __init__(self, code, detail=""):
        super().__init__(code)
        self.code = code
        self.detail = detail


# --- Arm 1 machinery, imported unmodified ---------------------------
_HERE = os.path.dirname(os.path.abspath(__file__))
_gap_path = os.path.join(_HERE, "edge-case-gap.py")
if not os.path.exists(_gap_path):
    raise SystemExit(f"STOP GAP_MODULE_NOT_FOUND: {_gap_path}")
_spec = importlib.util.spec_from_file_location("gap", _gap_path)
gap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gap)


# --- guards -----------------------------------------------------------

def check_inputs(manifest, data_root):
    if not os.path.exists(manifest):
        raise StopError("MANIFEST_NOT_FOUND", manifest)
    sha = hashlib.sha256(open(manifest, "rb").read()).hexdigest()
    if sha != MANIFEST_SHA_PIN:
        raise StopError("MANIFEST_SHA_MISMATCH",
                        f"{sha[:12]} != pin {MANIFEST_SHA_PIN[:12]}")
    if not os.path.isdir(data_root):
        raise StopError("DATA_ROOT_NOT_FOUND", data_root)
    return sha


def check_gap_copy():
    sha = hashlib.sha256(open(_gap_path, "rb").read()).hexdigest()
    if sha != GAP_COPY_SHA_PIN:
        raise StopError("GAP_COPY_SHA_MISMATCH",
                        "carried Arm 1 module is not the pinned bytes")
    return sha


def load_rows(manifest, partition):
    rows = list(csv.DictReader(open(manifest)))
    return [r for r in rows if r["partition"] == partition]


# --- CADC drive access (extracted tree, labeled.zip fallback) --------

def drive_dir(data_root, date, drive):
    return os.path.join(data_root, date, drive)


def _zip_members(ddir):
    zp = os.path.join(ddir, "labeled.zip")
    if not os.path.exists(zp):
        return None
    zf = zipfile.ZipFile(zp)
    return zf, zf.namelist()


def frame_bins(ddir):
    """Sorted lidar .bin identifiers for a drive: plain filenames when
    the extracted tree exists, zip member names otherwise."""
    lidar_dir = os.path.join(ddir, "labeled", "lidar_points", "data")
    if os.path.isdir(lidar_dir):
        return ("dir", sorted(os.listdir(lidar_dir)))
    got = _zip_members(ddir)
    if got is None:
        raise StopError("DRIVE_DATA_NOT_FOUND", ddir)
    zf, names = got
    bins = sorted(n for n in names
                  if "lidar_points/data/" in n and n.endswith(".bin"))
    return ("zip", bins)


def load_points(ddir, kind, name):
    if kind == "dir":
        raw = open(os.path.join(ddir, "labeled", "lidar_points",
                                "data", name), "rb").read()
    else:
        zf = zipfile.ZipFile(os.path.join(ddir, "labeled.zip"))
        raw = zf.read(name)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 4)


def load_ann(ddir):
    return json.load(open(os.path.join(ddir, "3d_ann.json")))


def novatel_texts(ddir):
    """Per-frame NovAtel INSPVAX texts for a drive (extracted tree or
    labeled.zip), as a list of strings in frame order, or None."""
    nov_dir = os.path.join(ddir, "labeled", "novatel", "data")
    if os.path.isdir(nov_dir):
        names = sorted(n for n in os.listdir(nov_dir)
                       if n.endswith(".txt") and n[0].isdigit())
        if names:
            return [open(os.path.join(nov_dir, n)).read() for n in names]
        return None
    got = _zip_members(ddir)
    if got is None:
        return None
    zf, names = got
    txts = sorted(n for n in names
                  if "novatel/data/" in n and n.endswith(".txt")
                  and os.path.basename(n)[0].isdigit())
    if not txts:
        return None
    return [zf.read(n).decode("utf-8", "replace") for n in txts]


# --- residual extraction (Arm 1's functions, verbatim calls) ---------

def frame_residual(points_xyz):
    """One frame's residual stream: (residual_points (n,3), blind
    clusters [(x, y, n)]). The band selection is blind_clusters' own
    mask, so the pooled stream and the single-frame stream are the
    same points by construction."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        heights, ok_mask = gap.ground_heights(points_xyz)
        clusters, _ = gap.blind_clusters(points_xyz, heights, ok_mask)
    res_mask = ok_mask & (heights >= gap.BAND_LO) & (heights <= gap.BAND_HI)
    res = points_xyz[res_mask].astype(np.float64)
    cl = [(float(c[0][0]), float(c[0][1]), int(c[1])) for c in clusters]
    return res, cl


def extract_partition(rows, data_root, cache_dir):
    """Per-drive checkpointed residual extraction (Arm 2 CR-P3
    pattern): a killed run resumes from its own per-drive pickles."""
    os.makedirs(cache_dir, exist_ok=True)
    out = {}
    for r in rows:
        date, drive = r["date"], r["drive"]
        ck = os.path.join(cache_dir, f"residual_{date}_{drive}.pkl")
        if os.path.exists(ck):
            with open(ck, "rb") as fh:
                out[(date, drive)] = pickle.load(fh)
            say(f"[{date}/{drive}] residual stream from checkpoint")
            continue
        ddir = drive_dir(data_root, date, drive)
        ann = load_ann(ddir)
        kind, bins = frame_bins(ddir)
        assert len(bins) == len(ann), f"{date}/{drive}: bins != frames"
        res_frames, cl_frames = [], []
        for bname in bins:
            pts = load_points(ddir, kind, bname)
            res, cl = frame_residual(pts[:, :3].astype(np.float64))
            res_frames.append(res.astype(np.float32))
            cl_frames.append(cl)
        payload = {"residual": res_frames, "clusters": cl_frames}
        with open(ck + ".tmp", "wb") as fh:
            pickle.dump(payload, fh)
        os.replace(ck + ".tmp", ck)
        out[(date, drive)] = payload
        say(f"[{date}/{drive}] extracted {len(res_frames)} frames")
    return out


# --- ego poses ---------------------------------------------------------
# A pose set for a drive is C: (n_frames, 4, 4) world-from-sensor
# rigid transforms. "World" is a per-drive local frame (origin at the
# drive's first frame); pooling is per-drive, so no cross-drive frame
# is ever needed. Transform of a point from frame s into frame t:
# C[t]^-1 @ C[s] @ p.

EARTH_R = 6371000.0


def novatel_poses(ddir, n_frames):
    """Poses from CADC's shipped NovAtel INSPVAX logs (columns per
    labeled/novatel/dataformat.txt: lat, lon, alt, undulation,
    lat_std, lon_std, alt_std, roll, pitch, azimuth, ...). Position
    -> local ENU metres about the first frame; azimuth (deg,
    clockwise from north) -> yaw. Roll/pitch are read but NOT
    applied: grading is BEV and at window scale (<= ~15 m of travel)
    a ~2 deg tilt moves BEV positions by ~1 cm; the ST-4 census
    grades the result empirically. The GPS-antenna-to-LiDAR lever
    arm is not in the shipped tree — a named limitation the same
    census prices. Returns (C, report) or (None, report)."""
    texts = novatel_texts(ddir)
    if texts is None:
        return None, {"source": "novatel", "present": False}
    rows = []
    for tx in texts:
        parts = tx.split()
        if len(parts) < 13:
            return None, {"source": "novatel", "present": True,
                          "parse": "short row"}
        rows.append([float(v) for v in parts[:13]])
    a = np.array(rows)
    report = {"source": "novatel", "present": True,
              "files": int(len(a)),
              "frames_expected": int(n_frames),
              "count_match": bool(len(a) == n_frames),
              "lat_std_median": float(np.median(a[:, 4])),
              "lon_std_median": float(np.median(a[:, 5])),
              "azimuth_std_median_deg": float(np.median(a[:, 12]))}
    n = min(len(a), n_frames)
    a = a[:n]
    lat0, lon0, alt0 = a[0, 0], a[0, 1], a[0, 2]
    x = np.radians(a[:, 1] - lon0) * EARTH_R * np.cos(np.radians(lat0))
    y = np.radians(a[:, 0] - lat0) * EARTH_R
    z = a[:, 2] - alt0
    theta = np.radians(90.0 - a[:, 9])       # azimuth -> ENU yaw
    C = np.tile(np.eye(4), (n, 1, 1))
    c, s = np.cos(theta), np.sin(theta)
    C[:, 0, 0], C[:, 0, 1] = c, -s
    C[:, 1, 0], C[:, 1, 1] = s, c
    C[:, 0, 3], C[:, 1, 3], C[:, 2, 3] = x, y, z
    return C, report


def _kabsch(src, dst):
    """Rigid transform (R, t) minimising |R src + t - dst|."""
    cs, cd = src.mean(axis=0), dst.mean(axis=0)
    H = (src - cs).T @ (dst - cd)
    U, _, Vt = np.linalg.svd(H)
    d = np.sign(np.linalg.det(Vt.T @ U.T))
    D = np.diag([1.0, 1.0, d])
    R = Vt.T @ D @ U.T
    return R, cd - R @ cs


def _downsample(points_xyz, cell=0.5, cap=8000, seed=7):
    keys = np.floor(points_xyz[:, :2] / cell).astype(np.int64)
    key = keys[:, 0] * 100000 + keys[:, 1]
    _, first = np.unique(key, return_index=True)
    pts = points_xyz[first]
    if len(pts) > cap:
        rng = np.random.default_rng(seed)
        pts = pts[np.sort(rng.choice(len(pts), size=cap, replace=False))]
    return pts


def icp_align(src, dst, caps=(6.0, 4.0, 2.5, 1.5, 1.0),
              iters_per_cap=12):
    """Point-to-point ICP: returns the 4x4 transform mapping src
    coordinates into dst coordinates, or None if correspondences
    collapse. Needs scipy's cKDTree (checked by the caller)."""
    from scipy.spatial import cKDTree
    tree = cKDTree(dst)
    T = np.eye(4)
    cur = src.copy()
    for cap_d in caps:
        for _ in range(iters_per_cap):
            d, idx = tree.query(cur)
            m = d <= cap_d
            if m.sum() < 50:
                return None
            R, t = _kabsch(cur[m], dst[idx[m]])
            cur = cur @ R.T + t
            step = np.eye(4)
            step[:3, :3], step[:3, 3] = R, t
            T = step @ T
    return T


def icp_poses(ddir, n_frames):
    """Frame-to-frame scan matching on the full cloud (the
    Stationarity S3 fallback). A_t aligns frame t into frame t-1;
    C_t = C_{t-1} @ A_t. Returns (C, report) or (None, report)."""
    try:
        import scipy  # noqa: F401
    except ImportError:
        return None, {"source": "icp", "present": False,
                      "reason": "scipy missing"}
    kind, bins = frame_bins(ddir)
    if len(bins) != n_frames:
        return None, {"source": "icp", "present": True,
                      "reason": f"bins {len(bins)} != frames {n_frames}"}
    clouds = []
    for bname in bins:
        pts = load_points(ddir, kind, bname)[:, :3].astype(np.float64)
        sel = ((pts[:, 0] >= gap.RANGE_X[0]) & (pts[:, 0] < gap.RANGE_X[1])
               & (pts[:, 1] >= gap.RANGE_Y[0]) & (pts[:, 1] < gap.RANGE_Y[1]))
        clouds.append(_downsample(pts[sel]))
    C = np.tile(np.eye(4), (n_frames, 1, 1))
    failed = 0
    for t in range(1, n_frames):
        A = icp_align(clouds[t], clouds[t - 1])
        if A is None:
            A = C[t - 1] * 0 + np.eye(4)   # hold still; drift bar judges
            failed += 1
        C[t] = C[t - 1] @ A
    return C, {"source": "icp", "present": True,
               "align_failures": int(failed)}


def apply_T(T, pts):
    return pts @ T[:3, :3].T + T[:3, 3]


def invert_T(T):
    Ti = np.eye(4)
    Ti[:3, :3] = T[:3, :3].T
    Ti[:3, 3] = -T[:3, :3].T @ T[:3, 3]
    return Ti


# --- ST-4: pose quality as static-cluster world drift ------------------

def chain_static_tracks(clusters_frames):
    """Chain per-frame blind clusters across consecutive frames
    (greedy nearest centroid, STATIC_GATE, sensor frame — the Arm 2
    association convention). Returns tracks as lists of
    (frame, (x, y)) with >= STATIC_MIN_OBS observations spanning
    >= STATIC_MIN_SPAN frame gaps."""
    tracks = []          # each: {"last": (x, y), "obs": [(f, (x, y))]}
    for fi, clusters in enumerate(clusters_frames):
        used = set()
        for c in sorted(clusters, key=lambda c: -c[2]):
            best, best_d = None, None
            for ti, tr in enumerate(tracks):
                if ti in used or tr["obs"][-1][0] != fi - 1:
                    continue
                d = float(np.hypot(c[0] - tr["last"][0],
                                   c[1] - tr["last"][1]))
                if d <= STATIC_GATE and (best_d is None or d < best_d):
                    best, best_d = ti, d
            if best is not None:
                tracks[best]["obs"].append((fi, (c[0], c[1])))
                tracks[best]["last"] = (c[0], c[1])
                used.add(best)
            else:
                tracks.append({"last": (c[0], c[1]),
                               "obs": [(fi, (c[0], c[1]))]})
                used.add(len(tracks) - 1)
    return [tr["obs"] for tr in tracks
            if len(tr["obs"]) >= STATIC_MIN_OBS
            and tr["obs"][-1][0] - tr["obs"][0][0] >= STATIC_MIN_SPAN]


def static_drift_median(clusters_frames, C):
    """Median world-frame drift (first->last observation, BEV) of
    long-dwell cluster tracks under pose set C. ST-4's quantity."""
    drifts = []
    for obs in chain_static_tracks(clusters_frames):
        (f0, p0), (f1, p1) = obs[0], obs[-1]
        w0 = apply_T(C[f0], np.array([[p0[0], p0[1], 0.0]]))[0, :2]
        w1 = apply_T(C[f1], np.array([[p1[0], p1[1], 0.0]]))[0, :2]
        drifts.append(float(np.hypot(*(w1 - w0))))
    if not drifts:
        return None, 0
    return float(np.median(drifts)), len(drifts)


# --- the pooling pass (Sequence's new machinery) ------------------------

def cluster_pooled(points_xy, cell):
    """Connected components (8-neighbour) over a `cell`-metre BEV
    grid, >= gap.MIN_CLUSTER_POINTS points — Arm 1 blind_clusters'
    parameters and semantics (cell key = int(x / cell), truncation
    toward zero, exactly as int() does there), with vectorised cell
    assignment since the pooled cloud is Wx a single frame's. Desk-
    verified equivalent to gap.blind_clusters at cell = 0.4 in the
    smoke stage. Returns [(centroid_xy, n_points)]."""
    if len(points_xy) == 0:
        return []
    keys = np.trunc(points_xy / cell).astype(np.int64)
    groups = {}
    for i in range(len(points_xy)):
        groups.setdefault((int(keys[i, 0]), int(keys[i, 1])), []).append(i)
    seen = set()
    out = []
    for cell_key in groups:
        if cell_key in seen:
            continue
        stack = [cell_key]
        seen.add(cell_key)
        members = []
        while stack:
            k = stack.pop()
            members.extend(groups[k])
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    nk = (k[0] + dx, k[1] + dy)
                    if nk in groups and nk not in seen:
                        seen.add(nk)
                        stack.append(nk)
        if len(members) >= gap.MIN_CLUSTER_POINTS:
            pts = points_xy[members]
            out.append((pts.mean(axis=0), len(members)))
    return out


def pooled_emissions(res_frames, C, t, W, mode):
    """The pooled cluster stream for the window ending at frame t.
    mode 'compensated': every window frame's residual points are
    transformed into frame t's coordinates via the poses, pooled,
    clustered at Arm 1's 0.4 m cell. mode 'pose_free': points pooled
    raw (each in its own sensor frame — the smear the design names),
    clustered at VARIANT_CELL. Windows at a drive's start are
    partial (fewer than W frames); stated in the design record."""
    lo = max(0, t - W + 1)
    if mode == "compensated":
        Ct_inv = invert_T(C[t])
        parts = []
        for s in range(lo, t + 1):
            if len(res_frames[s]) == 0:
                continue
            w = apply_T(C[s], res_frames[s][:, :3])
            parts.append(apply_T(Ct_inv, w)[:, :2])
        pooled = (np.concatenate(parts) if parts
                  else np.zeros((0, 2)))
        cl = cluster_pooled(pooled, gap.CLUSTER_CELL)
    else:
        parts = [res_frames[s][:, :2] for s in range(lo, t + 1)
                 if len(res_frames[s])]
        pooled = (np.concatenate(parts) if parts
                  else np.zeros((0, 2)))
        cl = cluster_pooled(pooled, VARIANT_CELL)
    return [(float(c[0][0]), float(c[0][1]), int(c[1])) for c in cl]


# --- grading (Stage 3's protocol, unchanged) ---------------------------

def greedy_claims(emit_xy, target_xy):
    """Carried verbatim from bib-stage3.py: emissions in given order
    claim their nearest unclaimed target within MATCH_DIST. Returns
    (matched_target_idx, matched_emit_idx)."""
    mt, me = set(), set()
    if len(emit_xy) == 0 or len(target_xy) == 0:
        return mt, me
    E = np.asarray(emit_xy, dtype=np.float64)
    T = np.asarray(target_xy, dtype=np.float64)
    for ei in range(len(E)):
        d = np.hypot(T[:, 0] - E[ei, 0], T[:, 1] - E[ei, 1])
        for tj in np.argsort(d, kind="stable"):
            if tj in mt:
                continue
            if d[tj] <= MATCH_DIST:
                mt.add(int(tj))
                me.add(ei)
            break
    return mt, me


def grade_config(drive_data, W, mode, poses_by_drive=None):
    """Grade one pooled configuration over the given drives.
    drive_data: {(date, drive): {"residual": [...], "clusters": [...],
    "ann": [...]}}. Returns the Stage-3-shaped totals plus the SQ-2
    aggregate-only accounting and SQ-4 latencies (Pedestrian, raw
    CADC label — the population Stage 3's frontier used)."""
    per_class = {}
    tot_emit = tot_tp_prec = 0
    per_frame = []
    animal_rows = []
    ped_matches = 0
    ped_agg_only = 0
    ped_first_graded = {}     # uuid -> first graded frame (global key)
    ped_first_match = {}      # uuid -> first pooled-matched frame
    for (date, drive), dd in sorted(drive_data.items()):
        res_frames = dd["residual"]
        cl_frames = dd["clusters"]
        ann = dd["ann"]
        C = poses_by_drive[(date, drive)] if poses_by_drive else None
        n_frames = len(ann)
        # uuid -> {frame: centroid_xy} for this drive (SQ-2 lookups)
        uuid_pos = {}
        for fi, frame in enumerate(ann):
            for cub in frame["cuboids"]:
                cb = gap.cuboid_box(cub)
                uuid_pos.setdefault(cub["uuid"], {})[fi] = (cb[0], cb[1])
        for fi, frame in enumerate(ann):
            emit = sorted(
                pooled_emissions(res_frames, C, fi, W, mode),
                key=lambda c: -c[2])
            exy = [(e[0], e[1]) for e in emit]
            cubs = frame["cuboids"]
            cboxes = [gap.cuboid_box(c) for c in cubs]
            tgt = [ci for ci, c in enumerate(cubs)
                   if c.get("points_count", 0) > 0
                   and gap.in_range(cboxes[ci][0], cboxes[ci][1])]
            txy = [(cboxes[ci][0], cboxes[ci][1]) for ci in tgt]
            mt, _ = greedy_claims(exy, txy)
            for tj in mt:
                cls = cubs[tgt[tj]]["label"]
                st = per_class.setdefault(cls, {"vis": 0, "tp": 0})
                st["tp"] += 1
            for ci in tgt:
                cls = cubs[ci]["label"]
                st = per_class.setdefault(cls, {"vis": 0, "tp": 0})
                st["vis"] += 1
                if cls == "Pedestrian":
                    key = (date, drive, cubs[ci]["uuid"])
                    ped_first_graded.setdefault(key, fi)
            # SQ-2 + SQ-4 bookkeeping on this frame's Pedestrian hits
            lo = max(0, fi - W + 1)
            for tj in mt:
                cub = cubs[tgt[tj]]
                if cub["label"] != "Pedestrian":
                    continue
                ped_matches += 1
                key = (date, drive, cub["uuid"])
                if key not in ped_first_match:
                    ped_first_match[key] = fi
                agg_only = True
                for s in range(lo, fi + 1):
                    pos = uuid_pos.get(cub["uuid"], {}).get(s)
                    if pos is None:
                        continue
                    if any(np.hypot(c[0] - pos[0], c[1] - pos[1])
                           <= MATCH_DIST for c in cl_frames[s]):
                        agg_only = False
                        break
                if agg_only:
                    ped_agg_only += 1
            allxy = [(cb[0], cb[1]) for cb in cboxes]
            _, me_prec = greedy_claims(exy, allxy)
            n_fp = len(emit) - len(me_prec)
            tot_emit += len(emit)
            tot_tp_prec += len(me_prec)
            per_frame.append({"date": date, "drive": drive,
                              "frame": fi, "emitted": len(emit),
                              "fp": n_fp})
            if any(cub["label"] == "Animals" for cub in cubs):
                for ci, cub in enumerate(cubs):
                    if cub["label"] != "Animals":
                        continue
                    cb = cboxes[ci]
                    graded = (cub.get("points_count", 0) > 0
                              and gap.in_range(cb[0], cb[1]))
                    hit = None
                    if graded:
                        hit = any(np.hypot(e[0] - cb[0], e[1] - cb[1])
                                  <= MATCH_DIST for e in emit)
                    animal_rows.append({
                        "date": date, "drive": drive, "frame": fi,
                        "points_count": int(cub.get("points_count", 0)),
                        "in_range": bool(gap.in_range(cb[0], cb[1])),
                        "graded": bool(graded), "hit_2m": hit})
    frames_total = sum(len(dd["ann"]) for dd in drive_data.values())
    latencies = [ped_first_match[k] - ped_first_graded[k]
                 for k in ped_first_match if k in ped_first_graded]
    return {
        "per_class": {cls: {"cuboids_visible_in_range": st["vis"],
                            "tp": st["tp"],
                            "recall_dist2m": (round(st["tp"] / st["vis"], 4)
                                              if st["vis"] else None)}
                      for cls, st in sorted(per_class.items())},
        "emissions": tot_emit,
        "precision_any_cuboid": (round(tot_tp_prec / tot_emit, 4)
                                 if tot_emit else None),
        "fp_total": tot_emit - tot_tp_prec,
        "fp_per_frame": round((tot_emit - tot_tp_prec) / frames_total, 3),
        "frames_graded": frames_total,
        "per_frame": per_frame,
        "animal_rows": animal_rows,
        "sq2": {"ped_matches": ped_matches,
                "ped_aggregate_only": ped_agg_only,
                "aggregate_share": (round(ped_agg_only / ped_matches, 4)
                                    if ped_matches else None)},
        "sq4": {"n_matched_ped_uuids": len(latencies),
                "median_frames_to_first_detection":
                    (float(np.median(latencies)) if latencies else None),
                "latencies": sorted(latencies)},
    }


def recall_sum(result):
    car = result["per_class"].get("Car", {}).get("recall_dist2m") or 0.0
    ped = (result["per_class"].get("Pedestrian", {})
           .get("recall_dist2m") or 0.0)
    return round(car + ped, 4), car, ped


def sq1_pass(result):
    s, _, _ = recall_sum(result)
    return (result["fp_per_frame"] <= SQ1_MAX_FP_PER_FRAME
            and (result["precision_any_cuboid"] or 0) >= SQ1_MIN_PRECISION
            and s >= SQ1_MIN_RECALL_SUM)


def dominates_stage3(seq_points):
    """K-SQ-2's test, operationalised on Stage 3's recorded grid:
    Sequence improves on a Stage 3 point if, at that point's recall
    or better, its FP/frame is lower — or at that point's FP/frame
    or better, its recall is higher. Returns True iff Sequence
    improves on at least one Stage 3 grid point."""
    for sp in STAGE3_GRID:
        for qp in seq_points:
            if (qp["recall_sum"] >= sp["recall_sum"]
                    and qp["fp_per_frame"] < sp["fp_per_frame"]):
                return True
            if (qp["fp_per_frame"] <= sp["fp_per_frame"]
                    and qp["recall_sum"] > sp["recall_sum"]):
                return True
    return False


def animal_summary(rows):
    graded = [r for r in rows if r["graded"]]
    dense = [r for r in graded
             if SQ3_DENSE_WINDOW[0] <= r["frame"] <= SQ3_DENSE_WINDOW[1]]
    return {"graded_frames": len(graded),
            "hits": sum(1 for r in graded if r["hit_2m"]),
            "dense_window_frames": len(dense),
            "dense_window_hits": sum(1 for r in dense if r["hit_2m"]),
            "rows": rows}


# --- stage: smoke (synthetic desk verification) -------------------------

def _t_matrix(yaw_deg=0.0, t=(0.0, 0.0, 0.0)):
    th = np.radians(yaw_deg)
    T = np.eye(4)
    T[0, 0], T[0, 1] = np.cos(th), -np.sin(th)
    T[1, 0], T[1, 1] = np.sin(th), np.cos(th)
    T[:3, 3] = t
    return T


def stage_smoke(manifest):
    import tempfile
    say("smoke: pins and guards")
    sha = hashlib.sha256(open(manifest, "rb").read()).hexdigest()
    assert sha == MANIFEST_SHA_PIN, "packaged manifest != freeze pin"
    check_gap_copy()
    say("smoke: manifest pin + carried Arm 1 copy pin OK")
    tmp = tempfile.mkdtemp(prefix="sequence-smoke-")
    bad = os.path.join(tmp, "bad.csv")
    with open(bad, "w") as fh:
        fh.write(open(manifest).read() + " ")
    try:
        check_inputs(bad, tmp)
        raise AssertionError("tampered manifest accepted")
    except StopError as e:
        assert e.code == "MANIFEST_SHA_MISMATCH", e.code
    say("smoke: MANIFEST_SHA_MISMATCH fires")

    say("smoke: cluster_pooled == Arm 1 blind_clusters at cell 0.4")
    rng = np.random.default_rng(3)
    pts = np.column_stack([rng.uniform(0, 60, 3000),
                           rng.uniform(-30, 30, 3000),
                           rng.uniform(0.2, 1.1, 3000)])
    bc, _ = gap.blind_clusters(pts, np.full(len(pts), 0.5),
                               np.ones(len(pts), dtype=bool))
    mine = cluster_pooled(pts[:, :2], gap.CLUSTER_CELL)
    norm = lambda cs: sorted((n, round(float(c[0]), 6), round(float(c[1]), 6))
                             for c, n in cs)
    assert norm([(c[0], c[1]) for c in bc]) == \
        norm([(c[0], c[1]) for c in mine]), "cluster mismatch"
    say(f"smoke: {len(mine)} clusters identical")

    say("smoke: ICP recovers a known rigid transform")
    gx, gy = np.meshgrid(np.arange(0.0, 50.0, 0.9),
                         np.arange(-18.0, 18.0, 0.9))
    ground = np.column_stack([gx.ravel() + rng.normal(0, 0.35, gx.size),
                              gy.ravel() + rng.normal(0, 0.35, gx.size),
                              np.zeros(gx.size)])
    poles = []
    for (px, py) in [(8, -6), (16, 9), (24, -12), (33, 4), (41, -3),
                     (46, 12)]:
        poles.append(np.column_stack(
            [px + rng.normal(0, 0.08, 30), py + rng.normal(0, 0.08, 30),
             rng.uniform(0, 2.0, 30)]))
    base = np.concatenate([ground] + poles)
    T_true = _t_matrix(2.0, (1.8, -0.7, 0.03))
    moved = apply_T(T_true, base)
    A = icp_align(moved, base)
    assert A is not None, "ICP collapsed"
    resid = apply_T(A, moved) - base
    med = float(np.median(np.hypot(resid[:, 0], resid[:, 1])))
    assert med < 0.05, f"ICP median residual {med}"
    say(f"smoke: ICP median residual {med:.4f} m")

    say("smoke: NovAtel parse (positions + azimuth convention)")
    ddir = os.path.join(tmp, "drive0")
    nov_dir = os.path.join(ddir, "labeled", "novatel", "data")
    os.makedirs(nov_dir)
    def nov_line(lat, lon, az):
        return (f"{lat} {lon} 340.0 -36.386 0.003 0.003 0.01 "
                f"1.0 -2.0 {az} 0.003 0.003 0.013 0 0")
    # Synthetic fixture coordinates (43.5, -80.53): parser test data
    # only, not a surveyed site. The latitude is load-bearing — the
    # asserts below check the cos(lat) conversion at this latitude.
    lines = [nov_line(43.5, -80.53, 90.0),
             nov_line(43.5, -80.5299, 90.0),
             nov_line(43.5001, -80.5299, 0.0)]
    for i, ln in enumerate(lines):
        open(os.path.join(nov_dir, f"{i:010d}.txt"), "w").write(ln)
    C, rep = novatel_poses(ddir, 3)
    assert C is not None and rep["count_match"]
    assert abs(C[1, 0, 3] - 8.07) < 0.1 and abs(C[1, 1, 3]) < 0.05, C[1]
    assert abs(C[2, 1, 3] - 11.12) < 0.1, C[2]
    assert abs(C[2, 0, 0]) < 1e-9 and abs(C[2, 1, 0] - 1.0) < 1e-9, C[2]
    say("smoke: NovAtel ENU + azimuth->yaw OK")

    say("smoke: zip fallback readers")
    zdir = os.path.join(tmp, "drive_zip")
    os.makedirs(zdir)
    zp = os.path.join(zdir, "labeled.zip")
    arr = np.arange(16, dtype=np.float32).reshape(-1, 4)
    with zipfile.ZipFile(zp, "w") as zf:
        zf.writestr("labeled/lidar_points/data/0000000000.bin",
                    arr.tobytes())
        zf.writestr("labeled/novatel/data/0000000000.txt", lines[0])
    kind, bins = frame_bins(zdir)
    assert kind == "zip" and len(bins) == 1
    back = load_points(zdir, kind, bins[0])
    assert np.array_equal(back, arr)
    assert novatel_texts(zdir) == [lines[0]]
    say("smoke: zip fallback OK")

    say("smoke: ego-compensated pooling concentrates; pose-free smears")
    res = []
    C5 = np.tile(np.eye(4), (5, 1, 1))
    for s in range(5):
        C5[s] = _t_matrix(0.0, (1.2 * s, 0.0, 0.0))
        blob = np.array([[25 - 1.2 * s + 0.05, 3.03, 0.5],
                         [25 - 1.2 * s - 0.04, 2.94, 0.5]])
        res.append(blob)
    comp = pooled_emissions(res, C5, 4, 5, "compensated")
    hit = [c for c in comp
           if np.hypot(c[0] - 20.2, c[1] - 3.0) <= 0.4]
    assert hit and hit[0][2] == 10, f"compensated pooling: {comp}"
    free = pooled_emissions(res, None, 4, 5, "pose_free")
    assert not any(np.hypot(c[0] - 20.2, c[1] - 3.0) <= MATCH_DIST
                   for c in free), f"pose-free should smear off: {free}"
    say("smoke: compensated support 10 at the true position; "
        "pose-free centroid smeared > 2 m off it")

    say("smoke: ST-4 drift — good poses pass, corrupted poses fail")
    cl_frames = [[(20.0 - 1.0 * s, 2.0, 5)] for s in range(6)]
    C_good = np.tile(np.eye(4), (6, 1, 1))
    for s in range(6):
        C_good[s] = _t_matrix(0.0, (1.0 * s, 0.0, 0.0))
    med, n = static_drift_median(cl_frames, C_good)
    assert n == 1 and med < 0.05, (med, n)
    C_bad = np.tile(np.eye(4), (6, 1, 1))
    for s in range(6):
        C_bad[s] = _t_matrix(2.0 * s) @ C_good[s]
    med_bad, _ = static_drift_median(cl_frames, C_bad)
    assert med_bad > ST4_DRIFT_BAR, med_bad
    say(f"smoke: drift good {med:.3f} m vs corrupted {med_bad:.2f} m")

    say("smoke: grading fixture — SQ-1 quantities, SQ-2, SQ-4")
    ann = []
    res_f, cl_f = [], []
    Cg = np.tile(np.eye(4), (12, 1, 1))
    for s in range(12):
        Cg[s] = _t_matrix(0.0, (1.0 * s, 0.0, 0.0))
        cubs = [
            {"label": "Pedestrian", "uuid": "ped-1",
             "position": {"x": 20.0 - s, "y": 2.0, "z": 0.8},
             "dimensions": {"x": 0.5, "y": 0.8, "z": 1.7},
             "yaw": 0.0, "points_count": 10},
            {"label": "Car", "uuid": "car-1",
             "position": {"x": 30.0 - s, "y": -4.0, "z": 0.8},
             "dimensions": {"x": 1.8, "y": 4.2, "z": 1.6},
             "yaw": 0.0, "points_count": 40},
        ]
        ann.append({"cuboids": cubs})
        pts = [np.array([[20.0 - s + 0.05, 2.03, 0.5],
                         [20.0 - s - 0.04, 1.94, 0.5]])]
        car = np.column_stack([30.0 - s + rng.normal(0, 0.1, 8),
                               -4.0 + rng.normal(0, 0.1, 8),
                               np.full(8, 0.6)])
        noise = np.column_stack([45.0 - s + rng.normal(0, 0.08, 4),
                                 15.0 + rng.normal(0, 0.08, 4),
                                 np.full(4, 0.6)])
        res_f.append(np.concatenate(pts + [car, noise]))
        cl_f.append([(30.0 - s, -4.0, 8), (45.0 - s, 15.0, 4)])
    dd = {("2099_01_01", "0001"): {"residual": res_f, "clusters": cl_f,
                                   "ann": ann}}
    poses = {("2099_01_01", "0001"): Cg}
    g = grade_config(dd, 5, "compensated", poses)
    ped = g["per_class"]["Pedestrian"]
    car = g["per_class"]["Car"]
    assert ped["tp"] == 11 and ped["cuboids_visible_in_range"] == 12, ped
    assert car["recall_dist2m"] == 1.0, car
    assert g["sq2"]["aggregate_share"] == 1.0, g["sq2"]
    assert g["sq4"]["median_frames_to_first_detection"] == 1.0, g["sq4"]
    assert g["fp_per_frame"] == 1.0, g["fp_per_frame"]
    assert abs(g["precision_any_cuboid"] - 23 / 35) < 0.001, \
        g["precision_any_cuboid"]
    say("smoke: Ped 11/12 (first pooled hit at frame 1), Car 12/12, "
        "aggregate share 1.0, latency 1, FP/frame 1.0, precision 0.657")

    say("smoke: K-SQ-2 dominance directions")
    assert dominates_stage3([{"recall_sum": 1.10, "fp_per_frame": 30.0}])
    assert dominates_stage3([{"recall_sum": 1.52, "fp_per_frame": 89.0}])
    assert not dominates_stage3([{"recall_sum": 1.00,
                                  "fp_per_frame": 95.0}])
    say("smoke: dominance fires / holds correctly")

    say("smoke: test-stage guards")
    out = os.path.join(tmp, "out")
    os.makedirs(out)
    try:
        test_guard(os.path.join(out, "sequence-selection.json"),
                   out, MANIFEST_SHA_PIN)
        raise AssertionError("guard accepted missing selection")
    except StopError as e:
        assert e.code == "SELECTION_NOT_FOUND", e.code
    sel = os.path.join(out, "sequence-selection.json")
    json.dump({"manifest_sha256": MANIFEST_SHA_PIN,
               "config": {"mode": "compensated", "W": 5}}, open(sel, "w"))
    try:
        test_guard(sel, out, MANIFEST_SHA_PIN)
        raise AssertionError("guard accepted missing authorization")
    except StopError as e:
        assert e.code == "TEST_NOT_AUTHORIZED", e.code
    open(os.path.join(out, "DIRECTOR_TEST_AUTHORIZED.txt"), "w").write(
        "authorized\n")
    got = test_guard(sel, out, MANIFEST_SHA_PIN)
    assert got["config"]["W"] == 5
    open(os.path.join(out, "TEST_TOUCHED.json"), "w").write("{}")
    json.dump({}, open(os.path.join(out, "bib-sequence-summary.json"),
                       "w"))
    try:
        test_guard(sel, out, MANIFEST_SHA_PIN)
        raise AssertionError("guard accepted touched test")
    except StopError as e:
        assert e.code == "TEST_ALREADY_TOUCHED", e.code
    say("smoke: SELECTION_NOT_FOUND / TEST_NOT_AUTHORIZED / "
        "TEST_ALREADY_TOUCHED all fire")
    say("SMOKE PASS")


# --- stage: census -------------------------------------------------------

def _drive_poses(source, ddir, n_frames):
    if source == "novatel":
        return novatel_poses(ddir, n_frames)
    return icp_poses(ddir, n_frames)


def _pooled_drift(ext, rows, data_root, poses_by_drive):
    drifts = []
    for r in rows:
        key = (r["date"], r["drive"])
        obs_tracks = chain_static_tracks(ext[key]["clusters"])
        C = poses_by_drive[key]
        for obs in obs_tracks:
            (f0, p0), (f1, p1) = obs[0], obs[-1]
            w0 = apply_T(C[f0], np.array([[p0[0], p0[1], 0.0]]))[0, :2]
            w1 = apply_T(C[f1], np.array([[p1[0], p1[1], 0.0]]))[0, :2]
            drifts.append(float(np.hypot(*(w1 - w0))))
    return drifts


def _cache_poses(out_dir, source, poses_by_drive):
    pdir = os.path.join(out_dir, "poses")
    os.makedirs(pdir, exist_ok=True)
    for (date, drive), C in poses_by_drive.items():
        np.savez(os.path.join(pdir, f"{source}_{date}_{drive}.npz"),
                 C=C)


def _load_cached_poses(out_dir, source, rows):
    poses = {}
    for r in rows:
        p = os.path.join(out_dir, "poses",
                         f"{source}_{r['date']}_{r['drive']}.npz")
        if not os.path.exists(p):
            return None
        poses[(r["date"], r["drive"])] = np.load(p)["C"]
    return poses


def stage_census(manifest, data_root, out_dir):
    sha = check_inputs(manifest, data_root)
    check_gap_copy()
    rows = load_rows(manifest, "val")
    say(f"census: val drives: {len(rows)}")
    ext = extract_partition(rows, data_root,
                            os.path.join(out_dir, "cache-val"))
    census = {"manifest_sha256": sha, "bar_m": ST4_DRIFT_BAR,
              "sources": {}}
    chosen = None
    for source in ("novatel", "icp"):
        poses, per_drive = {}, {}
        ok = True
        for r in rows:
            ddir = drive_dir(data_root, r["date"], r["drive"])
            n = len(ext[(r["date"], r["drive"])]["clusters"])
            C, rep = _drive_poses(source, ddir, n)
            per_drive[f"{r['date']}/{r['drive']}"] = rep
            if C is None or len(C) != n:
                ok = False
                continue
            poses[(r["date"], r["drive"])] = C
        entry = {"per_drive": per_drive, "complete": ok}
        if ok:
            drifts = _pooled_drift(ext, rows, data_root, poses)
            entry["n_static_tracks"] = len(drifts)
            entry["median_drift_m"] = (float(np.median(drifts))
                                       if drifts else None)
            entry["st4_pass"] = bool(
                drifts and np.median(drifts) <= ST4_DRIFT_BAR)
            if entry["st4_pass"] and chosen is None:
                chosen = source
                _cache_poses(out_dir, source, poses)
        else:
            entry["st4_pass"] = False
        census["sources"][source] = entry
        say(f"census: {source}: complete={ok} "
            f"median_drift={entry.get('median_drift_m')} "
            f"st4_pass={entry['st4_pass']}")
        if chosen is not None:
            break
    census["chosen_source"] = chosen
    census["verdict"] = ("POSE CENSUS PASS" if chosen
                         else "POSE CENSUS FAIL — pose-free variant "
                              "only; K-SQ-1 arms")
    path = os.path.join(out_dir, "census.json")
    json.dump(census, open(path, "w"), indent=1)
    say(f"census: {census['verdict']} (source={chosen}) -> {path}")
    return census


# --- stage: select -------------------------------------------------------

def _drive_data(ext, rows, data_root):
    dd = {}
    for r in rows:
        key = (r["date"], r["drive"])
        dd[key] = {"residual": ext[key]["residual"],
                   "clusters": ext[key]["clusters"],
                   "ann": load_ann(drive_dir(data_root, *key))}
    return dd


def stage_select(manifest, data_root, out_dir):
    sha = check_inputs(manifest, data_root)
    check_gap_copy()
    cpath = os.path.join(out_dir, "census.json")
    if not os.path.exists(cpath):
        raise StopError("CENSUS_NOT_FOUND",
                        "run --stage census first (design step 0)")
    census = json.load(open(cpath))
    rows = load_rows(manifest, "val")
    ext = extract_partition(rows, data_root,
                            os.path.join(out_dir, "cache-val"))
    dd = _drive_data(ext, rows, data_root)
    source = census["chosen_source"]
    table, results = [], {}
    if source is not None:
        poses = _load_cached_poses(out_dir, source, rows)
        if poses is None:
            raise StopError("POSES_CACHE_MISSING",
                            "census passed but its pose cache is gone; "
                            "re-run --stage census")
        for W in GRID_W_COMP:
            cfg = {"mode": "compensated", "W": W, "pose_source": source}
            g = grade_config(dd, W, "compensated", poses)
            s, car, ped = recall_sum(g)
            row = {**cfg, "car_recall": car, "ped_recall": ped,
                   "recall_sum": s,
                   "precision": g["precision_any_cuboid"],
                   "fp_per_frame": g["fp_per_frame"],
                   "emissions": g["emissions"],
                   "sq1_pass": sq1_pass(g)}
            table.append(row)
            results[(cfg["mode"], W)] = g
            say(f"grid compensated W={W} ({source}): sum={s} "
                f"prec={row['precision']} fp/f={row['fp_per_frame']} "
                f"sq1={'PASS' if row['sq1_pass'] else 'fail'}")
    else:
        for W in GRID_W_VAR:
            cfg = {"mode": "pose_free", "W": W, "pose_source": None}
            g = grade_config(dd, W, "pose_free")
            s, car, ped = recall_sum(g)
            row = {**cfg, "car_recall": car, "ped_recall": ped,
                   "recall_sum": s,
                   "precision": g["precision_any_cuboid"],
                   "fp_per_frame": g["fp_per_frame"],
                   "emissions": g["emissions"],
                   "sq1_pass": sq1_pass(g)}
            table.append(row)
            results[(cfg["mode"], W)] = g
            say(f"grid pose-free variant W={W}: sum={s} "
                f"prec={row['precision']} fp/f={row['fp_per_frame']} "
                f"sq1={'PASS' if row['sq1_pass'] else 'fail'}")
    order = lambda t: (-t["recall_sum"], t["fp_per_frame"], t["W"])
    passing = sorted([t for t in table if t["sq1_pass"]], key=order)
    headline_row = (passing[0] if passing
                    else sorted(table, key=order)[0])
    hg = results[(headline_row["mode"], headline_row["W"])]
    sq2_share = hg["sq2"]["aggregate_share"]
    sq4_med = hg["sq4"]["median_frames_to_first_detection"]
    kills = {
        "K-SQ-1": bool(source is None and not passing),
        "K-SQ-2": not dominates_stage3(table),
        "K-SQ-3": bool(passing and sq2_share is not None
                       and sq2_share < SQ2_MIN_AGGREGATE_SHARE),
    }
    if source is not None:
        w5 = [t for t in table if t["mode"] == "compensated"
              and t["W"] == 5]
        sq1_named = bool(w5 and w5[0]["sq1_pass"])
        sq1_on = "W=5 compensated (the pre-registered headline)"
    else:
        sq1_named = bool(passing)
        sq1_on = "pose-free short-window variant (named, design S2)"
    verdicts = {
        "manifest_sha256": sha,
        "census_source": source,
        "grid": table,
        "headline": {**headline_row,
                     "frozen": bool(passing),
                     "sq2": hg["sq2"], "sq4": hg["sq4"]},
        "SQ-1": {"pass": sq1_named,
                 "on": sq1_on,
                 "any_config_meets_bar": bool(passing),
                 "bar": {"fp_per_frame_max": SQ1_MAX_FP_PER_FRAME,
                         "precision_min": SQ1_MIN_PRECISION,
                         "recall_sum_min": SQ1_MIN_RECALL_SUM}},
        "SQ-2": {"aggregate_share": sq2_share,
                 "bar": SQ2_MIN_AGGREGATE_SHARE,
                 "pass": bool(sq2_share is not None
                              and sq2_share >= SQ2_MIN_AGGREGATE_SHARE),
                 "on": "headline configuration"},
        "SQ-4": {"median_frames_to_first_detection": sq4_med,
                 "bar": SQ4_MAX_MEDIAN_LATENCY,
                 "pass": bool(sq4_med is not None
                              and sq4_med <= SQ4_MAX_MEDIAN_LATENCY),
                 "on": "headline configuration"},
        "kills": kills,
    }
    json.dump({"manifest_sha256": sha, "grid": table},
              open(os.path.join(out_dir, "sequence-val-grid.json"), "w"),
              indent=1)
    json.dump(verdicts,
              open(os.path.join(out_dir, "sequence-verdicts.json"), "w"),
              indent=1)
    if passing:
        sel = {"manifest_sha256": sha,
               "config": {"mode": headline_row["mode"],
                          "W": headline_row["W"],
                          "pose_source": source},
               "val_row": headline_row,
               "selection_rule": ("max Car+Ped distance recall on val "
                                  "subject to SQ-1 (FP/frame <= 20, "
                                  "precision >= 0.10, recall sum "
                                  ">= 1.20); tie-break FP/frame, W"),
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        path = os.path.join(out_dir, "sequence-selection.json")
        json.dump(sel, open(path, "w"), indent=1)
        say(f"SELECTION FROZEN: {sel['config']} -> {path}")
    else:
        say("SELECTION EMPTY — no pooled configuration met SQ-1; "
            "no test touch is possible from this build")
    say(f"SQ-1 {'PASS' if sq1_named else 'FAIL'} (on {sq1_on}; "
        f"any config meets bar: {bool(passing)}) · "
        f"SQ-2 share={sq2_share} "
        f"({'PASS' if verdicts['SQ-2']['pass'] else 'FAIL'}) · "
        f"SQ-4 median={sq4_med} "
        f"({'PASS' if verdicts['SQ-4']['pass'] else 'FAIL'})")
    for k, fired in kills.items():
        say(f"{k}: {'FIRED' if fired else 'not fired'}")
    return verdicts


# --- stage: test (conditional, guarded — SQ-3) ---------------------------

def test_guard(selection_path, out_dir, manifest_sha):
    if not os.path.exists(selection_path):
        raise StopError("SELECTION_NOT_FOUND", selection_path)
    sel = json.load(open(selection_path))
    if sel.get("manifest_sha256") != manifest_sha:
        raise StopError("SELECTION_MANIFEST_MISMATCH",
                        "selection was frozen against another freeze")
    auth = os.path.join(out_dir, "DIRECTOR_TEST_AUTHORIZED.txt")
    if not os.path.exists(auth):
        raise StopError("TEST_NOT_AUTHORIZED",
                        "SQ-3's single test touch needs the director's "
                        "separate authorization file in the out dir")
    touched = os.path.join(out_dir, "TEST_TOUCHED.json")
    summary = os.path.join(out_dir, "bib-sequence-summary.json")
    ckpt = os.path.join(out_dir, "cache-test")
    if os.path.exists(touched) and os.path.exists(summary):
        raise StopError("TEST_ALREADY_TOUCHED",
                        "test already graded by this build")
    if os.path.exists(touched) and not os.path.isdir(ckpt):
        raise StopError("TEST_ALREADY_TOUCHED",
                        "touch marker without a run checkpoint: "
                        "ambiguous state, refusing")
    return sel


def stage_test(manifest, data_root, out_dir):
    sha = check_inputs(manifest, data_root)
    check_gap_copy()
    sel = test_guard(os.path.join(out_dir, "sequence-selection.json"),
                     out_dir, sha)
    cfg = sel["config"]
    touched = os.path.join(out_dir, "TEST_TOUCHED.json")
    if not os.path.exists(touched):
        json.dump({"manifest_sha256": sha, "config": cfg,
                   "touched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")},
                  open(touched, "w"), indent=1)
        say("TEST TOUCHED (marker written before any test frame read)")
    else:
        say("resuming the single test run from its checkpoint")
    rows = load_rows(manifest, "test")
    say(f"test drives: {len(rows)}")
    ext = extract_partition(rows, data_root,
                            os.path.join(out_dir, "cache-test"))
    dd = _drive_data(ext, rows, data_root)
    poses = None
    if cfg["mode"] == "compensated":
        poses = {}
        for r in rows:
            ddir = drive_dir(data_root, r["date"], r["drive"])
            n = len(ext[(r["date"], r["drive"])]["clusters"])
            C, rep = _drive_poses(cfg["pose_source"], ddir, n)
            if C is None or len(C) != n:
                raise StopError("TEST_POSES_UNAVAILABLE",
                                f"{cfg['pose_source']} poses failed on "
                                f"{r['date']}/{r['drive']}: {rep}")
            poses[(r["date"], r["drive"])] = C
    g = grade_config(dd, cfg["W"], cfg["mode"], poses)
    animal = animal_summary(g["animal_rows"])
    sq3_pass = bool(animal["hits"] >= SQ3_MIN_ANIMAL_HITS
                    and animal["dense_window_hits"] >= 1)
    out = {"build": "bib-sequence (frame stacking over the residual "
                    "stream)",
           "machine": platform.platform(),
           "python": sys.version.split()[0],
           "manifest_sha256": sha,
           "config": cfg,
           "selection": sel,
           "test_grade": {
               "per_class": g["per_class"],
               "precision_any_cuboid": g["precision_any_cuboid"],
               "fp_per_frame": g["fp_per_frame"],
               "emissions": g["emissions"]},
           "SQ-3": {"animal_counts": {k: animal[k] for k in
                                      ("graded_frames", "hits",
                                       "dense_window_frames",
                                       "dense_window_hits")},
                    "bar": {"hits_min": SQ3_MIN_ANIMAL_HITS,
                            "dense_window": list(SQ3_DENSE_WINDOW),
                            "dense_hits_min": 1},
                    "pass": sq3_pass,
                    "note": "counts within one encounter; never a rate"},
           "animal_rows": animal["rows"],
           "total_wall_s": round(time.perf_counter() - T0, 1)}
    with open(os.path.join(out_dir, "bib-sequence-summary.json"),
              "w") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(out_dir, "bib-sequence-per-frame.csv"),
              "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "drive", "frame",
                                          "emitted", "fp"])
        w.writeheader()
        w.writerows(g["per_frame"])
    say(f"SQ-3: animal stacked hits {animal['hits']} of "
        f"{animal['graded_frames']} graded frames; dense-window hits "
        f"{animal['dense_window_hits']} — "
        f"{'PASS' if sq3_pass else 'FAIL'} (counts, never a rate)")
    say("SUMMARY WRITTEN")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["smoke", "census", "select", "test"])
    ap.add_argument("--manifest", default=os.path.normpath(os.path.join(
        _HERE, "..", "edge-case-freeze-manifest-nov27.csv")))
    ap.add_argument("--data-root", default="",
                    help="CADC tree root (not needed for smoke)")
    ap.add_argument("--out-dir", default=os.path.normpath(os.path.join(
        _HERE, "..", "run-output")))
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    try:
        if args.stage == "smoke":
            stage_smoke(args.manifest)
        elif args.stage == "census":
            stage_census(args.manifest, args.data_root, args.out_dir)
        elif args.stage == "select":
            stage_select(args.manifest, args.data_root, args.out_dir)
        else:
            stage_test(args.manifest, args.data_root, args.out_dir)
    except StopError as e:
        say(f"STOP {e.code}: {e.detail}")
        sys.exit(2)


if __name__ == "__main__":
    main()
