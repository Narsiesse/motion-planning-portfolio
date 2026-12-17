# --- CELL ---
# LOCALIZATION v5 - the TWO-LINE CORRIDOR,
# named at v4's close and called by him
# Nov 14, 01:46 ("So v5 wow"), in the same
# message as a double-check of v4: the check
# ran first, from a fresh driver, and v4's
# headline numbers reproduced EXACTLY (max
# 1.84, mean 0.31, final 0.12, heading 7.0,
# worst seed 55, peak tick 149 at (89.7,70.4)).
# v1-v4 stand untouched.
#
# V4'S RESIDUAL: past the gate, on the
# driveway, the last point landmarks fall
# behind and a 7-degree heading error
# expresses ALONG-track, where the single
# fence line is blind by design - one line
# gives cross-track and nothing else.
#
# THE KNOB: the driveway's TWO edges. The
# south edge is the fence direction carried
# west from the gate foot; the north edge
# runs parallel at the driveway's measured
# width, 7.0 m (the fix-the-rest build's
# number, his ground truth). Both edges join
# the line set for cross-track fixes. And a
# corridor can see heading, through RATES:
# driving at an angle to the lines, the range
# to the south edge grows at sin(angle) per
# metre travelled, and the range to the north
# edge shrinks at the same rate. Sampling the
# two ranges every 5 m of travel gives an
# implied heading; the estimator blends it
# in (gain 0.5), gated to readings within
# 20 degrees of its own heading. Modelling
# note, stated: the far edge is PLACED at the
# measured width - it is not independently
# surveyed in the map.
import importlib.util
import math
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TREE = _load("tree", os.path.join(
    HERE, "..", "behaviour-layer-run2-tree",
    "behaviour-layer-run2-tree.py"))
BL = TREE.BL
COOP = TREE.COOP
M = BL.M
T = BL.T
P = BL.P

TRUE_XY, TRUE_HD, TRUE_TH = [], [], []
for pose in COOP.WIDE:
    c, hd, ln, wd = BL.pose_rects(pose)[0]
    TRUE_XY.append(c)
    TRUE_HD.append(hd)
    # the docked first pose has no trailer heading
    # (the trailer is in the bay); the rig starts
    # straight, so articulation there is zero
    TRUE_TH.append(pose[3] if pose[3] is not None
                   else hd)
N = len(TRUE_XY)


def wrap(a):
    while a > 180.0:
        a -= 360.0
    while a <= -180.0:
        a += 360.0
    return a


STEP_D = [math.hypot(TRUE_XY[i + 1][0] - TRUE_XY[i][0],
                     TRUE_XY[i + 1][1] - TRUE_XY[i][1])
          for i in range(N - 1)]
STEP_DH = [wrap(TRUE_HD[i + 1] - TRUE_HD[i])
           for i in range(N - 1)]

# sensor parameters (stated, as before)
ODO_SCALE = 0.01
ODO_NOISE = 0.03
GYRO_BIAS = 0.03
GYRO_NOISE = 0.15
GPS_EVERY = 25
GPS_SIGMA = 1.5
GPS_GAIN = 0.5
COG_GAIN = 0.3
LM_GAIN = 0.6
PAIR_POS_GAIN = 0.6
PAIR_HD_GAIN = 0.5
PAIR_SEP_MIN = 15.0   # degrees between the pair
HITCH_SIGMA = 0.5     # degrees

GA = P.GATE_ALONG
GO = P.GATE_OFF
POST_TAPE = P._pt(GA + 2.27, GO + 3.54)
# name -> (point, range, sigma)
LANDMARKS = {
    "parked combo (PC)": (M.PC_CENTRE, 15.0, 0.3),
    "island centre": ((91.0, 57.8), 15.0, 0.3),
    "gate post (tape)": (POST_TAPE, 15.0, 0.3),
    "gate foot": (M.GATE_FOOT, 15.0, 0.3),
    "B7 door": (M._face_point(63.0), 15.0, 0.3),
}
for _fx in (75.6, 83.2, 90.6, 97.5, 103.5):
    _bx, _by = M._face_point(_fx)
    LANDMARKS[f"docked front {_fx:.0f}"] = (
        (_bx + M.FACE_N[0] * M.TRAILER_LEN,
         _by + M.FACE_N[1] * M.TRAILER_LEN), 15.0, 0.3)
# knob 2's set: big shapes, longer range, worse fix
STAGING = {
    "staging 38": ((155.0, 38.0), 30.0, 0.8),
    "staging 42": ((155.0, 42.0), 30.0, 0.8),
    "staging 46": ((155.0, 46.0), 30.0, 0.8),
}
SEEDS = (11, 22, 33, 44, 55, 66, 77, 88, 99, 111)

# the fence polyline (the map's own segments):
# lot-edge line to the gate foot, then the jog
FENCE_SEGS = [
    (M.FENCE_A, M.GATE_FOOT),
    (T.JOG0, T.JOG1),
    (T.JOG1, M.FENCE_B),
]
FENCE_RANGE = 12.0    # m - side-sensor reach
FENCE_SIGMA = 0.15    # m - a clean line target
FENCE_GAIN = 0.5

# v5's corridor: the driveway's two edges,
# west from the gate foot along the fence's
# direction, 7.0 m apart (measured width)
_GF = M.GATE_FOOT
_FD = M.FENCE_DIR
_FN = M.FENCE_N
DRIVE_LEN = 45.0
DRIVE_W = 7.0
SOUTH_EDGE = (_GF, (_GF[0] - _FD[0] * DRIVE_LEN,
                    _GF[1] - _FD[1] * DRIVE_LEN))
_N0 = (_GF[0] + _FN[0] * DRIVE_W,
       _GF[1] + _FN[1] * DRIVE_W)
NORTH_EDGE = (_N0, (_N0[0] - _FD[0] * DRIVE_LEN,
                    _N0[1] - _FD[1] * DRIVE_LEN))
DRIVEWAY_SEGS = [SOUTH_EDGE, NORTH_EDGE]
ALL_LINES = FENCE_SEGS + DRIVEWAY_SEGS
PHI = math.degrees(math.atan2(_FD[1], _FD[0]))
CORR_EVERY = 5.0      # m of travel per sample
CORR_GAIN = 0.5
CORR_GATE = 20.0      # degrees


def seg_proj(px, py, seg):
    (ax, ay), (bx, by) = seg
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else (
        (px - ax) * dx + (py - ay) * dy) / L2
    cx, cy = ax + t * dx, ay + t * dy
    return math.hypot(px - cx, py - cy), t, (cx, cy)


def closest_seg(px, py, segs=FENCE_SEGS):
    """Distance from a point to the nearest
    segment in the set, and the closest point."""
    best, bpt = 1e18, None
    for seg in segs:
        d, t, cpt = seg_proj(px, py, seg)
        tc = max(0.0, min(1.0, t))
        if tc != t:
            (ax, ay), (bx, by) = seg
            cpt = (ax + tc * (bx - ax),
                   ay + tc * (by - ay))
            d = math.hypot(px - cpt[0], py - cpt[1])
        if d < best:
            best, bpt = d, cpt
    return best, bpt


print(f"True run: the wide exit line, {N} poses; "
      f"{len(SEEDS)} seeds, worst headlines")
# --- CELL ---


def resect(ex, ey, eh, meas):
    """Solve a pose from two landmarks' ranges
    and body bearings by Gauss-Newton from the
    current estimate. meas: [(L, rho, beta), ...]
    Returns the solved (x, y, heading)."""
    s = np.array([ex, ey, math.radians(eh)])

    def residuals(sv):
        x, y, th = sv
        out = []
        for (lx, ly), rho, beta in meas:
            dx, dy = lx - x, ly - y
            r = math.hypot(dx, dy)
            b = math.degrees(math.atan2(dy, dx)) \
                - math.degrees(th)
            out.append(r - rho)
            out.append(math.radians(wrap(b - beta))
                       * max(r, 1.0))
        return np.array(out)

    for _ in range(4):
        r0 = residuals(s)
        J = np.zeros((len(r0), 3))
        for k in range(3):
            sv = s.copy()
            sv[k] += 1e-5 if k < 2 else 1e-6
            J[:, k] = (residuals(sv) - r0) \
                / (1e-5 if k < 2 else 1e-6)
        try:
            delta = np.linalg.solve(
                J.T @ J + 1e-9 * np.eye(3), -J.T @ r0)
        except np.linalg.LinAlgError:
            break
        s = s + delta
        if np.max(np.abs(delta)) < 1e-6:
            break
    return s[0], s[1], math.degrees(s[2])


def run_mode(mode, seed, pairs=False, big=False,
             weighted=False, fence=False,
             corridor=False, zero_noise=False):
    rng = random.Random(seed)
    marks = dict(LANDMARKS)
    if big:
        marks.update(STAGING)
    ex, ey = TRUE_XY[0]
    eh = TRUE_HD[0]
    est = [(ex, ey)]
    est_hd = [eh]
    perr, herr = [0.0], [0.0]
    last_fix = None
    turn_since_fix = 0.0
    pair_fixes = 0
    trav = 0.0
    corr_prev = None
    corr_fixes = 0
    for i in range(N - 1):
        if zero_noise:
            d_meas = STEP_D[i]
            dh_meas = STEP_DH[i]
        else:
            d_meas = STEP_D[i] * (1 + ODO_SCALE) \
                + rng.gauss(0, ODO_NOISE)
            dh_meas = STEP_DH[i] + GYRO_BIAS \
                + rng.gauss(0, GYRO_NOISE)
        eh = eh + dh_meas
        turn_since_fix += abs(dh_meas)
        ex = ex + d_meas * math.cos(math.radians(eh))
        ey = ey + d_meas * math.sin(math.radians(eh))
        tx, ty = TRUE_XY[i + 1]
        thd = TRUE_HD[i + 1]
        if mode in ("B", "C") and not zero_noise \
                and (i + 1) % GPS_EVERY == 0:
            fx = tx + rng.gauss(0, GPS_SIGMA)
            fy = ty + rng.gauss(0, GPS_SIGMA)
            ex = ex + GPS_GAIN * (fx - ex)
            ey = ey + GPS_GAIN * (fy - ey)
            if last_fix is not None:
                dx = fx - last_fix[0]
                dy = fy - last_fix[1]
                if math.hypot(dx, dy) > 5.0 \
                        and turn_since_fix < 5.0:
                    cog = math.degrees(
                        math.atan2(dy, dx))
                    eh = eh + COG_GAIN * wrap(cog - eh)
            last_fix = (fx, fy)
            turn_since_fix = 0.0
        if mode == "C" and not zero_noise:
            in_range = []
            for name, ((lx, ly), rng_m, sig) \
                    in marks.items():
                d_true = math.hypot(lx - tx, ly - ty)
                if d_true <= rng_m:
                    in_range.append(
                        (name, lx, ly, sig, d_true))
            # per-landmark position fixes (v2's
            # channel; knob 3 weights the gain)
            for name, lx, ly, sig, d_true in in_range:
                rx = (lx - tx) + rng.gauss(0, sig)
                ry = (ly - ty) + rng.gauss(0, sig)
                ix, iy = lx - rx, ly - ry
                gain = LM_GAIN
                if weighted:
                    d_est = math.hypot(lx - ex, ly - ey)
                    gain = LM_GAIN * (
                        1 - 0.5 * min(
                            d_est / 15.0, 1.0))
                ex = ex + gain * (ix - ex)
                ey = ey + gain * (iy - ey)
            # knob 1: the bearing pair
            if pairs and len(in_range) >= 2:
                in_range.sort(key=lambda r: r[4])
                (n1, x1, y1, s1, _), \
                    (n2, x2, y2, s2, _) = \
                    in_range[0], in_range[1]
                meas = []
                for (lx, ly, sig) in (
                        (x1, y1, s1), (x2, y2, s2)):
                    rho = math.hypot(lx - tx, ly - ty) \
                        + rng.gauss(0, sig)
                    beta = wrap(math.degrees(
                        math.atan2(ly - ty, lx - tx))
                        - thd) + rng.gauss(0, 1.5)
                    meas.append(((lx, ly), rho, beta))
                sep = abs(wrap(meas[0][2] - meas[1][2]))
                if sep >= PAIR_SEP_MIN:
                    sx, sy, sh = resect(ex, ey, eh, meas)
                    if math.hypot(sx - ex, sy - ey) < 8.0:
                        ex = ex + PAIR_POS_GAIN * (sx - ex)
                        ey = ey + PAIR_POS_GAIN * (sy - ey)
                        eh = eh + PAIR_HD_GAIN * wrap(sh - eh)
                        pair_fixes += 1
            # v4's knob: the fence line. Fires on
            # the true distance (the sensor sees
            # the real fence); the estimator
            # corrects along the normal of ITS
            # closest segment, cross-track only.
            # In v5 the driveway edges join the
            # line set when the corridor is on.
            if fence:
                lines = ALL_LINES if corridor \
                    else FENCE_SEGS
                d_true, _ = closest_seg(tx, ty, lines)
                if d_true <= FENCE_RANGE:
                    meas_d = d_true + rng.gauss(
                        0, FENCE_SIGMA)
                    d_est, (cx, cy) = closest_seg(
                        ex, ey, lines)
                    nx, ny = ex - cx, ey - cy
                    nn = math.hypot(nx, ny)
                    if nn > 1e-6:
                        corr = FENCE_GAIN * (
                            meas_d - d_est)
                        ex = ex + corr * nx / nn
                        ey = ey + corr * ny / nn
            # v5's knob: the corridor heading.
            # Sample the two edge ranges every
            # CORR_EVERY metres of travel; their
            # rates of change imply the heading
            # against the lines' known direction.
            if corridor:
                trav += d_meas
                dS, tS, _ = seg_proj(tx, ty,
                                     SOUTH_EDGE)
                dN, tN, _ = seg_proj(tx, ty,
                                     NORTH_EDGE)
                if dS <= FENCE_RANGE \
                        and dN <= FENCE_RANGE \
                        and 0.0 <= tS <= 1.0 \
                        and 0.0 <= tN <= 1.0:
                    mS = dS + rng.gauss(0, FENCE_SIGMA)
                    mN = dN + rng.gauss(0, FENCE_SIGMA)
                    if corr_prev is None:
                        corr_prev = (trav, mS, mN)
                    elif trav - corr_prev[0] \
                            >= CORR_EVERY:
                        dt = trav - corr_prev[0]
                        rS = (mS - corr_prev[1]) / dt
                        rN = (mN - corr_prev[2]) / dt
                        aS = PHI + math.degrees(
                            math.asin(max(-1.0, min(
                                1.0, rS))))
                        aN = PHI + math.degrees(
                            math.asin(max(-1.0, min(
                                1.0, -rN))))
                        off = 0.5 * (wrap(aS - eh)
                                     + wrap(aN - eh))
                        if abs(off) < CORR_GATE:
                            eh = eh + CORR_GAIN * off
                            corr_fixes += 1
                        corr_prev = (trav, mS, mN)
        est.append((ex, ey))
        est_hd.append(eh)
        perr.append(math.hypot(ex - tx, ey - ty))
        herr.append(abs(wrap(eh - thd)))
    return est, est_hd, perr, herr, pair_fixes, corr_fixes


def grade(mode, **kw):
    worst = None
    for seed in SEEDS:
        est, est_hd, perr, herr, pf, cf = run_mode(
            mode, seed, **kw)
        row = (max(perr), sum(perr) / len(perr),
               perr[-1], max(herr), pf, est, est_hd,
               cf)
        if worst is None or row[0] > worst[0]:
            worst = row
    return worst


_, _, p0, h0, _, _ = run_mode("A", 0, zero_noise=True)
print(f"\nIntegrator check (noise zeroed): max "
      f"position error {max(p0):.3f} m, max heading "
      f"error {max(h0):.3f} deg - "
      f"{'PASS' if max(p0) < 0.05 else 'FAIL'}")

print("\nTHE LADDER - v4's final against v5 "
      "(worst of 10 seeds):")
V4_KW = {"pairs": True, "big": True,
         "weighted": True, "fence": True}
ladder = [
    ("S4  v4 final config", V4_KW),
    ("S5  + two-line corridor",
     {**V4_KW, "corridor": True}),
]
stage_rows = {}
for tag, kw in ladder:
    w = grade("C", **kw)
    stage_rows[tag] = w
    print(f"  {tag}: max {w[0]:.2f} m, mean "
          f"{w[1]:.2f} m, final {w[2]:.2f} m, "
          f"heading {w[3]:.1f} deg"
          + (f", pair fixes {w[4]}" if kw.get("pairs")
             else "")
          + (f", corridor fixes {w[7]}"
             if kw.get("corridor") else "")
          + f" - {'WITHIN the 1.0 m bar' if w[0] < 1.0 else 'over the bar'}")
FINAL_KW = {**V4_KW, "corridor": True}
# --- CELL ---

print("\nFULL TABLE - final v5 configuration:")
final = {}
for mode in ("A", "B", "C"):
    w = grade(mode, **(FINAL_KW if mode == "C"
                       else {}))
    final[mode] = w
    print(f"Mode {mode}: max {w[0]:.2f} m, mean "
          f"{w[1]:.2f} m, final {w[2]:.2f} m, "
          f"max heading error {w[3]:.1f} deg - "
          f"{'WITHIN the 1.0 m bar' if w[0] < 1.0 else 'OVER the 1.0 m bar'}")

# The payoff at the gate post (tape face, as in
# the post-tape check), and knob 4: the hitch.


def lane_offset(points, radius=16.0):
    gx, gy = M.GATE_FOOT
    offs = sorted(
        T.line_offset((p[0], p[1])) for p in points
        if math.hypot(p[0] - gx, p[1] - gy) <= radius)
    return offs[len(offs) // 2]


FACE_OFF = lane_offset(COOP.WIDE_PTS) - 4.55 / 2
FACE = [P._pt(GA, FACE_OFF),
        P._pt(GA + 4.54, FACE_OFF)]


def trailer_clear(poses):
    best = 1e9
    for pose in poses:
        rects = BL.pose_rects(pose)
        if len(rects) < 2:
            continue
        c, hd, ln, wd = rects[1]
        d = BL.rect_dist(BL.rect_poly(c, hd, ln, wd),
                         FACE)
        if d < best:
            best = d
    return best


true_clear = trailer_clear(COOP.WIDE)
print(f"\nTrue trailer clearance at the post: "
      f"{true_clear:+.2f} m")
est, est_hd = stage_rows[
    "S5  + two-line corridor"][5], stage_rows[
    "S5  + two-line corridor"][6]
t_pts, t_heads = M.trailer_follow(est, est_hd)
bel_model = trailer_clear(
    list(zip(est, est_hd, t_pts, t_heads)))
print(f"Mode C believed (follow-model trailer): "
      f"{bel_model:+.2f} m - off by "
      f"{bel_model - true_clear:+.2f} m")
# knob 4: believed trailer heading = estimated
# tractor heading + measured articulation
rng = random.Random(111)
hitch_th = []
for i in range(N):
    art_true = wrap(TRUE_TH[i] - TRUE_HD[i])
    art_meas = art_true + rng.gauss(0, HITCH_SIGMA)
    hitch_th.append(wrap(est_hd[i] + art_meas))
bel_hitch = trailer_clear(
    list(zip(est, est_hd, t_pts, hitch_th)))
print(f"Mode C believed (hitch trailer, knob 4): "
      f"{bel_hitch:+.2f} m - off by "
      f"{bel_hitch - true_clear:+.2f} m")
# --- CELL ---


def render(path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a",
        "#e8862e", "#8e44ad", "#57ab3f"])
    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(15, 7.5),
        gridspec_kw={"width_ratios": [1.5, 1]})
    ax.imshow(T._base_cls(), origin="lower",
              cmap=cmap, vmin=0, vmax=5,
              interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT), aspect="equal")
    T._draw_fence(ax)
    ax.plot([p[0] for p in COOP.WIDE_PTS],
            [p[1] for p in COOP.WIDE_PTS],
            color="#148f77", lw=2, label="true path")
    ax.plot([p[0] for p in est],
            [p[1] for p in est], color="#922b21",
            lw=1.6, linestyle="--",
            label="estimated path (v5, mode C)")
    for name, ((lx, ly), r_m, s_g) in {
            **LANDMARKS, **STAGING}.items():
        ax.plot(lx, ly, marker="*", color="#2e4053",
                markersize=13,
                markeredgecolor="white", zorder=8)
    ax.annotate("staging row (30 m range)",
                (155, 42), fontsize=9, color="#2e4053",
                xytext=(118, 34))
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlabel("x - metres east along the bays")
    ax.set_ylabel("y - metres north from dock face")
    ax.set_title("Localization v5: truth vs estimate")
    # re-run the two stages' worst seeds for curves
    for tag, kw, col in (
            ("S4 - v4 final", V4_KW, "#922b21"),
            ("S5 - v5 final",
             FINAL_KW, "#148f77")):
        worst = None
        for seed in SEEDS:
            _, _, pr, _, _, _ = run_mode("C", seed, **kw)
            if worst is None or max(pr) > max(worst):
                worst = pr
        ax2.plot(range(len(worst)), worst,
                 color=col, lw=1.6, label=tag)
    ax2.axhline(1.0, color="black", lw=1,
                linestyle=":")
    ax2.annotate("the 1.0 m bar", (2, 1.05),
                 fontsize=9)
    ax2.set_xlabel("tick along the exit")
    ax2.set_ylabel("position error (m)")
    ax2.set_title("Error: v4 final vs v5 final")
    ax2.legend(fontsize=9)
    fig.savefig(path_png, dpi=110, bbox_inches="tight")
    print(f"saved {path_png}")


render(os.path.join(HERE, "localization-run2-v5.png"))
