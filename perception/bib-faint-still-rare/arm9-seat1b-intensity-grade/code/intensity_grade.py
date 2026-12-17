#!/usr/bin/env python3
"""BIB Arm 9 Seat 1(b) -- the intensity-convention grade, as a CLI.

Grades BOTH LiDAR intensity conventions (x255 vs x1) on the FROZEN CADC
TEST partition, per class, under the Arm 1 Gap protocol, and writes the
full pre-registered grade (IG-P1..P6 verdicts, K-IG-1..K-IG-3 states)
to intensity-grade-summary.json. The notebook's run cell is a thin
wrapper over this script; the script is headless-runnable on its own:

  python3 code/intensity_grade.py --cadc-root <CADC tree> \
      --weights <pointpillar.onnx> --gap-module <edge-case-gap.py> \
      --manifest <freeze manifest csv> --out-dir <out dir> \
      --conventions x255,x1

Protocol (Arm 1, unchanged): the detector is gap's ONNX PointPillars
pipeline (voxelize with the cap fix -> ORT session via
gap.repair_model_for_ort -> decode at DECODE_SCORE_THRESH 0.1 -> nms).
Volume (the section R7 definition) = mean post-NMS detections/frame at
>= 0.10, i.e. len(nms output) before the 0.30 reporting cut. Grading
population: cuboids with points_count > 0 and in_range. Per named class
(Car/Pedestrian/Cyclist): IoU 0.5 and distance 2.0 m greedy matching;
precision per class vs all in-range cuboids of the mapped classes
(DET_FOR_CADC: Bicycle->Cyclist, Pedestrian With Object->Pedestrian),
exactly as gap's main computes it. Truck/Bus: any-class distance
matching (the flags["any"] pattern in gap's main). Animal (drive 0079):
counts only -- graded frames/cuboids and detection hits within 2.0 m;
no class rate is computed (IG-P5 fence).

The ONLY difference between the two passes is the intensity convention
applied to points[:, 3] BEFORE voxelize (x255 or x1, the notebook's
apply_convention semantics).

Points loading is ZIP-AWARE (the calibration runner's pattern): the
extracted labeled/lidar_points/data tree is used when present, else the
per-drive labeled.zip is read. (gap's own main uses extracted paths
only; that limitation is NOT copied here.)

Resumable: per drive and convention a partial JSON is written under
<out-dir>/partials/; a re-run skips drives whose partial is complete.

K-IG-1 baselines of record (Run 0, x255, frozen test):
  Car IoU recall        = 0.4679  (files/edge-case-gap/desk-run-b/
                                   edge-case-gap-summary.json, per_class
                                   Car total det_recall_iou05)
  Pedestrian dist recall = 0.2444 (notebook / build note, Run 0 record)
  Pedestrian IoU recall  = 0.1752 (notebook / build note, Run 0 record)

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse -- assistance labelled openly, per his standing rule.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import sys

import numpy as np

REPORT_THRESH = 0.30  # gap's reporting threshold (Run 0's invocation)
RUN0 = {"car_iou_x255": 0.4679,        # desk-run-b summary (see header)
        "ped_dist_x255": 0.2444,       # notebook record
        "ped_iou_x255": 0.1752}        # notebook record
RUN0_CAR_IOU_SOURCE = ("files/edge-case-gap/desk-run-b/"
                       "edge-case-gap-summary.json per_class.Car.total."
                       "det_recall_iou05")
ANIMAL_DATE, ANIMAL_DRIVE = "2019_02_27", "0079"


def stop(name):
    raise RuntimeError("STOP: " + name)


def load_gap_module(path):
    """Load Arm 1's module by path (the Stage 3 importlib pattern)."""
    if not os.path.exists(path):
        stop("GAP_MODULE_NOT_FOUND")
    spec = importlib.util.spec_from_file_location("gap_module", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def apply_convention(intensity01, convention):
    """The notebook's apply_convention, verbatim semantics."""
    if convention == "x255":
        return intensity01 * 255.0
    if convention == "x1":
        return intensity01.copy()
    raise ValueError(convention)


# ================================================================
# Grading arithmetic (ORT-free; importable for the desk fixture).
# det_frames / ann_frames are parallel per-frame lists:
#   det_frames[i] = {"kept_all": (n,9) array >=0.10 post-NMS,
#                    "kept":     (m,9) array >=0.30}
#     detection rows are gap's box convention:
#     [x, y, z, dx, dy, dz, yaw, class_id, score]
#   ann_frames[i] = {"cuboids": [CADC cuboid dicts],
#                    "is_animal_drive": bool}
# `gap` supplies cuboid_box / in_range / greedy_match_det / CLASS_NAMES
# / DET_FOR_CADC -- the real module at the seat, loaded by the fixture
# at the desk.
# ================================================================
def empty_counts():
    return {"n_frames": 0, "kept_all_total": 0,
            "per_class": {}, "any_class": {"Truck": {"n_gt": 0,
                                                     "tp_dist": 0},
                                            "Bus": {"n_gt": 0,
                                                    "tp_dist": 0}},
            "animal": {"graded_frames": 0, "graded_cuboids": 0,
                       "hits": 0}}


def grade_frames(det_frames, ann_frames, gap):
    counts = empty_counts()
    for cname in gap.CLASS_NAMES:
        counts["per_class"][cname] = {"n_gt": 0, "tp_iou": 0,
                                      "tp_dist": 0, "n_det": 0,
                                      "fp_iou": 0}
    for dets, ann in zip(det_frames, ann_frames):
        kept = dets["kept"]
        kept_all = dets["kept_all"]
        counts["n_frames"] += 1
        counts["kept_all_total"] += int(len(kept_all))
        cubs = ann["cuboids"]
        cboxes = [gap.cuboid_box(c) for c in cubs]
        tgt = [ci for ci, c in enumerate(cubs)
               if c.get("points_count", 0) > 0
               and gap.in_range(cboxes[ci][0], cboxes[ci][1])]
        # any-class distance matching (gap main's flags["any"])
        any_matched = set()
        if len(kept) and tgt:
            mc, _ = gap.greedy_match_det(
                kept, kept[:, 8], [cboxes[ci] for ci in tgt],
                ("dist", 2.0))
            any_matched = {tgt[i] for i in mc}
        # per named class: IoU + distance recall on the visible,
        # in-range population
        for cname in gap.CLASS_NAMES:
            cid = gap.CLASS_NAMES.index(cname)
            st = counts["per_class"][cname]
            group = [ci for ci in tgt
                     if gap.DET_FOR_CADC.get(cubs[ci]["label"]) == cname]
            st["n_gt"] += len(group)
            sel = kept[kept[:, 7] == cid] if len(kept) else kept
            st["n_det"] += int(len(sel))
            if group and len(sel):
                gboxes = [cboxes[ci] for ci in group]
                mc, _ = gap.greedy_match_det(sel, sel[:, 8], gboxes,
                                             ("iou", 0.5))
                st["tp_iou"] += len(mc)
                mc, _ = gap.greedy_match_det(sel, sel[:, 8], gboxes,
                                             ("dist", 2.0))
                st["tp_dist"] += len(mc)
            # precision FPs: vs ALL in-range cuboids of the mapped
            # classes (gap main's accounting, points_count unfiltered)
            if len(sel):
                targets = [cboxes[ci] for ci, c in enumerate(cubs)
                           if gap.DET_FOR_CADC.get(c["label"]) == cname
                           and gap.in_range(cboxes[ci][0], cboxes[ci][1])]
                if targets:
                    _, used_d = gap.greedy_match_det(
                        sel, sel[:, 8], targets, ("iou", 0.5))
                    st["fp_iou"] += int(len(sel) - len(used_d))
                else:
                    st["fp_iou"] += int(len(sel))
        # Truck / Bus: any-class distance recall
        for lab in ("Truck", "Bus"):
            st = counts["any_class"][lab]
            group = [ci for ci in tgt if cubs[ci]["label"] == lab]
            st["n_gt"] += len(group)
            st["tp_dist"] += sum(1 for ci in group if ci in any_matched)
        # animal: counts only (IG-P5)
        if ann.get("is_animal_drive"):
            graded_here = False
            for ci, c in enumerate(cubs):
                if c["label"] != "Animals":
                    continue
                if (c.get("points_count", 0) > 0
                        and gap.in_range(cboxes[ci][0], cboxes[ci][1])):
                    counts["animal"]["graded_cuboids"] += 1
                    graded_here = True
                    if ci in any_matched:
                        counts["animal"]["hits"] += 1
            if graded_here:
                counts["animal"]["graded_frames"] += 1
    return counts


def _sum_counts(a, b):
    out = empty_counts()
    out["n_frames"] = a["n_frames"] + b["n_frames"]
    out["kept_all_total"] = a["kept_all_total"] + b["kept_all_total"]
    for src in (a, b):
        for cname, st in src["per_class"].items():
            dst = out["per_class"].setdefault(
                cname, {"n_gt": 0, "tp_iou": 0, "tp_dist": 0,
                        "n_det": 0, "fp_iou": 0})
            for k in dst:
                dst[k] += st[k]
        for lab in ("Truck", "Bus"):
            for k in ("n_gt", "tp_dist"):
                out["any_class"][lab][k] += src["any_class"][lab][k]
        for k in out["animal"]:
            out["animal"][k] += src["animal"][k]
    return out


def aggregate_counts(partials):
    total = empty_counts()
    for p in partials:
        total = _sum_counts(total, p)
    return total


def _r(num, den):
    return round(num / den, 4) if den else None


def finalize(counts):
    """Counts -> the reported per-convention grade rows."""
    out = {"frames_graded": counts["n_frames"],
           "mean_det_per_frame_ge_010": _r(counts["kept_all_total"],
                                           counts["n_frames"]),
           "per_class": {}, "any_class": {},
           "animal_counts_only": dict(counts["animal"])}
    for cname, st in counts["per_class"].items():
        out["per_class"][cname] = {
            "n_gt": st["n_gt"], "tp_iou": st["tp_iou"],
            "tp_dist": st["tp_dist"], "n_det": st["n_det"],
            "fp_iou": st["fp_iou"],
            "recall_iou05": _r(st["tp_iou"], st["n_gt"]),
            "recall_dist2m": _r(st["tp_dist"], st["n_gt"]),
            "precision_iou05": _r(st["tp_iou"],
                                  st["tp_iou"] + st["fp_iou"])}
    for lab, st in counts["any_class"].items():
        out["any_class"][lab] = {
            "n_gt": st["n_gt"], "tp_dist_any": st["tp_dist"],
            "recall_dist2m_anyclass": _r(st["tp_dist"], st["n_gt"])}
    return out


def evaluate_verdicts(by_conv):
    """IG-P1..P6 + K-IG-1/K-IG-2 from the finalized per-convention
    grades {convention: finalize(counts)}. Bars are pre-registered and
    do not change."""
    a = by_conv["x255"]   # primary
    b = by_conv["x1"]
    v255 = a["mean_det_per_frame_ge_010"]
    v1 = b["mean_det_per_frame_ge_010"]
    swing = ((v255 - v1) / v255 * 100.0) if v255 else None
    verdicts = {}
    verdicts["IG-P1"] = ("HELD" if swing is not None
                         and 15.0 <= swing <= 35.0 else "MISSED")
    car_a, car_b = a["per_class"]["Car"], b["per_class"]["Car"]
    car_drop = (car_a["recall_iou05"] - car_b["recall_iou05"]
                if None not in (car_a["recall_iou05"],
                                car_b["recall_iou05"]) else None)
    prec_gap = (abs(car_a["precision_iou05"] - car_b["precision_iou05"])
                if None not in (car_a["precision_iou05"],
                                car_b["precision_iou05"]) else None)
    verdicts["IG-P2"] = ("HELD" if car_a["recall_iou05"] is not None
                         and 0.42 <= car_a["recall_iou05"] <= 0.52
                         and car_drop is not None
                         and 0.03 <= car_drop <= 0.10
                         and prec_gap is not None and prec_gap <= 0.06
                         else "MISSED")
    ped_a, ped_b = (a["per_class"]["Pedestrian"],
                    b["per_class"]["Pedestrian"])
    ped_dd = (ped_a["recall_dist2m"] - ped_b["recall_dist2m"]
              if None not in (ped_a["recall_dist2m"],
                              ped_b["recall_dist2m"]) else None)
    ped_id = (ped_a["recall_iou05"] - ped_b["recall_iou05"]
              if None not in (ped_a["recall_iou05"],
                              ped_b["recall_iou05"]) else None)
    verdicts["IG-P3"] = ("HELD" if ped_a["recall_dist2m"] is not None
                         and 0.19 <= ped_a["recall_dist2m"] <= 0.30
                         and ped_dd is not None and 0.02 <= ped_dd <= 0.09
                         and ped_id is not None and 0.02 <= ped_id <= 0.08
                         else "MISSED")
    p4_parts = []
    for lab in ("Truck", "Bus"):
        ra = a["any_class"][lab]["recall_dist2m_anyclass"]
        rb = b["any_class"][lab]["recall_dist2m_anyclass"]
        if ra is None or rb is None:
            continue
        p4_parts.append(abs(ra - rb) <= 0.10)
    verdicts["IG-P4"] = ("HELD" if p4_parts and all(p4_parts)
                         else "MISSED" if p4_parts else "NOT_EVALUABLE")
    verdicts["IG-P5"] = ("FENCE HELD: animal reported as counts only "
                          "per convention (graded frames / graded "
                          "cuboids / hits); no class rate, no recovery "
                          "claim")
    p6 = True
    for cname in ("Car", "Pedestrian", "Cyclist"):
        for key in ("recall_iou05", "recall_dist2m"):
            ra = a["per_class"][cname][key]
            rb = b["per_class"][cname][key]
            if ra is None or rb is None:
                continue
            if rb > ra:
                p6 = False
    verdicts["IG-P6"] = "HELD" if p6 else "MISSED (reversal = a finding)"
    k1 = (car_a["recall_iou05"] is not None
          and abs(car_a["recall_iou05"] - RUN0["car_iou_x255"]) <= 0.03
          and ped_a["recall_dist2m"] is not None
          and abs(ped_a["recall_dist2m"] - RUN0["ped_dist_x255"]) <= 0.03)
    kills = {
        "K-IG-1": ("clear" if k1 else
                   "FIRED: in-run x255 fails to reproduce Run 0 within "
                   "+/-0.03 (Car IoU and/or Pedestrian distance) -- "
                   "seam broken, deltas void"),
        "K-IG-2": ("FIRED: test volume swing < 5% -- graded negative, "
                   "seat closes" if swing is not None and swing < 5.0
                   else "clear"),
        "K-IG-3": "clear (guards enforced by the notebook run cell: "
                  "frozen selection verified, TEST_TOUCHED written "
                  "before this script is invoked)",
    }
    return {"volume": {"x255_mean_det_per_frame_ge_010": v255,
                       "x1_mean_det_per_frame_ge_010": v1,
                       "swing_pct_below_x255": (round(swing, 2)
                                                if swing is not None
                                                else None)},
            "verdicts": verdicts, "kills": kills,
            "run0_baselines": dict(RUN0),
            "run0_car_iou_source": RUN0_CAR_IOU_SOURCE}


def assemble_summary(by_conv_counts):
    by_conv = {c: finalize(cnt) for c, cnt in by_conv_counts.items()}
    ev = evaluate_verdicts(by_conv)
    return {"build": "bib-intensity-grade (Arm 9 Seat 1(b))",
            "per_convention": by_conv, **ev}


# ================================================================
# Seat-side data loading (ZIP-aware) + the detector pass
# ================================================================
def list_bins(cadc_root, date, drive):
    bdir = os.path.join(cadc_root, date, drive, "labeled",
                        "lidar_points", "data")
    if os.path.isdir(bdir):
        return sorted(os.listdir(bdir))
    import zipfile
    zpath = os.path.join(cadc_root, date, drive, "labeled.zip")
    if not os.path.isfile(zpath):
        stop("CADC_INCOMPLETE")
    with zipfile.ZipFile(zpath) as z:
        return sorted(os.path.basename(n) for n in z.namelist()
                      if n.startswith("labeled/lidar_points/data/")
                      and n.endswith(".bin"))


def load_points(cadc_root, date, drive, bname):
    path = os.path.join(cadc_root, date, drive, "labeled",
                        "lidar_points", "data", bname)
    if os.path.isfile(path):
        return np.fromfile(path, dtype=np.float32).reshape(-1, 4)
    import zipfile
    zpath = os.path.join(cadc_root, date, drive, "labeled.zip")
    with zipfile.ZipFile(zpath) as z:
        raw = z.read("labeled/lidar_points/data/" + bname)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 4)


def load_annotations(cadc_root, date, drive):
    path = os.path.join(cadc_root, date, drive, "3d_ann.json")
    if os.path.isfile(path):
        with open(path) as f:
            return json.load(f)
    import zipfile
    zpath = os.path.join(cadc_root, date, drive, "labeled.zip")
    if os.path.isfile(zpath):
        with zipfile.ZipFile(zpath) as z:
            names = [n for n in z.namelist() if n.endswith("3d_ann.json")]
            if names:
                return json.loads(z.read(names[0]).decode("utf-8"))
    stop("CADC_INCOMPLETE")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cadc-root", required=True)
    ap.add_argument("--weights", required=True,
                    help="the ONNX model path (Run 0's checkpoint)")
    ap.add_argument("--gap-module", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--conventions", default="x255,x1")
    ap.add_argument("--partition", default="test",
                    help="only 'test' is gradable by this seat")
    args = ap.parse_args()

    if args.partition != "test":
        stop("NON_TEST_PARTITION_REFUSED")
    if not os.path.isdir(args.cadc_root):
        stop("CADC_INCOMPLETE")
    if not os.path.isfile(args.weights):
        stop("WEIGHTS_NOT_FOUND")
    os.makedirs(args.out_dir, exist_ok=True)
    partial_dir = os.path.join(args.out_dir, "partials")
    os.makedirs(partial_dir, exist_ok=True)

    gap = load_gap_module(args.gap_module)

    # --- model pin (gap's constants are the pin of record) ----------
    data = open(args.weights, "rb").read()
    got = hashlib.sha256(data).hexdigest()
    if len(data) != gap.MODEL_BYTES or got != gap.MODEL_SHA256:
        stop("MODEL_PIN_MISMATCH")
    print("PIN OK", len(data), got[:12], flush=True)

    import onnxruntime as ort
    ort_path = os.path.join(args.out_dir, "pointpillar_ort.onnx")
    repair_info = gap.repair_model_for_ort(args.weights, ort_path)
    print("repair:", repair_info, flush=True)
    session = ort.InferenceSession(ort_path,
                                   providers=["CPUExecutionProvider"])
    print("execution provider:", session.get_providers(), flush=True)

    def run_frame(points):
        voxels, voxel_idxs, voxel_num, _nv, _cap = gap.voxelize(points)
        cls_p, box_p, dir_p = session.run(
            None, {"voxels": voxels, "voxel_idxs": voxel_idxs,
                   "voxel_num": voxel_num})
        cand = gap.decode(cls_p, box_p, dir_p)
        kept_all = gap.nms(cand)
        kept = (kept_all[kept_all[:, 8] >= REPORT_THRESH]
                if len(kept_all) else kept_all)
        return kept_all, kept

    rows = list(csv.DictReader(open(args.manifest)))
    test = [r for r in rows if r["partition"] == "test"]
    print("test drives in scope: %d" % len(test), flush=True)

    conventions = [c.strip() for c in args.conventions.split(",")
                   if c.strip()]
    by_conv_counts = {}
    for conv in conventions:
        partials = []
        for r in test:
            date, drive = r["date"], r["drive"]
            ppath = os.path.join(partial_dir,
                                 "%s_%s_%s.json" % (conv, date, drive))
            if os.path.isfile(ppath):
                with open(ppath) as f:
                    part = json.load(f)
                if part.get("complete"):
                    print("[%s %s/%s] partial present, skipping"
                          % (conv, date, drive), flush=True)
                    partials.append(part["counts"])
                    continue
            ann = load_annotations(args.cadc_root, date, drive)
            bins = list_bins(args.cadc_root, date, drive)
            if len(bins) != len(ann):
                stop("CADC_INCOMPLETE")
            is_animal = (date == ANIMAL_DATE and drive == ANIMAL_DRIVE)
            det_frames, ann_frames = [], []
            for frame, bname in zip(ann, bins):
                points = load_points(args.cadc_root, date, drive,
                                     bname).copy()
                # the ONLY change between passes: the convention,
                # applied to the intensity channel before voxelize
                points[:, 3] = apply_convention(points[:, 3], conv)
                kept_all, kept = run_frame(points)
                det_frames.append({"kept_all": kept_all, "kept": kept})
                ann_frames.append({"cuboids": frame["cuboids"],
                                   "is_animal_drive": is_animal})
            counts = grade_frames(det_frames, ann_frames, gap)
            with open(ppath, "w") as f:
                json.dump({"convention": conv, "date": date,
                           "drive": drive, "complete": True,
                           "counts": counts}, f, indent=1)
            partials.append(counts)
            print("[%s %s/%s] graded: %d frames"
                  % (conv, date, drive, counts["n_frames"]), flush=True)
        by_conv_counts[conv] = aggregate_counts(partials)

    summary = assemble_summary(by_conv_counts)
    summary["guard_state"] = {
        "partition_graded": "test (only)",
        "drives": ["%s/%s" % (r["date"], r["drive"]) for r in test],
        "model_pin": "verified against gap constants (bytes + sha256)",
        "repair": repair_info}
    out_path = os.path.join(args.out_dir, "intensity-grade-summary.json")
    with open(out_path, "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))
    print("SUMMARY WRITTEN", out_path)


if __name__ == "__main__":
    main()
