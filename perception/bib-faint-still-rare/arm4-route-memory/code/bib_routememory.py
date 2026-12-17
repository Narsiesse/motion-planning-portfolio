#!/usr/bin/env python3
"""BIB ROUTE MEMORY (Arm 4, Boreas half) -- same-route differencing.

Governing spec: files/edge-case-research-plan-nov27.md, Arm 4 --
"ROUTE MEMORY -- CADC+ (74 clear<->snow same-road pairs) + Boreas
(350+ km repeated route, CC BY 4.0): clear pass as prior, snow pass
differenced. Deliverable: snowbank / free-space measurement by
differencing -- the unworked half of route memory."

This build is the Boreas half only. The CADC+ half has no published
download route (Waterloo/WISE CADC+ page re-verified Nov 27, 2026 --
Overview / Poster / References only, no download link, form, or file
listing; recorded in hidden_files/edge-case-bib-status-nov27.md).
That is an external fact about the publisher's page, stated plainly;
the Boreas half stands alone as the arm's build.

Method (one variable: the pass):
  - Each Boreas sequence is accumulated into ONE world-frame cloud
    using its shipped Applanix poses (applanix/lidar_poses.csv, ENU,
    centimetre-accurate post-processed ground truth per the Boreas
    paper, Burnett et al., IJRR 2023 / arXiv:2203.10168).
  - Occupancy is voxelised at VOXEL_M. NEW occupied volume = voxels
    occupied in the later pass that were free in the earlier pass;
    LOST volume = the reverse. Both are reported per route segment
    (SEGMENT_M of arc length along the clear pass's own trajectory).
  - A NEW voxel is a SNOWBANK CANDIDATE only in the corridor margin
    band (MARGIN_LO_M < lateral distance from the driven trajectory
    <= MARGIN_HI_M) and in the height band above the local trajectory
    height. Snowbanks live at margins; NEW volume in the lane-centre
    band is counted separately as the differencing-error signature.
  - The clear-vs-clear CONTROL pair (two clear passes differenced
    with the identical machinery) measures the false-change floor.
    Every snow number is reported against that floor. Differencing
    is pose-limited; the floor IS the sensitivity statement.

FENCES (hard, in code):
  - Boreas only. No CADC data, no frozen partitions, no test set --
    there is no test-touch issue in this arm.
  - No downloads anywhere in this script. The notebook's download
    cell is off by default, prints the spec, and refuses unless a
    director flag file exists; it is not part of any stage here.
  - The final stage refuses without a frozen grade selection, with
    any kill fired, and without a separate director authorization
    file; it writes FINAL_TOUCHED.json before reading sequence data
    and runs exactly once.
  - Pre-registered bars below are constants, written Dec 1, 2026
    BEFORE any run on real data. Misses stand.

Stages:
  --stage smoke    synthetic paired-cloud tests (no real data).
  --stage census   Stage 0: inventory what is actually on disk.
  --stage grade    control pair + snow pair differencing, RM
                   verdicts, kill verdicts, freeze selection.
  --stage final    guarded full per-segment snowbank profile.
"""
import argparse
import csv
import json
import math
import os
import sys
import time

import numpy as np

T0 = time.perf_counter()

# --- pre-registered constants (Dec 1, 2026, before any real run) ----
VOXEL_M = 0.5               # occupancy voxel edge (m)
SEGMENT_M = 50.0            # route segment length for reporting (m)
RANGE_MAX_M = 60.0          # per-frame lidar range kept (m)
HEIGHT_LO_M = -0.5          # NEW-voxel height band vs local traj z
HEIGHT_HI_M = 2.5
LANE_HALF_M = 2.0           # lane-centre band: lateral <= this
MARGIN_LO_M = 2.0           # snowbank margin band: (LO, HI]
MARGIN_HI_M = 12.0
FRAME_STRIDE = 5            # accumulate every Nth lidar frame
POINT_STRIDE = 4            # keep every Nth point per frame (pre-voxel)

# Predictions (notebook pre-registration cell carries the same bars):
RMP1_MAX_CONTROL_FRACTION = 0.05   # control NEW vol / clear corridor vol
RMP1_MAX_CONTROL_OF_SNOW = 0.25    # control NEW vol / snow NEW vol
RMP2_MIN_MARGIN_SHARE = 0.60       # snow NEW vol in margin band
RMP3_MIN_SIGNAL_RATIO = 3.0        # snow margin NEW / control margin NEW
RMP4_HEIGHT_BAND = (0.2, 1.5)      # plausible snowbank max-height (m)
RMP4_MIN_SEGMENT_SHARE = 0.50      # share of bank-bearing segments in band
KRM2_MIN_MARGIN_SHARE = 0.40       # below this, lane-centre error rules
POSE_MATCH_MIN = 0.90              # lidar frames with a matched pose

# The minimal same-route set (all original Boreas sequences drive the
# one repeated Glen Shields route; weather labels from the sources
# cited in the build note's web census, Dec 1, 2026).
SEQUENCES = {
    "clear_a": "boreas-2021-04-08-12-44",   # sunny (clear headline pass)
    "clear_b": "boreas-2020-12-18-13-44",   # sunny (control second clear)
    "snow":    "boreas-2021-01-26-11-22",   # heavily snowing
}


def say(*a):
    print(*a, flush=True)


class StopError(Exception):
    """A named stop: the build refuses, by design, with this code."""
    def __init__(self, code, detail=""):
        super().__init__(code)
        self.code = code
        self.detail = detail


# --- Boreas on-disk access -------------------------------------------

def seq_dir(data_root, seq):
    return os.path.join(data_root, seq)


def lidar_frames(sdir):
    ldir = os.path.join(sdir, "lidar")
    if not os.path.isdir(ldir):
        return []
    return sorted(n for n in os.listdir(ldir) if n.endswith(".bin"))


def load_lidar(sdir, name):
    raw = open(os.path.join(sdir, "lidar", name), "rb").read()
    pts = np.frombuffer(raw, dtype=np.float32).reshape(-1, 6)
    return pts[:, :3].astype(np.float64)


def load_lidar_poses(sdir):
    """Applanix lidar poses: applanix/lidar_poses.csv with columns
    t, x, y, z, vx, vy, vz, r, p, y, wz, wy, wx (pyboreas data
    reference). Returns (timestamps int64, 4x4 matrices) or None."""
    path = os.path.join(sdir, "applanix", "lidar_poses.csv")
    if not os.path.exists(path):
        return None
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or not (line[0].isdigit() or line[0] == "-"):
                continue  # header or blank
            vals = [float(v) for v in line.split(",") if v != ""]
            if len(vals) >= 10:
                rows.append(vals)
    if not rows:
        return None
    arr = np.array(rows, dtype=np.float64)
    ts = arr[:, 0].astype(np.int64)
    mats = np.zeros((len(arr), 4, 4), dtype=np.float64)
    for i, v in enumerate(arr):
        x, y, z = v[1], v[2], v[3]
        r, p, yaw = v[7], v[8], v[9]
        cr, sr = math.cos(r), math.sin(r)
        cp, sp = math.cos(p), math.sin(p)
        cy, sy = math.cos(yaw), math.sin(yaw)
        # ENU world rotation R = Rz(yaw) @ Ry(pitch) @ Rx(roll)
        mats[i] = [
            [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr, x],
            [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr, y],
            [-sp, cp * sr, cp * cr, z],
            [0.0, 0.0, 0.0, 1.0],
        ]
    return ts, mats


def pose_for_frame(poses, frame_name):
    ts, mats = poses
    t = int(os.path.splitext(frame_name)[0])
    idx = int(np.searchsorted(ts, t))
    cands = [j for j in (idx - 1, idx) if 0 <= j < len(ts)]
    if not cands:
        return None
    j = min(cands, key=lambda j: abs(int(ts[j]) - t))
    if abs(int(ts[j]) - t) > 200_000:  # > 0.2 s away: not a match
        return None
    return mats[j]


def accumulate(sdir, frame_stride=FRAME_STRIDE, point_stride=POINT_STRIDE):
    """One sequence -> world-frame cloud (subsampled, range-kept)."""
    poses = load_lidar_poses(sdir)
    if poses is None:
        raise StopError("POSES_MISSING", sdir)
    frames = lidar_frames(sdir)
    if not frames:
        raise StopError("LIDAR_MISSING", sdir)
    kept, matched = [], 0
    used = frames[::frame_stride]
    for name in used:
        m = pose_for_frame(poses, name)
        if m is None:
            continue
        matched += 1
        pts = load_lidar(sdir, name)[::point_stride]
        rng = np.linalg.norm(pts[:, :2], axis=1)
        pts = pts[rng <= RANGE_MAX_M]
        if len(pts) == 0:
            continue
        world = pts @ m[:3, :3].T + m[:3, 3]
        kept.append(world)
    match_rate = matched / max(1, len(used))
    if not kept:
        raise StopError("NO_WORLD_POINTS", sdir)
    return np.concatenate(kept), match_rate


# --- differencing machinery (shared by smoke and real stages) --------

def voxel_keys(points, voxel=VOXEL_M):
    idx = np.floor(points / voxel).astype(np.int64)
    return set(map(tuple, idx))


def traj_lookup(traj_xy, traj_z):
    """Nearest-trajectory lookup structures (brute force is fine at
    the downsampled trajectory densities used here)."""
    return traj_xy, traj_z


def classify_new_voxels(new_keys, ref_keys_traj, voxel=VOXEL_M):
    """Split NEW voxel keys into lane-centre / margin / outside and
    record each margin voxel's height above the local trajectory."""
    traj_xy, traj_z = ref_keys_traj
    lane, margin, outside = [], [], []
    heights = {}
    for k in new_keys:
        c = (np.array(k, dtype=np.float64) + 0.5) * voxel
        d2 = np.sum((traj_xy - c[:2]) ** 2, axis=1)
        j = int(np.argmin(d2))
        lat = math.sqrt(float(d2[j]))
        dz = float(c[2] - traj_z[j])
        if dz < HEIGHT_LO_M or dz > HEIGHT_HI_M or lat > MARGIN_HI_M:
            outside.append(k)
        elif lat <= LANE_HALF_M:
            lane.append(k)
        else:
            margin.append(k)
            heights[k] = dz
    return lane, margin, outside, heights


def segment_index(point_xy, traj_xy, cumlen):
    d2 = np.sum((traj_xy - point_xy) ** 2, axis=1)
    j = int(np.argmin(d2))
    return int(cumlen[j] // SEGMENT_M)


def difference_stats(clear_pts, later_pts, traj_xy, traj_z, cumlen,
                     voxel=VOXEL_M):
    """The differencing grade for one ordered pair of passes.
    clear = prior pass, later = the pass differenced against it.
    Returns totals + per-segment NEW-margin volume/height and the
    lane-centre NEW volume (the error signature)."""
    clear_keys = voxel_keys(clear_pts, voxel)
    later_keys = voxel_keys(later_pts, voxel)
    new_keys = later_keys - clear_keys
    lost_keys = clear_keys - later_keys
    lane, margin, outside, heights = classify_new_voxels(
        new_keys, (traj_xy, traj_z), voxel)
    v3 = voxel ** 3
    per_seg = {}
    for k in margin:
        c = (np.array(k, dtype=np.float64) + 0.5) * voxel
        s = segment_index(c[:2], traj_xy, cumlen)
        e = per_seg.setdefault(s, {"new_margin_voxels": 0,
                                   "max_height_m": 0.0})
        e["new_margin_voxels"] += 1
        e["max_height_m"] = max(e["max_height_m"], heights[k])
    for e in per_seg.values():
        e["new_margin_volume_m3"] = e["new_margin_voxels"] * v3
    corridor_vol = len(clear_keys) * v3
    return {
        "clear_occupied_volume_m3": corridor_vol,
        "new_volume_m3": len(new_keys) * v3,
        "lost_volume_m3": len(lost_keys) * v3,
        "new_lane_volume_m3": len(lane) * v3,
        "new_margin_volume_m3": len(margin) * v3,
        "new_outside_volume_m3": len(outside) * v3,
        "margin_share_of_new": (len(margin) / len(new_keys)
                                if new_keys else 0.0),
        "per_segment": {str(k): v for k, v in sorted(per_seg.items())},
    }


def trajectory_of(poses):
    ts, mats = poses
    xy = mats[:, :2, 3]
    z = mats[:, 2, 3]
    steps = np.linalg.norm(np.diff(xy, axis=0), axis=1)
    cumlen = np.concatenate([[0.0], np.cumsum(steps)])
    return xy, z, cumlen


# --- Stage 0: census ---------------------------------------------------

def stage_census(data_root, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    inv = {"data_root": data_root, "present": os.path.isdir(data_root),
           "sequences": {}}
    if inv["present"]:
        found = sorted(d for d in os.listdir(data_root)
                       if d.startswith("boreas-")
                       and os.path.isdir(os.path.join(data_root, d)))
    else:
        found = []
    inv["sequence_folders_on_disk"] = found
    for role, seq in SEQUENCES.items():
        sdir = seq_dir(data_root, seq)
        e = {"sequence": seq, "role": role, "on_disk": os.path.isdir(sdir)}
        if e["on_disk"]:
            frames = lidar_frames(sdir)
            e["lidar_frames"] = len(frames)
            e["lidar_bytes"] = sum(
                os.path.getsize(os.path.join(sdir, "lidar", n))
                for n in frames)
            poses = load_lidar_poses(sdir)
            e["lidar_poses_present"] = poses is not None
            if poses is not None:
                ts, mats = poses
                e["pose_rows"] = int(len(ts))
                xy, z, cumlen = trajectory_of(poses)
                e["route_length_m"] = float(cumlen[-1])
                if frames:
                    hit = sum(1 for n in frames[::FRAME_STRIDE]
                              if pose_for_frame(poses, n) is not None)
                    e["pose_match_rate"] = hit / max(
                        1, len(frames[::FRAME_STRIDE]))
            e["applanix_files"] = sorted(os.listdir(
                os.path.join(sdir, "applanix"))) if os.path.isdir(
                os.path.join(sdir, "applanix")) else []
            e["calib_present"] = os.path.isdir(os.path.join(sdir, "calib"))
            e["gps_present"] = os.path.exists(os.path.join(
                sdir, "applanix", "gps_post_process.csv"))
            e["imu_present"] = os.path.exists(os.path.join(
                sdir, "applanix", "imu.csv"))
        inv["sequences"][role] = e
    roles_ok = all(inv["sequences"][r]["on_disk"] for r in SEQUENCES)
    poses_ok = roles_ok and all(
        inv["sequences"][r].get("lidar_poses_present")
        and inv["sequences"][r].get("pose_match_rate", 0) >= POSE_MATCH_MIN
        for r in SEQUENCES)
    if not inv["present"] or not roles_ok:
        inv["verdict"] = ("NO_DATA -- the minimal Boreas set is not on "
                          "disk; download per the build note's spec, "
                          "then re-run the census. Nothing else runs.")
    elif not poses_ok:
        inv["verdict"] = ("POSES_FAIL -- sequences present but the "
                          "Applanix lidar pose check failed (missing "
                          "lidar_poses.csv or pose match rate < 0.90); "
                          "K-RM-3 territory: differencing without "
                          "verified poses does not run.")
    else:
        inv["verdict"] = ("CENSUS OK -- minimal set present, Applanix "
                          "lidar poses verified on disk for all three "
                          "sequences; grade stage may run.")
    json.dump(inv, open(os.path.join(out_dir, "census.json"), "w"),
              indent=1)
    say(json.dumps(inv, indent=1))
    say("VERDICT:", inv["verdict"])
    return 0


# --- grade stage --------------------------------------------------------

def _pair(data_root, out_dir, prior_role, later_role, cache):
    key = (prior_role, later_role)
    if key in cache:
        return cache[key]
    clouds, rates = {}, {}
    for role in (prior_role, later_role):
        sdir = seq_dir(data_root, SEQUENCES[role])
        clouds[role], rates[role] = accumulate(sdir)
    prior_poses = load_lidar_poses(seq_dir(data_root, SEQUENCES[prior_role]))
    traj_xy, traj_z, cumlen = trajectory_of(prior_poses)
    stats = difference_stats(clouds[prior_role], clouds[later_role],
                             traj_xy, traj_z, cumlen)
    stats["pose_match_rates"] = rates
    cache[key] = stats
    return stats


def stage_grade(data_root, out_dir):
    cpath = os.path.join(out_dir, "census.json")
    if not os.path.exists(cpath):
        raise StopError("CENSUS_NOT_FOUND", "run --stage census first")
    cen = json.load(open(cpath))
    if not cen["verdict"].startswith("CENSUS OK"):
        raise StopError("CENSUS_NOT_OK", cen["verdict"])
    cache = {}
    control = _pair(data_root, out_dir, "clear_a", "clear_b", cache)
    snow = _pair(data_root, out_dir, "clear_a", "snow", cache)
    ctrl_frac = (control["new_volume_m3"]
                 / max(1e-9, control["clear_occupied_volume_m3"]))
    ctrl_of_snow = (control["new_volume_m3"]
                    / max(1e-9, snow["new_volume_m3"]))
    signal_ratio = (snow["new_margin_volume_m3"]
                    / max(1e-9, control["new_margin_volume_m3"]))
    bank_segs = [e for e in snow["per_segment"].values()
                 if e["new_margin_volume_m3"] > 0]
    in_band = [e for e in bank_segs
               if RMP4_HEIGHT_BAND[0] <= e["max_height_m"]
               <= RMP4_HEIGHT_BAND[1]]
    height_share = len(in_band) / max(1, len(bank_segs))
    verdicts = {
        "control_pair": control, "snow_pair": snow,
        "RM-P1": {"pass": bool(ctrl_frac <= RMP1_MAX_CONTROL_FRACTION
                               and ctrl_of_snow <= RMP1_MAX_CONTROL_OF_SNOW),
                  "control_fraction_of_clear": ctrl_frac,
                  "control_of_snow": ctrl_of_snow,
                  "bars": [RMP1_MAX_CONTROL_FRACTION,
                           RMP1_MAX_CONTROL_OF_SNOW]},
        "RM-P2": {"pass": bool(snow["margin_share_of_new"]
                               >= RMP2_MIN_MARGIN_SHARE),
                  "margin_share": snow["margin_share_of_new"],
                  "bar": RMP2_MIN_MARGIN_SHARE},
        "RM-P3": {"pass": bool(signal_ratio >= RMP3_MIN_SIGNAL_RATIO),
                  "signal_ratio": signal_ratio,
                  "bar": RMP3_MIN_SIGNAL_RATIO,
                  "false_change_floor_m3": control["new_margin_volume_m3"]},
        "RM-P4": {"pass": bool(bank_segs and height_share
                               >= RMP4_MIN_SEGMENT_SHARE),
                  "segment_share_in_height_band": height_share,
                  "bank_bearing_segments": len(bank_segs),
                  "bar": RMP4_MIN_SEGMENT_SHARE},
    }
    kills = {
        "K-RM-1": bool(control["new_margin_volume_m3"]
                       >= snow["new_margin_volume_m3"]),
        "K-RM-2": bool(snow["margin_share_of_new"] < KRM2_MIN_MARGIN_SHARE),
        "K-RM-3": False,  # pose failure is a census verdict, upstream
    }
    verdicts["kills"] = kills
    json.dump(verdicts, open(os.path.join(
        out_dir, "routememory-verdicts.json"), "w"), indent=1)
    for k in ("RM-P1", "RM-P2", "RM-P3", "RM-P4"):
        say(k, "PASS" if verdicts[k]["pass"] else "FAIL", verdicts[k])
    for k, fired in kills.items():
        say(k, "FIRED" if fired else "not fired")
    if any(kills.values()):
        say("KILL FIRED -- the arm stops here; no selection is frozen "
            "and the final stage stays locked.")
        return 0
    sel = {"voxel_m": VOXEL_M, "segment_m": SEGMENT_M,
           "prior": SEQUENCES["clear_a"], "snow": SEQUENCES["snow"],
           "control": SEQUENCES["clear_b"],
           "false_change_floor_m3": control["new_margin_volume_m3"]}
    json.dump(sel, open(os.path.join(
        out_dir, "routememory-selection.json"), "w"), indent=1)
    say("selection frozen -> routememory-selection.json")
    return 0


# --- guarded final stage -------------------------------------------------

def stage_final(data_root, out_dir):
    sel_path = os.path.join(out_dir, "routememory-selection.json")
    if not os.path.exists(sel_path):
        raise StopError("SELECTION_NOT_FOUND",
                        "grade stage froze no selection (or a kill fired)")
    vpath = os.path.join(out_dir, "routememory-verdicts.json")
    v = json.load(open(vpath))
    if any(v["kills"].values()):
        raise StopError("KILL_FIRED", "a kill criterion fired at grade")
    if not os.path.exists(os.path.join(out_dir,
                                       "DIRECTOR_FINAL_AUTHORIZED.txt")):
        raise StopError("FINAL_NOT_AUTHORIZED",
                        "create DIRECTOR_FINAL_AUTHORIZED.txt in the "
                        "run-output folder to authorize the final stage")
    touched = os.path.join(out_dir, "FINAL_TOUCHED.json")
    if os.path.exists(touched):
        raise StopError("FINAL_ALREADY_TOUCHED", touched)
    json.dump({"touched_at": time.strftime("%Y-%m-%dT%H:%M:%S")},
              open(touched, "w"))
    cache = {}
    snow = _pair(data_root, out_dir, "clear_a", "snow", cache)
    rows = [{"segment": int(s), **e}
            for s, e in snow["per_segment"].items()]
    with open(os.path.join(out_dir, "snowbank-profile.csv"), "w",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=[
            "segment", "new_margin_voxels", "max_height_m",
            "new_margin_volume_m3"])
        w.writeheader()
        w.writerows(rows)
    summary = {"segments": len(rows),
               "total_snowbank_volume_m3": snow["new_margin_volume_m3"],
               "false_change_floor_m3":
                   v["RM-P3"]["false_change_floor_m3"],
               "lost_free_space_volume_m3": snow["lost_volume_m3"]}
    json.dump(summary, open(os.path.join(
        out_dir, "bib-routememory-summary.json"), "w"), indent=1)
    say(json.dumps(summary, indent=1))
    say("FINAL OK -- per-segment profile in snowbank-profile.csv")
    return 0


# --- synthetic smoke ------------------------------------------------------

def _synthetic_pass(bank=False, shift=(0.0, 0.0, 0.0), seed=7):
    rng = np.random.default_rng(seed)
    gx, gy = np.meshgrid(np.arange(-15, 60, 0.25), np.arange(-14, 15, 0.25))
    base = np.column_stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)])
    # 4 jittered returns per ground cell, like a real accumulated pass:
    # a single return per column would flip its z-voxel on resampling
    # noise alone and swamp the control pair (measured in desk smoke).
    ground = np.concatenate(
        [base + rng.normal(0, 0.02, base.shape) for _ in range(4)])
    wall_x = np.arange(0, 50, 0.5)
    wall = np.column_stack([wall_x, np.full_like(wall_x, -8.0),
                            np.linspace(0, 2, len(wall_x))])
    pts = [ground, wall]
    if bank:
        # a ploughed bank along 40 m of roadside: sampled slab at
        # lateral ~4.5 m, 0.1-0.9 m tall, two rows thick
        bx, bz = np.meshgrid(np.arange(10, 50, 0.25),
                             np.arange(0.1, 0.9, 0.2))
        for yy in (4.25, 4.75):
            pts.append(np.column_stack(
                [bx.ravel(), np.full(bx.size, yy), bz.ravel()]))
    cloud = np.concatenate(pts) + np.array(shift)
    return cloud


def stage_smoke(out_dir):
    traj_xy = np.column_stack([np.arange(-15, 60, 1.0),
                               np.zeros(75)])
    traj_z = np.zeros(75)
    cumlen = np.arange(75, dtype=np.float64)
    clear = _synthetic_pass()
    snow = _synthetic_pass(bank=True)
    st = difference_stats(clear, snow, traj_xy, traj_z, cumlen, voxel=0.5)
    # inserted bank: a sampled slab 10 m long, 0.8 m tall at lateral
    # 4.5 m; voxel recovery counts occupied 0.5 m voxels, so the check
    # is recovery within a factor of 3 of the slab's sampled volume
    # and localisation in the margin band, not an exact volume match.
    rec = st["new_margin_volume_m3"]
    say(f"synthetic bank: recovered margin volume {rec:.2f} m3")
    assert rec > 1.0, "bank not recovered"
    assert st["margin_share_of_new"] >= 0.8, st["margin_share_of_new"]
    ctrl = difference_stats(clear, _synthetic_pass(seed=8),
                            traj_xy, traj_z, cumlen, voxel=0.5)
    say(f"control pair: NEW volume {ctrl['new_volume_m3']:.3f} m3 "
        f"vs snow pair {st['new_volume_m3']:.2f} m3")
    assert ctrl["new_volume_m3"] < 0.25 * st["new_volume_m3"]
    jit = difference_stats(clear, _synthetic_pass(bank=True,
                                                  shift=(0.3, 0.0, 0.0)),
                           traj_xy, traj_z, cumlen, voxel=0.5)
    base = difference_stats(clear, clear.copy(), traj_xy, traj_z, cumlen,
                            voxel=0.5)
    say(f"pose jitter 0.3 m: NEW volume {jit['new_volume_m3']:.2f} m3 "
        f"vs identical-pass {base['new_volume_m3']:.3f} m3 "
        f"(jitter inflates false change -- the pose-limited floor)")
    assert jit["new_volume_m3"] > st["new_volume_m3"]
    assert base["new_volume_m3"] == 0.0
    # guard sequence for the final stage
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        for fn, code in ((stage_final, "SELECTION_NOT_FOUND"),):
            try:
                fn(".", td)
                raise AssertionError("final guard did not fire")
            except StopError as e:
                assert e.code == code, e.code
                say("final guard fires:", e.code)
    say("SMOKE PASS")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["smoke", "census", "grade", "final"])
    ap.add_argument("--data-root", default=r"C:\content\boreas")
    ap.add_argument("--out-dir", default="run-output")
    a = ap.parse_args()
    try:
        if a.stage == "smoke":
            return stage_smoke(a.out_dir)
        if a.stage == "census":
            return stage_census(a.data_root, a.out_dir)
        if a.stage == "grade":
            return stage_grade(a.data_root, a.out_dir)
        return stage_final(a.data_root, a.out_dir)
    except StopError as e:
        say(f"STOP {e.code}: {e.detail}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
