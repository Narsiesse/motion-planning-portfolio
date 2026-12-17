"""Arm 8 TRANSFER runner: Run 0 zero-shot control + grading.

Modes:
  check  - build-time convention check (build note section 1): 20 val
           frames under intensity x255 (primary) vs x1; report only.
  infer  - per-drive inference over a manifest partition, detections
           stored per drive at >=0.10 post-NMS (checkpointed: a drive
           with a done-marker is skipped on relaunch).
  grade  - Arm 1 grading protocol (verbatim-carried functions) over
           stored detections at the 0.30 reporting threshold, with the
           build note section 3 class mapping + declared secondary
           groups (TruckGroup, BusGroup).

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse - assistance labelled openly, per his standing rule.

CALIB VARIANT (Dec 1, 2026): verbatim copy of Arm 8's run_transfer.py
with ONLY these changes, each marked CALIB in place:
  (1) paths: WEIGHTS / MANIFEST resolve inside this package folder;
      DATA_ROOT comes from the CADC_ROOT environment variable
      (default C:\\content\\cadc, the Lane 1 PC tree);
  (2) load_points / the infer bin listing fall back to reading the
      per-drive labeled.zip when the extracted lidar tree is absent
      (the PC tree carries labeled.zip per drive, as Lane 1 read it).
No grading, matching, threshold or mapping code is changed.
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pp_model  # noqa: E402

# CALIB (1): package-relative paths; CADC root from the environment.
_PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEIGHTS = os.path.join(_PKG, "weights", "model.safetensors")
MANIFEST = os.path.join(_PKG, "edge-case-freeze-manifest-nov27.csv")
DATA_ROOT = os.environ.get("CADC_ROOT", r"C:\content\cadc")
REPORT_THRESH = 0.30

# Arm 1 grading fence (Arm 1 protocol, verbatim): x [0, 69.12),
# y [-39.68, 39.68)
RANGE_X = (0.0, 69.12)
RANGE_Y = (-39.68, 39.68)

# Build note section 3 mapping (frozen).
# group name -> (detector class indices, CADC labels, named?)
GROUPS = {
    "Car": ([0], ["Car"], True),
    "Pedestrian": ([8], ["Pedestrian", "Pedestrian With Object"], True),
    "Cyclist": ([7], ["Bicycle"], True),
    "TruckGroup": ([1, 2, 4], ["Truck"], False),
    "BusGroup": ([3], ["Bus"], False),
}
DET_FOR_CADC = {}
for _g, (_dets, _labs, _n) in GROUPS.items():
    for _lab in _labs:
        DET_FOR_CADC[_lab] = _g


# ================================================================
# Carried verbatim from Arm 1 (files/edge-case-gap/edge-case-gap.py):
# cuboid_box, in_range, greedy_match_det. bev_iou is carried in
# pp_model (also verbatim from Arm 1).
# ================================================================
def cuboid_box(cub):
    p, d = cub["position"], cub["dimensions"]
    return np.array([p["x"], p["y"], p["z"], d["y"], d["x"], d["z"],
                     cub["yaw"]], dtype=np.float64)


def in_range(x, y):
    return (RANGE_X[0] <= x < RANGE_X[1]) and (RANGE_Y[0] <= y < RANGE_Y[1])


def greedy_match_det(det_boxes, det_scores, cub_boxes, gate):
    order = np.argsort(-det_scores, kind="stable")
    used_c = set()
    used_d = set()
    for di in order:
        best, best_v = None, None
        for ci, cb in enumerate(cub_boxes):
            if ci in used_c:
                continue
            if gate[0] == "iou":
                v = pp_model.bev_iou(det_boxes[di], cb)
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


def load_points(date, drive, bname):
    path = os.path.join(DATA_ROOT, date, drive, "labeled",
                        "lidar_points", "data", bname)
    if os.path.isfile(path):
        return np.fromfile(path, dtype=np.float32).reshape(-1, 4)
    # CALIB (2): fall back to the per-drive labeled.zip (PC tree form).
    import zipfile
    zpath = os.path.join(DATA_ROOT, date, drive, "labeled.zip")
    with zipfile.ZipFile(zpath) as z:
        raw = z.read("labeled/lidar_points/data/" + bname)
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 4)


def list_bins(date, drive):
    """Lidar bin filenames for a drive, from the extracted tree if
    present, else from labeled.zip (CALIB (2))."""
    bdir = os.path.join(DATA_ROOT, date, drive, "labeled",
                        "lidar_points", "data")
    if os.path.isdir(bdir):
        return sorted(os.listdir(bdir))
    import zipfile
    zpath = os.path.join(DATA_ROOT, date, drive, "labeled.zip")
    with zipfile.ZipFile(zpath) as z:
        return sorted(os.path.basename(n) for n in z.namelist()
                      if n.startswith("labeled/lidar_points/data/")
                      and n.endswith(".bin"))


def make_input(points, intensity_scale):
    out = np.zeros((len(points), 5), dtype=np.float32)
    out[:, :3] = points[:, :3]
    out[:, 3] = points[:, 3] * intensity_scale
    out[:, 4] = 0.0
    return out


def run_one_frame(model, points, intensity_scale):
    import torch
    inp = make_input(points, intensity_scale)
    voxels, indices, num_points = pp_model.hard_voxelize(inp)
    with torch.no_grad():
        out = model(torch.from_numpy(voxels),
                    torch.from_numpy(num_points),
                    torch.from_numpy(indices))
        boxes, scores, labels = model.head.decode(out)
    return pp_model.postprocess(boxes, scores, labels)


def partition_drives(partition):
    rows = list(csv.DictReader(open(MANIFEST)))
    return [r for r in rows if r["partition"] == partition]


def mode_check(args):
    import torch
    torch.set_num_threads(4)
    model, rep = pp_model.load_model(WEIGHTS)
    print("LOAD REPORT:", json.dumps(rep), flush=True)
    drives = partition_drives("val")[:2]
    frames = []
    for r in drives:
        ddir = os.path.join(DATA_ROOT, r["date"], r["drive"])
        bins = list_bins(r["date"], r["drive"])  # CALIB (2)
        for b in bins:
            frames.append((r["date"], r["drive"], b))
    frames = frames[:20]
    for scale, name in [(255.0, "x255"), (1.0, "x1")]:
        counts = []
        t0 = time.perf_counter()
        for date, drive, b in frames:
            det = run_one_frame(model, load_points(date, drive, b), scale)
            counts.append(len(det))
        dt = time.perf_counter() - t0
        print(f"CHECK {name}: frames={len(frames)} "
              f"mean_det_per_frame={np.mean(counts):.2f} "
              f"total={int(np.sum(counts))} wall={dt:.1f}s "
              f"per_frame={dt/len(frames):.2f}s", flush=True)


def weights_path(args):
    return getattr(args, "weights", None) or WEIGHTS


def mode_infer(args):
    import torch
    torch.set_num_threads(4)
    model, rep = pp_model.load_model(weights_path(args))
    print("LOAD REPORT:", json.dumps(rep), flush=True)
    out_dir = os.path.join(args.out_dir, "detections")
    os.makedirs(out_dir, exist_ok=True)
    drives = partition_drives(args.partition)
    if args.drives:
        want = set(args.drives.split(","))
        drives = [r for r in drives
                  if f"{r['date']}/{r['drive']}" in want]
    for r in drives:
        tag = f"{r['date']}_{r['drive']}"
        done = os.path.join(out_dir, tag + ".done")
        if os.path.exists(done):
            print(f"[{tag}] already done, skipping", flush=True)
            continue
        ddir = os.path.join(DATA_ROOT, r["date"], r["drive"])
        ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
        bins = list_bins(r["date"], r["drive"])  # CALIB (2) [AUDIT PATCH Dec 3: was list_bins(date, drive) -- date/drive unbound in mode_infer, NameError on first drive]
        assert len(bins) == len(ann), \
            f"{tag}: bins {len(bins)} != frames {len(ann)}"
        dets = []
        t0 = time.perf_counter()
        for fi, b in enumerate(bins):
            det = run_one_frame(
                model, load_points(r["date"], r["drive"], b), 255.0)
            dets.append(det)
            if (fi + 1) % 25 == 0:
                print(f"[{tag}] {fi+1}/{len(bins)} frames, "
                      f"{time.perf_counter()-t0:.0f}s", flush=True)
        np.savez_compressed(
            os.path.join(out_dir, tag + ".npz"),
            **{f"f{i}": d for i, d in enumerate(dets)})
        with open(done, "w") as f:
            f.write(f"frames={len(dets)} "
                    f"wall_s={time.perf_counter()-t0:.1f}\n")
        print(f"[{tag}] DONE {len(dets)} frames "
              f"{time.perf_counter()-t0:.0f}s", flush=True)


def mode_grade(args):
    drives = partition_drives(args.partition)
    det_dir = os.path.join(args.out_dir, "detections")
    group_names = list(GROUPS.keys())

    def new_stat():
        return {"cub_vis_range": 0, "cub_ann_range": 0, "cub_all": 0,
                "det_tp_iou": 0, "det_tp_dist": 0, "any_tp_dist": 0}

    stats = {}
    det_fp = {g: 0 for g in group_names}
    det_n = {g: 0 for g in group_names}
    animal_frames = []
    total_frames = 0
    det_per_frame = []

    for r in drives:
        date, drive = r["date"], r["drive"]
        tag = f"{date}_{drive}"
        ddir = os.path.join(DATA_ROOT, date, drive)
        ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
        z = np.load(os.path.join(det_dir, tag + ".npz"))
        assert len(z.files) == len(ann), \
            f"{tag}: stored frames {len(z.files)} != ann {len(ann)}"
        for fi, frame in enumerate(ann):
            total_frames += 1
            stored = z[f"f{fi}"]
            kept = stored[stored[:, 8] >= REPORT_THRESH] \
                if len(stored) else stored
            det_per_frame.append(len(kept))
            cubs = frame["cuboids"]
            cboxes = [cuboid_box(c) for c in cubs]
            tgt = [ci for ci, c in enumerate(cubs)
                   if c.get("points_count", 0) > 0
                   and in_range(cboxes[ci][0], cboxes[ci][1])]
            flags = {"iou": set(), "dist": set(), "any": set()}
            if len(kept) and tgt:
                mc, _ = greedy_match_det(
                    kept, kept[:, 8], [cboxes[ci] for ci in tgt],
                    ("dist", 2.0))
                flags["any"] = {tgt[i] for i in mc}
            for gname in group_names:
                det_ids, _labs, _named = GROUPS[gname]
                group = [ci for ci in tgt
                         if DET_FOR_CADC.get(cubs[ci]["label"]) == gname]
                if not group:
                    continue
                sel = kept[np.isin(kept[:, 7], det_ids)] \
                    if len(kept) else kept
                if not len(sel):
                    continue
                gboxes = [cboxes[ci] for ci in group]
                mc, _ = greedy_match_det(sel, sel[:, 8], gboxes,
                                         ("iou", 0.5))
                flags["iou"] |= {group[i] for i in mc}
                mc, _ = greedy_match_det(sel, sel[:, 8], gboxes,
                                         ("dist", 2.0))
                flags["dist"] |= {group[i] for i in mc}
            for ci, cub in enumerate(cubs):
                cls = cub["label"]
                key = (cls, date)
                st = stats.setdefault(key, new_stat())
                st["cub_all"] += 1
                cb = cboxes[ci]
                if date == "2019_02_27" and drive == "0079" \
                        and cls == "Animals":
                    vis_rng = (cub.get("points_count", 0) > 0
                               and in_range(cb[0], cb[1]))
                    animal_frames.append({
                        "frame": fi,
                        "points_count": int(cub.get("points_count", 0)),
                        "in_range": bool(in_range(cb[0], cb[1])),
                        "det_any_hit_2m": (ci in flags["any"])
                        if vis_rng else None})
                if not in_range(cb[0], cb[1]):
                    continue
                st["cub_ann_range"] += 1
                if cub.get("points_count", 0) <= 0:
                    continue
                st["cub_vis_range"] += 1
                if ci in flags["iou"]:
                    st["det_tp_iou"] += 1
                if ci in flags["dist"]:
                    st["det_tp_dist"] += 1
                if ci in flags["any"]:
                    st["any_tp_dist"] += 1
            for gname in group_names:
                det_ids, _labs, _named = GROUPS[gname]
                sel = kept[np.isin(kept[:, 7], det_ids)] \
                    if len(kept) else kept
                if not len(sel):
                    continue
                det_n[gname] += len(sel)
                targets = [cboxes[ci] for ci, c in enumerate(cubs)
                           if DET_FOR_CADC.get(c["label"]) == gname
                           and in_range(cboxes[ci][0], cboxes[ci][1])]
                if targets:
                    _, used_d = greedy_match_det(sel, sel[:, 8], targets,
                                                 ("iou", 0.5))
                    det_fp[gname] += len(sel) - len(used_d)
                else:
                    det_fp[gname] += len(sel)
        print(f"[{date}/{drive}] graded ({total_frames} cumulative)",
              flush=True)

    def recall(num, den):
        return round(num / den, 4) if den else None

    per_class = {}
    for (cls, date), st in sorted(stats.items()):
        e = per_class.setdefault(cls, {"by_date": {}})
        e["by_date"][date] = {
            "cuboids_visible_in_range": st["cub_vis_range"],
            "cuboids_annotated_in_range": st["cub_ann_range"],
            "cuboids_all": st["cub_all"],
            "det_recall_iou05": recall(st["det_tp_iou"],
                                       st["cub_vis_range"]),
            "det_recall_dist2m": recall(st["det_tp_dist"],
                                        st["cub_vis_range"]),
            "det_anyclass_recall_dist2m": recall(st["any_tp_dist"],
                                                 st["cub_vis_range"])}
    for cls, e in per_class.items():
        tot = new_stat()
        for (c2, _d), st in stats.items():
            if c2 == cls:
                for k in tot:
                    tot[k] += st.get(k, 0)
        e["total"] = {
            "cuboids_visible_in_range": tot["cub_vis_range"],
            "cuboids_annotated_in_range": tot["cub_ann_range"],
            "cuboids_all": tot["cub_all"],
            "det_recall_iou05": recall(tot["det_tp_iou"],
                                       tot["cub_vis_range"]),
            "det_recall_dist2m": recall(tot["det_tp_dist"],
                                        tot["cub_vis_range"]),
            "det_anyclass_recall_dist2m": recall(tot["any_tp_dist"],
                                                 tot["cub_vis_range"])}
    precision = {}
    for gname in group_names:
        _d, labs, _n = GROUPS[gname]
        tp = sum(st["det_tp_iou"] for (cls, _), st in stats.items()
                 if cls in labs)
        precision[gname] = {
            "detections": det_n[gname], "tp_iou05": tp,
            "fp_iou05": det_fp[gname],
            "precision_iou05": recall(tp, tp + det_fp[gname])}
    graded_animal = [a for a in animal_frames
                     if a["det_any_hit_2m"] is not None]
    summary = {
        "build": "edge-case-transfer Run 0 (zero-shot control)",
        "partition": args.partition,
        "manifest_sha256": hashlib.sha256(
            open(MANIFEST, "rb").read()).hexdigest(),
        "weights_sha256": hashlib.sha256(
            open(weights_path(args), "rb").read()).hexdigest(),
        "frames_graded": total_frames,
        "mean_detections_per_frame_ge_030":
            round(float(np.mean(det_per_frame)), 3) if det_per_frame
            else None,
        "per_class": per_class,
        "detector_precision_groups": precision,
        "animal_case_study_0079": animal_frames,
        "animal_graded_frames": len(graded_animal),
        "animal_det_hits": int(sum(1 for a in graded_animal
                                   if a["det_any_hit_2m"])),
    }
    out_path = os.path.join(
        args.out_dir,
        f"transfer-{args.tag}-{args.partition}-summary.json")
    with open(out_path, "w") as f:
        json.dump(summary, f, indent=1)
    print("SUMMARY WRITTEN", out_path, flush=True)
    print(json.dumps({k: summary[k] for k in
                      ["frames_graded", "mean_detections_per_frame_ge_030",
                       "animal_graded_frames", "animal_det_hits"]}),
          flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["check", "infer", "grade"])
    ap.add_argument("--partition", default="test")
    ap.add_argument("--drives", default="")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--weights", default=None,
                    help="weights file override (default: base)")
    ap.add_argument("--tag", default="run0",
                    help="summary filename tag (default: run0)")
    args = ap.parse_args()
    if args.mode == "check":
        mode_check(args)
    elif args.mode == "infer":
        mode_infer(args)
    else:
        mode_grade(args)
