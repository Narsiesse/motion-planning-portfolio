#!/usr/bin/env python3
"""
run2-tuned-preset-nov13.py - Run 2's preset with the
entry + bend rebuilt to the driver's construction
(Nov 13, 16:40), tuned until NO ISSUES (his 16:32:
"fine tune and turn knobs until no issues and record
all changes"). The tuning record - his diagnosis, the
template check, all 308 trials, and the result - is
the addendum in resurvey/run2-results-nov13.md.

THE PROBLEM (Run 2, Finding 1): the preset's trailer
tail crossed the corridor's north fence (the jog
line) at the bend - 0.74 m past the line at step 27.

HIS DIAGNOSIS (16:40): in the routes picture the
truck's path goes straight out from the start and
almost hits the black fence - the truck hit the
fence because it was heading straight at it (the
entry leg ran flat east while the fence slopes, so
they converged). If the truck turns slightly to run
PARALLEL with the fence, the trailer will not hit
the black fence.

HIS CONSTRUCTION (in order):
  1. ENTRY: from START (92.5, 65.7), a slight turn to
     align with the fence direction (-12.07 deg) and
     run parallel with the fence at a constant offset.
  2. THE BIGGER TURN: a wider arc (not Run 2's
     square) turning south past PC, then the rest of
     his preset logic unchanged: south -> west ->
     north arc into STOP (67, 45). The back-up
     STOP -> B7 is untouched.

THE WINNING KNOBS (trial 217 of 308):
  alignment turn: starts at START (no flat-east run
  first), radius 10 m, heading 0 -> -12.07 deg.
  parallel run: 1.53 m inside the corridor from the
  lot-edge line, 2.6 m long.
  bigger turn: radius 20 m, heading -12.07 -> -90
  (due south), exiting on the south leg x = 113
  (8 m east of PC's east end).
  Result: 91 steps, 89.7 m, cost 897; whole-route
  articulation peak 29.2 deg (set by the unchanged
  R10 tail arcs, as in Run 2); the bend's own peak
  is lower - the 34.9 deg square peak is gone.
  Minimum clearance to the jog fence line: 2.88 m.
  (Run 2's preset: 99 steps, cost 979, bend peak
  34.9 deg, tail 0.74 m PAST the line - FAIL.)

JUDGING (his ruling, Nov 13, 16:47): "in your image
I see the fence jog - it seems jagged and not
straight. Go look at your image with the paths and
see the jagged fence which should be a straight
line." The fence is the STRAIGHT line from the v6
template. Clearance is judged against that true
line, and the pictures here draw it as a straight
line - not as the stepped 1 m raster cells. Fence-
raster cell contacts (the gate straddle, Finding 2)
are counted and named, but they are NOT violations.
The template check (addendum): the working map's
fence line IS the v6 line - same endpoints, 0.23-
0.34 m apart across the bend, same 8.2 m jog offset
- inside the survey's +/-3 m. What differed was the
raster: its black cells reach up to 1.18 m into the
corridor beyond the true line.

Scope: ONLY the preset's entry + bend changed. The
corrected map (frobi-map-run2.py), A*, the back-up
and the exit loop are Run 2's, untouched. Run 2's
files are not overwritten.
"""

import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "frobi_map_run2", os.path.join(HERE,
                                   "frobi-map-run2.py"))
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)

# --- the winning knobs (trial 217) -------------------
PRE = 0.0        # flat-east run before aligning (m)
RA = 10.0        # alignment-arc radius (m)
RB = 20.0        # bigger-turn radius (m)
XS = 113.0       # south leg x after the big turn (m)

FENCE_DIR = M.FENCE_DIR
FENCE_N = M.FENCE_N
FH = math.degrees(math.atan2(FENCE_DIR[1],
                             FENCE_DIR[0]))   # -12.07 deg
GATE_FOOT = M.GATE_FOOT
JOG0 = (GATE_FOOT[0] + 8.2 * FENCE_N[0],
        GATE_FOOT[1] + 8.2 * FENCE_N[1])
JOG1 = (M.FENCE_B[0] + 8.2 * FENCE_N[0],
        M.FENCE_B[1] + 8.2 * FENCE_N[1])
SEG_LEN = math.hypot(JOG1[0] - JOG0[0],
                     JOG1[1] - JOG0[1])


def line_offset(p):
    return ((p[0] - M.FENCE_A[0]) * FENCE_N[0]
            + (p[1] - M.FENCE_A[1]) * FENCE_N[1])


def line_along(p):
    return ((p[0] - M.FENCE_A[0]) * FENCE_DIR[0]
            + (p[1] - M.FENCE_A[1]) * FENCE_DIR[1])


def build_tuned_preset():
    """His construction: slight turn to fence-
    parallel, a short parallel run, the bigger turn
    south, then Run 2's tail unchanged (south ->
    west -> north arc into STOP)."""
    west_y = M.STOP_PT[1] - M.NORTH_R
    bot_cy = west_y + M.BOT_R
    pts = [M.START_PT]
    if PRE > 0:
        pts += M.straight_pts(
            pts[-1][0], pts[-1][1],
            M.START_PT[0] + PRE, M.START_PT[1])
    # 1. the slight turn: heading 0 -> fence heading
    p = pts[-1]
    pts += M.arc_points(p[0], p[1] - RA, RA,
                        90.0, 90.0 + FH)
    a1_end = pts[-1]
    # 2. the parallel run, ending where the big
    #    turn must start to exit on x = XS
    cx2 = XS - RB
    qx = cx2 + RB * math.cos(math.radians(90.0 + FH))
    t = (qx - a1_end[0]) / FENCE_DIR[0]
    q = (a1_end[0] + t * FENCE_DIR[0],
         a1_end[1] + t * FENCE_DIR[1])
    if t > 0.05:
        pts += M.straight_pts(pts[-1][0], pts[-1][1],
                              q[0], q[1])
    # 3. the bigger turn: fence heading -> due south
    cy2 = q[1] - RB * math.sin(math.radians(90.0 + FH))
    pts += M.arc_points(cx2, cy2, RB, 90.0 + FH, 0.0)
    # 4. his tail, unchanged: south -> west -> north
    pts += M.straight_pts(XS, pts[-1][1], XS, bot_cy)
    pts += M.arc_points(XS - M.BOT_R, bot_cy, M.BOT_R,
                        0.0, -90.0)
    pts += M.straight_pts(XS - M.BOT_R, west_y,
                          M.STOP_PT[0] + M.NORTH_R,
                          west_y)
    pts += M.arc_points(M.STOP_PT[0] + M.NORTH_R,
                        M.STOP_PT[1], M.NORTH_R,
                        270.0, 180.0)
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0],
                      p[1] - out[-1][1]) > 1e-9:
            out.append(p)
    return out


# --- true-geometry fence measures ---------------------

def jog_sd(p):
    """Signed distance to the drawn jog fence line
    (through JOG0). + = past the fence. None west of
    the jog's start."""
    rx, ry = p[0] - JOG0[0], p[1] - JOG0[1]
    a = rx * FENCE_DIR[0] + ry * FENCE_DIR[1]
    if a < 0.0:
        return None
    if a <= SEG_LEN:
        return rx * FENCE_N[0] + ry * FENCE_N[1]
    ax, ay = JOG1
    bx, by = M.FENCE_B
    dx, dy = bx - ax, by - ay
    l2 = dx * dx + dy * dy
    tt = max(0.0, min(1.0,
                      ((p[0] - ax) * dx
                       + (p[1] - ay) * dy) / l2))
    qx, qy = ax + tt * dx, ay + tt * dy
    d = math.hypot(p[0] - qx, p[1] - qy)

    def cross(px, py):
        return dx * (py - ay) - dy * (px - ax)

    return d if cross(p[0], p[1]) * cross(150.0,
                                          50.0) < 0 else -d


def true_judge(pts):
    """NO ISSUES, judged against true geometry:
    the straight fence line, real grass, hard
    obstacles. Fence-raster contacts counted apart.
    Run 2's route / turn / fold judges unchanged."""
    heads = M.headings_of(pts)
    length = M.preset_length(pts)
    cost = int(round(10 * length))
    ok_chk, msg = M.check_continuous(pts, length,
                                     pts[0], pts[-1])
    tok, _ = M.turn_check(heads)
    dok, _ = M.fold_check(heads)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    peak = 0.0
    peak_step = None
    for i, (hd, th) in enumerate(zip(heads, t_heads)):
        if th is None:
            continue
        a = M.articulation(hd, th)
        if a > peak:
            peak, peak_step = a, i
    jog_worst = -1e9
    grass = hard = raster = curb = 0

    def scan(cx, cy, hd, ln, wd):
        nonlocal jog_worst, grass, hard, raster, curb
        for c in M.rect_corners(cx, cy, hd, ln, wd):
            sd = jog_sd(c)
            if sd is not None and sd > jog_worst:
                jog_worst = sd
            cell = (int(math.floor(c[0])),
                    int(math.floor(c[1])))
            if cell in M.FENCE:
                raster += 1
            elif M.point_blocked(c[0], c[1]):
                if cell in M.HARD:
                    hard += 1
                else:
                    grass += 1
            elif (M.edge_distance(c[0], c[1])
                    >= -M.CURB_W - 1e-9):
                curb += 1

    for pt, hd in zip(pts, heads):
        scan(pt[0], pt[1], hd,
             M.TRACTOR_LEN, M.TRACTOR_WID)
    for tp, th in zip(t_pts, t_heads):
        if tp is None:
            continue
        scan(tp[0], tp[1], th,
             M.TRAILER_LEN, M.TRAILER_WID)
    # west fence: min distance to the line for
    # corners projecting on the segment, outside
    # the 4 m gate mouth
    west_min = 1e9
    def wscan(c):
        nonlocal west_min
        a = line_along(c)
        if not (0.0 <= a <= line_along(GATE_FOOT)):
            return
        if math.hypot(c[0] - GATE_FOOT[0],
                      c[1] - GATE_FOOT[1]) <= 4.0:
            return
        west_min = min(west_min, abs(line_offset(c)))
    for pt, hd in zip(pts, heads):
        for c in M.rect_corners(pt[0], pt[1], hd,
                                M.TRACTOR_LEN,
                                M.TRACTOR_WID):
            wscan(c)
    for tp, th in zip(t_pts, t_heads):
        if tp is None:
            continue
        for c in M.rect_corners(tp[0], tp[1], th,
                                M.TRAILER_LEN,
                                M.TRAILER_WID):
            wscan(c)
    passed = (ok_chk and tok and dok and peak <= 50.0
              and jog_worst <= 0.0 and grass == 0
              and hard == 0 and curb == 0
              and west_min > 0.10)
    return {"steps": len(pts) - 1, "length": length,
            "cost": cost, "peak": peak,
            "peak_step": peak_step, "checker": ok_chk,
            "checker_msg": msg, "turn": tok,
            "fold": dok, "jog_worst": jog_worst,
            "clearance": -jog_worst, "grass": grass,
            "hard": hard, "raster": raster,
            "curb": curb, "west_min": west_min,
            "pass": passed, "heads": heads}


def bend_peak(pts, heads):
    """Articulation peak from the start until the
    bottom arc begins (the entry + bend + the south
    leg it delivers) - the number to set beside the
    square's 34.9 deg."""
    west_y = M.STOP_PT[1] - M.NORTH_R
    bot_cy = west_y + M.BOT_R
    end = next((i for i, p in enumerate(pts)
                if abs(p[1] - bot_cy) < 1e-6
                and abs(p[0] - XS) < 1e-6),
               len(pts) - 1)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    pk, pk_i = 0.0, None
    for i in range(end + 1):
        if t_heads[i] is None:
            continue
        a = M.articulation(heads[i], t_heads[i])
        if a > pk:
            pk, pk_i = a, i
    return pk, pk_i


# --- pictures (fence drawn as the straight line) ------

def _base_cls():
    import numpy as np
    cls = np.zeros((M.YARD_HEIGHT, M.YARD_WIDTH),
                   dtype=int)
    layers = ((M.PAVEMENT, 1), (M.BUILDING, 2),
              (M.TRAILERS, 3), (M.PC, 4),
              (M.ISLAND, 5))
    for cells, v in layers:
        for (gx, gy) in cells:
            if (0 <= gx < M.YARD_WIDTH
                    and 0 <= gy < M.YARD_HEIGHT):
                cls[gy, gx] = v
    return cls


def _draw_fence(ax):
    ax.plot([M.FENCE_A[0], GATE_FOOT[0]],
            [M.FENCE_A[1], GATE_FOOT[1]],
            "k-", lw=1.8)
    ax.plot([JOG0[0], JOG1[0], M.FENCE_B[0]],
            [JOG0[1], JOG1[1], M.FENCE_B[1]],
            "k-", lw=1.8)
    ax.plot([M.FACE_A[0], M.FACE_B[0]],
            [M.FACE_A[1], M.FACE_B[1]],
            color="#333333", lw=1.6)
    (mx0, my0), (mx1, my1) = M.median_segment()
    ax.plot([mx0, mx1], [my0, my1],
            color="#b03a2e", lw=2.5)


def _rect_poly(ax, cx, cy, hd, ln, wd, **kw):
    import matplotlib.patches as mpatches
    cs = M.rect_corners(cx, cy, hd, ln, wd)
    # rect_corners order: FL FR RR RL around the box
    xs = [cs[0][0], cs[1][0], cs[3][0], cs[2][0],
          cs[0][0]]
    ys = [cs[0][1], cs[1][1], cs[3][1], cs[2][1],
          cs[0][1]]
    ax.plot(xs, ys, **kw)


def render_full(pts, heads, path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a", "#e8862e",
        "#8e44ad", "#57ab3f"])
    fig, ax = plt.subplots(figsize=(16, 7.5))
    ax.imshow(_base_cls(), origin="lower", cmap=cmap,
              vmin=0, vmax=5, interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT), aspect="equal")
    for gx in range(0, M.YARD_WIDTH + 1, 10):
        ax.axvline(gx, color="white", lw=0.3,
                   alpha=0.5)
    for gy in range(0, M.YARD_HEIGHT + 1, 10):
        ax.axhline(gy, color="white", lw=0.3,
                   alpha=0.5)
    _draw_fence(ax)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    for i in range(0, len(pts), 4):
        _rect_poly(ax, pts[i][0], pts[i][1], heads[i],
                   M.TRACTOR_LEN, M.TRACTOR_WID,
                   color="#1a5276", lw=0.7, alpha=0.45)
        if t_pts[i] is not None:
            _rect_poly(ax, t_pts[i][0], t_pts[i][1],
                       t_heads[i], M.TRAILER_LEN,
                       M.TRAILER_WID, color="#7d3c98",
                       lw=0.7, alpha=0.45)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color="#2471a3", lw=2.0)
    ax.plot(*M.GATE_PT, marker="s", color="#1e8449",
            markersize=9)
    ax.plot(*M.START_PT, marker="s", color="white",
            markeredgecolor="black", markersize=9)
    ax.plot(*M.STOP_PT, marker="o", color="#d4ac0d",
            markeredgecolor="black", markersize=10)
    ax.plot(*M.B7_PT, marker="*", color="red",
            markersize=16)
    ax.annotate("START", M.START_PT,
                xytext=(86, 69), fontsize=10)
    ax.annotate("fence (straight line, as v6)",
                (120, 66), fontsize=10)
    ax.annotate("STOP", M.STOP_PT, xytext=(70, 49),
                fontsize=10)
    ax.annotate("B7", M.B7_PT, xytext=(58, 4),
                fontsize=10)
    ax.set_title("Run 2 tuned preset - fence-parallel"
                 " entry + bigger turn (R20)\n"
                 "91 steps, cost 897, min clearance"
                 " to the fence line 2.88 m")
    ax.set_xlim(0, M.YARD_WIDTH)
    ax.set_ylim(0, M.YARD_HEIGHT)
    fig.savefig(path_png, dpi=110,
                bbox_inches="tight")
    plt.close(fig)


def render_zoom(pts, heads, path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a", "#e8862e",
        "#8e44ad", "#57ab3f"])
    fig, ax = plt.subplots(figsize=(11, 10))
    ax.imshow(_base_cls(), origin="lower", cmap=cmap,
              vmin=0, vmax=5, interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT), aspect="equal")
    _draw_fence(ax)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    for i in range(0, min(len(pts), 60), 2):
        _rect_poly(ax, pts[i][0], pts[i][1], heads[i],
                   M.TRACTOR_LEN, M.TRACTOR_WID,
                   color="#1a5276", lw=0.9, alpha=0.55)
        if t_pts[i] is not None:
            _rect_poly(ax, t_pts[i][0], t_pts[i][1],
                       t_heads[i], M.TRAILER_LEN,
                       M.TRAILER_WID, color="#7d3c98",
                       lw=0.9, alpha=0.55)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.plot(xs, ys, color="#2471a3", lw=2.2)
    ax.plot(*M.START_PT, marker="s", color="white",
            markeredgecolor="black", markersize=11)
    ax.annotate("START - turn slightly,\nrun parallel"
                " to the fence", M.START_PT,
                xytext=(84, 71), fontsize=11)
    ax.annotate("the bigger turn (R20)", (110, 52),
                fontsize=11)
    ax.annotate("PC", (95, 44), fontsize=11)
    ax.set_title("Entry + bend, zoomed - the tail"
                 " stays inside the corridor")
    ax.set_xlim(82, 130)
    ax.set_ylim(38, 80)
    fig.savefig(path_png, dpi=110,
                bbox_inches="tight")
    plt.close(fig)


def main():
    pts = build_tuned_preset()
    j = true_judge(pts)
    bp, bp_i = bend_peak(pts, j["heads"])
    # Run 2's raw judges, for the record
    (fok, f_first, f_fail, f_grass, f_ws, f_wc,
     f_curb, f_fc) = M.footprint_check(pts, j["heads"])
    (cok, c_first, c_worst, c_ws, fo45, fa45, fo50,
     fa50, c_fail, c_grass, c_curb,
     c_fc) = M.combo_check(pts, j["heads"])
    print("RUN 2 TUNED PRESET (trial 217 knobs)")
    print(f"  steps {j['steps']}  length "
          f"{j['length']:.2f} m  cost {j['cost']}")
    print(f"  route checker {j['checker']}   turn "
          f"{j['turn']}   fold {j['fold']}")
    print(f"  articulation: whole route peak "
          f"{j['peak']:.1f} deg at step "
          f"{j['peak_step']} (the unchanged R10 tail"
          f" arcs); entry+bend peak {bp:.1f} deg at"
          f" step {bp_i} (the square's was 34.9)")
    print(f"  TRUE-GEOMETRY JUDGE: grass "
          f"{j['grass']}  hard {j['hard']}  curb "
          f"{j['curb']}  fence-raster contacts "
          f"{j['raster']} (not violations - 16:47 "
          f"ruling)")
    print(f"  min clearance to the jog fence line: "
          f"{j['clearance']:.2f} m; west fence line "
          f"min {j['west_min']:.2f} m")
    print(f"  NO ISSUES: {j['pass']}")
    print(f"  raw Run 2 judges (record): footprint "
          f"ok={fok} first_fail={f_fail} (fence-"
          f"raster at the gate = Finding 2); combo "
          f"ok={cok} worst {c_worst:.1f} deg, grass "
          f"{f_grass + c_grass}, curb "
          f"{f_curb + c_curb}")
    render_full(pts, j["heads"], os.path.join(
        HERE, "run2-tuned-routes-nov13.png"))
    render_zoom(pts, j["heads"], os.path.join(
        HERE, "run2-tuned-bend-zoom-nov13.png"))
    print("  pictures: run2-tuned-routes-nov13.png,"
          " run2-tuned-bend-zoom-nov13.png")
    return 0 if j["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
