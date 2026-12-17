#!/usr/bin/env python3
"""BIB fence-break, Lane 1 — camera-trap teacher, zero-shot on CADC cameras.

Design: files/edge-case-transfer/edge-case-transfer-published-recipes-nov28.md
section R12.4, Lane 1 only. Build note beside this script:
lidar-fencebreak-lane1-build-note.md (predictions FB-P1..FB-P5 and the
operational rules were registered there BEFORE any run).

Stages:
  drawcheck  geometry only: draw projected cuboids on one val frame (no teacher)
  smoke      end-to-end on 5 frames of val drive 2018_03_06/0001
  val        Step 0: teacher over val camera images that contain a
             projected-visible Car/Pedestrian cuboid; grades the mechanics
             check into val_summary.json (per-drive checkpoints, re-runnable)
  test0079   Step 1: the single frozen-test touch. Drive 2019_02_27/0079 is
             HARDCODED; refuses unless val graded PASS; writes the
             TEST_TOUCHED.json marker before reading any test image and
             refuses if the marker already exists.

Named stops (exit code 2, "STOP: <NAME> -- <detail>"): DATA_ROOT_NOT_FOUND,
MANIFEST_NOT_FOUND, MANIFEST_SHA_MISMATCH, CALIB_NOT_FOUND,
DRIVE_ZIP_NOT_FOUND, ANNOTATION_NOT_FOUND, ANIMAL_NOT_FOUND,
ANIMAL_FRAMES_MISMATCH, WEIGHTS_NOT_FOUND, TEACHER_LOAD_FAILED,
VAL_SUMMARY_NOT_FOUND, VAL_MECHANICS_FAILED, TEST_ALREADY_TOUCHED.

GPU package (Nov 30, 2026): fencebreak_lane1_gpu.py is this script with ONE
change — the teacher device is CUDA when available, else CPU (see Teacher).
Protocol, thresholds, denominators and guards are identical. See
lidar-fencebreak-lane1-gpu-addendum.md.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
import time
import zipfile

import numpy as np

# --------------------------------------------------------------------------
# Constants (registered in the build note before any run)
# --------------------------------------------------------------------------
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GOAL_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "..", "..", "..", ".."))
DEFAULT_DATA_ROOT = os.path.join(GOAL_ROOT, "data", "cadc")
DEFAULT_MANIFEST = os.path.join(
    GOAL_ROOT, "hidden_files", "edge-case-freeze-manifest-nov27.csv")
MANIFEST_SHA256 = "ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1"

CONF_THRESHOLD = 0.2          # MegaDetector standard operating point
IOU_VAL = 0.3                 # Step 0 cuboid-found rule
IOU_TEST = 0.1                # Step 1 flag rule (or centre-in-dilated-box)
DILATE = 1.5                  # Step 1 centre rule dilation factor
MECH_CAR_MIN = 0.30           # Step 0 mechanics PASS bars (pre-stated)
MECH_PED_MIN = 0.10
FB_P1_MIN = 8                 # FB-P1: >= 8 of 26 visible animal frames
TEST_DATE, TEST_DRIVE = "2019_02_27", "0079"   # the ONLY test drive, hardcoded
ANIMAL_VISIBLE_FRAMES_EXPECTED = 26

# CADC label -> (grade class, teacher class); pinned SCORED_MAP convention
LABEL_MAP = {"Car": ("Car", "vehicle"),
             "Pedestrian": ("Pedestrian", "person"),
             "Pedestrian_With_Object": ("Pedestrian", "person"),
             "Truck": ("Truck", "vehicle")}   # Truck: context only


def stop(name, detail=""):
    print(f"STOP: {name}" + (f" -- {detail}" if detail else ""),
          file=sys.stderr)
    sys.exit(2)


# --------------------------------------------------------------------------
# Freeze + data access
# --------------------------------------------------------------------------
def load_manifest(path):
    if not os.path.isfile(path):
        stop("MANIFEST_NOT_FOUND", path)
    h = hashlib.sha256(open(path, "rb").read()).hexdigest()
    if h != MANIFEST_SHA256:
        stop("MANIFEST_SHA_MISMATCH", f"{h} != {MANIFEST_SHA256}")
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append((r["date"], r["drive"], r["partition"],
                         int(r["frames"])))
    return rows


def drive_paths(data_root, date, drive):
    ddir = os.path.join(data_root, date, drive)
    return (os.path.join(ddir, "labeled.zip"),
            os.path.join(ddir, "3d_ann.json"),
            os.path.join(data_root, date, "calib.zip"))


def load_annotations(data_root, date, drive):
    _, ann_path, _ = drive_paths(data_root, date, drive)
    if not os.path.isfile(ann_path):
        stop("ANNOTATION_NOT_FOUND", ann_path)
    with open(ann_path) as f:
        return json.load(f)


def _floats(s):
    return [float(x) for x in re.findall(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", s)]


def load_calib(data_root, date):
    """Per-date calib.zip -> {cam: (K 3x3, w, h)}, {cam: T_lidar_cam 4x4}."""
    calib_zip = os.path.join(data_root, date, "calib.zip")
    if not os.path.isfile(calib_zip):
        stop("CALIB_NOT_FOUND", calib_zip)
    Ks, Ts = {}, {}
    with zipfile.ZipFile(calib_zip) as z:
        names = set(z.namelist())
        extr = z.read("calib/extrinsics.yaml").decode("utf-8", "replace")
        for cam in range(8):
            yname = f"calib/{cam:02d}.yaml"
            if yname not in names:
                stop("CALIB_NOT_FOUND", f"{yname} in {calib_zip}")
            ytxt = z.read(yname).decode("utf-8", "replace")
            w = int(re.search(r"image_width:\s*(\d+)", ytxt).group(1))
            h = int(re.search(r"image_height:\s*(\d+)", ytxt).group(1))
            m = re.search(r"camera_matrix:.*?data:\s*\[([^\]]+)\]",
                          ytxt, re.S)
            K = np.array(_floats(m.group(1)), dtype=np.float64).reshape(3, 3)
            Ks[cam] = (K, w, h)
            m = re.search(r"T_LIDAR_CAM%02d:\s*((?:\[[^\]]*\]\s*,?\s*){4})"
                          % cam, extr)
            if not m:
                stop("CALIB_NOT_FOUND", f"T_LIDAR_CAM{cam:02d} in extrinsics")
            Ts[cam] = np.array(_floats(m.group(1)),
                               dtype=np.float64).reshape(4, 4)
    return Ks, Ts


def read_image(data_root, date, drive, cam, frame):
    zip_path, _, _ = drive_paths(data_root, date, drive)
    if not os.path.isfile(zip_path):
        stop("DRIVE_ZIP_NOT_FOUND", zip_path)
    name = f"labeled/image_{cam:02d}/data/{frame:010d}.png"
    with zipfile.ZipFile(zip_path) as z:
        try:
            raw = z.read(name)
        except KeyError:
            stop("DRIVE_ZIP_NOT_FOUND", f"{name} in {zip_path}")
    from PIL import Image
    return np.asarray(Image.open(io.BytesIO(raw)).convert("RGB"))


# --------------------------------------------------------------------------
# Geometry: cuboid -> projected 2D box per camera
# --------------------------------------------------------------------------
def cuboid_corners_3d(cub):
    """Pinned convention (Gap/trip grader cuboid_box): extent along the
    yaw direction is dimensions.y. Returns (8,3) corners in LiDAR frame."""
    p, d = cub["position"], cub["dimensions"]
    c = np.array([p["x"], p["y"], p["z"]], dtype=np.float64)
    hx, hy, hz = d["y"] / 2.0, d["x"] / 2.0, d["z"] / 2.0
    yaw = float(cub["yaw"])
    cy, sy = np.cos(yaw), np.sin(yaw)
    rot = np.array([[cy, -sy, 0.0], [sy, cy, 0.0], [0.0, 0.0, 1.0]])
    local = np.array([[sx, sy_, sz] for sx in (hx, -hx)
                      for sy_ in (hy, -hy) for sz in (hz, -hz)])
    return c + local @ rot.T


def project_box(corners_lidar, K, T_lidar_cam, img_w, img_h):
    """Project 3D corners -> clipped 2D box [x0,y0,x1,y1] or None.
    Visible: >=4 corners with depth > 0.5 m; clipped box >= 4 px/side."""
    R, t = T_lidar_cam[:3, :3], T_lidar_cam[:3, 3]
    pc = (corners_lidar - t) @ R          # rows: R^T (p - t)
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


def frame_projections(cuboids, Ks, Ts):
    """-> list of dicts: {label, grade_class, teacher_class, points_count,
    cam, box} for every projected-visible cuboid/camera pair."""
    out = []
    for cub in cuboids:
        if cub["label"] not in LABEL_MAP and cub["label"] != "Animals":
            continue
        corners = cuboid_corners_3d(cub)
        for cam in range(8):
            K, w, h = Ks[cam]
            box = project_box(corners, K, Ts[cam], w, h)
            if box is None:
                continue
            if cub["label"] == "Animals":
                gc, tc = "Animal", "animal"
            else:
                gc, tc = LABEL_MAP[cub["label"]]
            out.append({"label": cub["label"], "grade_class": gc,
                        "teacher_class": tc,
                        "points_count": int(cub.get("points_count", 0)),
                        "cam": cam, "box": box})
    return out


# --------------------------------------------------------------------------
# Teacher (MegaDetector via PyTorch-Wildlife), lazy + defensive wrapper
# --------------------------------------------------------------------------
class Teacher:
    def __init__(self):
        self.name = None
        self.weights_sha = None
        self.device = None
        self._model = None
        try:
            from PytorchWildlife.models import detection as pw_det
        except Exception as e:  # pragma: no cover
            stop("TEACHER_LOAD_FAILED", f"PytorchWildlife import: {e}")
        import torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"teacher device: {self.device}")
        last_err = None
        for cls_name in ("MegaDetectorV6", "MegaDetectorV5"):
            try:
                cls = getattr(pw_det, cls_name)
                self._model = cls(device=self.device, pretrained=True)
                self.name = cls_name
                break
            except Exception as e:
                last_err = e
        if self._model is None:
            stop("WEIGHTS_NOT_FOUND",
                 f"no MegaDetector weights obtainable: {last_err}")
        # Record weights identity: the wrapper's own path attribute if it
        # exposes one, else the torch-hub checkpoint matching MODEL_NAME.
        cands = []
        for attr in ("weights", "weight_path", "model_path", "pretrained_path"):
            p = getattr(self._model, attr, None)
            if isinstance(p, str) and os.path.isfile(p):
                cands.append(p)
        if not cands:
            import glob as _glob
            hub = os.path.expanduser("~/.cache/torch/hub/checkpoints")
            name = getattr(self._model, "MODEL_NAME", "MDV6*.pt")
            cands = _glob.glob(os.path.join(hub, name)) or \
                _glob.glob(os.path.join(hub, "MDV6*.pt"))
        if cands:
            self.weights_path = sorted(cands)[0]
            self.weights_sha = hashlib.sha256(
                open(self.weights_path, "rb").read()).hexdigest()

    def detect(self, img_np):
        """-> list of {class, conf, box[xyxy px]} at CONF_THRESHOLD."""
        res = self._model.single_image_detection(img_np)
        dets = []
        # PytorchWildlife returns a dict with a supervision Detections
        # object under 'detections' plus model.labels, or the Detections
        # directly, depending on version. Handle both.
        sv_det = res["detections"] if isinstance(res, dict) else res
        labels = getattr(self._model, "labels", None) or \
            getattr(sv_det, "metadata", {}).get("labels") or \
            {0: "animal", 1: "person", 2: "vehicle"}
        xyxy = np.asarray(sv_det.xyxy, dtype=float)
        conf = np.asarray(sv_det.confidence, dtype=float)
        cls_id = np.asarray(sv_det.class_id, dtype=int)
        for box, c, k in zip(xyxy, conf, cls_id):
            if c < CONF_THRESHOLD:
                continue
            name = labels[int(k)] if not isinstance(labels, dict) \
                else labels.get(int(k), str(k))
            dets.append({"class": str(name).lower(), "conf": float(c),
                         "box": [float(v) for v in box]})
        return dets


# --------------------------------------------------------------------------
# Grading helpers
# --------------------------------------------------------------------------
def iou(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[2], b[2]), min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    inter = (x1 - x0) * (y1 - y0)
    area = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1])
    return inter / (area - inter)


def centre_in_dilated(det_box, gt_box, factor=DILATE):
    cx = (det_box[0] + det_box[2]) / 2.0
    cy = (det_box[1] + det_box[3]) / 2.0
    gx = (gt_box[0] + gt_box[2]) / 2.0
    gy = (gt_box[1] + gt_box[3]) / 2.0
    hw = (gt_box[2] - gt_box[0]) * factor / 2.0
    hh = (gt_box[3] - gt_box[1]) * factor / 2.0
    return abs(cx - gx) <= hw and abs(cy - gy) <= hh


# --------------------------------------------------------------------------
# Stages
# --------------------------------------------------------------------------
def stage_drawcheck(args):
    from PIL import Image, ImageDraw
    date, drive = "2018_03_06", "0001"
    Ks, Ts = load_calib(args.data_root, date)
    ann = load_annotations(args.data_root, date, drive)
    best_f, best_n = None, -1
    for fi, fr in enumerate(ann):
        n = sum(1 for c in fr["cuboids"] if c["label"] == "Car")
        if n > best_n:
            best_f, best_n = fi, n
    proj = frame_projections(ann[best_f]["cuboids"], Ks, Ts)
    img = read_image(args.data_root, date, drive, 0, best_f)
    im = Image.fromarray(img)
    dr = ImageDraw.Draw(im)
    for p in proj:
        if p["cam"] != 0:
            continue
        col = {"Car": "red", "Pedestrian": "yellow",
               "Truck": "orange"}.get(p["grade_class"], "cyan")
        dr.rectangle(p["box"], outline=col, width=3)
        dr.text((p["box"][0] + 2, p["box"][1] + 2), p["grade_class"],
                fill=col)
    out = os.path.join(SCRIPT_DIR, f"drawcheck_{date}_{drive}_f{best_f}.png")
    im.save(out)
    print(f"drawcheck: frame {best_f} ({best_n} Car cuboids), "
          f"{sum(1 for p in proj if p['cam'] == 0)} boxes on camera 00")
    print(f"wrote {out}")


def _run_images(teacher, args, date, drive, image_keys):
    """image_keys: sorted set of (frame, cam). -> {(frame, cam): dets}"""
    out = {}
    for (fi, cam) in sorted(image_keys):
        img = read_image(args.data_root, date, drive, cam, fi)
        out[(fi, cam)] = teacher.detect(img)
    return out


def stage_smoke(args):
    date, drive = "2018_03_06", "0001"
    Ks, Ts = load_calib(args.data_root, date)
    ann = load_annotations(args.data_root, date, drive)
    teacher = Teacher()
    print(f"teacher: {teacher.name} weights_sha={teacher.weights_sha}")
    keys, proj_by_key = set(), {}
    for fi in range(5):
        for p in frame_projections(ann[fi]["cuboids"], Ks, Ts):
            if p["grade_class"] in ("Car", "Pedestrian"):
                keys.add((fi, p["cam"]))
                proj_by_key.setdefault((fi, p["cam"]), []).append(p)
        keys.add((fi, 0))
    t0 = time.time()
    dets = _run_images(teacher, args, date, drive, keys)
    dt = time.time() - t0
    found = tot = 0
    for key, projs in proj_by_key.items():
        for p in projs:
            tot += 1
            if any(d["class"] == p["teacher_class"] and
                   iou(d["box"], p["box"]) >= IOU_VAL
                   for d in dets.get(key, [])):
                found += 1
    n_det = sum(len(v) for v in dets.values())
    summary = {"stage": "smoke", "teacher": teacher.name,
               "weights_sha256": teacher.weights_sha,
               "images": len(keys), "seconds": round(dt, 2),
               "sec_per_image": round(dt / max(len(keys), 1), 3),
               "detections_at_0.2": n_det,
               "cuboids_projected": tot, "cuboids_found_iou0.3": found}
    print(json.dumps(summary, indent=1))
    with open(os.path.join(SCRIPT_DIR, "smoke_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)


def _val_drive(args, teacher, date, drive):
    det_path = os.path.join(SCRIPT_DIR, f"val_detections_{date}_{drive}.jsonl")
    geo_path = os.path.join(SCRIPT_DIR, f"val_geometry_{date}_{drive}.json")
    if os.path.isfile(det_path) and os.path.isfile(geo_path):
        with open(det_path) as f:
            if '"complete": true' in f.read():
                print(f"  {date}/{drive}: checkpoint present, skipped")
                return
    Ks, Ts = load_calib(args.data_root, date)
    ann = load_annotations(args.data_root, date, drive)
    keys, geo = set(), []
    for fi, fr in enumerate(ann):
        for p in frame_projections(fr["cuboids"], Ks, Ts):
            p2 = dict(p, frame=fi)
            geo.append(p2)
            if p["grade_class"] in ("Car", "Pedestrian"):
                keys.add((fi, p["cam"]))
    print(f"  {date}/{drive}: {len(ann)} frames, {len(keys)} images to run")
    t0 = time.time()
    dets = _run_images(teacher, args, date, drive, keys)
    with open(det_path, "w") as f:
        for (fi, cam) in sorted(dets):
            f.write(json.dumps({"frame": fi, "cam": cam,
                                "detections": dets[(fi, cam)]}) + "\n")
        f.write(json.dumps({"complete": True,
                            "seconds": round(time.time() - t0, 1)}) + "\n")
    with open(geo_path, "w") as f:
        json.dump(geo, f)
    print(f"    done in {time.time() - t0:.0f}s")


def _grade_val(args, rows):
    per_drive, pooled = {}, {}
    for (date, drive, partition, _) in rows:
        if partition != "val":
            continue
        geo = json.load(open(os.path.join(
            SCRIPT_DIR, f"val_geometry_{date}_{drive}.json")))
        dets = {}
        with open(os.path.join(
                SCRIPT_DIR, f"val_detections_{date}_{drive}.jsonl")) as f:
            for line in f:
                r = json.loads(line)
                if "detections" in r:
                    dets[(r["frame"], r["cam"])] = r["detections"]
        stats = {}
        for p in geo:
            gc = p["grade_class"]
            if gc not in ("Car", "Pedestrian", "Truck"):
                continue
            s = stats.setdefault(gc, [0, 0])
            s[1] += 1
            if gc in ("Car", "Pedestrian") and any(
                    d["class"] == p["teacher_class"] and
                    iou(d["box"], p["box"]) >= IOU_VAL
                    for d in dets.get((p["frame"], p["cam"]), [])):
                s[0] += 1
        per_drive[f"{date}/{drive}"] = {
            gc: {"found": v[0], "projected": v[1],
                 "recall": round(v[0] / v[1], 4) if v[1] else None}
            for gc, v in stats.items()}
        for gc, v in stats.items():
            pp = pooled.setdefault(gc, [0, 0])
            pp[0] += v[0]
            pp[1] += v[1]
    pooled_out = {gc: {"found": v[0], "projected": v[1],
                       "recall": round(v[0] / v[1], 4) if v[1] else None}
                  for gc, v in pooled.items()}
    car_r = pooled_out.get("Car", {}).get("recall") or 0.0
    ped_r = pooled_out.get("Pedestrian", {}).get("recall") or 0.0
    verdict = "PASS" if (car_r >= MECH_CAR_MIN and
                         ped_r >= MECH_PED_MIN) else "FAIL"
    return {"stage": "val", "conf_threshold": CONF_THRESHOLD,
            "iou_rule": IOU_VAL, "pooled": pooled_out,
            "per_drive": per_drive, "mechanics_verdict": verdict,
            "mechanics_bars": {"Car>=": MECH_CAR_MIN,
                               "Pedestrian>=": MECH_PED_MIN}}


def stage_val(args, rows):
    teacher = Teacher()
    print(f"teacher: {teacher.name} weights_sha={teacher.weights_sha}")
    for (date, drive, partition, _) in rows:
        if partition == "val":
            _val_drive(args, teacher, date, drive)
    summary = _grade_val(args, rows)
    summary["teacher"] = teacher.name
    summary["weights_sha256"] = teacher.weights_sha
    with open(os.path.join(SCRIPT_DIR, "val_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary["pooled"], indent=1))
    print("MECHANICS:", summary["mechanics_verdict"])


def stage_test0079(args):
    val_path = os.path.join(SCRIPT_DIR, "val_summary.json")
    if not os.path.isfile(val_path):
        stop("VAL_SUMMARY_NOT_FOUND", "val stage must be graded first")
    val = json.load(open(val_path))
    if val.get("mechanics_verdict") != "PASS":
        stop("VAL_MECHANICS_FAILED",
             "Step 0 mechanics did not pass; Step 1 does not run")
    marker = os.path.join(SCRIPT_DIR, "TEST_TOUCHED.json")
    if os.path.exists(marker):
        stop("TEST_ALREADY_TOUCHED", marker)
    # The marker is written BEFORE any test image is read: exactly once.
    with open(marker, "w") as f:
        json.dump({"drive": f"{TEST_DATE}/{TEST_DRIVE}",
                   "touched_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                   "note": "Lane 1 Step 1 single test touch (design R12.4)"},
                  f, indent=1)
    teacher = Teacher()
    Ks, Ts = load_calib(args.data_root, TEST_DATE)
    ann = load_annotations(args.data_root, TEST_DATE, TEST_DRIVE)
    visible, animal_frames = [], 0
    per_frame = {}
    for fi, fr in enumerate(ann):
        animals = [c for c in fr["cuboids"] if c["label"] == "Animals"]
        if not animals:
            continue
        animal_frames += 1
        cub = animals[0]
        if int(cub.get("points_count", 0)) < 1:
            continue
        visible.append(fi)
        corners = cuboid_corners_3d(cub)
        cams = {}
        for cam in range(8):
            K, w, h = Ks[cam]
            box = project_box(corners, K, Ts[cam], w, h)
            if box is not None:
                cams[cam] = box
        per_frame[fi] = {"cams": cams, "flagged": False, "hits": []}
    if animal_frames == 0:
        stop("ANIMAL_NOT_FOUND", f"{TEST_DATE}/{TEST_DRIVE}")
    if len(visible) != ANIMAL_VISIBLE_FRAMES_EXPECTED:
        stop("ANIMAL_FRAMES_MISMATCH",
             f"recomputed {len(visible)} visible frames, "
             f"expected {ANIMAL_VISIBLE_FRAMES_EXPECTED}")
    det_path = os.path.join(SCRIPT_DIR, "test0079_detections.jsonl")
    with open(det_path, "w") as f:
        for fi in visible:
            for cam, box in sorted(per_frame[fi]["cams"].items()):
                img = read_image(args.data_root, TEST_DATE, TEST_DRIVE,
                                 cam, fi)
                dets = teacher.detect(img)
                f.write(json.dumps({"frame": fi, "cam": cam,
                                    "animal_box": box,
                                    "detections": dets}) + "\n")
                for d in dets:
                    if d["class"] == "animal" and (
                            iou(d["box"], box) >= IOU_TEST or
                            centre_in_dilated(d["box"], box)):
                        per_frame[fi]["flagged"] = True
                        per_frame[fi]["hits"].append(
                            {"cam": cam, "conf": d["conf"], "box": d["box"]})
    flagged = sum(1 for v in per_frame.values() if v["flagged"])
    projecting = sum(1 for v in per_frame.values() if v["cams"])
    summary = {"stage": "test0079", "teacher": teacher.name,
               "weights_sha256": teacher.weights_sha,
               "conf_threshold": CONF_THRESHOLD,
               "visible_frames": len(visible),
               "frames_with_projecting_camera": projecting,
               "frames_flagged": flagged,
               "FB_P1_bar": f">= {FB_P1_MIN} of {len(visible)}",
               "FB_P1_verdict": "HELD" if flagged >= FB_P1_MIN else "MISSED",
               "per_frame": {str(k): {"cameras": sorted(v["cams"]),
                                      "flagged": v["flagged"],
                                      "hits": v["hits"]}
                             for k, v in sorted(per_frame.items())}}
    with open(os.path.join(SCRIPT_DIR, "test0079_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(f"0079: {flagged} of {len(visible)} visible frames flagged "
          f"({projecting} had a projecting camera)")
    print("FB-P1:", summary["FB_P1_verdict"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["drawcheck", "smoke", "val", "test0079"])
    ap.add_argument("--data-root", default=DEFAULT_DATA_ROOT)
    ap.add_argument("--manifest", default=DEFAULT_MANIFEST)
    args = ap.parse_args()
    if not os.path.isdir(args.data_root):
        stop("DATA_ROOT_NOT_FOUND", args.data_root)
    rows = load_manifest(args.manifest)
    if args.stage == "drawcheck":
        stage_drawcheck(args)
    elif args.stage == "smoke":
        stage_smoke(args)
    elif args.stage == "val":
        stage_val(args, rows)
    elif args.stage == "test0079":
        stage_test0079(args)


if __name__ == "__main__":
    main()
