#!/usr/bin/env python3
"""Desk fixture for BIB Arm 9 Seat 1(b) (bib-intensity-grade-9s1b).

Runs the grading arithmetic of code/intensity_grade.py WITHOUT the
ONNX session (numpy/stdlib + Arm 1's gap module for the matching
machinery only), and re-runs the notebook's desk check + guard
self-test standalone. It NEVER executes the notebook's run cell and
never touches the real OUT_DIR -- no TEST_TOUCHED marker is created.

Checks:
  1. py_compile of intensity_grade.py and every notebook code cell.
  2. Notebook cells standalone (setup -> guards -> machinery -> desk
     check -> guard self-test), cwd = this package folder so the setup
     cell resolves the in-package manifest copy. The desk check must
     PASS and the guard self-test must PASS (it works in temp dirs).
  3. grade_frames on synthetic detection/cuboid frames reproducing the
     notebook desk-check's hand counts (Car recall 0.5 / precision 0.5;
     Pedestrian recall 1.0 / precision 0.5), plus the animal
     counts-only path on a planted 0079-style frame.
  4. Volume swing computation on planted per-convention counts.
  5. Verdict logic on planted aggregates: an all-HELD case, a MISSED
     case, a K-IG-1 trip (planted out-of-band x255 Car IoU), and a
     K-IG-2 trip (planted < 5% volume swing).

Built with AI assistance (Beulah), directed, run, and reviewed by
Narsiesse -- assistance labelled openly, per his standing rule.
"""
import json
import os
import py_compile
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import intensity_grade as ig  # noqa: E402

GAP_DEFAULT = os.path.expanduser(
    "~/workspace/goals/motion-planning-learning-portfolio/"
    "files/edge-case-gap/edge-case-gap.py")
gap = ig.load_gap_module(os.environ.get("IG_GAP_MODULE", GAP_DEFAULT))
print("gap module loaded:", gap.__file__ if hasattr(gap, "__file__")
      else "edge-case-gap.py")
print("gap pin: bytes", gap.MODEL_BYTES, "sha256", gap.MODEL_SHA256)

# ---------------------------------------------------------------- 1
py_compile.compile(os.path.join(HERE, "intensity_grade.py"),
                   doraise=True)
nb = json.load(open(os.path.join(PKG, "bib-intensity-grade.ipynb")))
cells = {c["id"]: "".join(c["source"]) for c in nb["cells"]
         if c["cell_type"] == "code"}
for cid, src in cells.items():
    if src.strip():
        compile(src, cid, "exec")
print("PY_COMPILE OK (intensity_grade.py + notebook cells)")

# ---------------------------------------------------------------- 2
os.chdir(PKG)
ns = {}
for cid in ("cell-3", "cell-4", "cell-5", "cell-6", "cell-7"):
    print("=== executing notebook %s ===" % cid)
    exec(compile(cells[cid], cid, "exec"), ns)
print("NOTEBOOK DESK CHECK + GUARD SELF-TEST OK (run cell NOT executed)")

# ---------------------------------------------------------------- 3
def det(x, y, cls_id, score, dx=3.9, dy=1.6):
    return [x, y, 0.0, dx, dy, 1.5, 0.0, float(cls_id), float(score)]


def cub(label, x, y, dx=1.6, dy=3.9, points=5):
    return {"position": {"x": x, "y": y, "z": 0.0},
            "dimensions": {"x": dx, "y": dy, "z": 1.5},
            "yaw": 0.0, "label": label, "points_count": points}


# Frame 1: the notebook desk-check's hand-count shape, in box space.
# Car GT x2 (one matched, one missed), Car FP x1; Ped GT x1 matched,
# Ped duplicate = FP. kept_all adds 6 sub-0.30 rows (volume only).
kept1 = np.array([
    det(10, 0, 0, 0.9),                       # Car TP on GT A
    det(55, 30, 0, 0.8),                      # Car FP (far)
    det(5, 5, 1, 0.7, dx=0.8, dy=0.6),        # Ped TP
    det(5, 5, 1, 0.6, dx=0.8, dy=0.6),        # Ped duplicate -> FP
])
low = np.array([det(1 + i, -20, 0, 0.15) for i in range(6)])
kept_all1 = np.vstack([kept1, low])
gts1 = [cub("Car", 10, 0), cub("Car", 30, 0),
        cub("Pedestrian", 5, 5, dx=0.6, dy=0.8)]
# Frame 2: no GT, no kept, 20 volume-only rows.
kept_all2 = np.array([det(1 + i, -20, 0, 0.15) for i in range(20)])
empty = np.zeros((0, 9))

det_frames = [{"kept_all": kept_all1, "kept": kept1},
              {"kept_all": kept_all2, "kept": empty}]
ann_frames = [{"cuboids": gts1, "is_animal_drive": False},
              {"cuboids": [], "is_animal_drive": False}]
counts = ig.grade_frames(det_frames, ann_frames, gap)
fin = ig.finalize(counts)
print("fixture per-class:", json.dumps(fin["per_class"], indent=1))
assert fin["per_class"]["Car"]["recall_iou05"] == 0.5
assert fin["per_class"]["Car"]["precision_iou05"] == 0.5
assert fin["per_class"]["Car"]["recall_dist2m"] == 0.5
assert fin["per_class"]["Pedestrian"]["recall_iou05"] == 1.0
assert fin["per_class"]["Pedestrian"]["precision_iou05"] == 0.5
assert fin["per_class"]["Pedestrian"]["recall_dist2m"] == 1.0
assert fin["mean_det_per_frame_ge_010"] == 15.0, fin
print("GRADE_FRAMES HAND COUNTS OK (Car 0.5/0.5, Ped 1.0/0.5, "
      "volume 15.0 det/frame)")

# animal counts-only path: one graded animal cuboid, one hit within 2 m
a_det = np.array([det(20.5, 10, 0, 0.9)])
a_counts = ig.grade_frames(
    [{"kept_all": a_det, "kept": a_det}],
    [{"cuboids": [cub("Animals", 20, 10, dx=1.0, dy=1.5, points=6)],
      "is_animal_drive": True}], gap)
assert a_counts["animal"] == {"graded_frames": 1, "graded_cuboids": 1,
                              "hits": 1}, a_counts["animal"]
print("ANIMAL COUNTS OK:", a_counts["animal"])

# ---------------------------------------------------------------- 4+5
def make_counts(vol_total, car, ped, cyc, truck, bus, n_frames=100):
    c = ig.empty_counts()
    c["n_frames"] = n_frames
    c["kept_all_total"] = vol_total
    for name, (n_gt, tp_i, tp_d, n_det, fp) in (
            ("Car", car), ("Pedestrian", ped), ("Cyclist", cyc)):
        c["per_class"][name] = {"n_gt": n_gt, "tp_iou": tp_i,
                                "tp_dist": tp_d, "n_det": n_det,
                                "fp_iou": fp}
    c["any_class"]["Truck"] = {"n_gt": truck[0], "tp_dist": truck[1]}
    c["any_class"]["Bus"] = {"n_gt": bus[0], "tp_dist": bus[1]}
    c["animal"] = {"graded_frames": 20, "graded_cuboids": 25, "hits": 0}
    return c


held = ig.assemble_summary({
    "x255": make_counts(15000, (1000, 470, 490, 1000, 530),
                        (1000, 160, 240, 350, 190), (100, 10, 12, 50, 40),
                        (100, 50), (100, 40)),
    "x1": make_counts(12000, (1000, 410, 430, 900, 490),
                      (1000, 110, 190, 320, 210), (100, 8, 10, 45, 37),
                      (100, 45), (100, 38))})
print("planted HELD case: swing",
      held["volume"]["swing_pct_below_x255"], "verdicts",
      held["verdicts"], "kills", held["kills"])
assert held["volume"]["swing_pct_below_x255"] == 20.0
for p in ("IG-P1", "IG-P2", "IG-P3", "IG-P4", "IG-P6"):
    assert held["verdicts"][p] == "HELD", (p, held["verdicts"])
assert held["kills"]["K-IG-1"].startswith("clear")
assert held["kills"]["K-IG-2"].startswith("clear")
print("VERDICT HELD CASE OK")

missed = ig.assemble_summary({
    "x255": make_counts(15000, (1000, 300, 320, 1000, 700),
                        (1000, 160, 240, 350, 190), (100, 10, 12, 50, 40),
                        (100, 50), (100, 40)),
    "x1": make_counts(12000, (1000, 250, 270, 900, 650),
                      (1000, 110, 190, 320, 210), (100, 8, 10, 45, 37),
                      (100, 45), (100, 38))})
assert missed["verdicts"]["IG-P2"] == "MISSED"
assert missed["kills"]["K-IG-1"].startswith("FIRED"), missed["kills"]
print("VERDICT MISSED + K-IG-1 TRIP OK:", missed["kills"]["K-IG-1"][:60],
      "...")

k2 = ig.assemble_summary({
    "x255": make_counts(15000, (1000, 470, 490, 1000, 530),
                        (1000, 160, 240, 350, 190), (100, 10, 12, 50, 40),
                        (100, 50), (100, 40)),
    "x1": make_counts(14500, (1000, 410, 430, 900, 490),
                      (1000, 110, 190, 320, 210), (100, 8, 10, 45, 37),
                      (100, 45), (100, 38))})
assert k2["volume"]["swing_pct_below_x255"] == 3.33, k2["volume"]
assert k2["kills"]["K-IG-2"].startswith("FIRED")
assert k2["verdicts"]["IG-P1"] == "MISSED"
print("K-IG-2 TRIP OK (swing 3.33% < 5%)")

print("GRADE FIXTURE PASS")
