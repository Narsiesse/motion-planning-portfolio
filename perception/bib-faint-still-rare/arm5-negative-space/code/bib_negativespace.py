#!/usr/bin/env python3
"""BIB Arm 5 -- NEGATIVE SPACE: the verification stage.

Governing spec: files/edge-case-research-plan-nov27.md, Arm 5 --
"NEGATIVE SPACE -- model the road, flag whatever isn't road" + its
candidate-features paragraph. Stated role, verbatim in spirit: a
CHEAP VERIFICATION STAGE on candidates the other arms propose. Each
signature is weak alone; jointly they stack. Strongest at mid-range
where the blob exists but the class is ambiguous; weakest at smudge
range.

The candidates: Stage 3's promoted residual tracks (bib-stage3.py's
persistence rule over Arm 1's ground-filter residual stream). Stage 3
closed as a graded negative: persistence keeps recall (val Car up to
0.7011 / Pedestrian 0.8136) but its FP mass is STATIC SCENE STRUCTURE
(best val FP/frame 40.4; precision ceiling 0.1099; no config met
FP/frame <= 20 AND precision >= 0.10). This stage is the
discriminator Stage 3's record points to: four signatures that
static clutter fails BY CONSTRUCTION -- snowbanks and standing
clutter have no gait (nothing oscillates) and no eyeshine (no paired
retroreflectors at animal eye height) -- stacked into one
verification score per candidate.

Signatures (weights pre-registered below, never tuned on grades):
  (a) EYESHINE 0.30 -- camera: paired small high-intensity blobs
      inside the candidate's projected box, at plausible eye
      height/spacing for the candidate's range, brighter than the
      local surround (tapetum lucidum retroreflection).
  (b) CAST SHADOW 0.20 -- camera: an elongated dark region on the
      ground plane beyond the candidate, on the side AWAY from the
      ego vehicle. GEOMETRY ASSUMPTION, stated plainly: at night the
      dominant light is the ego vehicle's own headlights, so a real
      object's cast shadow points away from the ego. (Daylight /
      streetlight geometry violates this; the signature is computed
      under the stated assumption on every frame and the census
      reports the day/night split so the grade can be read with it.)
  (c) PART/SILHOUETTE 0.25 -- LiDAR: what the cluster's own points
      can carry: vertical profile + footprint compactness + the
      LEG-BAND test (points absent in the lowest band except at
      separated leg columns, vs the solid profile of a bag/box/
      snowbank). CONCEDED LIMIT (pre-registered, verbatim in
      spirit): ear/tail protrusion proxies are near-impossible at
      CADC point counts (peak 14 points on the one animal); at
      smudge range the parts do not exist in the data. This stage
      grades the mid-range.
  (d) GAIT 0.25 -- temporal, over the candidate's Stage 3 track:
      periodic oscillation in cluster height-extent (leg-cycle
      proxy). A static bag/box/snowbank scores ZERO by construction
      (a constant series has no oscillation power); legs cycle,
      bags don't.

FENCES (hard, in code):
  - Selection/grading on the frozen VAL partition only (14 drives).
    Train is never read. The test stage refuses without a frozen
    val selection AND a separate DIRECTOR_TEST_AUTHORIZED.txt,
    writes TEST_TOUCHED.json before reading any test frame, and
    touches test exactly once.
  - The one CADC animal is in the TEST partition (2019_02_27/0079).
    Val has no animal. Animal counts are never rates anywhere in
    this programme; this build never grades the animal -- the test
    stage grades Car/Pedestrian + clutter only and emits no animal
    rows.
  - Manifest SHA-256 pinned to the Nov 27 freeze; the carried Arm 1
    module is byte-identical to the graded original (SHA-pinned).

Stages:
  --stage smoke    synthetic fixtures for every signature + guards
                   (no real data; safe anywhere).
  --stage census   Stage 0 census on val: candidate-stream census
                   under Stage 3's reference config, BEFORE-stream
                   reproduction readout vs Stage 3's recorded val
                   row, camera-coverage / gait-eligibility /
                   day-night census, verdict against the registered
                   floors (K-NS-4 arms on a fail).
  --stage select   grade BEFORE vs AFTER the verification stage on
                   val at the pre-registered threshold grid, print
                   the NS verdicts + kill verdicts, freeze
                   verify-selection.json iff the freeze rule is met.
  --stage test     the guarded single test touch (Car/Pedestrian +
                   clutter only; the animal is NOT touched).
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
import re
import sys
import time
import warnings
import zipfile

import numpy as np

T0 = time.perf_counter()

# --- pins and pre-registered constants ------------------------------
MANIFEST_SHA_PIN = ("ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f"
                    "46e36c9a1")
GAP_COPY_SHA_PIN = ("1b92c7a1ee919119b96f5df6b63ea19d2ea8545dda3ce298a"
                    "7704c1ef9a9c215")
MATCH_DIST = 2.0            # grading gate (project convention)

# Candidate stream: Stage 3's reference configuration -- its
# best-recall val row (bib-stage3-build-note.md S8, grade (a)):
# gate 5.0, k 2, min_pts 3 -> Car 0.7011 / Ped 0.8136 / FP/f 89.616 /
# precision 0.0766. BEFORE is graded in-run against these numbers.
REF_CONFIG = {"gate": 5.0, "k": 2, "min_pts": 3, "n": 5, "death": 3}
STAGE3_REF_ROW = {"car_recall": 0.7011, "ped_recall": 0.8136,
                  "fp_per_frame": 89.616, "precision": 0.0766}

# Signature weights -- PRE-REGISTERED, never tuned on grades.
W_EYESHINE = 0.30
W_SHADOW = 0.20
W_SHAPE = 0.25
W_GAIT = 0.25

# Verification threshold grid -- pre-registered; the freeze rule
# (below) picks from these three only.
TAU_GRID = (0.35, 0.50, 0.65)
TAU_HEADLINE = 0.50

# NS-P1 bar: FP/frame cut >= 30% at recall cost <= 0.05 per class.
NSP1_MIN_FP_CUT = 0.30
NSP1_MAX_RECALL_COST = 0.05
# NS-P2 bar: >= 50% of BEFORE FP emissions rejected at the headline
# tau; >= 90% of FP emissions on long static tracks score gait == 0
# AND eyeshine == 0 (the asymmetry, measured not assumed).
NSP2_MIN_FP_REJECT = 0.50
NSP2_MIN_ASYM_SHARE = 0.90
STATIC_TRACK_MIN_OBS = 8    # "long" track for the asymmetry census
STATIC_DRIFT_MAX = 0.5      # m, first<->last centroid (sensor frame
                            # is ego-moving; static means the track's
                            # WORLD claim is unknowable here -- so the
                            # operational proxy is: track matched NO
                            # cuboid in ANY frame (pure FP track) and
                            # lived >= STATIC_TRACK_MIN_OBS frames)
# NS-P3 bar: eyeshine fires on >= 5% of small true-positive
# candidates (matched Pedestrian emissions, footprint <= 1.0 m --
# the animal-adjacent proxy val can supply; val has no animal).
NSP3_MIN_EYESHINE_RATE = 0.05
# NS-P4 bar: median gait of gait-eligible TP emissions exceeds the
# median gait of gait-eligible pure-FP-track emissions by >= 0.15.
NSP4_MIN_GAIT_GAP = 0.15
# K-NS-3: recall cost > 0.10 on either class at a candidate tau
# kills that tau (FP bought by deleting real objects).
KNS3_MAX_RECALL_COST = 0.10
# Stage 0 census floors (K-NS-4 arms below them).
CENSUS_MIN_CAM_COVERAGE = 0.50    # share of emissions projectable
                                  # into >= 1 camera with an image
CENSUS_MIN_GAIT_SHARE = 0.30      # share of emissions on tracks
                                  # with >= GAIT_MIN_OBS observations
CENSUS_MIN_IMAGE_SHARE = 0.90     # share of sampled (frame, cam)
                                  # images actually present
GAIT_MIN_OBS = 6                  # gait needs >= 6 observations
GAIT_BAND_HZ = (1.0, 4.0)         # leg-cycle band at CADC's 10 Hz
FRAME_RATE_HZ = 10.0

# Eyeshine geometry (pre-registered): eye spacing for the target
# family (small quadruped .. pedestrian) and eye height above the
# candidate's ground contact.
EYE_SPACING_M = (0.08, 0.45)
EYE_HEIGHT_M = (0.20, 1.05)
EYE_BLOB_MIN_PX = 3
EYE_BLOB_MAX_PX = 60
EYE_MIN_ABS = 170.0         # blob peak grey level floor (0-255)
EYE_MIN_SURROUND_RATIO = 1.35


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
# Access pattern carried from Lane 1B (lidar-fencebreak-lane1b.ipynb,
# machinery cell): per-date calib.zip -> T_LIDAR_CAM00..07 + per-cam
# K; images at labeled/image_{cam:02d}/data/{frame:010d}.png inside
# labeled.zip (extracted tree when present).

def drive_dir(data_root, date, drive):
    return os.path.join(data_root, date, drive)


def _zip_members(ddir):
    zp = os.path.join(ddir, "labeled.zip")
    if not os.path.exists(zp):
        return None
    zf = zipfile.ZipFile(zp)
    return zf, zf.namelist()


def frame_bins(ddir):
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


def _floats(s):
    return [float(x) for x in
            re.findall(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", s)]


def load_calib(data_root, date):
    """Per-date calib.zip -> ({cam: (K, w, h)}, {cam: T_lidar_cam}).
    Lane 1B's loader, verbatim in pattern."""
    calib_zip = os.path.join(data_root, date, "calib.zip")
    if not os.path.isfile(calib_zip):
        raise StopError("CALIB_NOT_FOUND", calib_zip)
    Ks, Ts = {}, {}
    with zipfile.ZipFile(calib_zip) as z:
        names = set(z.namelist())
        extr = z.read("calib/extrinsics.yaml").decode("utf-8", "replace")
        for cam in range(8):
            yname = f"calib/{cam:02d}.yaml"
            if yname not in names:
                raise StopError("CALIB_NOT_FOUND",
                                f"{yname} in {calib_zip}")
            ytxt = z.read(yname).decode("utf-8", "replace")
            w = int(re.search(r"image_width:\s*(\d+)", ytxt).group(1))
            h = int(re.search(r"image_height:\s*(\d+)", ytxt).group(1))
            m = re.search(r"camera_matrix:.*?data:\s*\[([^\]]+)\]",
                          ytxt, re.S)
            K = np.array(_floats(m.group(1)),
                         dtype=np.float64).reshape(3, 3)
            Ks[cam] = (K, w, h)
            m = re.search(r"T_LIDAR_CAM%02d:\s*((?:\[[^\]]*\]\s*,?\s*){4})"
                          % cam, extr)
            if not m:
                raise StopError("CALIB_NOT_FOUND",
                                f"T_LIDAR_CAM{cam:02d} in extrinsics")
            Ts[cam] = np.array(_floats(m.group(1)),
                               dtype=np.float64).reshape(4, 4)
    return Ks, Ts


def image_present(ddir, cam, frame):
    ext = os.path.join(ddir, "labeled", f"image_{cam:02d}", "data",
                       f"{frame:010d}.png")
    if os.path.isfile(ext):
        return True
    got = _zip_members(ddir)
    if got is None:
        return False
    _, names = got
    return f"labeled/image_{cam:02d}/data/{frame:010d}.png" in set(names)


def read_image_gray(ddir, cam, frame):
    """One camera frame as a float64 grey array (H, W), or None.
    Lane 1B's read pattern (labeled.zip member; extracted tree
    first when present), decoded with PIL."""
    from PIL import Image
    ext = os.path.join(ddir, "labeled", f"image_{cam:02d}", "data",
                       f"{frame:010d}.png")
    if os.path.isfile(ext):
        raw = open(ext, "rb").read()
    else:
        zp = os.path.join(ddir, "labeled.zip")
        if not os.path.isfile(zp):
            return None
        with zipfile.ZipFile(zp) as z:
            try:
                raw = z.read(
                    f"labeled/image_{cam:02d}/data/{frame:010d}.png")
            except KeyError:
                return None
    img = Image.open(io.BytesIO(raw)).convert("L")
    return np.asarray(img, dtype=np.float64)


# --- projection (Lane 1B, verbatim) -----------------------------------

def project_point(point_lidar, K, T_lidar_cam):
    R, t = T_lidar_cam[:3, :3], T_lidar_cam[:3, 3]
    pc = (np.asarray(point_lidar, dtype=np.float64) - t) @ R
    if pc[2] <= 0.5:
        return None
    uv = K @ pc
    return (float(uv[0] / uv[2]), float(uv[1] / uv[2]))


def project_box(corners_lidar, K, T_lidar_cam, img_w, img_h):
    R, t = T_lidar_cam[:3, :3], T_lidar_cam[:3, 3]
    pc = (corners_lidar - t) @ R
    front = pc[:, 2] > 0.5
    if front.sum() < 4:
        return None
    uvw = pc[front] @ K.T
    uv = uvw[:, :2] / uvw[:, 2:3]
    x0, y0 = uv.min(axis=0)
    x1, y1 = uv.max(axis=0)
    x0, y0 = max(x0, 0.0), max(y0, 0.0)
    x1, y1 = min(x1, float(img_w)), min(y1, float(img_h))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None
    return [float(x0), float(y0), float(x1), float(y1)]


def cluster_corners(pts):
    """The 8 corners of a cluster's axis-aligned 3D extent (the
    candidate box this stage projects)."""
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    return np.array([[x, y, z] for x in (lo[0], hi[0])
                     for y in (lo[1], hi[1])
                     for z in (lo[2], hi[2])], dtype=np.float64)


def best_camera(pts, Ks, Ts):
    """The camera whose projected candidate box has the largest
    in-frame area; returns (cam, box, depth_m) or None."""
    corners = cluster_corners(pts)
    centroid = pts.mean(axis=0)
    best = None
    for cam in range(8):
        K, w, h = Ks[cam]
        box = project_box(corners, K, Ts[cam], w, h)
        if box is None:
            continue
        uv = project_point(centroid, K, Ts[cam])
        if uv is None:
            continue
        R, t = Ts[cam][:3, :3], Ts[cam][:3, 3]
        depth = float(((centroid - t) @ R)[2])
        area = (box[2] - box[0]) * (box[3] - box[1])
        if best is None or area > best[3]:
            best = (cam, box, depth, area)
    if best is None:
        return None
    return best[0], best[1], best[2]


# --- residual extraction with cluster members (Arm 1, unmodified) ----

def frame_candidates(points_xyz):
    """One frame's residual candidates WITH their member points:
    [{x, y, n, pts (n,3), hts (n,)}]. The clustering is Arm 1's
    blind_clusters verbatim (it returns member indices); only the
    bookkeeping is new."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        heights, ok_mask = gap.ground_heights(points_xyz)
        clusters, _ = gap.blind_clusters(points_xyz, heights, ok_mask)
    out = []
    for centroid_xy, n, members in clusters:
        pts = points_xyz[members].astype(np.float64)
        out.append({"x": float(centroid_xy[0]),
                    "y": float(centroid_xy[1]), "n": int(n),
                    "pts": pts, "hts": heights[members].astype(np.float64)})
    return out


def extract_partition(rows, data_root, cache_dir):
    """Per-drive checkpointed candidate extraction (Arm 2 CR-P3
    pattern): a killed run resumes from its own per-drive pickles."""
    os.makedirs(cache_dir, exist_ok=True)
    out = {}
    for r in rows:
        date, drive = r["date"], r["drive"]
        ck = os.path.join(cache_dir, f"cands_{date}_{drive}.pkl")
        if os.path.exists(ck):
            with open(ck, "rb") as fh:
                out[(date, drive)] = pickle.load(fh)
            say(f"[{date}/{drive}] candidates from checkpoint")
            continue
        ddir = drive_dir(data_root, date, drive)
        ann = load_ann(ddir)
        kind, bins = frame_bins(ddir)
        assert len(bins) == len(ann), f"{date}/{drive}: bins != frames"
        frames = []
        for bname in bins:
            pts = load_points(ddir, kind, bname)
            frames.append(frame_candidates(pts[:, :3].astype(np.float64)))
        with open(ck + ".tmp", "wb") as fh:
            pickle.dump(frames, fh)
        os.replace(ck + ".tmp", ck)
        out[(date, drive)] = frames
        say(f"[{date}/{drive}] extracted {len(frames)} frames")
    return out


# --- Stage 3 persistence, carried (association identical) -------------
# bib-stage3.py's Track / run_tracks, with observations carrying the
# cluster record (points + heights) the signatures need. Association
# order, gate, k-of-n promotion in a trailing n=5 window and death
# after 3 misses are Stage 3's, unchanged; desk-verified in the
# smoke stage to emit identically to Stage 3's run_tracks.

class Track:
    __slots__ = ("tid", "obs", "missed", "promoted", "first_frame",
                 "promotion_frame")

    def __init__(self, tid, frame, cand):
        self.tid = tid
        self.obs = [(frame, cand)]
        self.missed = 0
        self.promoted = False
        self.first_frame = frame
        self.promotion_frame = None

    def last(self):
        return self.obs[-1][1]

    def count_in_window(self, frame, n):
        return sum(1 for f, _ in self.obs if frame - f < n)


def run_tracks_full(frames_cands, gate_m, k, min_pts,
                    n_win=REF_CONFIG["n"], death=REF_CONFIG["death"]):
    """Stage 3's run_tracks + a complete track registry (every track
    ever created, dead ones included) for the gait signature. The
    registry is bookkeeping only and cannot change an emission.
    Returns (emissions, histories): emissions[fi] is a list of
    {x, y, n, tid, cand} from promoted tracks observed that frame;
    histories maps tid -> [(frame, cand), ...]."""
    tracks, registry = [], {}
    emissions = []
    next_tid = 0
    for fi, cands in enumerate(frames_cands):
        cand = sorted((c for c in cands if c["n"] >= min_pts),
                      key=lambda c: -c["n"])
        used = set()
        for c in cand:
            best, best_d = None, None
            for ti, tr in enumerate(tracks):
                if ti in used or tr.missed >= death:
                    continue
                lb = tr.last()
                d = float(np.hypot(c["x"] - lb["x"], c["y"] - lb["y"]))
                if d <= gate_m and (best_d is None or d < best_d):
                    best, best_d = ti, d
            if best is not None:
                tracks[best].obs.append((fi, c))
                tracks[best].missed = 0
                used.add(best)
            else:
                tr = Track(next_tid, fi, c)
                next_tid += 1
                tracks.append(tr)
                registry[tr.tid] = tr
                used.add(len(tracks) - 1)
        for ti, tr in enumerate(tracks):
            if ti not in used and tr.obs[-1][0] != fi:
                tr.missed += 1
        emitted = []
        for tr in tracks:
            if not tr.promoted and tr.count_in_window(fi, n_win) >= k:
                tr.promoted = True
                tr.promotion_frame = fi
            if tr.promoted and tr.obs[-1][0] == fi:
                lc = tr.last()
                emitted.append({"x": lc["x"], "y": lc["y"],
                                "n": lc["n"], "tid": tr.tid,
                                "cand": lc})
        emissions.append(emitted)
        tracks = [tr for tr in tracks if tr.missed < death]
    histories = {tid: tr.obs for tid, tr in registry.items()}
    return emissions, histories


# --- signature (a): EYESHINE -------------------------------------------

def _bright_blobs(region):
    """Connected bright components in a grey patch: threshold at the
    pre-registered absolute floor AND 1.35x the patch's surround
    (its 75th percentile). Returns [{cx, cy, peak, size}]."""
    if region.size == 0:
        return []
    surround = float(np.percentile(region, 75))
    thr = max(EYE_MIN_ABS, EYE_MIN_SURROUND_RATIO * surround)
    mask = region >= thr
    if not mask.any():
        return []
    seen = np.zeros(mask.shape, dtype=bool)
    blobs = []
    H, W = mask.shape
    for sy in range(H):
        for sx in range(W):
            if not mask[sy, sx] or seen[sy, sx]:
                continue
            stack = [(sy, sx)]
            seen[sy, sx] = True
            cells = []
            while stack:
                y, x = stack.pop()
                cells.append((y, x))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if (0 <= ny < H and 0 <= nx < W
                                and mask[ny, nx] and not seen[ny, nx]):
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if EYE_BLOB_MIN_PX <= len(cells) <= EYE_BLOB_MAX_PX:
                ys = [c[0] for c in cells]
                xs = [c[1] for c in cells]
                blobs.append({
                    "cx": float(np.mean(xs)), "cy": float(np.mean(ys)),
                    "peak": float(max(region[y, x] for y, x in cells)),
                    "size": len(cells)})
    return blobs


def eyeshine_score(gray, box, depth_m, fx):
    """Paired-retroreflector test inside a projected candidate box.
    The search band is the box's eye-height slice: the candidate's
    3D eye band (EYE_HEIGHT_M above ground contact) projects to
    roughly the box rows between 15% and 75% of its height (the box
    spans ground..top); the band is stated, not hidden. A pair
    passes when: two blobs, vertical alignment within 25% of the
    box height, horizontal separation inside the pixel range the
    pre-registered metric spacing spans at this depth, and each
    blob's peak >= 1.35x the box surround. Returns (score, detail):
    1.0 pair / 0.0 otherwise (a single blob earns NOTHING -- an
    unpaired bright pixel is a reflector, a sign, a plate)."""
    H, W = gray.shape
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0 = max(x0, 0), max(y0, 0)
    x1, y1 = min(x1, W), min(y1, H)
    if x1 - x0 < 6 or y1 - y0 < 6 or depth_m <= 0:
        return 0.0, {"reason": "box too small / no depth"}
    bh = y1 - y0
    by0 = y0 + int(0.15 * bh)
    by1 = y0 + int(0.75 * bh)
    region = gray[by0:by1, x0:x1]
    blobs = _bright_blobs(region)
    sep_lo = fx * EYE_SPACING_M[0] / depth_m
    sep_hi = fx * EYE_SPACING_M[1] / depth_m
    detail = {"blobs": len(blobs), "sep_px_range": [round(sep_lo, 1),
                                                   round(sep_hi, 1)]}
    for i in range(len(blobs)):
        for j in range(i + 1, len(blobs)):
            a, b = blobs[i], blobs[j]
            sep = abs(a["cx"] - b["cx"])
            if (abs(a["cy"] - b["cy"]) <= 0.25 * bh
                    and sep_lo <= sep <= sep_hi):
                detail["pair"] = [i, j]
                return 1.0, detail
    return 0.0, detail


# --- signature (b): CAST SHADOW -----------------------------------------

def _strip_mean(gray, corners_uv):
    """Mean grey inside a projected ground strip (sampled on a 2 px
    grid, point-in-polygon by ray casting). None if degenerate."""
    pts = np.asarray(corners_uv, dtype=np.float64)
    if len(pts) < 4 or np.any(~np.isfinite(pts)):
        return None
    H, W = gray.shape
    x0 = max(int(np.floor(pts[:, 0].min())), 0)
    x1 = min(int(np.ceil(pts[:, 0].max())), W - 1)
    y0 = max(int(np.floor(pts[:, 1].min())), 0)
    y1 = min(int(np.ceil(pts[:, 1].max())), H - 1)
    if x1 - x0 < 3 or y1 - y0 < 3:
        return None
    vals = []
    poly = [(float(p[0]), float(p[1])) for p in pts]
    for yy in range(y0, y1 + 1, 2):
        for xx in range(x0, x1 + 1, 2):
            inside = False
            for i in range(len(poly)):
                ax, ay = poly[i]
                bx, by = poly[(i + 1) % len(poly)]
                if (ay > yy) != (by > yy):
                    xin = (bx - ax) * (yy - ay) / (by - ay) + ax
                    if xx < xin:
                        inside = not inside
            if inside:
                vals.append(gray[yy, xx])
    if len(vals) < 8:
        return None
    return float(np.mean(vals))


def shadow_score(gray, cand_pts, K, T):
    """Dark-strip test on the ground plane BEYOND the candidate,
    away from the ego (the stated night geometry: the ego's own
    headlights are the dominant light, so the shadow falls away
    from the ego). The strip runs from the candidate's far edge to
    1.2 m beyond it, at the candidate's width; the flanks are the
    same strip shifted one width sideways each way. Fires (1.0)
    when the strip is <= 0.78x the flanks' mean; partial credit
    scales linearly to 0 at 0.95x. Returns (score, detail)."""
    c = cand_pts.mean(axis=0)
    r = float(np.hypot(c[0], c[1]))
    if r < 2.0:
        return 0.0, {"reason": "too close to ego for a cast strip"}
    d = np.array([c[0], c[1]]) / r                      # away from ego
    perp = np.array([-d[1], d[0]])
    lo, hi = cand_pts.min(axis=0), cand_pts.max(axis=0)
    width = max(float(np.hypot(hi[0] - lo[0], hi[1] - lo[1])), 0.4)
    half_w = 0.5 * width
    z_g = float(cand_pts[:, 2].min()) - 0.05            # ground contact
    near = c[:2] + d * (0.5 * width)
    far = c[:2] + d * (0.5 * width + 1.2)

    def strip(center_shift):
        cs = perp * center_shift
        corners = []
        for p in (near + perp * half_w + cs, far + perp * half_w + cs,
                  far - perp * half_w + cs, near - perp * half_w + cs):
            uv = project_point([p[0], p[1], z_g], K, T)
            if uv is None:
                return None
            corners.append(uv)
        return _strip_mean(gray, corners)

    main = strip(0.0)
    flanks = [m for m in (strip(width + 0.4), strip(-(width + 0.4)))
              if m is not None]
    if main is None or not flanks:
        return 0.0, {"reason": "strip not projectable"}
    flank = float(np.mean(flanks))
    if flank <= 1.0:
        return 0.0, {"reason": "flanks ~black; ratio undefined"}
    ratio = main / flank
    score = float(np.clip((0.95 - ratio) / (0.95 - 0.78), 0.0, 1.0))
    return score, {"strip_mean": round(main, 1),
                   "flank_mean": round(flank, 1),
                   "ratio": round(ratio, 3)}


# --- signature (c): PART / SILHOUETTE proxies (LiDAR points) -----------

LEG_BAND = (0.15, 0.45)     # m above ground: the leg band
BODY_BAND = (0.45, 1.2)     # m: where a body must also live


def legband_score(pts, hts):
    """Leg-band emptiness test. In the lowest band, a legged object
    touches ground at separated columns with empty cells between;
    a bag/box/snowbank fills the band solidly across its footprint.
    Score = (empty share of the band's footprint cells) gated on
    evidence: needs >= 4 band points in >= 2 separated column
    groups, else 0 (no legs visible = no credit, never negative
    evidence). Footprint cells are Arm 1's 0.4 m cluster cells."""
    band = (hts >= LEG_BAND[0]) & (hts < LEG_BAND[1])
    body = (hts >= BODY_BAND[0]) & (hts <= BODY_BAND[1])
    if band.sum() < 4 or body.sum() < 2:
        return 0.0, {"band_pts": int(band.sum()),
                     "body_pts": int(body.sum())}
    bp = pts[band]
    cells = set((int(p[0] / gap.CLUSTER_CELL),
                 int(p[1] / gap.CLUSTER_CELL)) for p in bp)
    xs = sorted(set(c[0] for c in cells))
    groups, run = 1, xs[0]
    for x in xs[1:]:
        if x - run > 1:
            groups += 1
        run = x
    if groups < 2:
        return 0.0, {"band_pts": int(band.sum()), "groups": groups}
    bxs = [c[0] for c in cells]
    bys = [c[1] for c in cells]
    band_span = (max(bxs) - min(bxs) + 1) * (max(bys) - min(bys) + 1)
    empty_share = 1.0 - len(cells) / max(band_span, 1)
    return float(np.clip(empty_share, 0.0, 1.0)), {
        "band_pts": int(band.sum()), "groups": groups,
        "empty_share": round(float(empty_share), 3),
        "band_span_cells": int(band_span)}


def shape_score(pts, hts):
    """The silhouette proxy the points can actually carry:
    0.5 * leg-band test + 0.5 * object-profile test. The profile
    test rewards a compact, bounded object (height extent in
    [0.25, 2.0] m; footprint max dimension <= 3.5 m; points in BOTH
    the low and the upper band -- a standing thing, not a ground
    smear) and scores a long low ramp (the snowbank profile:
    footprint > 3.5 m with height extent < 0.6 m) at 0. Ear/tail
    protrusions are NOT tested -- conceded in the pre-registration:
    at CADC point counts the parts do not exist in the data."""
    leg, leg_detail = legband_score(pts, hts)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    h_ext = float(hts.max() - hts.min()) if len(hts) else 0.0
    foot = float(max(hi[0] - lo[0], hi[1] - lo[1]))
    has_low = bool(((hts >= LEG_BAND[0]) & (hts < LEG_BAND[1])).any())
    has_up = bool(((hts >= BODY_BAND[0]) & (hts <= BODY_BAND[1])).any())
    if foot > 3.5 and h_ext < 0.6:
        profile = 0.0                       # the snowbank profile
    elif 0.25 <= h_ext <= 2.0 and foot <= 3.5 and has_low and has_up:
        profile = 1.0
    elif has_low and has_up:
        profile = 0.5
    else:
        profile = 0.0
    return 0.5 * leg + 0.5 * profile, {
        "leg": round(leg, 3), "profile": profile,
        "h_extent_m": round(h_ext, 3), "footprint_m": round(foot, 3),
        **leg_detail}


# --- signature (d): GAIT (temporal, over the track) ---------------------

def gait_score(history, upto_frame=None):
    """Leg-cycle proxy: the share of the cluster height-extent
    series' oscillation power inside the leg band GAIT_BAND_HZ at
    CADC's 10 Hz. The series is the track's observations up to
    upto_frame (inclusive). A constant series (static bag/box/
    snowbank) has zero detrended power -> score EXACTLY 0 by
    construction. Tracks shorter than GAIT_MIN_OBS score 0: no
    temporal evidence, no credit."""
    obs = [(f, c) for f, c in history
           if upto_frame is None or f <= upto_frame]
    if len(obs) < GAIT_MIN_OBS:
        return 0.0, {"n_obs": len(obs), "reason": "track too short"}
    series = np.array([float(c["hts"].max() - c["hts"].min())
                       if len(c["hts"]) else 0.0 for _, c in obs])
    x = series - series.mean()
    power_total = float(np.sum(x ** 2))
    if power_total <= 1e-12:
        return 0.0, {"n_obs": len(obs), "reason": "constant series"}
    spec = np.abs(np.fft.rfft(x)) ** 2
    freqs = np.fft.rfftfreq(len(x), d=1.0 / FRAME_RATE_HZ)
    in_band = (freqs >= GAIT_BAND_HZ[0]) & (freqs <= GAIT_BAND_HZ[1])
    share = float(spec[in_band].sum() / spec[1:].sum()) \
        if spec[1:].sum() > 0 else 0.0
    return float(np.clip(share, 0.0, 1.0)), {
        "n_obs": len(obs), "band_share": round(share, 3),
        "series_std_m": round(float(series.std()), 3)}


# --- the stack ----------------------------------------------------------

def verify_score(emission, frame, gray_by_cam, Ks, Ts, history):
    """One verification score per candidate emission. Camera
    signatures run on the best camera (largest projected box);
    when no camera sees the candidate (or no image is available),
    the camera weights renormalise over the LiDAR-side signatures
    and the record says so (coverage is graded in the census --
    renormalisation never silently pretends the camera voted).
    Returns (score, parts dict)."""
    cand = emission["cand"]
    pts, hts = cand["pts"], cand["hts"]
    shape, shape_detail = shape_score(pts, hts)
    gait, gait_detail = gait_score(history, upto_frame=frame) \
        if history else (0.0, {"n_obs": 0})
    parts = {"shape": round(shape, 4), "gait": round(gait, 4),
             "shape_detail": shape_detail, "gait_detail": gait_detail,
             "camera": None}
    bc = best_camera(pts, Ks, Ts) if Ks is not None else None
    if bc is None or gray_by_cam is None:
        denom = W_SHAPE + W_GAIT
        score = (W_SHAPE * shape + W_GAIT * gait) / denom
        parts["renormalised"] = True
        return float(score), parts
    cam, box, depth = bc
    gray = gray_by_cam.get(cam)
    if gray is None:
        denom = W_SHAPE + W_GAIT
        score = (W_SHAPE * shape + W_GAIT * gait) / denom
        parts["renormalised"] = True
        return float(score), parts
    K, w, h = Ks[cam]
    eye, eye_detail = eyeshine_score(gray, box, depth, float(K[0, 0]))
    shad, shad_detail = shadow_score(gray, pts, K, Ts[cam])
    parts.update({"camera": cam, "eyeshine": round(eye, 4),
                  "shadow": round(shad, 4), "eye_detail": eye_detail,
                  "shadow_detail": shad_detail, "renormalised": False})
    score = (W_EYESHINE * eye + W_SHADOW * shad
             + W_SHAPE * shape + W_GAIT * gait)
    return float(score), parts


# --- grading (Stage 3's protocol, unchanged) ---------------------------

def greedy_claims(emit_xy, target_xy):
    """Carried verbatim from bib-stage3.py: emissions in given order
    claim their nearest unclaimed target within MATCH_DIST."""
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


def grade_partition(partition_cands, rows, data_root, score_them):
    """Grade the reference-config candidate stream over a partition.
    BEFORE = Stage 3's promoted stream, graded exactly as Stage 3
    graded (LiDAR-visible in-range cuboids, 2.0 m claims, precision
    against any-cuboid matching -- with ONE stated fence: cuboids
    labelled Animals are never used as targets, in any partition;
    the animal is not this build's to touch). If score_them, every
    emission also gets its verification score + signature parts
    (camera images read lazily, best camera only). Returns totals
    + the per-emission record list."""
    per_class_vis = {}
    records = []
    frames_total = 0
    calib_cache = {}
    for r in rows:
        date, drive = r["date"], r["drive"]
        key = (date, drive)
        ddir = drive_dir(data_root, date, drive)
        ann = load_ann(ddir)
        frames_cands = partition_cands[key]
        assert len(ann) == len(frames_cands)
        emissions, histories = run_tracks_full(
            frames_cands, REF_CONFIG["gate"], REF_CONFIG["k"],
            REF_CONFIG["min_pts"])
        Ks = Ts = None
        if score_them:
            if date not in calib_cache:
                calib_cache[date] = load_calib(data_root, date)
            Ks, Ts = calib_cache[date]
        img_cache = {}
        for fi, frame in enumerate(ann):
            frames_total += 1
            emit = sorted(emissions[fi], key=lambda e: -e["n"])
            exy = [(e["x"], e["y"]) for e in emit]
            cubs = frame["cuboids"]
            cboxes = [gap.cuboid_box(c) for c in cubs]
            tgt = [ci for ci, c in enumerate(cubs)
                   if c.get("points_count", 0) > 0
                   and c["label"] != "Animals"
                   and gap.in_range(cboxes[ci][0], cboxes[ci][1])]
            txy = [(cboxes[ci][0], cboxes[ci][1]) for ci in tgt]
            matched_class = {}
            # deterministic emission<->target pairing in the same
            # emission order greedy_claims uses, kept explicit so
            # each emission record knows the class it claimed
            used_t = set()
            for ei, e in enumerate(emit):
                best, best_d = None, None
                for tj, (tx, ty) in enumerate(txy):
                    if tj in used_t:
                        continue
                    d = float(np.hypot(e["x"] - tx, e["y"] - ty))
                    if d <= MATCH_DIST and (best_d is None or d < best_d):
                        best, best_d = tj, d
                if best is not None:
                    used_t.add(best)
                    matched_class[ei] = cubs[tgt[best]]["label"]
            for ci in tgt:
                cls = cubs[ci]["label"]
                per_class_vis[cls] = per_class_vis.get(cls, 0) + 1
            allxy = [(cboxes[ci][0], cboxes[ci][1])
                     for ci, c in enumerate(cubs)
                     if c["label"] != "Animals"]
            _, me_prec = greedy_claims(exy, allxy)
            for ei, e in enumerate(emit):
                rec = {"date": date, "drive": drive, "frame": fi,
                       "tid": int(e["tid"]),
                       "matched_class": matched_class.get(ei),
                       "prec_tp": bool(ei in me_prec),
                       "track_n_obs": len(histories[e["tid"]])}
                if score_them:
                    bc = best_camera(e["cand"]["pts"], Ks, Ts)
                    gray_by_cam = None
                    if bc is not None:
                        cam = bc[0]
                        if cam not in img_cache or \
                                img_cache[cam][0] != fi:
                            img_cache[cam] = (
                                fi, read_image_gray(ddir, cam, fi))
                        gray_by_cam = {cam: img_cache[cam][1]}
                    score, parts = verify_score(
                        e, fi, gray_by_cam, Ks, Ts,
                        histories[e["tid"]])
                    rec["score"] = round(score, 4)
                    rec["parts"] = parts
                records.append(rec)
    before = totals_from_records(records, None, frames_total,
                                 per_class_vis)
    return {"before": before, "records": records,
            "per_class_vis": per_class_vis,
            "frames_total": frames_total}


def totals_from_records(records, tau, frames_total, per_class_vis):
    """Stage-3-shaped totals for the emission subset with
    score >= tau (tau=None: the full BEFORE stream)."""
    kept = [r for r in records if tau is None
            or r.get("score", 0.0) >= tau]
    per_class = {}
    for cls, vis in sorted(per_class_vis.items()):
        tp = sum(1 for r in kept if r["matched_class"] == cls)
        per_class[cls] = {
            "cuboids_visible_in_range": vis, "tp": tp,
            "recall_dist2m": round(tp / vis, 4) if vis else None}
    n_tp_prec = sum(1 for r in kept if r["prec_tp"])
    return {"per_class": per_class, "emissions": len(kept),
            "precision_any_cuboid": (round(n_tp_prec / len(kept), 4)
                                     if kept else None),
            "fp_total": len(kept) - n_tp_prec,
            "fp_per_frame": round((len(kept) - n_tp_prec)
                                  / max(frames_total, 1), 3)}


def recall_of(totals, cls):
    return totals["per_class"].get(cls, {}).get("recall_dist2m") or 0.0


# --- stage: census -------------------------------------------------------

def stage_census(manifest, data_root, out_dir):
    sha = check_inputs(manifest, data_root)
    check_gap_copy()
    rows = load_rows(manifest, "val")
    say(f"census: val drives: {len(rows)}")
    ext = extract_partition(rows, data_root,
                            os.path.join(out_dir, "cache-val"))
    graded = grade_partition(ext, rows, data_root, score_them=False)
    before = graded["before"]
    repro = {"stage3_ref_row": STAGE3_REF_ROW,
             "in_run_before": {
                 "car_recall": recall_of(before, "Car"),
                 "ped_recall": recall_of(before, "Pedestrian"),
                 "fp_per_frame": before["fp_per_frame"],
                 "precision": before["precision_any_cuboid"]},
             "within_tolerance": bool(
                 abs(recall_of(before, "Car")
                     - STAGE3_REF_ROW["car_recall"]) <= 0.03
                 and abs(recall_of(before, "Pedestrian")
                         - STAGE3_REF_ROW["ped_recall"]) <= 0.03
                 and abs(before["fp_per_frame"]
                         - STAGE3_REF_ROW["fp_per_frame"])
                 <= 0.10 * STAGE3_REF_ROW["fp_per_frame"])}
    say(f"census: BEFORE reproduction: {repro['in_run_before']} "
        f"(Stage 3 ref {STAGE3_REF_ROW}) "
        f"within tolerance: {repro['within_tolerance']}")
    # coverage census: projectability + image presence on every 5th
    # frame's emissions (stated sample); day/night on cam00 samples.
    calib_cache, name_cache = {}, {}
    n_samp = n_proj = n_img = 0
    gait_eligible = n_emit = 0
    track_lens, cluster_ns = [], []
    night = day = 0
    for r in rows:
        date, drive = r["date"], r["drive"]
        ddir = drive_dir(data_root, date, drive)
        if date not in calib_cache:
            calib_cache[date] = load_calib(data_root, date)
        Ks, Ts = calib_cache[date]
        zp = os.path.join(ddir, "labeled.zip")
        names = set(zipfile.ZipFile(zp).namelist()) \
            if os.path.exists(zp) else set()
        name_cache[(date, drive)] = names
        emissions, histories = run_tracks_full(
            ext[(date, drive)], REF_CONFIG["gate"], REF_CONFIG["k"],
            REF_CONFIG["min_pts"])
        track_lens += [len(h) for h in histories.values()]
        for fi, emit in enumerate(emissions):
            for e in emit:
                n_emit += 1
                cluster_ns.append(e["n"])
                if len(histories[e["tid"]]) >= GAIT_MIN_OBS:
                    gait_eligible += 1
                if fi % 5 != 0:
                    continue
                n_samp += 1
                bc = best_camera(e["cand"]["pts"], Ks, Ts)
                if bc is None:
                    continue
                n_proj += 1
                member = (f"labeled/image_{bc[0]:02d}/data/"
                          f"{fi:010d}.png")
                ext_p = os.path.join(
                    ddir, "labeled", f"image_{bc[0]:02d}", "data",
                    f"{fi:010d}.png")
                if member in names or os.path.isfile(ext_p):
                    n_img += 1
        ann_len = len(emissions)
        for fi in (0, ann_len // 2, ann_len - 1):
            g = read_image_gray(ddir, 0, fi)
            if g is None:
                continue
            if float(g.mean()) < 60.0:
                night += 1
            else:
                day += 1
    cam_cov = n_proj / max(n_samp, 1)
    img_share = n_img / max(n_proj, 1)
    gait_share = gait_eligible / max(n_emit, 1)
    census = {
        "manifest_sha256": sha,
        "reference_config": REF_CONFIG,
        "before_reproduction": repro,
        "emissions_total": n_emit,
        "frames_total": graded["frames_total"],
        "camera_coverage_sampled": {
            "sampled_emissions": n_samp, "projectable": n_proj,
            "share": round(cam_cov, 4),
            "floor": CENSUS_MIN_CAM_COVERAGE},
        "image_presence_sampled": {
            "of_projectable": n_proj, "present": n_img,
            "share": round(img_share, 4),
            "floor": CENSUS_MIN_IMAGE_SHARE},
        "gait_eligibility": {
            "emissions_on_tracks_ge_6_obs": gait_eligible,
            "share": round(gait_share, 4),
            "floor": CENSUS_MIN_GAIT_SHARE},
        "track_lengths": {
            "n_tracks": len(track_lens),
            "median": float(np.median(track_lens)) if track_lens
            else None,
            "p90": float(np.percentile(track_lens, 90))
            if track_lens else None},
        "cluster_points": {
            "median": float(np.median(cluster_ns)) if cluster_ns
            else None,
            "p90": float(np.percentile(cluster_ns, 90))
            if cluster_ns else None},
        "day_night_sample_cam00": {"night": night, "day": day,
                                   "night_threshold_mean_grey": 60.0},
        "floors_pass": bool(cam_cov >= CENSUS_MIN_CAM_COVERAGE
                            and img_share >= CENSUS_MIN_IMAGE_SHARE
                            and gait_share >= CENSUS_MIN_GAIT_SHARE)}
    census["verdict"] = ("CENSUS PASS" if census["floors_pass"]
                         else "CENSUS FAIL -- K-NS-4 FIRED: the "
                              "machinery cannot see the candidates "
                              "it is asked to verify; select refuses")
    path = os.path.join(out_dir, "census.json")
    json.dump(census, open(path, "w"), indent=1)
    say(f"census: camera coverage {cam_cov:.3f} (floor "
        f"{CENSUS_MIN_CAM_COVERAGE}) - image presence {img_share:.3f} "
        f"(floor {CENSUS_MIN_IMAGE_SHARE}) - gait share "
        f"{gait_share:.3f} (floor {CENSUS_MIN_GAIT_SHARE}) - "
        f"night/day sample {night}/{day}")
    say(f"census: {census['verdict']} -> {path}")
    return census


# --- stage: select -------------------------------------------------------

def _sig(rec, name):
    parts = rec.get("parts") or {}
    v = parts.get(name)
    return float(v) if v is not None else 0.0


def stage_select(manifest, data_root, out_dir):
    sha = check_inputs(manifest, data_root)
    check_gap_copy()
    cpath = os.path.join(out_dir, "census.json")
    if not os.path.exists(cpath):
        raise StopError("CENSUS_NOT_FOUND",
                        "run --stage census first (Stage 0)")
    census = json.load(open(cpath))
    if not census.get("floors_pass"):
        raise StopError("CENSUS_NOT_PASSED",
                        "K-NS-4 fired at the census; the select "
                        "stage refuses by design")
    rows = load_rows(manifest, "val")
    ext = extract_partition(rows, data_root,
                            os.path.join(out_dir, "cache-val"))
    graded = grade_partition(ext, rows, data_root, score_them=True)
    records, frames_total = graded["records"], graded["frames_total"]
    vis = graded["per_class_vis"]
    before = graded["before"]
    b_car, b_ped = recall_of(before, "Car"), recall_of(before, "Pedestrian")
    say(f"select: BEFORE Car {b_car} Ped {b_ped} "
        f"FP/f {before['fp_per_frame']} prec "
        f"{before['precision_any_cuboid']} over {frames_total} frames")
    table = []
    for tau in TAU_GRID:
        after = totals_from_records(records, tau, frames_total, vis)
        fp_cut = 1.0 - after["fp_per_frame"] / before["fp_per_frame"] \
            if before["fp_per_frame"] else 0.0
        row = {"tau": tau,
               "car_recall": recall_of(after, "Car"),
               "ped_recall": recall_of(after, "Pedestrian"),
               "car_cost": round(b_car - recall_of(after, "Car"), 4),
               "ped_cost": round(b_ped - recall_of(after, "Pedestrian"), 4),
               "precision": after["precision_any_cuboid"],
               "fp_per_frame": after["fp_per_frame"],
               "fp_cut": round(fp_cut, 4),
               "emissions": after["emissions"],
               "nsp1_pass": bool(fp_cut >= NSP1_MIN_FP_CUT
                                 and b_car - recall_of(after, "Car")
                                 <= NSP1_MAX_RECALL_COST
                                 and b_ped - recall_of(after, "Pedestrian")
                                 <= NSP1_MAX_RECALL_COST)}
        table.append(row)
        say(f"grid tau={tau}: Car {row['car_recall']} "
            f"(cost {row['car_cost']}) Ped {row['ped_recall']} "
            f"(cost {row['ped_cost']}) prec {row['precision']} "
            f"FP/f {row['fp_per_frame']} (cut {row['fp_cut']}) "
            f"NS-P1 {'PASS' if row['nsp1_pass'] else 'fail'}")
    head = next(t for t in table if t["tau"] == TAU_HEADLINE)
    kept_head = [r for r in records if r["score"] >= TAU_HEADLINE]
    # NS-P2: FP rejection + the static-clutter asymmetry, at headline.
    fp_before = [r for r in records if not r["prec_tp"]]
    fp_kept = [r for r in kept_head if not r["prec_tp"]]
    fp_reject = 1.0 - len(fp_kept) / max(len(fp_before), 1)
    track_fp = {}
    for r in records:
        track_fp.setdefault((r["date"], r["drive"], r["tid"]),
                            []).append(r)
    pure_long = {k for k, rs in track_fp.items()
                 if len(rs) >= STATIC_TRACK_MIN_OBS
                 and not any(x["prec_tp"] for x in rs)}
    asym_recs = [r for k in pure_long for r in track_fp[k]]
    asym_zero = [r for r in asym_recs
                 if _sig(r, "gait") == 0.0 and _sig(r, "eyeshine") == 0.0]
    asym_share = len(asym_zero) / max(len(asym_recs), 1) \
        if asym_recs else None
    # NS-P3: eyeshine on small true positives (animal-adjacent proxy).
    small_tp = [r for r in records
                if r["matched_class"] == "Pedestrian"
                and (r.get("parts") or {}).get("shape_detail", {})
                .get("footprint_m", 99.0) <= 1.0]
    eye_rate = (sum(1 for r in small_tp if _sig(r, "eyeshine") >= 1.0)
                / len(small_tp)) if small_tp else None
    # NS-P4: gait gap, gait-eligible records only.
    elig = [r for r in records
            if (r.get("parts") or {}).get("gait_detail", {})
            .get("n_obs", 0) >= GAIT_MIN_OBS]
    tp_gait = [r for r in elig if r["prec_tp"]]
    fp_gait = [r for r in elig
               if (r["date"], r["drive"], r["tid"]) in pure_long]
    med = lambda rs: float(np.median([_sig(r, "gait") for r in rs])) \
        if rs else None
    gait_gap = (med(tp_gait) - med(fp_gait)) \
        if tp_gait and fp_gait else None
    verdicts = {
        "manifest_sha256": sha,
        "reference_config": REF_CONFIG,
        "weights": {"eyeshine": W_EYESHINE, "shadow": W_SHADOW,
                    "shape": W_SHAPE, "gait": W_GAIT},
        "before": {"car_recall": b_car, "ped_recall": b_ped,
                   "fp_per_frame": before["fp_per_frame"],
                   "precision": before["precision_any_cuboid"],
                   "emissions": before["emissions"]},
        "grid": table,
        "NS-P1": {"pass": bool(head["nsp1_pass"]),
                  "on": f"headline tau={TAU_HEADLINE}",
                  "fp_cut": head["fp_cut"],
                  "car_cost": head["car_cost"],
                  "ped_cost": head["ped_cost"],
                  "bar": {"min_fp_cut": NSP1_MIN_FP_CUT,
                          "max_recall_cost": NSP1_MAX_RECALL_COST}},
        "NS-P2": {"fp_reject_rate": round(fp_reject, 4),
                  "asym_records": len(asym_recs),
                  "asym_zero_share": (round(asym_share, 4)
                                      if asym_share is not None
                                      else None),
                  "pass": bool(fp_reject >= NSP2_MIN_FP_REJECT
                               and asym_share is not None
                               and asym_share >= NSP2_MIN_ASYM_SHARE),
                  "bar": {"min_fp_reject": NSP2_MIN_FP_REJECT,
                          "min_asym_share": NSP2_MIN_ASYM_SHARE}},
        "NS-P3": {"small_tp_candidates": len(small_tp),
                  "eyeshine_fire_rate": (round(eye_rate, 4)
                                         if eye_rate is not None
                                         else None),
                  "pass": bool(eye_rate is not None
                               and eye_rate >= NSP3_MIN_EYESHINE_RATE),
                  "bar": NSP3_MIN_EYESHINE_RATE},
        "NS-P4": {"median_gait_tp": med(tp_gait),
                  "median_gait_pure_fp": med(fp_gait),
                  "gap": (round(gait_gap, 4) if gait_gap is not None
                          else None),
                  "pass": bool(gait_gap is not None
                               and gait_gap >= NSP4_MIN_GAIT_GAP),
                  "bar": NSP4_MIN_GAIT_GAP},
        "kills": {
            "K-NS-1": bool(eye_rate is not None
                           and eye_rate < NSP3_MIN_EYESHINE_RATE),
            "K-NS-2": not any(t["nsp1_pass"] for t in table),
            "K-NS-3": bool(head["car_cost"] > KNS3_MAX_RECALL_COST
                           or head["ped_cost"] > KNS3_MAX_RECALL_COST),
            "K-NS-4": False},
    }
    json.dump({"manifest_sha256": sha, "before": verdicts["before"],
               "grid": table},
              open(os.path.join(out_dir, "verify-val-grid.json"), "w"),
              indent=1)
    json.dump(verdicts,
              open(os.path.join(out_dir, "verify-verdicts.json"), "w"),
              indent=1)
    json.dump(records,
              open(os.path.join(out_dir, "verify-records.json"), "w"),
              indent=1, default=str)
    eligible = [t for t in table
                if t["car_cost"] <= NSP1_MAX_RECALL_COST
                and t["ped_cost"] <= NSP1_MAX_RECALL_COST]
    if eligible and not verdicts["kills"]["K-NS-2"]:
        chosen = sorted(eligible,
                        key=lambda t: (-t["fp_cut"], t["tau"]))[0]
        sel = {"manifest_sha256": sha,
               "config": {**REF_CONFIG, "tau": chosen["tau"],
                          "weights": verdicts["weights"]},
               "val_row": chosen,
               "selection_rule": ("among the pre-registered taus with "
                                  "recall cost <= 0.05 per class on "
                                  "val, max FP/frame cut; tie-break "
                                  "smaller tau"),
               "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
        path = os.path.join(out_dir, "verify-selection.json")
        json.dump(sel, open(path, "w"), indent=1)
        say(f"SELECTION FROZEN: tau={chosen['tau']} -> {path}")
    else:
        say("SELECTION EMPTY -- no pre-registered tau met the freeze "
            "rule; no test touch is possible from this build")
    for k in ("NS-P1", "NS-P2", "NS-P3", "NS-P4"):
        say(f"{k}: {'PASS' if verdicts[k]['pass'] else 'FAIL'} "
            f"({verdicts[k]})")
    for k, fired in verdicts["kills"].items():
        say(f"{k}: {'FIRED' if fired else 'not fired'}")
    return verdicts


# --- stage: test (guarded, single touch) ---------------------------------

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
                        "the single test touch needs the director's "
                        "separate authorization file in the out dir")
    touched = os.path.join(out_dir, "TEST_TOUCHED.json")
    summary = os.path.join(out_dir, "bib-negativespace-summary.json")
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
    sel = test_guard(os.path.join(out_dir, "verify-selection.json"),
                     out_dir, sha)
    tau = sel["config"]["tau"]
    touched = os.path.join(out_dir, "TEST_TOUCHED.json")
    if not os.path.exists(touched):
        json.dump({"manifest_sha256": sha, "config": sel["config"],
                   "touched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")},
                  open(touched, "w"), indent=1)
        say("TEST TOUCHED (marker written before any test frame read)")
    else:
        say("resuming the single test run from its checkpoint")
    rows = load_rows(manifest, "test")
    say(f"test drives: {len(rows)} -- grading Car/Pedestrian + "
        f"clutter only; Animals cuboids are never used as targets "
        f"and no animal rows are emitted")
    ext = extract_partition(rows, data_root,
                            os.path.join(out_dir, "cache-test"))
    graded = grade_partition(ext, rows, data_root, score_them=True)
    before = graded["before"]
    after = totals_from_records(graded["records"], tau,
                                graded["frames_total"],
                                graded["per_class_vis"])
    out = {"build": "bib-negativespace-verify (Arm 5 verification stage)",
           "machine": platform.platform(),
           "python": sys.version.split()[0],
           "manifest_sha256": sha,
           "config": sel["config"], "selection": sel,
           "before": before, "after": after,
           "animal_fence": "Animals cuboids excluded from every "
                           "target set; no animal rows emitted; "
                           "the 0079 encounter is not graded here",
           "total_wall_s": round(time.perf_counter() - T0, 1)}
    with open(os.path.join(out_dir, "bib-negativespace-summary.json"),
              "w") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(out_dir, "bib-negativespace-per-frame.csv"),
              "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "drive", "frame",
                                          "emitted_before",
                                          "emitted_after"])
        w.writeheader()
        from collections import Counter
        cb = Counter((r["date"], r["drive"], r["frame"])
                     for r in graded["records"])
        ca = Counter((r["date"], r["drive"], r["frame"])
                     for r in graded["records"]
                     if r["score"] >= tau)
        for (d, dr, fi) in sorted(set(cb) | set(ca)):
            w.writerow({"date": d, "drive": dr, "frame": fi,
                        "emitted_before": cb.get((d, dr, fi), 0),
                        "emitted_after": ca.get((d, dr, fi), 0)})
    say("SUMMARY WRITTEN")
    return out


# --- stage: smoke (synthetic desk verification) --------------------------

def _cand(x, y, pts, hts):
    pts = np.asarray(pts, dtype=np.float64)
    hts = np.asarray(hts, dtype=np.float64)
    return {"x": float(x), "y": float(y), "n": int(len(pts)),
            "pts": pts, "hts": hts}


def stage_smoke(manifest):
    import tempfile
    say("smoke: pins and guards")
    sha = hashlib.sha256(open(manifest, "rb").read()).hexdigest()
    assert sha == MANIFEST_SHA_PIN, "packaged manifest != freeze pin"
    check_gap_copy()
    tmp = tempfile.mkdtemp(prefix="negspace-smoke-")
    bad = os.path.join(tmp, "bad.csv")
    with open(bad, "w") as fh:
        fh.write(open(manifest).read() + " ")
    try:
        check_inputs(bad, tmp)
        raise AssertionError("tampered manifest accepted")
    except StopError as e:
        assert e.code == "MANIFEST_SHA_MISMATCH", e.code
    say("smoke: manifest pin + Arm 1 copy pin OK; "
        "MANIFEST_SHA_MISMATCH fires")

    say("smoke: tracks == Stage 3 run_tracks emissions")
    # Stage 3's own rule, re-implemented inline from bib-stage3.py's
    # published semantics (size-ordered greedy association, gate,
    # k-of-n in trailing 5, death 3) on (x, y, n) triples, vs this
    # build's run_tracks_full on the same stream.
    rng = np.random.default_rng(5)
    frames_triples, frames_cands = [], []
    spots = [(20.0, 2.0), (35.0, -8.0), (50.0, 10.0)]
    for fi in range(25):
        tr, ca = [], []
        for (sx, sy) in spots:
            if rng.random() < 0.85:
                n = int(rng.integers(3, 12))
                cx, cy = sx + rng.normal(0, 0.2), sy + rng.normal(0, 0.2)
                tr.append((cx, cy, n))
                pts = np.column_stack([
                    cx + rng.normal(0, 0.15, n),
                    cy + rng.normal(0, 0.15, n),
                    rng.uniform(0.3, 0.9, n)])
                ca.append(_cand(cx, cy, pts,
                                rng.uniform(0.2, 1.0, n)))
        if rng.random() < 0.5:
            tr.append((float(rng.uniform(5, 60)),
                       float(rng.uniform(-20, 20)), 3))
            n = 3
            cx, cy = tr[-1][0], tr[-1][1]
            pts = np.column_stack([cx + rng.normal(0, 0.1, n),
                                   cy + rng.normal(0, 0.1, n),
                                   rng.uniform(0.3, 0.9, n)])
            ca.append(_cand(cx, cy, pts, rng.uniform(0.2, 1.0, n)))
        frames_triples.append(tr)
        frames_cands.append(ca)

    def stage3_emissions(frames, gate_m, k, min_pts):
        # bib-stage3.py run_tracks, transcribed on (x, y, n) triples
        class T3:
            __slots__ = ("obs", "missed", "promoted")

            def __init__(self, f, c):
                self.obs = [(f, c)]
                self.missed = 0
                self.promoted = False

            def last(self):
                return self.obs[-1][1]

            def cnt(self, f, n):
                return sum(1 for ff, _ in self.obs if f - ff < n)
        tracks, out = [], []
        for fi, clusters in enumerate(frames):
            cand = sorted((c for c in clusters if c[2] >= min_pts),
                          key=lambda c: -c[2])
            used = set()
            for c in cand:
                best, best_d = None, None
                for ti, tr in enumerate(tracks):
                    if ti in used or tr.missed >= 3:
                        continue
                    lb = tr.last()
                    d = float(np.hypot(c[0] - lb[0], c[1] - lb[1]))
                    if d <= gate_m and (best_d is None or d < best_d):
                        best, best_d = ti, d
                if best is not None:
                    tracks[best].obs.append((fi, c))
                    tracks[best].missed = 0
                    used.add(best)
                else:
                    tracks.append(T3(fi, c))
                    used.add(len(tracks) - 1)
            for ti, tr in enumerate(tracks):
                if ti not in used and tr.obs[-1][0] != fi:
                    tr.missed += 1
            emitted = []
            for tr in tracks:
                if not tr.promoted and tr.cnt(fi, 5) >= k:
                    tr.promoted = True
                if tr.promoted and tr.obs[-1][0] == fi:
                    emitted.append(tr.last())
            out.append(sorted((e[0], e[1], e[2]) for e in emitted))
            tracks = [tr for tr in tracks if tr.missed < 3]
        return out

    for (g_, k_, mp_) in ((5.0, 2, 3), (3.0, 3, 6)):
        ref = stage3_emissions(frames_triples, g_, k_, mp_)
        mine, _ = run_tracks_full(frames_cands, g_, k_, mp_)
        mine_t = [sorted((round(e["x"], 9), round(e["y"], 9), e["n"])
                         for e in emit) for emit in mine]
        ref_t = [sorted((round(a, 9), round(b, 9), n)
                        for a, b, n in emit) for emit in ref]
        assert mine_t == ref_t, f"emission mismatch at {(g_, k_, mp_)}"
    say("smoke: emissions identical to Stage 3's rule at 2 configs")

    say("smoke: eyeshine -- planted pair detected; single / "
        "misaligned / wide pairs rejected")
    fx = 654.0
    depth = 15.0
    box = [40, 40, 160, 140]           # 120 x 100 px candidate box
    base = np.full((200, 220), 30.0)
    img = base.copy()
    img[78:83, 84:89] = 255.0          # blob A (in the eye band)
    img[78:83, 95:100] = 255.0         # blob B, 11 px right (~0.25 m)
    s, det = eyeshine_score(img, box, depth, fx)
    assert s == 1.0, f"planted pair scored {s} {det}"
    img1 = base.copy()
    img1[78:83, 84:89] = 255.0
    s1, _ = eyeshine_score(img1, box, depth, fx)
    assert s1 == 0.0, f"single blob scored {s1}"
    img2 = base.copy()
    img2[60:65, 84:89] = 255.0
    img2[100:105, 95:100] = 255.0      # vertical offset 40 px > 25
    s2, _ = eyeshine_score(img2, box, depth, fx)
    assert s2 == 0.0, f"misaligned pair scored {s2}"
    img3 = base.copy()
    img3[78:83, 60:65] = 255.0
    img3[78:83, 130:135] = 255.0       # 70 px apart >> spacing range
    s3, _ = eyeshine_score(img3, box, depth, fx)
    assert s3 == 0.0, f"over-wide pair scored {s3}"
    say("smoke: eyeshine pair=1.0, single=0, misaligned=0, wide=0")

    say("smoke: cast shadow -- dark far strip fires; uniform does not")
    K = np.array([[654.0, 0, 640.0], [0, 655.0, 512.0], [0, 0, 1.0]])
    T_id = np.eye(4)
    # Candidate 20 m ahead; z is LiDAR-frame, so the ground sits at
    # z ~ -1.8 (the sensor rides ~1.8 m up, as on CADC) -- with the
    # camera at ground level a ground strip would project to ~1 px
    # and the fixture would test nothing.
    pts = np.array([[20.0, 0.0, -1.8], [20.6, 0.3, -1.0],
                    [19.5, -0.3, -1.3], [20.2, 0.1, -1.6]])
    # Synthetic forward camera: T maps lidar so that cam z = lidar
    # x (swap axes) -- projection only.
    T_sw = np.array([[0.0, 0.0, 1.0, 0.0], [-1.0, 0.0, 0.0, 0.0],
                     [0.0, -1.0, 0.0, 0.0], [0.0, 0.0, 0.0, 1.0]])
    uv_c = project_point([20.0, 0.0, -1.4], K, T_sw)
    assert uv_c is not None
    img = np.full((1024, 1280), 120.0)
    s_flat, _ = shadow_score(img, pts, K, T_sw)
    assert s_flat == 0.0, f"uniform scene shadow {s_flat}"
    # darken the far strip: project its corners and fill the quad's
    # bounding rows/cols region coarsely via the strip sampler grid
    c = pts.mean(axis=0)
    d = np.array([c[0], c[1]]) / np.hypot(c[0], c[1])
    perp = np.array([-d[1], d[0]])
    near = c[:2] + d * 0.5
    far = c[:2] + d * 1.7
    corners = []
    for p in (near + perp * 0.5, far + perp * 0.5,
              far - perp * 0.5, near - perp * 0.5):
        corners.append(project_point([p[0], p[1], -1.85], K, T_sw))
    xs = [u for u, v in corners]
    ys = [v for u, v in corners]
    img[int(min(ys)):int(max(ys)) + 1,
        int(min(xs)):int(max(xs)) + 1] = 35.0
    s_dark, det_dark = shadow_score(img, pts, K, T_sw)
    assert s_dark >= 0.8, f"dark strip shadow {s_dark} {det_dark}"
    say(f"smoke: shadow uniform=0.0, dark strip={s_dark:.2f}")

    say("smoke: leg-band -- four legs score high; solid box low")
    leg_pts, leg_h = [], []
    for (lx, ly) in ((0.0, 0.0), (0.0, 0.6), (1.2, 0.0), (1.2, 0.6)):
        for _ in range(3):
            leg_pts.append([lx, ly, 0.3])
            leg_h.append(0.3)
    for _ in range(10):                # the body above
        leg_pts.append([0.4 + rng.normal(0, 0.15), 0.3, 0.8])
        leg_h.append(0.8)
    ls, ld = legband_score(np.array(leg_pts) + [20.13, 2.0, 0.0],
                           np.array(leg_h))
    assert ls >= 0.4, f"legged cluster leg-band {ls} {ld}"
    box_pts, box_h = [], []
    for gx in np.arange(0.0, 1.0, 0.2):
        for gy in np.arange(0.0, 0.8, 0.2):
            box_pts.append([gx, gy, 0.3])
            box_h.append(0.3)
            box_pts.append([gx, gy, 0.8])
            box_h.append(0.8)
    bs, bd = legband_score(np.array(box_pts) + [20.0, 2.0, 0.0],
                           np.array(box_h))
    assert bs <= 0.2, f"solid box leg-band {bs} {bd}"
    say(f"smoke: leg-band legged={ls:.2f} vs solid={bs:.2f}")

    say("smoke: gait -- oscillating extent positive; static ZERO")
    hist_osc, hist_stat = [], []
    for i in range(12):
        ext = 0.55 + 0.25 * np.sin(2 * np.pi * i / 4.0)   # 2.5 Hz
        pp = np.array([[20.0, 2.0, 0.2], [20.3, 2.2, 0.2 + ext]])
        hist_osc.append((i, _cand(20.0, 2.0, pp, [0.2, 0.2 + ext])))
        pp2 = np.array([[35.0, -8.0, 0.2], [35.4, -7.8, 0.7]])
        hist_stat.append((i, _cand(35.0, -8.0, pp2, [0.2, 0.7])))
    g_osc, _ = gait_score(hist_osc)
    g_stat, _ = gait_score(hist_stat)
    assert g_osc >= 0.5, f"oscillating gait {g_osc}"
    assert g_stat == 0.0, f"static gait {g_stat} (must be exactly 0)"
    g_short, _ = gait_score(hist_osc[:4])
    assert g_short == 0.0, "short track must score 0"
    say(f"smoke: gait oscillating={g_osc:.2f}, static=0.0 exactly, "
        f"short track=0.0")

    say("smoke: stack + BEFORE/AFTER fixture (end-to-end totals)")
    # One TP emission with a planted eyeshine pair + gait, one pure
    # FP emission (static, no camera signatures): at tau=0.50 the FP
    # dies and the TP survives.
    recs = [
        {"date": "d", "drive": "0", "frame": 0, "tid": 1,
         "matched_class": "Pedestrian", "prec_tp": True,
         "track_n_obs": 12, "score": 0.81,
         "parts": {"eyeshine": 1.0, "gait": 0.9, "shape": 0.8,
                   "shadow": 0.5,
                   "shape_detail": {"footprint_m": 0.8},
                   "gait_detail": {"n_obs": 12}}},
        {"date": "d", "drive": "0", "frame": 0, "tid": 2,
         "matched_class": None, "prec_tp": False,
         "track_n_obs": 12, "score": 0.13,
         "parts": {"eyeshine": 0.0, "gait": 0.0, "shape": 0.5,
                   "shadow": 0.0,
                   "shape_detail": {"footprint_m": 4.0},
                   "gait_detail": {"n_obs": 12}}},
    ]
    vis = {"Pedestrian": 2, "Car": 4}
    b = totals_from_records(recs, None, 1, vis)
    a = totals_from_records(recs, 0.50, 1, vis)
    assert b["fp_per_frame"] == 1.0 and a["fp_per_frame"] == 0.0, (b, a)
    assert a["per_class"]["Pedestrian"]["recall_dist2m"] == 0.5
    say("smoke: fixture FP/frame 1.0 -> 0.0 at tau 0.50, TP kept")

    say("smoke: test-stage guards")
    out = os.path.join(tmp, "out")
    os.makedirs(out)
    try:
        test_guard(os.path.join(out, "verify-selection.json"),
                   out, MANIFEST_SHA_PIN)
        raise AssertionError("guard accepted missing selection")
    except StopError as e:
        assert e.code == "SELECTION_NOT_FOUND", e.code
    sel = os.path.join(out, "verify-selection.json")
    json.dump({"manifest_sha256": MANIFEST_SHA_PIN,
               "config": {**REF_CONFIG, "tau": 0.5}}, open(sel, "w"))
    try:
        test_guard(sel, out, MANIFEST_SHA_PIN)
        raise AssertionError("guard accepted missing authorization")
    except StopError as e:
        assert e.code == "TEST_NOT_AUTHORIZED", e.code
    open(os.path.join(out, "DIRECTOR_TEST_AUTHORIZED.txt"), "w").write(
        "authorized\n")
    got = test_guard(sel, out, MANIFEST_SHA_PIN)
    assert got["config"]["tau"] == 0.5
    open(os.path.join(out, "TEST_TOUCHED.json"), "w").write("{}")
    json.dump({}, open(os.path.join(
        out, "bib-negativespace-summary.json"), "w"))
    try:
        test_guard(sel, out, MANIFEST_SHA_PIN)
        raise AssertionError("guard accepted touched test")
    except StopError as e:
        assert e.code == "TEST_ALREADY_TOUCHED", e.code
    say("smoke: SELECTION_NOT_FOUND / TEST_NOT_AUTHORIZED / "
        "TEST_ALREADY_TOUCHED all fire")
    say("SMOKE PASS")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["smoke", "census", "select", "test"])
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--data-root", default=r"C:\content\cadc")
    ap.add_argument("--out-dir", required=True)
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
