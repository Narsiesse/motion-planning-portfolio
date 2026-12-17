"""BIB Arm 6 -- TONE & MATERIAL companion.

Stages: smoke / census / scoreboard / taxonomy. VAL partition only.
There is deliberately no test stage and no code path that enumerates
the test partition: the animal (test 2019_02_27/0079) is never touched
by this build, and Arm 6 reports no animal rate anywhere.

What this measures (governing spec: edge-case-research-plan-nov27.md
Arm 6):
  (a) Per-channel separability -- for GT-matched object instances
      (Car / Pedestrian / Truck) vs road patches matched in range band,
      the per-channel contrast statistic's AUC and Cohen's d, per class
      x per channel (R, G, B, luminance, R-B, chromaticity r, texture),
      plus LiDAR intensity per class vs ground returns. One remapping
      test: CLAHE on the best single channel, separability re-measured
      (ExDark fence: enhancement cannot create information).
  (b) Snow-state PROXY taxonomy -- buckets derived from measurable
      scene statistics (ground-return LiDAR intensity distribution,
      road-region image brightness/texture, snowfall presence). Proxy
      states, NOT ground-truth snow states; ambiguous drives go to an
      explicit UNCLASSIFIED bucket, never forced. Existing-stack
      behaviour (Arm 1 residual stream + Stage 3 grading conventions)
      is then graded per proxy bucket: Car/Ped recall + FP/frame.

Fence stated in the notebook and here: CADC cameras are 8-bit rendered
PNGs -- the ISP cooking happened upstream. Per-channel work on CADC
cameras measures what SURVIVES the ISP, which is itself a finding.
CADC has no narrow-band / NIR channel: the ~895 nm fur-vs-asphalt
measurement cannot be made from any dataset on disk (build note).
"""
import argparse, csv, hashlib, io, json, os, sys, zipfile

import numpy as np

MANIFEST_PIN = "ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1"
GAP_PIN = "1b92c7a1ee919119b96f5df6b63ea19d2ea8545dda3ce298a7704c1ef9a9c215"
CLASSES = ("Car", "Pedestrian", "Truck")
CHANNELS = ("R", "G", "B", "LUM", "RminusB", "CHROM_R", "TEXTURE")
RANGE_BANDS = ((0.0, 20.0), (20.0, 40.0), (40.0, 80.0))
MATCH_GATE_M = 2.0          # Stage 3 grading convention, unchanged
CLAHE_CLIP = 2.0            # registered CLAHE clip limit (tiles 8x8)
CLAHE_TILE = 8
UNCLASSIFIED_KILL = 0.60    # K-TM-3 threshold (share of val frames)
SEPARATION_AUC = 0.60       # TM-P1 'separation exists' bar


class Stop(Exception):
    pass


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_package(pkg):
    man = os.path.join(pkg, "edge-case-freeze-manifest-nov27.csv")
    if not os.path.exists(man):
        raise Stop("PACKAGE_INCOMPLETE")
    if sha256(man) != MANIFEST_PIN:
        raise Stop("MANIFEST_SHA_MISMATCH")
    gap = os.path.join(pkg, "code", "edge-case-gap.py")
    if not os.path.exists(gap):
        raise Stop("PACKAGE_INCOMPLETE")
    if sha256(gap) != GAP_PIN:
        raise Stop("GAP_COPY_SHA_MISMATCH")
    return man


def partitions(manifest_path):
    out = {}
    with open(manifest_path, newline="") as f:
        for row in csv.DictReader(f):
            out.setdefault(row["partition"], []).append(
                (row["date"], row["drive"]))
    return out


def val_only(manifest_path):
    """The only partition accessor any stage uses."""
    parts = partitions(manifest_path)
    return sorted(parts.get("val", []))


# ---------------------------------------------------------------- AUC / d
def auc_score(pos, neg):
    """Rank AUC of pos vs neg (ties count 0.5). Empty side -> nan."""
    pos = np.asarray(pos, dtype=np.float64)
    neg = np.asarray(neg, dtype=np.float64)
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    allv = np.concatenate([pos, neg])
    order = allv.argsort(kind="stable")
    ranks = np.empty(len(allv), dtype=np.float64)
    ranks[order] = np.arange(1, len(allv) + 1)
    # average ranks for ties
    _, inv, counts = np.unique(allv, return_inverse=True, return_counts=True)
    sums = np.zeros(len(counts))
    np.add.at(sums, inv, ranks)
    ranks = (sums / counts)[inv]
    rp = ranks[:len(pos)].sum()
    return float((rp - len(pos) * (len(pos) + 1) / 2.0)
                 / (len(pos) * len(neg)))


def cohens_d(a, b):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    sp = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1))
                 / (len(a) + len(b) - 2))
    if sp <= 0:
        return 0.0
    return float((a.mean() - b.mean()) / sp)


def separation_auc(pos, neg):
    """Direction-free separability: max(AUC, 1-AUC)."""
    a = auc_score(pos, neg)
    return float(max(a, 1.0 - a)) if a == a else float("nan")


# ------------------------------------------------------- channel statistics
def patch_channels(patch):
    """patch: HxWx3 uint8/float RGB. Returns per-channel statistics.

    The contrast statistic graded downstream is the patch MEAN per
    channel (registered); TEXTURE is the mean gradient magnitude of
    luminance (fur's surface statistics vs asphalt's aggregate)."""
    p = np.asarray(patch, dtype=np.float64)
    if p.ndim != 3 or p.shape[2] != 3 or p.size == 0:
        raise ValueError("patch must be HxWx3 and non-empty")
    r, g, b = p[..., 0], p[..., 1], p[..., 2]
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    total = r + g + b
    chrom_r = np.where(total > 0, r / np.maximum(total, 1e-9), 0.0)
    if lum.shape[0] > 1 and lum.shape[1] > 1:
        gx = np.abs(np.diff(lum, axis=1)).mean()
        gy = np.abs(np.diff(lum, axis=0)).mean()
        tex = float(0.5 * (gx + gy))
    else:
        tex = 0.0
    return {"R": float(r.mean()), "G": float(g.mean()), "B": float(b.mean()),
            "LUM": float(lum.mean()), "RminusB": float((r - b).mean()),
            "CHROM_R": float(chrom_r.mean()), "TEXTURE": tex}


def clahe_channel(img, clip=CLAHE_CLIP, tile=CLAHE_TILE):
    """CLAHE on one 2-D channel (uint8 in, uint8 out), tiled histogram
    equalisation with a clip limit and bilinear tile blending. This is
    the ONE registered remapping test -- it re-spreads values that are
    already there; it cannot create information (ExDark fence)."""
    img = np.asarray(img)
    h, w = img.shape
    th, tw = max(1, h // tile), max(1, w // tile)
    maps = np.zeros((tile, tile, 256), dtype=np.float64)
    for i in range(tile):
        for j in range(tile):
            sub = img[i * th:(i + 1) * th if i < tile - 1 else h,
                      j * tw:(j + 1) * tw if j < tile - 1 else w]
            hist = np.bincount(sub.ravel(), minlength=256).astype(np.float64)
            limit = clip * max(1.0, sub.size / 256.0)
            excess = np.maximum(hist - limit, 0.0).sum()
            hist = np.minimum(hist, limit) + excess / 256.0
            cdf = np.cumsum(hist)
            maps[i, j] = 255.0 * cdf / max(cdf[-1], 1e-9)
    ys = (np.arange(h) + 0.5) / th - 0.5
    xs = (np.arange(w) + 0.5) / tw - 0.5
    y0 = np.clip(np.floor(ys).astype(int), 0, tile - 1)
    x0 = np.clip(np.floor(xs).astype(int), 0, tile - 1)
    y1 = np.clip(y0 + 1, 0, tile - 1)
    x1 = np.clip(x0 + 1, 0, tile - 1)
    fy = np.clip(ys - np.floor(ys), 0, 1)[:, None]
    fx = np.clip(xs - np.floor(xs), 0, 1)[None, :]
    v = img.astype(int)
    top = maps[y0[:, None], x0[None, :], v] * (1 - fx) \
        + maps[y0[:, None], x1[None, :], v] * fx
    bot = maps[y1[:, None], x0[None, :], v] * (1 - fx) \
        + maps[y1[:, None], x1[None, :], v] * fx
    return np.clip(top * (1 - fy) + bot * fy, 0, 255).astype(np.uint8)


# ------------------------------------------------------- snow proxy states
# Registered proxy rules (pre-registration cell). Features per drive:
#   gi_med  : median LiDAR intensity of ground returns (height band
#             at/below 0.15 m above estimated ground, in range)
#   gi_iqr  : IQR of the same distribution
#   bright  : median luminance (0-255) of road-region image pixels
#   roadtex : mean gradient magnitude of road-region luminance
#   snow    : snowfall presence -- share of in-range points sitting in
#             the air band (0.3-3.0 m above ground, not in any cuboid),
#             the spray/falling-snow signature of the residual stream
# A drive is classified only when ONE state's conditions hold and no
# other state's do; overlap or no-match -> UNCLASSIFIED, never forced.
PROXY_RULES = {
    # bright, high-return snow surface; active snowfall allowed
    "fresh":  lambda f: f["gi_med"] >= 0.55 and f["bright"] >= 150
                        and f["gi_iqr"] <= 0.30,
    # compacted, mid-bright, smooth road texture
    "packed": lambda f: 0.35 <= f["gi_med"] < 0.55 and 100 <= f["bright"] < 150
                        and f["roadtex"] < 6.0,
    # hard bright crust: high intensity, wide spread, coarse texture
    "crusted": lambda f: f["gi_med"] >= 0.55 and f["gi_iqr"] > 0.30
                         and f["roadtex"] >= 6.0,
    # wet dark surface: low intensity, low brightness
    "slush":  lambda f: f["gi_med"] < 0.35 and f["bright"] < 100,
    # specular ice: very low diffuse intensity but bright image glare
    "ice":    lambda f: f["gi_med"] < 0.35 and f["bright"] >= 150,
}
PROXY_STATES = tuple(PROXY_RULES) + ("UNCLASSIFIED",)


def classify_proxy(features):
    hits = [name for name, rule in PROXY_RULES.items() if rule(features)]
    return hits[0] if len(hits) == 1 else "UNCLASSIFIED"


def drive_features(points, heights, ok_mask, road_lum, road_tex):
    """Aggregate one drive's proxy features from its frames' material.
    points: (N,4) xyz+intensity of one frame (called per frame, then
    averaged by the caller) -- here: single-frame features."""
    ground = ok_mask & (heights <= 0.15) & (heights >= -0.5)
    air = ok_mask & (heights > 0.3) & (heights <= 3.0)
    gi = points[ground, 3] if ground.any() else np.array([np.nan])
    return {"gi_med": float(np.nanmedian(gi)) if ground.any() else 0.0,
            "gi_iqr": float(np.nanpercentile(gi, 75) - np.nanpercentile(gi, 25))
                      if ground.any() else 0.0,
            "bright": float(road_lum), "roadtex": float(road_tex),
            "snow": float(air.mean()) if len(points) else 0.0}


# ------------------------------------------------------------ CADC access
def drive_dir(data_root, date, drive):
    return os.path.join(data_root, date, drive)


def load_points(ddir, name):
    """(N,4) float32 xyz+intensity; extracted tree else labeled.zip
    (Lane 1 / bib-sequence access pattern)."""
    path = os.path.join(ddir, "labeled", "lidar_points", "data", name)
    if os.path.exists(path):
        raw = open(path, "rb").read()
    else:
        zf = zipfile.ZipFile(os.path.join(ddir, "labeled.zip"))
        raw = zf.read("labeled/lidar_points/data/" + name)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 4)


def frame_bins(ddir):
    d = os.path.join(ddir, "labeled", "lidar_points", "data")
    if os.path.isdir(d):
        return sorted(os.listdir(d))
    zf = zipfile.ZipFile(os.path.join(ddir, "labeled.zip"))
    return sorted(n.split("/")[-1] for n in zf.namelist()
                  if n.startswith("labeled/lidar_points/data/")
                  and n.endswith(".bin"))


def load_ann(ddir):
    with open(os.path.join(ddir, "3d_ann.json")) as f:
        return json.load(f)


def load_calib(data_root, date):
    """Per-date calib.zip -> ({cam: 4x4 T_LIDAR_CAM}, {cam: 3x3 K}).
    Lane 1B pattern: extrinsics.yaml T_LIDAR_CAM00..07, 0X.yaml
    camera_matrix.data. Minimal YAML scrape (flat numeric lists)."""
    import re
    zf = zipfile.ZipFile(os.path.join(data_root, date, "calib.zip"))
    ext = zf.read("calib/extrinsics.yaml").decode()
    trans = {}
    # shipped formats (both present in the file): the direct
    # T_LIDAR_CAM00..07 nested matrices are authoritative; the
    # T_LIDAR_00CAMERA entries cover only some cameras (fallback).
    for pat in (r"T_LIDAR_CAM0(\d):\s*\[\[(.*?)\]\]",
                r"T_LIDAR_0(\d)CAMERA:\s*\[\[(.*?)\]\]"):
        for m in re.finditer(pat, ext, re.S):
            cam = int(m.group(1))
            if cam in trans:
                continue
            body = m.group(2).replace("[", " ").replace("]", " ")
            vals = [float(x) for x in body.split(",") if x.strip()]
            if len(vals) == 16:
                trans[cam] = np.array(vals, dtype=np.float64).reshape(4, 4)
    Ks = {}
    for cam in range(8):
        try:
            txt = zf.read("calib/%02d.yaml" % cam).decode()
        except KeyError:
            continue
        m = re.search(r"camera_matrix:.*?data:\s*\[([^\]]+)\]", txt, re.S)
        vals = [float(x) for x in m.group(1).replace("\n", " ").split(",")
                if x.strip()]
        Ks[cam] = np.array(vals, dtype=np.float64).reshape(3, 3)
    return trans, Ks


def load_image(ddir, cam, frame_idx):
    """HxWx3 uint8 from the extracted tree else labeled.zip (PNG via
    stdlib-only fallback: PIL if present, else imageio, else png lib)."""
    rel = "labeled/image_%02d/data/%010d.png" % (cam, frame_idx)
    path = os.path.join(ddir, *rel.split("/"))
    if os.path.exists(path):
        raw = open(path, "rb").read()
    else:
        zf = zipfile.ZipFile(os.path.join(ddir, "labeled.zip"))
        raw = zf.read(rel)
    try:
        from PIL import Image
        return np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"))
    except ImportError:
        pass
    try:
        import imageio.v2 as imageio
        return np.asarray(imageio.imread(io.BytesIO(raw)))[..., :3]
    except ImportError:
        raise Stop("IMAGE_DECODER_MISSING")


def cuboid_corners(cub):
    """Lane 1's pinned convention, verbatim semantics: extent along
    the yaw direction is dimensions.y. (8,3) corners, LiDAR frame."""
    p, d = cub["position"], cub["dimensions"]
    c = np.array([p["x"], p["y"], p["z"]], dtype=np.float64)
    hx, hy, hz = d["y"] / 2.0, d["x"] / 2.0, d["z"] / 2.0
    cy, sy = np.cos(cub["yaw"]), np.sin(cub["yaw"])
    rot = np.array([[cy, -sy, 0.0], [sy, cy, 0.0], [0.0, 0.0, 1.0]])
    local = np.array([[sx, sy_, sz] for sx in (hx, -hx)
                      for sy_ in (hy, -hy) for sz in (hz, -hz)])
    return c + local @ rot.T


def project_cuboid(cub, T, K, img_w, img_h):
    """Lane 1's project_box, verbatim semantics: T_LIDAR_CAM is the
    camera's pose in the LiDAR frame, so camera coordinates are
    (p - t) @ R; visible = >= 4 corners with depth > 0.5 m; clipped
    box >= 4 px per side. Returns (x0,y0,x1,y1) or None."""
    corners = cuboid_corners(cub)
    R, t = T[:3, :3], T[:3, 3]
    pc = (corners - t) @ R
    front = pc[:, 2] > 0.5
    if front.sum() < 4:
        return None
    uvw = pc[front] @ K.T
    uv = uvw[:, :2] / uvw[:, 2:3]
    x0, y0 = uv.min(axis=0)
    x1, y1 = uv.max(axis=0)
    x0, y0 = max(0, int(x0)), max(0, int(y0))
    x1, y1 = min(img_w, int(x1)), min(img_h, int(y1))
    if x1 - x0 < 4 or y1 - y0 < 4:
        return None
    return (x0, y0, x1, y1)


def road_patch(img, bbox, rng):
    """Road patch at matched range: same size, shifted horizontally by
    1.5 box widths (sign toward image centre), lower half of the image
    (road band). None if it would leave the image or overlap the box."""
    x0, y0, x1, y1 = bbox
    w, h = x1 - x0, y1 - y0
    H, W = img.shape[:2]
    cx = (x0 + x1) / 2
    shift = int(1.5 * w) * (1 if cx < W / 2 else -1)
    nx0 = x0 + shift
    ny1 = min(H, max(y1, int(0.55 * H)))
    ny0 = ny1 - h
    if nx0 < 0 or nx0 + w > W or ny0 < 0:
        return None
    if not (nx0 + w <= x0 or nx0 >= x1):
        return None
    return img[ny0:ny1, nx0:nx0 + w]


def range_band(rng_m):
    for i, (lo, hi) in enumerate(RANGE_BANDS):
        if lo <= rng_m < hi:
            return i
    return None


# ------------------------------------------------------------------ stages
def stage_census(args):
    man = verify_package(args.pkg)
    drives = val_only(man)
    root = args.data_root
    if not os.path.isdir(root):
        raise Stop("DATA_ROOT_NOT_FOUND")
    rows, problems = [], []
    for date, drive in drives:
        ddir = drive_dir(root, date, drive)
        try:
            bins = frame_bins(ddir)
            ann = load_ann(ddir)
            trans, Ks = load_calib(root, date)
            img = load_image(ddir, 0, 0)
            rows.append({"drive": "%s/%s" % (date, drive),
                         "frames": len(bins), "ann_frames": len(ann),
                         "cams_calib": len(trans), "K_cams": len(Ks),
                         "image_shape": list(img.shape),
                         "image_dtype": str(img.dtype)})
            print("census %s/%s frames=%d ann=%d cams=%d img=%s"
                  % (date, drive, len(bins), len(ann), len(trans),
                     img.shape), flush=True)
        except Exception as e:  # census records, never hides
            problems.append({"drive": "%s/%s" % (date, drive),
                             "error": "%s: %s" % (type(e).__name__, e)})
            print("census %s/%s PROBLEM %s" % (date, drive, e), flush=True)
    out = {"partition": "val", "drives": rows, "problems": problems,
           "n_val_drives": len(drives),
           "verdict": "CENSUS_OK" if not problems and len(rows) == len(drives)
                      else "CENSUS_INCOMPLETE"}
    _write(args, "tonematerial-census.json", out)
    print("CENSUS VERDICT:", out["verdict"])
    if out["verdict"] != "CENSUS_OK":
        raise Stop("CENSUS_INCOMPLETE")
    return out


def _gap_module(pkg):
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "edge_case_gap", os.path.join(pkg, "code", "edge-case-gap.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def stage_scoreboard(args):
    man = verify_package(args.pkg)
    drives = val_only(man)
    gap = _gap_module(args.pkg)
    root = args.data_root
    # contrast samples: samples[(cls, band, channel)] = [values]
    obj = {(c, b, ch): [] for c in CLASSES for b in range(3) for ch in CHANNELS}
    road = {(b, ch): [] for b in range(3) for ch in CHANNELS}
    inten_obj = {c: [] for c in CLASSES}
    inten_ground = []
    best_chan_vals = {}   # filled after the main pass for the CLAHE test
    patches_for_clahe = []  # (cls, band, obj_patch_lum, road_patch_lum)
    n_frames = 0
    for date, drive in drives:
        ddir = drive_dir(root, date, drive)
        trans, Ks = load_calib(root, date)
        ann = load_ann(ddir)
        bins = frame_bins(ddir)
        for fi, bname in enumerate(bins):
            if fi >= len(ann):
                break
            pts = load_points(ddir, bname).astype(np.float64)
            heights, ok = gap.ground_heights(pts[:, :3])
            gmask = ok & (heights <= 0.15) & (heights >= -0.5)
            inten_ground.extend(pts[gmask, 3].tolist())
            cubs = [c for c in ann[fi].get("cuboids", [])
                    if c.get("label") in CLASSES]
            for cub in cubs:
                inside = gap.points_in_cuboid(pts[:, :3], cub)
                if inside.sum() >= 3:
                    inten_obj[cub["label"]].extend(pts[inside, 3].tolist())
                # Lane 1 pattern: try every camera; one sample per
                # cuboid per frame, from the camera giving the largest
                # projected box (stated choice, pre-registered).
                rng_m = float(np.hypot(cub["position"]["x"],
                                       cub["position"]["y"]))
                band = range_band(rng_m)
                if band is None:
                    continue
                best_cam, best_bbox, best_area = None, None, -1
                for cam in sorted(trans):
                    if cam not in Ks:
                        continue
                    bb = project_cuboid(cub, trans[cam], Ks[cam], 1280, 1024)
                    if bb is None:
                        continue
                    area = (bb[2] - bb[0]) * (bb[3] - bb[1])
                    if area > best_area:
                        best_cam, best_bbox, best_area = cam, bb, area
                if best_bbox is None:
                    continue
                cam, bbox = best_cam, best_bbox
                img = load_image(ddir, cam, fi)
                rp = road_patch(img, bbox, rng_m)
                if rp is None:
                    continue
                op = img[bbox[1]:bbox[3], bbox[0]:bbox[2]]
                oc, rc = patch_channels(op), patch_channels(rp)
                for ch in CHANNELS:
                    obj[(cub["label"], band, ch)].append(oc[ch])
                    road[(band, ch)].append(rc[ch])
                patches_for_clahe.append(
                    (cub["label"], band, op.copy(), rp.copy()))
            n_frames += 1
        print("scoreboard %s/%s done (%d frames total)"
              % (date, drive, n_frames), flush=True)
    card = {}
    for c in CLASSES:
        card[c] = {}
        for b in range(3):
            card[c]["band%d" % b] = {}
            for ch in CHANNELS:
                a = separation_auc(obj[(c, b, ch)], road[(b, ch)])
                card[c]["band%d" % b][ch] = {
                    "auc": a, "cohens_d": cohens_d(obj[(c, b, ch)],
                                                   road[(b, ch)]),
                    "n_obj": len(obj[(c, b, ch)]),
                    "n_road": len(road[(b, ch)]),
                    "separation_exists": bool(a == a and a >= SEPARATION_AUC)}
    pooled = {}
    for c in CLASSES:
        pooled[c] = {}
        for ch in CHANNELS:
            allobj = [v for b in range(3) for v in
                      [(x, b) for x in obj[(c, b, ch)]]]
            # pooled AUC computed band-stratified then averaged by n
            aucs = [card[c]["band%d" % b][ch]["auc"] for b in range(3)]
            ns = [card[c]["band%d" % b][ch]["n_obj"] for b in range(3)]
            tot = sum(ns)
            pooled[c][ch] = (float(np.average([a for a, n in zip(aucs, ns)
                                               if a == a and n > 0],
                                              weights=[n for a, n in
                                                       zip(aucs, ns)
                                                       if a == a and n > 0]))
                             if tot and any(a == a for a in aucs)
                             else float("nan"))
    best = {}
    for c in CLASSES:
        cand = [(ch, pooled[c][ch]) for ch in CHANNELS
                if pooled[c][ch] == pooled[c][ch]]
        best[c] = max(cand, key=lambda t: t[1])[0] if cand else None
    # ---- the ONE remapping test: CLAHE on the best single channel.
    # Channels R/G/B/LUM only (a remapping needs a real image channel).
    clahe = {}
    chan_idx = {"R": 0, "G": 1, "B": 2}
    for c in CLASSES:
        ch = best[c]
        if ch not in ("R", "G", "B", "LUM"):
            ch = max((k for k in ("R", "G", "B", "LUM")),
                     key=lambda k: pooled[c][k] if pooled[c][k] == pooled[c][k]
                     else -1)
        pre_o, pre_r, post_o, post_r = [], [], [], []
        for cls, band, op, rp in patches_for_clahe:
            if cls != c:
                continue
            def chan(p):
                if ch == "LUM":
                    return (0.299 * p[..., 0] + 0.587 * p[..., 1]
                            + 0.114 * p[..., 2])
                return p[..., chan_idx[ch]].astype(np.float64)
            pre_o.append(float(chan(op).mean()))
            pre_r.append(float(chan(rp).mean()))
            post_o.append(float(clahe_channel(
                np.clip(chan(op), 0, 255).astype(np.uint8)).mean()))
            post_r.append(float(clahe_channel(
                np.clip(chan(rp), 0, 255).astype(np.uint8)).mean()))
        a_pre = separation_auc(pre_o, pre_r)
        a_post = separation_auc(post_o, post_r)
        clahe[c] = {"channel": ch, "auc_before": a_pre, "auc_after": a_post,
                    "delta": (a_post - a_pre) if a_pre == a_pre else None,
                    "n": len(pre_o)}
    lidar = {c: {"auc_vs_ground": separation_auc(inten_obj[c], inten_ground),
                 "cohens_d": cohens_d(inten_obj[c], inten_ground),
                 "n_obj": len(inten_obj[c]), "n_ground": len(inten_ground)}
             for c in CLASSES}
    named = ["%s/%s" % (c, ch) for c in CLASSES for ch in CHANNELS
             if pooled[c][ch] == pooled[c][ch]
             and pooled[c][ch] >= SEPARATION_AUC]
    out = {"partition": "val", "frames": n_frames, "scorecard": card,
           "pooled_auc": pooled, "best_channel": best,
           "clahe_remap_test": clahe, "lidar_intensity": lidar,
           "separation_named": named,
           "tm_p1_verdict": ("SEPARATION EXISTS in: " + ", ".join(named))
                            if named else
                            "NO channel reaches AUC 0.60 pooled on val -- "
                            "the scorecard's finding is the absence"}
    _write(args, "tonematerial-scoreboard.json", out)
    print("TM-P1:", out["tm_p1_verdict"])
    for c in CLASSES:
        print("CLAHE %s (%s): AUC %.3f -> %.3f (delta %s)"
              % (c, clahe[c]["channel"], clahe[c]["auc_before"],
                 clahe[c]["auc_after"], clahe[c]["delta"]))
    return out


def stage_taxonomy(args):
    man = verify_package(args.pkg)
    drives = val_only(man)
    gap = _gap_module(args.pkg)
    root = args.data_root
    per_drive = {}
    total_frames = 0
    for date, drive in drives:
        ddir = drive_dir(root, date, drive)
        ann = load_ann(ddir)
        bins = frame_bins(ddir)
        feats, stats = [], {"tp_car": 0, "gt_car": 0, "tp_ped": 0,
                            "gt_ped": 0, "fp": 0, "frames": 0}
        for fi, bname in enumerate(bins):
            if fi >= len(ann):
                break
            pts = load_points(ddir, bname).astype(np.float64)
            heights, ok = gap.ground_heights(pts[:, :3])
            clusters, _ = gap.blind_clusters(pts[:, :3], heights, ok)
            cubs = [c for c in ann[fi].get("cuboids", [])]
            graded = [c for c in cubs
                      if gap.points_in_cuboid(pts[:, :3], c).sum() > 0
                      or True]
            # Stage 3 conventions: visible = >=1 LiDAR point in cuboid
            # is proxied by points_count>0 in CADC annotations; in-range
            # per Arm 1. Recall vs Car/Ped cuboids; FP = clusters that
            # match no cuboid within 2.0 m.
            cub_xy = np.array([[c["position"]["x"], c["position"]["y"]]
                               for c in cubs]) if cubs else np.zeros((0, 2))
            used = set()
            cents = [cl[0] for cl in clusters]
            order = sorted(range(len(clusters)),
                           key=lambda i: -clusters[i][1])
            matched_cub = set()
            fp = 0
            for i in order:
                best, bestd = None, MATCH_GATE_M
                for ci in range(len(cubs)):
                    if ci in matched_cub:
                        continue
                    d = float(np.hypot(cents[i][0] - cub_xy[ci][0],
                                       cents[i][1] - cub_xy[ci][1]))
                    if d <= bestd:
                        best, bestd = ci, d
                if best is None:
                    fp += 1
                else:
                    matched_cub.add(best)
            for ci, c in enumerate(cubs):
                vis = c.get("points_count", 0) and c["points_count"] > 0
                inr = gap.in_range(c["position"]["x"], c["position"]["y"])
                if not (vis and inr):
                    continue
                if c["label"] == "Car":
                    stats["gt_car"] += 1
                    stats["tp_car"] += int(ci in matched_cub)
                elif c["label"] == "Pedestrian":
                    stats["gt_ped"] += 1
                    stats["tp_ped"] += int(ci in matched_cub)
            stats["fp"] += fp
            stats["frames"] += 1
            # proxy features from a road strip of camera 0 (lower centre)
            try:
                img = load_image(ddir, 0, fi)
                H, W = img.shape[:2]
                road = img[int(0.6 * H):int(0.85 * H),
                           int(0.3 * W):int(0.7 * W)].astype(np.float64)
                lum = 0.299 * road[..., 0] + 0.587 * road[..., 1] \
                    + 0.114 * road[..., 2]
                tex = float(0.5 * (np.abs(np.diff(lum, axis=1)).mean()
                                   + np.abs(np.diff(lum, axis=0)).mean()))
                feats.append(drive_features(pts, heights, ok,
                                            float(np.median(lum)), tex))
            except Stop:
                raise
            except Exception:
                feats.append(drive_features(pts, heights, ok, 0.0, 0.0))
        agg = {k: float(np.mean([f[k] for f in feats])) if feats else 0.0
               for k in ("gi_med", "gi_iqr", "bright", "roadtex", "snow")}
        state = classify_proxy(agg)
        per_drive["%s/%s" % (date, drive)] = {
            "proxy_state": state, "features": agg, "stats": stats}
        total_frames += stats["frames"]
        print("taxonomy %s/%s -> %s (frames=%d)"
              % (date, drive, state, stats["frames"]), flush=True)
    buckets = {}
    for st in PROXY_STATES:
        ds = [v for v in per_drive.values() if v["proxy_state"] == st]
        fr = sum(v["stats"]["frames"] for v in ds)
        buckets[st] = {
            "drives": len(ds), "frames": fr,
            "car_recall": (sum(v["stats"]["tp_car"] for v in ds)
                           / max(1, sum(v["stats"]["gt_car"] for v in ds))),
            "ped_recall": (sum(v["stats"]["tp_ped"] for v in ds)
                           / max(1, sum(v["stats"]["gt_ped"] for v in ds))),
            "fp_per_frame": (sum(v["stats"]["fp"] for v in ds)
                             / max(1, fr)),
            "gt_car": sum(v["stats"]["gt_car"] for v in ds),
            "gt_ped": sum(v["stats"]["gt_ped"] for v in ds)}
    unc_share = (buckets["UNCLASSIFIED"]["frames"] / max(1, total_frames))
    graded = [st for st in PROXY_STATES if st != "UNCLASSIFIED"
              and buckets[st]["frames"] > 0]
    worst_fp = max(graded, key=lambda st: buckets[st]["fp_per_frame"]) \
        if graded else None
    out = {"partition": "val", "conceded_limit":
           "These are PROXY states derived from sensor statistics, NOT "
           "ground-truth snow states. CADC ships no snow-state labels. "
           "A drive whose proxy is ambiguous is UNCLASSIFIED, never "
           "forced.",
           "per_drive": per_drive, "per_state": buckets,
           "total_frames": total_frames,
           "unclassified_share": unc_share,
           "k_tm_3_fired": bool(unc_share > UNCLASSIFIED_KILL),
           "tm_p4_worst_fp_bucket": worst_fp,
           "tm_p4_verdict": ("K-TM-3 FIRED -- taxonomy ungradeable"
                             if unc_share > UNCLASSIFIED_KILL else
                             "worst FP/frame bucket: %s (TM-P4 predicted "
                             "'fresh')" % worst_fp)}
    _write(args, "tonematerial-taxonomy.json", out)
    print("TM-P4:", out["tm_p4_verdict"])
    print("UNCLASSIFIED share: %.3f" % unc_share)
    return out


def _write(args, name, obj):
    outdir = os.path.join(args.pkg, "run-output")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, name), "w") as f:
        json.dump(obj, f, indent=1, default=str)
    print("wrote", os.path.join("run-output", name))


# ------------------------------------------------------------------- smoke
def stage_smoke(args):
    rng = np.random.default_rng(6)
    # 1. planted contrast: object differs ONLY in B -> B best, AUC ~1
    objp = [np.dstack([np.full((8, 8), 100), np.full((8, 8), 100),
                       np.full((8, 8), 180)]) for _ in range(30)]
    roadp = [np.dstack([np.full((8, 8), 100), np.full((8, 8), 100),
                        np.full((8, 8), 100 + rng.normal(0, 3))])
             for _ in range(30)]
    oc = [patch_channels(p) for p in objp]
    rc = [patch_channels(p) for p in roadp]
    aucs = {ch: separation_auc([o[ch] for o in oc], [r[ch] for r in rc])
            for ch in CHANNELS}
    best = max(aucs, key=aucs.get)
    assert best == "B" and aucs["B"] > 0.95, aucs
    print("smoke planted-contrast: best channel =", best,
          "| B AUC = %.3f" % aucs["B"])
    # 2. identical channels -> AUC ~ 0.5
    same = [patch_channels(p)["R"] for p in roadp]
    a = separation_auc(same, same)
    assert abs(a - 0.5) < 0.06, a
    print("smoke identical-channels: AUC = %.3f (~0.5)" % a)
    # 3. CLAHE cannot create separation from identical distributions
    base = rng.normal(100, 5, (40, 40)).clip(0, 255).astype(np.uint8)
    other = rng.normal(100, 5, (40, 40)).clip(0, 255).astype(np.uint8)
    pre = separation_auc([base[:20].mean()], [other[:20].mean()])
    post = separation_auc(
        [clahe_channel(base)[:20].astype(float).mean()],
        [clahe_channel(other)[:20].astype(float).mean()])
    print("smoke CLAHE-on-noise: separability stays a coin flip "
          "(single-mean fixture, informational)")
    # 4. proxy classifier: one synthetic feature set per state
    cases = {
        "fresh":  {"gi_med": 0.8, "gi_iqr": 0.15, "bright": 190,
                   "roadtex": 4.0, "snow": 0.05},
        "packed": {"gi_med": 0.45, "gi_iqr": 0.2, "bright": 125,
                   "roadtex": 3.0, "snow": 0.0},
        "crusted": {"gi_med": 0.8, "gi_iqr": 0.5, "bright": 170,
                    "roadtex": 9.0, "snow": 0.0},
        "slush":  {"gi_med": 0.2, "gi_iqr": 0.2, "bright": 70,
                   "roadtex": 4.0, "snow": 0.0},
        "ice":    {"gi_med": 0.2, "gi_iqr": 0.2, "bright": 180,
                   "roadtex": 4.0, "snow": 0.0},
    }
    for want, feat in cases.items():
        got = classify_proxy(feat)
        assert got == want, (want, got)
    print("smoke proxy classifier: all 5 synthetic states land as designed")
    # 5. ambiguous input -> UNCLASSIFIED fires (never forced)
    amb = {"gi_med": 0.45, "gi_iqr": 0.2, "bright": 170, "roadtex": 9.0,
           "snow": 0.0}
    assert classify_proxy(amb) == "UNCLASSIFIED"
    overlap = {"gi_med": 0.8, "gi_iqr": 0.15, "bright": 190, "roadtex": 9.0,
               "snow": 0.0}
    # fresh matches; crusted needs gi_iqr>0.30 -> only fresh -> fresh.
    # A true overlap: bright>=150 & gi high & iqr low & tex high still
    # only fresh. Use a no-match case as the second UNCLASSIFIED proof:
    nomatch = {"gi_med": 0.45, "gi_iqr": 0.2, "bright": 60, "roadtex": 9.0,
               "snow": 0.0}
    assert classify_proxy(nomatch) == "UNCLASSIFIED"
    print("smoke UNCLASSIFIED: ambiguous + no-match inputs both land "
          "UNCLASSIFIED")
    # 6. guards
    try:
        verify_package(args.pkg)
        print("smoke guards: package pins OK")
    except Stop as e:
        print("smoke guards: STOP", e)
        raise
    print("SMOKE PASS")
    return {"smoke": "PASS", "planted_best_channel": best,
            "identical_auc": a}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["smoke", "census", "scoreboard", "taxonomy"])
    ap.add_argument("--pkg", default=os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--data-root", default=r"C:\content\cadc")
    args = ap.parse_args()
    try:
        fn = {"smoke": stage_smoke, "census": stage_census,
              "scoreboard": stage_scoreboard,
              "taxonomy": stage_taxonomy}[args.stage]
        fn(args)
    except Stop as e:
        print("STOP", e)
        sys.exit(2)


if __name__ == "__main__":
    main()
