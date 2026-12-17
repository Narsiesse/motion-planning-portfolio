#!/usr/bin/env python3
"""BIB Stage 3 — PERSISTENCE OVER RESIDUAL CANDIDATES.

Arm 1 (Gap) measured the ground-filter residual stream carrying the
forgotten objects' signal under ~106 false clusters/frame; Arm 2
(Persistence) proved a k-of-n evidence rule lifts recall when a
stream contains the object — and that the detector's stream is empty
at the animal. This build applies Arm 2's persistence rule to
Arm 1's residual candidates.

Design + predictions: bib-stage3-build-note.md (written before the
val selection and before any test run; misses stand). Residual
extraction is imported from the Arm 1 build
(files/edge-case-gap/edge-case-gap.py), unmodified — one source of
truth for the machinery.

Stages:
  --stage smoke    synthetic end-to-end fixture + falsified-input
                   gates + test-stage guard checks (no real data).
  --stage select   extract val residual clusters (checkpointed),
                   evaluate the pre-registered criteria grid, apply
                   the selection rule, freeze stage3-selection.json.
  --stage test     ONE touch of the frozen test partition: refuses
                   without a matching selection file; writes
                   TEST_TOUCHED.json before reading any test frame;
                   grades the single-frame baseline (reproduction)
                   and the promoted stream under the frozen config.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import pickle
import platform
import sys
import time
import warnings

import numpy as np

T0 = time.perf_counter()

MANIFEST_SHA_PIN = ("ebcf5ccbbbfff3ffb1a98276c84a4f4a9fd2289cbb6783e55387b6f46e36c9a1")
N_WIN = 5            # trailing window (Arm 2 convention)
DEATH = 3            # track dies after 3 consecutive misses (Arm 2)
GRID_GATES = (3.0, 5.0)
GRID_K = (2, 3)
GRID_MIN_PTS = (3, 6)
SEL_MAX_FP_PER_FRAME = 20.0
SEL_MIN_PRECISION = 0.10
MATCH_DIST = 2.0     # grading gate (project convention)


def say(*a):
    print(*a, flush=True)


class StopError(Exception):
    """A named stop: the build refuses, by design, with this code."""
    def __init__(self, code, detail=""):
        super().__init__(code)
        self.code = code
        self.detail = detail


# --- Arm 1 machinery, imported unmodified -------------------------
_gap_path = os.path.normpath(os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
    "edge-case-gap", "edge-case-gap.py"))
if not os.path.exists(_gap_path):
    raise SystemExit(f"STOP GAP_MODULE_NOT_FOUND: {_gap_path}")
_spec = importlib.util.spec_from_file_location("gap", _gap_path)
gap = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gap)


# --- guards ---------------------------------------------------------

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


def load_rows(manifest, partition):
    rows = list(csv.DictReader(open(manifest)))
    return [r for r in rows if r["partition"] == partition]


# --- residual extraction (Arm 1's functions, verbatim calls) -------

def frame_clusters(points_xyz):
    """Blind residual clusters of one frame as (x, y, n_points)."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        heights, ok_mask = gap.ground_heights(points_xyz)
        clusters, _ = gap.blind_clusters(points_xyz, heights, ok_mask)
    return [(float(c[0][0]), float(c[0][1]), int(c[1])) for c in clusters]


def extract_partition(rows, data_root, cache_dir):
    """Per-drive checkpointed cluster extraction (Arm 2 CR-P3 pattern):
    a killed run resumes from its own per-drive pickles."""
    os.makedirs(cache_dir, exist_ok=True)
    out = {}
    for r in rows:
        date, drive = r["date"], r["drive"]
        ck = os.path.join(cache_dir, f"clusters_{date}_{drive}.pkl")
        if os.path.exists(ck):
            with open(ck, "rb") as fh:
                out[(date, drive)] = pickle.load(fh)
            say(f"[{date}/{drive}] clusters from checkpoint")
            continue
        ddir = os.path.join(data_root, date, drive)
        ann = json.load(open(os.path.join(ddir, "3d_ann.json")))
        lidar_dir = os.path.join(ddir, "labeled", "lidar_points", "data")
        bins = sorted(os.listdir(lidar_dir))
        assert len(bins) == len(ann), f"{date}/{drive}: bins != frames"
        frames = []
        for bname in bins:
            pts = np.fromfile(os.path.join(lidar_dir, bname),
                              dtype=np.float32).reshape(-1, 4)
            frames.append(frame_clusters(pts[:, :3]))
        with open(ck + ".tmp", "wb") as fh:
            pickle.dump(frames, fh)
        os.replace(ck + ".tmp", ck)
        out[(date, drive)] = frames
        say(f"[{date}/{drive}] extracted {len(frames)} frames")
    return out


# --- persistence over cluster candidates (Arm 2's rule, class-free) -

class Track:
    __slots__ = ("obs", "missed", "promoted", "first_frame",
                 "promotion_frame")

    def __init__(self, frame, cand):
        self.obs = [(frame, cand)]     # cand = (x, y, n_points)
        self.missed = 0
        self.promoted = False
        self.first_frame = frame
        self.promotion_frame = None

    def last(self):
        return self.obs[-1][1]

    def count_in_window(self, frame, n):
        return sum(1 for f, _ in self.obs if frame - f < n)


def run_tracks(frames_clusters, gate_m, k, min_pts):
    """Returns (emissions, promotions, latencies): emissions[fi] is a
    list of (x, y, n) emitted by promoted tracks observed that frame;
    promotions is a list of (frame, x, y) promotion events."""
    tracks = []
    emissions, promotions, latencies = [], [], []
    for fi, clusters in enumerate(frames_clusters):
        cand = sorted((c for c in clusters if c[2] >= min_pts),
                      key=lambda c: -c[2])
        used = set()
        for c in cand:
            best, best_d = None, None
            for ti, tr in enumerate(tracks):
                if ti in used or tr.missed >= DEATH:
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
                tracks.append(Track(fi, c))
                used.add(len(tracks) - 1)
        for ti, tr in enumerate(tracks):
            if ti not in used and tr.obs[-1][0] != fi:
                tr.missed += 1
        emitted = []
        for tr in tracks:
            if not tr.promoted and tr.count_in_window(fi, N_WIN) >= k:
                tr.promoted = True
                tr.promotion_frame = fi
                promotions.append((fi, tr.last()[0], tr.last()[1]))
                latencies.append(fi - tr.first_frame)
            if tr.promoted and tr.obs[-1][0] == fi:
                emitted.append(tr.last())
        emissions.append(emitted)
        tracks = [tr for tr in tracks if tr.missed < DEATH]
    return emissions, promotions, latencies


# --- grading ---------------------------------------------------------

def greedy_claims(emit_xy, target_xy):
    """Emissions in given order claim their nearest unclaimed target
    within MATCH_DIST. Returns (matched_target_idx, matched_emit_idx)."""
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


def grade_stream(partition_clusters, rows, data_root, config=None,
                 promotions=None):
    """Grade one emission stream. config=None grades the single-frame
    baseline (all clusters with n>=3, no persistence). Otherwise
    emissions come from run_tracks under config. Returns totals dict
    plus per-frame rows and the animal table (0079 present or not)."""
    per_class = {}
    tot_emit = tot_tp_prec = 0
    per_frame = []
    animal_rows = []
    latencies = []
    for r in rows:
        date, drive = r["date"], r["drive"]
        frames_clusters = partition_clusters[(date, drive)]
        ann = json.load(open(os.path.join(data_root, date, drive,
                                          "3d_ann.json")))
        assert len(ann) == len(frames_clusters)
        if config is None:
            emissions = [[c for c in cl if c[2] >= 3]
                         for cl in frames_clusters]
            prom = []
        else:
            emissions, prom, latencies = run_tracks(
                frames_clusters, config["gate"], config["k"],
                config["min_pts"])
        if promotions is not None and (date, drive) == ("2019_02_27", "0079"):
            promotions.extend(prom)
        for fi, frame in enumerate(ann):
            emit = sorted(emissions[fi], key=lambda c: -c[2])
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
            allxy = [(cb[0], cb[1]) for cb in cboxes]
            _, me_prec = greedy_claims(exy, allxy)
            n_fp = len(emit) - len(me_prec)
            tot_emit += len(emit)
            tot_tp_prec += len(me_prec)
            per_frame.append({"date": date, "drive": drive, "frame": fi,
                              "clusters_ge3": len([c for c in frames_clusters[fi] if c[2] >= 3]),
                              "emitted": len(emit), "fp": n_fp})
            # animal case-study rows: recorded wherever an Animals
            # cuboid appears (on the frozen split that is 0079 only;
            # the smoke fixture carries its own synthetic animal)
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
                        "frame": fi,
                        "points_count": int(cub.get("points_count", 0)),
                        "in_range": bool(gap.in_range(cb[0], cb[1])),
                        "graded": bool(graded),
                        "hit_2m": hit})
    frames_total = sum(len(v) for v in partition_clusters.values())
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
        "per_frame": per_frame,
        "animal_rows": animal_rows,
        "latencies": latencies,
    }


def animal_summary(rows):
    graded = [r for r in rows if r["graded"]]
    return {"graded_frames": len(graded),
            "hits": sum(1 for r in graded if r["hit_2m"]),
            "rows": rows}


# --- stage: smoke -----------------------------------------------------

def stage_smoke(out_dir):
    import tempfile
    tmp = tempfile.mkdtemp(prefix="stage3-smoke-")
    drive_dir = os.path.join(tmp, "2099_01_01", "0001")
    lidar_dir = os.path.join(drive_dir, "labeled", "lidar_points", "data")
    os.makedirs(lidar_dir)
    rng = np.random.default_rng(11)
    ann = []
    noise_spots = [(25.0, -12.0), (40.0, 10.0), (15.0, 14.0),
                   (50.0, -6.0), (30.0, 16.0), (55.0, 12.0),
                   (20.0, -16.0), (45.0, -14.0)]
    for fi in range(8):
        gx, gy = np.meshgrid(np.arange(0.0, 60.0, 0.25),
                             np.arange(-20.0, 20.0, 0.25))
        ground = np.stack([gx.ravel(), gy.ravel(),
                           np.zeros(gx.size)], axis=1)
        ox, oy = 10.0 + 0.3 * fi, 2.0
        blob = np.stack([ox + rng.normal(0, 0.12, 40),
                         oy + rng.normal(0, 0.12, 40),
                         rng.uniform(0.35, 0.95, 40)], axis=1)
        nx, ny = noise_spots[fi]
        noise = np.stack([nx + rng.normal(0, 0.1, 5),
                          ny + rng.normal(0, 0.1, 5),
                          rng.uniform(0.3, 0.9, 5)], axis=1)
        pts = np.concatenate([ground, blob, noise]).astype(np.float32)
        pts4 = np.concatenate([pts, np.full((len(pts), 1), 0.1,
                                            dtype=np.float32)], axis=1)
        pts4.astype(np.float32).tofile(
            os.path.join(lidar_dir, f"{fi:010d}.bin"))
        ann.append({"cuboids": [{
            "label": "Animals",
            "position": {"x": ox, "y": oy, "z": 0.65},
            "dimensions": {"x": 0.5, "y": 0.8, "z": 0.6},
            "yaw": 0.0, "points_count": 40}]})
    json.dump(ann, open(os.path.join(drive_dir, "3d_ann.json"), "w"))
    rows = [{"date": "2099_01_01", "drive": "0001"}]
    clusters = extract_partition(rows, tmp, os.path.join(tmp, "cache"))
    cfg = {"gate": 2.0, "k": 3, "min_pts": 3}
    graded = grade_stream(clusters, rows, tmp, config=cfg)
    hits = sum(1 for r in graded["animal_rows"] if r["hit_2m"])
    assert hits >= 3, f"smoke: persistent object promoted hits {hits} < 3"
    say(f"smoke: persistent object promoted, hits {hits}/8 frames")
    # falsified gate 1: an impossible association gate -> no promotions
    emis, prom, _ = run_tracks(clusters[("2099_01_01", "0001")],
                               gate_m=0.01, k=3, min_pts=3)
    assert not prom and all(len(e) == 0 for e in emis), \
        "smoke: falsified gate still promoted"
    say("smoke: falsified gate (0.01 m) -> zero promotions, gate fires")
    # falsified gate 2: noise-only stream (object frames removed by
    # keeping only clusters far from the object track) -> no promotions
    only_noise = [[c for c in cl if abs(c[1] - 2.0) > 5.0 or c[0] > 13.0]
                  for cl in clusters[("2099_01_01", "0001")]]
    _, prom2, _ = run_tracks(only_noise, gate_m=2.0, k=3, min_pts=3)
    assert not prom2, "smoke: noise-only stream promoted"
    say("smoke: noise-only stream -> zero promotions")
    # guards
    sel = os.path.join(tmp, "no-selection.json")
    try:
        test_guard(sel, os.path.join(tmp, "out"), MANIFEST_SHA_PIN)
        raise AssertionError("smoke: guard accepted missing selection")
    except StopError as e:
        assert e.code == "SELECTION_NOT_FOUND", e.code
    say("smoke: guard SELECTION_NOT_FOUND fires")
    out2 = os.path.join(tmp, "out2")
    os.makedirs(out2)
    json.dump({"manifest_sha256": MANIFEST_SHA_PIN, "config": cfg},
              open(sel, "w"))
    open(os.path.join(out2, "TEST_TOUCHED.json"), "w").write("{}")
    try:
        test_guard(sel, out2, MANIFEST_SHA_PIN)
        raise AssertionError("smoke: guard accepted touched test")
    except StopError as e:
        assert e.code == "TEST_ALREADY_TOUCHED", e.code
    say("smoke: guard TEST_ALREADY_TOUCHED fires")
    say("SMOKE PASS")


# --- stage: select ----------------------------------------------------

def stage_select(manifest, data_root, out_dir):
    sha = check_inputs(manifest, data_root)
    rows = load_rows(manifest, "val")
    say(f"val drives: {len(rows)}")
    clusters = extract_partition(rows, data_root,
                                 os.path.join(out_dir, "cache-val"))
    table = []
    for gate in GRID_GATES:
        for k in GRID_K:
            for mp in GRID_MIN_PTS:
                cfg = {"gate": gate, "k": k, "min_pts": mp}
                g = grade_stream(clusters, rows, data_root, config=cfg)
                car = g["per_class"].get("Car", {}).get("recall_dist2m") or 0.0
                ped = g["per_class"].get("Pedestrian", {}).get("recall_dist2m") or 0.0
                table.append({**cfg,
                              "car_recall": car, "ped_recall": ped,
                              "recall_sum": round(car + ped, 4),
                              "precision": g["precision_any_cuboid"],
                              "fp_per_frame": g["fp_per_frame"],
                              "emissions": g["emissions"]})
                say(f"grid gate={gate} k={k} min_pts={mp}: "
                    f"sum={car + ped:.4f} prec={g['precision_any_cuboid']} "
                    f"fp/f={g['fp_per_frame']}")
    qual = [t for t in table
            if t["fp_per_frame"] <= SEL_MAX_FP_PER_FRAME
            and (t["precision"] or 0) >= SEL_MIN_PRECISION]
    grid_path = os.path.join(out_dir, "stage3-val-grid.json")
    json.dump({"manifest_sha256": sha, "grid": table}, open(grid_path, "w"),
              indent=1)
    if not qual:
        raise StopError("SELECTION_EMPTY",
                        "no grid config met the pre-registered rule; "
                        f"grid written to {grid_path}")
    qual.sort(key=lambda t: (-t["recall_sum"], t["fp_per_frame"],
                             t["gate"], -t["k"]))
    chosen = qual[0]
    sel = {"manifest_sha256": sha,
           "config": {"gate": chosen["gate"], "k": chosen["k"],
                      "min_pts": chosen["min_pts"], "n": N_WIN,
                      "death": DEATH},
           "val_row": chosen,
           "selection_rule": ("max Car+Ped distance recall on val subject "
                              f"to FP/frame <= {SEL_MAX_FP_PER_FRAME} and "
                              f"precision >= {SEL_MIN_PRECISION}; tie-break "
                              "FP/frame, gate, k"),
           "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    path = os.path.join(out_dir, "stage3-selection.json")
    json.dump(sel, open(path, "w"), indent=1)
    say(f"SELECTION FROZEN: {sel['config']} -> {path}")


# --- stage: test --------------------------------------------------------

def test_guard(selection_path, out_dir, manifest_sha):
    if not os.path.exists(selection_path):
        raise StopError("SELECTION_NOT_FOUND", selection_path)
    sel = json.load(open(selection_path))
    if sel.get("manifest_sha256") != manifest_sha:
        raise StopError("SELECTION_MANIFEST_MISMATCH",
                        "selection was frozen against another freeze")
    touched = os.path.join(out_dir, "TEST_TOUCHED.json")
    summary = os.path.join(out_dir, "bib-stage3-summary.json")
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
    sel = test_guard(os.path.join(out_dir, "stage3-selection.json"),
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
    clusters = extract_partition(rows, data_root,
                                 os.path.join(out_dir, "cache-test"))
    base = grade_stream(clusters, rows, data_root, config=None)
    say("baseline (single-frame blind) graded")
    promotions = []
    arm = grade_stream(clusters, rows, data_root, config=cfg,
                       promotions=promotions)
    say("promoted stream graded")
    # animal promotion inside the dense window / anywhere, from events
    ann79 = json.load(open(os.path.join(data_root, "2019_02_27", "0079",
                                        "3d_ann.json")))
    promo_frames_near = []
    for fi, frame in enumerate(ann79):
        for cub in frame["cuboids"]:
            if cub["label"] != "Animals":
                continue
            for (pf, px, py) in promotions:
                if pf == fi and np.hypot(px - cub["position"]["x"],
                                         py - cub["position"]["y"]) <= MATCH_DIST:
                    promo_frames_near.append(fi)
    lat = arm["latencies"]
    out = {"build": "bib-stage3-residual-persistence (Stage 3 / Arm 9 Seat 1 core)",
           "machine": platform.platform(),
           "python": sys.version.split()[0],
           "manifest_sha256": sha,
           "config": cfg,
           "selection": sel,
           "baseline_single_frame_blind": {
               "per_class": base["per_class"],
               "precision_any_cuboid": base["precision_any_cuboid"],
               "fp_per_frame": base["fp_per_frame"],
               "emissions": base["emissions"],
               "animal": animal_summary(base["animal_rows"])},
           "promoted": {
               "per_class": arm["per_class"],
               "precision_any_cuboid": arm["precision_any_cuboid"],
               "fp_per_frame": arm["fp_per_frame"],
               "emissions": arm["emissions"],
               "animal": animal_summary(arm["animal_rows"]),
               "promotion_latency_frames": {
                   "n_promoted": len(lat),
                   "median": (float(np.median(lat)) if lat else None),
                   "p90": (float(np.percentile(lat, 90)) if lat else None)},
               "animal_promotion_frames": sorted(set(promo_frames_near))},
           "total_wall_s": round(time.perf_counter() - T0, 1)}
    with open(os.path.join(out_dir, "bib-stage3-summary.json"), "w") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(out_dir, "bib-stage3-per-frame.csv"), "w",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=["date", "drive", "frame",
                                          "clusters_ge3",
                                          "baseline_fp", "promoted_emitted",
                                          "promoted_fp"])
        w.writeheader()
        for b, a in zip(base["per_frame"], arm["per_frame"]):
            w.writerow({"date": b["date"], "drive": b["drive"],
                        "frame": b["frame"],
                        "clusters_ge3": b["clusters_ge3"],
                        "baseline_fp": b["fp"],
                        "promoted_emitted": a["emitted"],
                        "promoted_fp": a["fp"]})
    say("SUMMARY WRITTEN")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["smoke", "select", "test"])
    ap.add_argument("--manifest", default=os.path.normpath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..",
        "hidden_files", "edge-case-freeze-manifest-nov27.csv")))
    ap.add_argument("--data-root", default=os.path.normpath(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..",
        "data", "cadc")))
    ap.add_argument("--out-dir", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "desk-run"))
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    try:
        if args.stage == "smoke":
            stage_smoke(args.out_dir)
        elif args.stage == "select":
            stage_select(args.manifest, args.data_root, args.out_dir)
        else:
            stage_test(args.manifest, args.data_root, args.out_dir)
    except StopError as e:
        say(f"STOP {e.code}: {e.detail}")
        sys.exit(2)


if __name__ == "__main__":
    main()
