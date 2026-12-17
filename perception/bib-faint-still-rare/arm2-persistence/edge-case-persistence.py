#!/usr/bin/env python3
"""Arm 2 — PERSISTENCE: a k-of-n evidence rule over the pinned
detector's sub-threshold stream, graded as a delta from the
per-frame baseline on the frozen CADC test partition.

Design + predictions: edge-case-persistence-build-note.md.
The detector pipeline is imported from the Arm 1 build
(files/edge-case-gap/edge-case-gap.py), whose carried code was
AST-verified verbatim against lidar-cap-fix.ipynb — one source of
truth for the machinery.

Modes:
  --measure-gate   print per-frame cuboid centre-displacement
                   percentiles over the test drives (annotations
                   only); the association gate is set from this,
                   before the run, and recorded in the build note.
  (default)        run the arm with --gate G (metres), --k, --n.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import platform
import sys
import time

import numpy as np

T0 = time.perf_counter()


def say(*a):
    print(*a, flush=True)


_spec = importlib.util.spec_from_file_location(
    "gap", os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "..", "edge-case-gap", "edge-case-gap.py"))
gap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gap)

FLOOR = 0.10          # sub-threshold stream floor (the decode floor)
DEATH = 3             # track dies after 3 consecutive misses


def load_session(model_path, out_dir):
    import onnxruntime as ort
    data = open(model_path, "rb").read()
    assert len(data) == gap.MODEL_BYTES and \
        hashlib.sha256(data).hexdigest() == gap.MODEL_SHA256, \
        "model pin mismatch"
    ort_path = os.path.join(out_dir, "pointpillar_ort.onnx")
    info = gap.repair_model_for_ort(model_path, ort_path)
    return ort.InferenceSession(ort_path, providers=["CPUExecutionProvider"]), info


def frame_candidates(session, points):
    """All NMS survivors at the decode floor, (x,y,z,dx,dy,dz,yaw,
    class_id, score) — the sub-threshold stream plus detections."""
    voxels, voxel_idxs, voxel_num, _nv, _cap = gap.voxelize(points)
    cls_p, box_p, dir_p = session.run(
        None, {"voxels": voxels, "voxel_idxs": voxel_idxs,
               "voxel_num": voxel_num})
    cand = gap.decode(cls_p, box_p, dir_p)
    kept = gap.nms(cand)
    return kept


class Track:
    __slots__ = ("cls", "obs", "missed", "promoted", "first_frame",
                 "promotion_frame")

    def __init__(self, cls, frame, box):
        self.cls = cls
        self.obs = [(frame, box)]      # (frame, box row)
        self.missed = 0
        self.promoted = False
        self.first_frame = frame
        self.promotion_frame = None

    def last_box(self):
        return self.obs[-1][1]

    def count_in_window(self, frame, n):
        return sum(1 for f, _ in self.obs if frame - f < n)


def run_drive(session, ann, lidar_dir, gate_m, k, n):
    """Returns per-frame final detection sets for (baseline, arm),
    plus the animal stream record for drive 0079."""
    bins = sorted(os.listdir(lidar_dir))
    assert len(bins) == len(ann)
    tracks = {c: [] for c in range(3)}   # per-class live tracks
    latencies = {c: [] for c in range(3)}
    baseline_frames, arm_frames, animal_stream = [], [], []
    for fi, (frame, bname) in enumerate(zip(ann, bins)):
        points = np.fromfile(os.path.join(lidar_dir, bname),
                             dtype=np.float32).reshape(-1, 4)
        cand = frame_candidates(session, points)
        base = (cand[cand[:, 8] >= gap.REPORT_THRESH]
                if len(cand) else cand)
        baseline_frames.append(base)
        # --- associate sub-threshold + detection stream -----------
        emitted = []
        for cid in range(3):
            stream = cand[cand[:, 7] == cid] if len(cand) else cand
            live = tracks[cid]
            used_t = set()
            if len(stream):
                order = np.argsort(-stream[:, 8], kind="stable")
                for oi in order:
                    box = stream[oi]
                    best, best_d = None, None
                    for ti, tr in enumerate(live):
                        if ti in used_t or tr.missed >= DEATH:
                            continue
                        lb = tr.last_box()
                        d = float(np.hypot(box[0] - lb[0], box[1] - lb[1]))
                        if d <= gate_m and (best_d is None or d < best_d):
                            best, best_d = ti, d
                    if best is not None:
                        live[best].obs.append((fi, box))
                        live[best].missed = 0
                        used_t.add(best)
                    else:
                        live.append(Track(cid, fi, box))
                        used_t.add(len(live) - 1)
            for ti, tr in enumerate(live):
                if ti not in used_t and (not live[ti].obs or live[ti].obs[-1][0] != fi):
                    tr.missed += 1
            # promotion + emission
            for tr in live:
                if not tr.promoted and tr.count_in_window(fi, n) >= k:
                    tr.promoted = True
                    tr.promotion_frame = fi
                    latencies[cid].append(fi - tr.first_frame)
                if tr.promoted and tr.obs and tr.obs[-1][0] == fi:
                    emitted.append(tr.obs[-1][1])
            tracks[cid] = [tr for tr in live if tr.missed < DEATH]
        arm_set = list(base) + [e for e in emitted
                                if e[8] < gap.REPORT_THRESH]
        arm_frames.append(np.array(arm_set, dtype=np.float64)
                          if arm_set else np.zeros((0, 9)))
        # animal stream record (0079 only; caller filters)
        animal_stream.append(cand)
    return baseline_frames, arm_frames, animal_stream, latencies


def grade(det_frames, test_rows, data_root):
    """Mirror of Arm 1's grading for one detection-set stream.
    Returns (per_class_totals, precision, animal_rows)."""
    def new_stat():
        return {"vis": 0, "tp_iou": 0, "tp_dist": 0, "tp_any": 0}
    stats = {}
    det_fp = {c: 0 for c in gap.CLASS_NAMES}
    det_n = {c: 0 for c in gap.CLASS_NAMES}
    det_tp = {c: 0 for c in gap.CLASS_NAMES}
    animal_rows = []
    fi_global = 0
    for r in test_rows:
        date, drive = r["date"], r["drive"]
        ddir = os.path.join(data_root, date, drive)
        ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
        for fi, frame in enumerate(ann):
            kept = det_frames[fi_global]
            fi_global += 1
            cubs = frame["cuboids"]
            cboxes = [gap.cuboid_box(c) for c in cubs]
            tgt = [ci for ci, c in enumerate(cubs)
                   if c.get("points_count", 0) > 0
                   and gap.in_range(cboxes[ci][0], cboxes[ci][1])]
            flags = {"iou": set(), "dist": set(), "any": set()}
            if len(kept) and tgt:
                mc, _ = gap.greedy_match_det(kept, kept[:, 8],
                                             [cboxes[ci] for ci in tgt],
                                             ("dist", 2.0))
                flags["any"] = {tgt[i] for i in mc}
            for cname in gap.CLASS_NAMES:
                cid = gap.CLASS_NAMES.index(cname)
                group = [ci for ci in tgt
                         if gap.DET_FOR_CADC.get(cubs[ci]["label"]) == cname]
                if not group:
                    continue
                sel = kept[kept[:, 7] == cid] if len(kept) else kept
                if not len(sel):
                    continue
                gb = [cboxes[ci] for ci in group]
                mc, _ = gap.greedy_match_det(sel, sel[:, 8], gb, ("iou", 0.5))
                flags["iou"] |= {group[i] for i in mc}
                mc, _ = gap.greedy_match_det(sel, sel[:, 8], gb, ("dist", 2.0))
                flags["dist"] |= {group[i] for i in mc}
            for ci in tgt:
                cls = cubs[ci]["label"]
                st = stats.setdefault(cls, new_stat())
                st["vis"] += 1
                if ci in flags["iou"]:
                    st["tp_iou"] += 1
                if ci in flags["dist"]:
                    st["tp_dist"] += 1
                if ci in flags["any"]:
                    st["tp_any"] += 1
                if date == "2019_02_27" and drive == "0079" and cls == "Animals":
                    animal_rows.append({
                        "frame": fi,
                        "points_count": int(cubs[ci].get("points_count", 0)),
                        "hit_2m": ci in flags["any"]})
            for cid, cname in enumerate(gap.CLASS_NAMES):
                sel = kept[kept[:, 7] == cid] if len(kept) else kept
                if not len(sel):
                    continue
                det_n[cname] += len(sel)
                targets = [cboxes[ci] for ci, c in enumerate(cubs)
                           if gap.DET_FOR_CADC.get(c["label"]) == cname
                           and gap.in_range(cboxes[ci][0], cboxes[ci][1])]
                if targets:
                    _, used_d = gap.greedy_match_det(sel, sel[:, 8], targets, ("iou", 0.5))
                    det_fp[cname] += len(sel) - len(used_d)
                    det_tp[cname] += len(used_d)
                else:
                    det_fp[cname] += len(sel)
    return stats, det_n, det_fp, det_tp, animal_rows


def measure_gate(test_rows, data_root):
    disps = []
    for r in test_rows:
        ann = json.load(open(os.path.join(
            data_root, r["date"], r["drive"], "3d_ann.json")))
        prev = {}
        for frame in ann:
            cur = {}
            for cub in frame["cuboids"]:
                if cub.get("points_count", 0) > 0:
                    cur[cub["uuid"]] = (cub["position"]["x"],
                                        cub["position"]["y"])
            for u, xy in cur.items():
                if u in prev:
                    disps.append(float(np.hypot(xy[0] - prev[u][0],
                                                xy[1] - prev[u][1])))
            prev = cur
    disps = np.array(disps)
    return {"n_pairs": int(len(disps)),
            "p50": round(float(np.percentile(disps, 50)), 3),
            "p90": round(float(np.percentile(disps, 90)), 3),
            "p99": round(float(np.percentile(disps, 99)), 3),
            "max": round(float(disps.max()), 3)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--data-root", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--model", default=os.path.expanduser(
        "~/workspace/goals/motion-planning-learning-portfolio/"
        "hidden_files/lidar-sequence-scratch/pointpillar.onnx"))
    ap.add_argument("--gate", type=float, default=None)
    ap.add_argument("--k", type=int, default=3)
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--measure-gate", action="store_true")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    rows = list(csv.DictReader(open(args.manifest)))
    test = [r for r in rows if r["partition"] == "test"]
    say(f"test drives: {len(test)}")

    if args.measure_gate:
        res = measure_gate(test, args.data_root)
        say("GATE MEASUREMENT (per-frame centre displacement, "
            "LiDAR-visible cuboids, consecutive frames):")
        say(json.dumps(res, indent=1))
        return
    assert args.gate is not None, "--gate is required for the run"

    session, repair_info = load_session(args.model, args.out_dir)
    base_all, arm_all = [], []
    lat_all = {c: [] for c in range(3)}
    animal_cand = {}
    # per-drive checkpointing (CR-P3): a VM replacement must not cost
    # the whole run; state is pickled after every drive and resumed.
    import pickle
    ckpt_path = os.path.join(args.out_dir, "checkpoint.pkl")
    done_keys = []
    if os.path.exists(ckpt_path):
        with open(ckpt_path, "rb") as fh:
            st = pickle.load(fh)
        done_keys = st["done_keys"]
        base_all, arm_all = st["base_all"], st["arm_all"]
        lat_all = {int(c): v for c, v in st["lat_all"].items()}
        animal_cand = {int(fi): v for fi, v in st["animal_cand"].items()}
        say(f"resumed checkpoint: {len(done_keys)} drives done")
    for r in test:
        date, drive = r["date"], r["drive"]
        if (date, drive) in done_keys:
            continue
        ddir = os.path.join(args.data_root, date, drive)
        ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
        lidar_dir = os.path.join(ddir, "labeled", "lidar_points", "data")
        b, a, cand, lat = run_drive(session, ann, lidar_dir,
                                    args.gate, args.k, args.n)
        base_all.extend(b)
        arm_all.extend(a)
        for c in range(3):
            lat_all[c].extend(lat[c])
        if (date, drive) == ("2019_02_27", "0079"):
            animal_cand = {fi: cand[fi] for fi in range(len(ann))}
        done_keys.append((date, drive))
        with open(ckpt_path + ".tmp", "wb") as fh:
            pickle.dump({"done_keys": done_keys, "base_all": base_all,
                         "arm_all": arm_all, "lat_all": lat_all,
                         "animal_cand": animal_cand}, fh)
        os.replace(ckpt_path + ".tmp", ckpt_path)
        say(f"[{date}/{drive}] done")

    out = {"build": "edge-case-persistence (Arm 2)",
           "machine": platform.platform(),
           "python": sys.version.split()[0],
           "gate_m": args.gate, "k": args.k, "n": args.n,
           "manifest_sha256": hashlib.sha256(
               open(args.manifest, "rb").read()).hexdigest(),
           "repair": repair_info}
    for name, frames in (("baseline", base_all), ("arm", arm_all)):
        stats, det_n, det_fp, det_tp, animal_rows = grade(
            frames, test, args.data_root)
        per_class = {}
        for cls, st in sorted(stats.items()):
            per_class[cls] = {
                "cuboids_visible_in_range": st["vis"],
                "recall_iou05": round(st["tp_iou"] / st["vis"], 4) if st["vis"] else None,
                "recall_dist2m": round(st["tp_dist"] / st["vis"], 4) if st["vis"] else None,
                "anyclass_recall_dist2m": round(st["tp_any"] / st["vis"], 4) if st["vis"] else None}
        prec = {c: (round(det_tp[c] / (det_tp[c] + det_fp[c]), 4)
                    if det_tp[c] + det_fp[c] else None)
                for c in gap.CLASS_NAMES}
        out[name] = {"per_class": per_class, "precision_iou05": prec,
                     "detections": det_n}
        if name == "arm":
            out["animal_hits"] = animal_rows
    out["promotion_latency_frames"] = {
        gap.CLASS_NAMES[c]: {
            "n_promoted": len(lat_all[c]),
            "median": (float(np.median(lat_all[c])) if lat_all[c] else None),
            "p90": (float(np.percentile(lat_all[c], 90))
                    if lat_all[c] else None)}
        for c in range(3)}
    # animal sub-threshold stream contents
    stream_rows = []
    ann79_path = os.path.join(args.data_root, "2019_02_27", "0079",
                              "3d_ann.json")
    ann79 = (json.load(open(ann79_path)) if os.path.exists(ann79_path)
             else [])
    for fi, frame in enumerate(ann79):
        for cub in frame["cuboids"]:
            if cub["label"] != "Animals":
                continue
            cand = animal_cand.get(fi, np.zeros((0, 9)))
            near = 0
            best = None
            if len(cand):
                d = np.hypot(cand[:, 0] - cub["position"]["x"],
                             cand[:, 1] - cub["position"]["y"])
                near = int(np.sum(d <= 2.0))
                if near:
                    best = round(float(cand[d <= 2.0][:, 8].max()), 3)
            stream_rows.append({"frame": fi,
                                "points_count": int(cub.get("points_count", 0)),
                                "candidates_within_2m": near,
                                "best_score_within_2m": best})
    out["animal_stream"] = stream_rows
    out["total_wall_s"] = round(time.perf_counter() - T0, 1)
    with open(os.path.join(args.out_dir,
                           "edge-case-persistence-summary.json"), "w") as f:
        json.dump(out, f, indent=1)
    say("SUMMARY WRITTEN")


if __name__ == "__main__":
    main()
