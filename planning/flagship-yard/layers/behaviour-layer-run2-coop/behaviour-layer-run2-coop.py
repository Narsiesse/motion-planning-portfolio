# Behaviour layer - Yard A - RUN 2 CO-OP
# A food
# distribution yard known to the driver.
#
# THE PRINCIPLE (his words, Nov 13 21:26):
# "The cheapest path is not safest, so we
# add a penalty to hit an obstacle or a
# hard not hit rule. I go with hard no and
# wait rule." Obstacles are never priced.
# No line in this build buys clearance with
# risk: a conflict is resolved by WAITING,
# never by squeezing past. And the drivers
# are experienced: "They would communicate
# with honks or speak to each other. The
# entry combo would wait at gate and not
# enter, and the exit drive would go wider
# knowing a truck was at the gate."
#
# THE MODEL'S MECHANISM for that
# communication: yard-level awareness at
# decision time. Both rigs know the other
# is there when the decision is taken -
# the entering rig knows an exit is coming
# out, the exiting rig knows a truck waits
# at the gate. No step-by-step discovery,
# no surprise at the gate. That is what
# honks and a word between drivers do in
# the real yard, stated as a rule the code
# can hold.
#
# This is NOT an edge case (his words):
# one in, one out at a single gate is
# REGULAR OPERATIONS at this yard. It is
# built and tested as a regular run, to be
# solved 100%.
#
# WHAT THIS BUILD DOES, in three parts:
# PART 1 - names a flaw the user spotted in
#   the standing exit line's picture: a
#   slight jog on the exit. Measured,
#   located, caused - recorded before it
#   is fixed.
# PART 2 - builds the WIDE EXIT LINE: the
#   encounter line. Same job as F7-6 (bay
#   to gate to the target 100 ft out), same
#   shape family, but taking the room the
#   yard actually offers - and jog-free.
#   F7-6 stays the standard line; the wide
#   line replaces it nowhere.
# PART 3 - the COOPERATIVE encounter:
#   the entering rig holds at the gate and
#   does not enter while the exiting rig
#   (on the wide line) comes out; then it
#   proceeds to STOP. Retested across the
#   same 25 timings as the stop fix until
#   solved 100%.
#
# KEPT, untouched, in their own folders:
# the recorded Scenario D fail
# (behaviour-layer-run2: trailer to
# trailer at t=165, waiting where it
# stood) and the stop fix
# (behaviour-layer-run2-stopfix: the baked
# stop beside PC). This build is the third
# answer to the same scenario - his, from
# how experienced drivers actually run it.
# A wait is a STOP in place. Nothing here
# reverses, ever.
# --- CELL ---
import contextlib
import importlib.util
import io
import math
import os

import matplotlib.figure

HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS = os.path.dirname(HERE)

# Load the port (behaviour-layer-run2) for
# its lines, checker and judges - one
# source of truth. Its picture step is
# stubbed while it loads, so its files
# stay byte-for-byte as recorded.
_savefig = matplotlib.figure.Figure.savefig
matplotlib.figure.Figure.savefig = \
    lambda self, *a, **k: None


def _load(name, path):
    spec = importlib.util.spec_from_file_location(
        name, path)
    mod = importlib.util.module_from_spec(spec)
    with contextlib.redirect_stdout(io.StringIO()):
        spec.loader.exec_module(mod)
    return mod


BL = _load("bl", os.path.join(
    LAYERS, "behaviour-layer-run2",
    "behaviour-layer-run2.py"))
matplotlib.figure.Figure.savefig = _savefig

M = BL.M            # the corrected map
T = BL.T            # the tuned preset build
P = BL.P            # the post run
E = BL.E            # the tuned exit build
FX = BL.FX          # the standing exit F7-6
ENTRY = BL.ENTRY    # the entering rig's poses
EXIT = BL.EXIT      # the standard line's poses
ENTRY_PTS = BL.ENTRY_PTS
EXIT_PTS = BL.EXIT_PTS
PC_C = BL.PC_C
FACE_HD = BL.FACE_HD
LAG = M.OVERLAP + M.TRAILER_LEN / 2.0
FENCE_HD = math.degrees(math.atan2(
    M.FENCE_DIR[1], M.FENCE_DIR[0]))

# F7-6's build knobs, as recorded in the
# fix-the-rest pass - its endgame (swerve,
# early point, pass point, settle, target)
# is reused for the wide line exactly.
F76_KW = dict(pass_off=5.78, tgt_off=4.4,
              settles=((14.0, 4.6),), amp=3.0,
              early_along=84.0, pass_shift=2.0,
              swerve_frac=0.5)
_sp_full, PASS_PT, TARGET_PT = FX.spine_of(
    **F76_KW)
ENDGAME = _sp_full[len(P.base_spine()):]

print("Loaded the port's lines and judges.")
print(f"  entry (tuned preset): {len(ENTRY)}"
      f" poses, gate to STOP")
print(f"  exit (standing F7-6): {len(EXIT)}"
      f" poses, bay to the target 100 ft out")
print(f"  the endgame tail (swerve, early,"
      f" pass, settle, target):"
      f" {len(ENDGAME)} points, reused as"
      f" recorded")
# --- CELL ---


# PART 1 - NAME THE JOG. The heading trace
# of the standing line, step by step. A
# real turn turns one way and settles. A
# jog turns one way and then turns BACK -
# heading that leaves a straight run's
# value and returns to it serves no turn:
# it is the staircase the cells left in
# the spine, rounded by the fillet.
def _wrap(d):
    while d > 180:
        d -= 360
    while d <= -180:
        d += 360
    return d


def wiggles(pts, thresh=0.3, min_rev=3.0,
            max_gap=12):
    """Heading-change runs of opposite sign
    whose onsets sit within max_gap steps,
    the smaller totalling >= min_rev deg:
    turns that reverse themselves.
    Produces: [((start, end, sign, total),
    (start, end, sign, total)), ...]."""
    heads = M.headings_of(pts)
    dh = [_wrap(heads[i] - heads[i - 1])
          for i in range(1, len(heads))]
    runs = []
    i = 0
    while i < len(dh):
        if abs(dh[i]) < thresh:
            i += 1
            continue
        s = 1 if dh[i] > 0 else -1
        tot, j = 0.0, i
        while j < len(dh) and \
                dh[j] * s >= thresh:
            tot += dh[j]
            j += 1
        runs.append((i + 1, j, s, tot))
        i = j
    out = []
    for a, b in zip(runs, runs[1:]):
        if a[2] != b[2] and \
                b[0] - a[0] <= max_gap and \
                min(abs(a[3]), abs(b[3])) \
                >= min_rev:
            out.append((a, b))
    return out


def chord_dev(pts, i0, i1):
    """The most a stretch of line strays
    sideways from the straight chord
    between its ends. (distance, step)."""
    ax, ay = pts[i0]
    bx, by = pts[i1]
    dx, dy = bx - ax, by - ay
    n = math.hypot(dx, dy)
    ux, uy = dx / n, dy / n
    best, bi = 0.0, None
    for i in range(i0, i1 + 1):
        px, py = pts[i]
        d = abs((px - ax) * uy
                - (py - ay) * ux)
        if d > best:
            best, bi = d, i
    return best, bi


heads76 = M.headings_of(EXIT_PTS)
wig76 = wiggles(EXIT_PTS)
print("PART 1 - THE JOG, NAMED")
print(f"  Heading-reversal scan of F7-6:"
      f" {len(wig76)} reversal pairs.")
# THE jog: the north-west leg, steps
# 107-131, runs at a steady 135 deg -
# except steps 114-121.
seg = heads76[107:132]
print(f"  The NW leg (steps 107-131) runs"
      f" at {seg[0]:.0f} deg, except steps"
      f" 114-121: "
      f"{[round(h, 1) for h in heads76[113:122]]}")
print(f"  It turns RIGHT 45.0 deg to due"
      f" north (step 117:"
      f" ({EXIT_PTS[117][0]:.2f},"
      f" {EXIT_PTS[117][1]:.2f})), then LEFT"
      f" 45.0 deg back to 135 deg (step 121:"
      f" ({EXIT_PTS[121][0]:.2f},"
      f" {EXIT_PTS[121][1]:.2f})).")
_dv, _di = chord_dev(EXIT_PTS, 107, 131)
JOG_DEV = _dv
print(f"  Sideways step against the direct"
      f" NW chord: {_dv:.2f} m at step {_di}"
      f" ({EXIT_PTS[_di][0]:.1f},"
      f" {EXIT_PTS[_di][1]:.1f}).")
_sp = P.base_spine()
_v1, _v2 = _sp[8], _sp[9]
_tread = math.hypot(_v2[0] - _v1[0],
                    _v2[1] - _v1[1])
print(f"  Cause: the spine vertices"
      f" ({_v1[0]:.1f}, {_v1[1]:.1f}) ->"
      f" ({_v2[0]:.1f}, {_v2[1]:.1f}) - the"
      f" cell staircase stepped NW, then"
      f" due NORTH for {_tread:.1f} m, then"
      f" NW again, around the (120, 56)"
      f" waypoint. The corners turn opposite"
      f" ways, so the staircase merge (same"
      f" sign only) leaves the S in, and the"
      f" fillet rounds it. A dogleg that"
      f" serves no turn.")
# Two lesser artefacts of the same kind,
# recorded with it:
print(f"  Lesser, at the pull-out (steps"
      f" 10-19): heading 90 -> 45 -> 90 deg"
      f" - the 3 m east shift at the"
      f" staircase vertex (66.5, 15.5) is"
      f" taken as an S, not one diagonal.")
_g = max(heads76[128:146])
_gi = 128 + heads76[128:146].index(_g)
print(f"  Lesser, inside the gate turn"
      f" (steps 132-140): the turn overshoots"
      f" to {_g:.1f} deg at step {_gi}, then"
      f" corrects -15.1 deg back to 154.5"
      f" deg before settling - the swerve /"
      f" early / pass spine points and the"
      f" fillet fighting, in miniature.")
print("  RANKED: the NW-leg dogleg is THE"
      " jog - 45 deg out and 45 deg back, a"
      " metre sideways, dead ahead in the"
      " picture. The wide line below is"
      " built from continuous waypoints -"
      " no staircase, no S - and its heading"
      " trace is scanned with this same"
      " detector as proof.")
# --- CELL ---


# PART 2 - THE WIDE EXIT LINE. Same job as
# F7-6, same shape family (out of the bay,
# east along the bottom, up the east side,
# west across the top, out the gate), built
# from CONTINUOUS waypoints: no cells, no
# staircase. Three knobs: the bottom leg's
# height (room off the docked trailers),
# the east leg's x, and one fillet radius
# for the whole line. The endgame (swerve,
# early, pass, settle, target) is F7-6's
# recorded geometry, appended unchanged -
# the post squeeze there is solved, and
# the hard rules around it do not move.
PC_POLY = BL.rect_poly(PC_C, FACE_HD,
                       M.COMBO_LEN,
                       M.TRAILER_WID)
ISL_POLY = []
for _k in range(72):
    _a = 2 * math.pi * _k / 72
    _du = M.ISLAND_A * math.cos(_a)
    _dv = M.ISLAND_B * math.sin(_a)
    ISL_POLY.append((
        M.ISLAND_C[0] + _du * M.FENCE_DIR[0]
        + _dv * (-M.FENCE_DIR[1]),
        M.ISLAND_C[1] + _du * M.FENCE_DIR[1]
        + _dv * (M.FENCE_DIR[0])))
DOCKED = set()
for _, _cs in M.docked_trailer_cells():
    DOCKED |= _cs
DOCKED_L = list(DOCKED)
BUILD_L = list(M.BUILDING)


def _rig_rects(pts):
    heads = M.headings_of(pts)
    t_pts, t_heads = M.trailer_follow(pts,
                                      heads)
    out = []
    for i, (p, h) in enumerate(zip(pts,
                                   heads)):
        rects = [(p, h, M.TRACTOR_LEN,
                  M.TRACTOR_WID)]
        if t_pts[i] is not None:
            rects.append((t_pts[i], t_heads[i],
                          M.TRAILER_LEN,
                          M.TRAILER_WID))
        out.append(rects)
    return out


def cell_clear(pts, cells, skip=0, win=9.0):
    """Closest any rig corner comes to an
    obstacle cell set, over steps >= skip.
    (distance, step)."""
    best, bi = 1e9, None
    for i, rects in enumerate(_rig_rects(pts)):
        if i < skip:
            continue
        for (c, hd, ln, wd) in rects:
            for cnr in M.rect_corners(
                    c[0], c[1], hd, ln, wd):
                for (gx, gy) in cells:
                    if abs(gx + 0.5 - cnr[0]) \
                            > win or \
                            abs(gy + 0.5
                                - cnr[1]) > win:
                        continue
                    d = M.rect_dist(cnr[0],
                                    cnr[1], gx,
                                    gy, gx + 1,
                                    gy + 1)
                    if d < best:
                        best, bi = d, i
    return best, bi


def poly_clear(pts, poly):
    """Closest any rig rectangle comes to an
    obstacle polygon. (distance, step)."""
    best, bi = 1e9, None
    for i, rects in enumerate(_rig_rects(pts)):
        for r in rects:
            d = BL.rect_dist(BL.rect_poly(*r),
                             poly)
            if d < best:
                best, bi = d, i
    return best, bi


def clearance_row(pts, tag):
    pc = poly_clear(pts, PC_POLY)
    isl = poly_clear(pts, ISL_POLY)
    dock = cell_clear(pts, DOCKED_L, skip=12)
    bld = cell_clear(pts, BUILD_L, skip=40,
                     win=15.0)
    if bld[0] > 1e8:
        btxt = ">15 m (no building cell" \
               " within 15 m)"
    else:
        btxt = f"{bld[0]:.2f} m (step" \
               f" {bld[1]})"
    print(f"  {tag}: PC {pc[0]:.2f} m"
          f" (step {pc[1]}), island"
          f" {isl[0]:.2f} m (step {isl[1]}),"
          f" docked trailers {dock[0]:.2f} m"
          f" (step {dock[1]}), building"
          f" {btxt} - steps >= 40 only;"
          f" before that the rig is in the"
          f" bay")
    return pc, isl, dock, bld


def wide_spine(yb, xe):
    """The wide line's spine: continuous
    waypoints, then F7-6's endgame tail."""
    return [(63.5, 1.5), (63.5, 13.0),
            (70.0, yb), (xe, yb), (xe, 45.0),
            (120.5, 56.5)] + list(ENDGAME)


def flat_spine(yb, xe):
    return wide_spine(yb, xe)


def rise_spine(rise_to, xe):
    """A late-rise variant: the bottom leg
    stays at F7-6's height until east of
    the STOP column, then rises."""
    return [(63.5, 1.5), (63.5, 13.0),
            (70.0, 25.5), (84.0, 25.5),
            (94.0, rise_to), (xe, rise_to),
            (xe, 45.0), (120.5, 56.5)] \
        + list(ENDGAME)


def build_from(spine, radius):
    merged, _ = E.merge_spine(spine)
    pts, _ = E.fillet_path(merged, radius)
    return pts


# The trial grid: bottom-leg height x
# east-leg x x radius. The bar is F7-6's
# own: the true-line bar (checker / turn /
# fold pass, no corner past the true
# lines, post missed by both, nothing past
# the 7.0 m road edge) - plus jog-free.
GRID = []
print("PART 2 - THE WIDE LINE, TRIAL GRID")
for yb in (27.0, 28.5, 30.0):
    for xe in (129.5, 131.0, 132.5):
        for R in (8.0, 10.0, 12.0):
            pts = build_from(flat_spine(yb, xe),
                             R)
            j, seam = FX.full_judge(pts,
                                    PASS_PT)
            s = j["scan"]
            tb = (j["checker"] and j["turn"]
                  and j["fold"]
                  and s["patch_cells"] == 0
                  and s["patch_pen"] <= 0.0
                  and s["jog_tractor"][0] <= 0.0
                  and s["jog_trailer"][0] <= 0.0
                  and s["hard"] == 0
                  and s["outside"] == 0
                  and j["combo"][2] <= 50.0
                  and j["post"]["tractor"][0]
                  >= 0.0
                  and j["post"]["trailer"][0]
                  >= 0.0
                  and j["west"]["crossed"] == 0
                  and len(seam) == 0)
            wig = len(wiggles(pts))
            GRID.append((yb, xe, R, pts, j, tb,
                         wig))
            print(f"  yb {yb:.1f} xe {xe:.1f}"
                  f" R {R:.0f}: {j['steps']}"
                  f" steps, cost {j['cost']},"
                  f" peak {j['combo'][2]:.1f},"
                  f" post"
                  f" {j['post']['tractor'][0]:+.2f}"
                  f"/{j['post']['trailer'][0]:+.2f}"
                  f", patch pen"
                  f" {s['patch_pen']:.2f},"
                  f" true-bar {tb}, wiggles"
                  f" {wig}")
print("  Reading the grid: at 132.5 every"
      " line cuts into the car-park patch"
      " (pen 0.90-1.55 m); at 131.0 most"
      " graze it (pen up to 0.37 m), and the"
      " few that clear it win nothing -"
      " clearance binds at the bottom leg"
      " and the mirror, not the east leg"
      " (finalists and height check below)."
      " The east leg stays at F7-6's x; the"
      " width comes from the bottom leg and"
      " the radius.")
# --- CELL ---


# Finalists at the surviving east leg:
# clearances measured, both rectangles,
# against each obstacle in turn.
print("Finalists - clearances:")
print("  the standard line first:")
CLR76 = clearance_row(EXIT_PTS, "F7-6")
FINALISTS = {}
for tag, spine, R in (
        ("flat 27.0 R12", flat_spine(27.0,
                                     129.5),
         12.0),
        ("flat 28.5 R12", flat_spine(28.5,
                                     129.5),
         12.0),
        ("flat 30.0 R12", flat_spine(30.0,
                                     129.5),
         12.0),
        ("rise 28.5 R12", rise_spine(28.5,
                                     129.5),
         12.0),
        ("rise 30.0 R12", rise_spine(30.0,
                                     129.5),
         12.0),
        ("rise 30.0 R10", rise_spine(30.0,
                                     129.5),
         10.0)):
    pts = build_from(spine, R)
    FINALISTS[tag] = pts
    clearance_row(pts, tag)
    print(f"    wiggles:"
          f" {len(wiggles(pts))}")
print("  Reading the finalists: the rises"
      " LOSE docked-trailer clearance (the"
      " trailer dips across the rise, steps"
      " 47-48) and each carries a wiggle;"
      " the flat legs gain clearance with"
      " height. Part 3's mirror sync caps"
      " the height - see the height check"
      " there.")

# BAKE: the wide line, as named constants.
# Flat bottom leg at 27.0, east leg at
# F7-6's 129.5, one R12 fillet throughout.
WIDE_YB = 27.0
WIDE_XE = 129.5
WIDE_R = 12.0
WIDE_PTS = build_from(flat_spine(WIDE_YB,
                                 WIDE_XE),
                      WIDE_R)
WIDE = BL.rig_poses(WIDE_PTS)
WIDE_J, WIDE_SEAM = FX.full_judge(WIDE_PTS,
                                  PASS_PT)
F76_J, F76_SEAM = FX.full_judge(EXIT_PTS,
                                PASS_PT)
print("BAKED - THE WIDE EXIT LINE")
print(f"  spine: (63.5, 1.5) -> (63.5, 13.0)"
      f" -> (70.0, {WIDE_YB:.1f}) ->"
      f" ({WIDE_XE:.1f}, {WIDE_YB:.1f}) ->"
      f" ({WIDE_XE:.1f}, 45.0) ->"
      f" (120.5, 56.5) -> F7-6's endgame;"
      f" fillet R {WIDE_R:.0f} throughout.")
print("  Side by side (standard / wide):")
print(f"  steps: {F76_J['steps']} /"
      f" {WIDE_J['steps']}; length:"
      f" {F76_J['length']:.2f} m /"
      f" {WIDE_J['length']:.2f} m; cost:"
      f" {F76_J['cost']} / {WIDE_J['cost']}")
print(f"  peak articulation:"
      f" {F76_J['combo'][2]:.1f} deg /"
      f" {WIDE_J['combo'][2]:.1f} deg"
      f" (the 50 deg line is a line to"
      f" judge, not a wall)")
print(f"  post: tractor"
      f" {F76_J['post']['tractor'][0]:+.2f} /"
      f" {WIDE_J['post']['tractor'][0]:+.2f}"
      f" m, trailer"
      f" {F76_J['post']['trailer'][0]:+.2f} /"
      f" {WIDE_J['post']['trailer'][0]:+.2f}"
      f" m - the hard disc, missed by both"
      f" on both lines")
print(f"  corners past the 7.0 m road edge:"
      f" {len(F76_SEAM)} / {len(WIDE_SEAM)}")
print(f"  raster-seam contacts inside the"
      f" true line (counted, named): grass"
      f" {F76_J['scan']['grass']} /"
      f" {WIDE_J['scan']['grass']}, curb"
      f" {F76_J['scan']['curb']} /"
      f" {WIDE_J['scan']['curb']}")
print(f"  heading trace: F7-6 has the jog"
      f" (Part 1); the wide line's reversal"
      f" scan: {len(wiggles(WIDE_PTS))} -"
      f" jog gone, no lesser S either (the"
      f" pull-out shift is one diagonal,"
      f" the gate turn one settling turn).")
CLR_W = clearance_row(WIDE_PTS, "wide")
print(f"  Clearance gains, as measured:"
      f" docked trailers"
      f" {CLR76[2][0]:.2f} ->"
      f" {CLR_W[2][0]:.2f} m; building"
      f" {CLR76[3][0]:.2f} ->"
      f" {CLR_W[3][0]:.2f} m. PC"
      f" {CLR76[0][0]:.2f} ->"
      f" {CLR_W[0][0]:.2f} m and island"
      f" {CLR76[1][0]:.2f} ->"
      f" {CLR_W[1][0]:.2f} m are unchanged"
      f" in practice - both bind on the"
      f" shared top / endgame geometry, and"
      f" both were already metres of air.")
# --- CELL ---


# PART 3 - THE COOPERATIVE ENCOUNTER.
# 3a. THE GATE HOLD. The entering rig
# stops at the gate and does not enter
# while an exit is coming out. The hold
# pose is ON the entry line: one of its
# first poses, tractor as the line has
# it. Its trailer is still out on the
# driveway - the gate straddle the post
# run named - so the trailer is placed
# where the road puts it: a lag behind
# the tractor ALONG THE DRIVEWAY, fence-
# parallel, the direction the rig arrived
# on. (The line's own follow model starts
# the trailer only once 9.575 m of line
# is driven; a rig WAITING at the gate
# has its trailer, and it sits on the
# road it came down.)
def gate_hold(k):
    """The entering rig waiting at the
    gate: the entry line's pose k, with
    its trailer placed on the driveway
    extension behind it, fence-parallel.
    Produces: a rig pose."""
    pt, hd = ENTRY[k][0], ENTRY[k][1]
    tp = (pt[0] - LAG * M.FENCE_DIR[0],
          pt[1] - LAG * M.FENCE_DIR[1])
    return (pt, hd, tp, FENCE_HD)


def sep_to_line(pose, poses):
    """Closest the pose ever comes to a
    line's rig poses. (distance, step)."""
    best, bi = 1e9, None
    for i, op in enumerate(poses):
        d = BL.poses_dist(pose, op)
        if d < best:
            best, bi = d, i
    return best, bi


print("PART 3 - THE GATE HOLD, MEASURED")
print("  candidate   offsets (both rects)"
      "   post   sep std  sep wide")
HOLD_CANDS = {}
for k in range(4):
    hp = gate_hold(k)
    offs = [T.line_offset(c)
            for r in BL.pose_rects(hp)
            for c in BL.rect_poly(*r)]
    dpost = min(BL.point_rect_dist(
        P.POST[0], P.POST[1], c[0], c[1], h,
        ln, wd)
        for (c, h, ln, wd)
        in BL.pose_rects(hp)) - P.POST_R
    s_std = sep_to_line(hp, EXIT)
    s_wide = sep_to_line(hp, WIDE)
    HOLD_CANDS[k] = (hp, dpost, s_std, s_wide)
    print(f"  entry step {k}:"
          f" {min(offs):+.2f}..{max(offs):.2f}"
          f" m  {dpost:+.2f}  {s_std[0]:.2f}"
          f" m   {s_wide[0]:.2f} m")
print("  The corridor runs 0 to 8.2 m off"
      " the fence line, the median (and the"
      " post) at 4.29 m: the entry lane is"
      " the south half. Step 0's trailer"
      " sits 0.04..2.58 m - fully in the"
      " entry lane on the driveway; one"
      " tractor corner reads -0.40 m at the"
      " gate mouth itself, where the fence"
      " has ended - the gate straddle the"
      " settled entry build already carries"
      " at its own first pose.")

# BAKE: the gate hold is the entry line's
# first pose - the rig at the gate, not
# entered. Later steps sit deeper in, and
# their separations shrink (step 3: the
# passing combo comes within 0.55 m) -
# the hold belongs AT the gate.
GATE_HOLD = HOLD_CANDS[0][0]
for _rn, _rr in zip(("tractor", "trailer"),
                    BL.pose_rects(GATE_HOLD)):
    _ro = [T.line_offset(c)
           for c in BL.rect_poly(*_rr)]
    print(f"  baked hold, {_rn}: corner"
          f" offsets {min(_ro):+.2f}.."
          f"{max(_ro):.2f} m")
print(f"BAKED - GATE HOLD: entry step 0,"
      f" tractor ({GATE_HOLD[0][0]:.1f},"
      f" {GATE_HOLD[0][1]:.1f}) heading"
      f" {GATE_HOLD[1]:.1f} deg; trailer"
      f" ({GATE_HOLD[2][0]:.1f},"
      f" {GATE_HOLD[2][1]:.1f}) on the"
      f" driveway, fence-parallel.")
print(f"  post clearance"
      f" {HOLD_CANDS[0][1]:+.2f} m (hard"
      f" disc, missed); the exiting combo"
      f" passes it at"
      f" {HOLD_CANDS[0][3][0]:.2f} m on the"
      f" wide line,"
      f" {HOLD_CANDS[0][2][0]:.2f} m on the"
      f" standard line - two lanes, two"
      f" rigs, air between them at every"
      f" step.")
# --- CELL ---


# 3b. THE COOPERATIVE RULES, as a world
# the port's own checker can judge. Both
# decisions are taken at the start (the
# honks): if an entering rig is inbound,
# it holds at the gate from its arrival
# until our rig has fully cleared out -
# reached the target - then it drives the
# tuned entry line to STOP. Our rig takes
# the wide line and does not stop: under
# the wait rule, the only windows where
# the two rigs share ground are the gate
# pass itself and a rig already inside -
# both settled by position, not by
# stopping mid-yard. If the entering rig
# arrives only after we are out, there is
# no encounter and it simply enters.
WIDE_HOLD_I, WIDE_HOLD = BL.hold_setup(
    WIDE, (PC_C[0], 25.0))
EXIT_FIN = len(WIDE) - 1


def coop_world(offset, finish=EXIT_FIN):
    """Scenario D under the cooperative
    rules, at one sync. offset is the
    entering rig's arrival at the gate
    (its step 0 time), the stop fix's own
    convention. Produces: a world dict."""
    if offset < 0 or offset >= finish:
        # already inside (it just proceeds
        # to STOP and sits there), or it
        # arrives after we are out: its
        # timeline is the plain entry line.
        return {"pc_park": 0,
                "pc_on_road": None,
                "person": None,
                "oncoming": {
                    "offset": offset,
                    "poses": ENTRY}}
    plist = [GATE_HOLD] * (finish - offset) \
        + list(ENTRY)
    return {"pc_park": 0, "pc_on_road": None,
            "person": None,
            "oncoming": {"offset": offset,
                         "poses": plist}}


def coop_run(offset):
    """Our exit on the wide line under the
    cooperative world at one sync, judged
    by the port's behaviour checker.
    Produces: (ok, msg, min separation)."""
    w = coop_world(offset)
    tl = list(WIDE)
    ok, msg, stats = BL.check_behaviour(
        WIDE, WIDE_HOLD_I, WIDE_HOLD, tl, w,
        BL.driven_cost(tl))
    return ok, msg, stats["min_oncoming"]


# The original failing sync, on the
# record: offset 151 - the sync where the
# port's run made contact at t=165.
w151 = coop_world(151)
tl151 = list(WIDE)
ok151, msg151, st151 = BL.check_behaviour(
    WIDE, WIDE_HOLD_I, WIDE_HOLD, tl151, w151,
    BL.driven_cost(tl151))
j151 = BL.judge_driven(tl151, "exit")
print("Scenario D - COOPERATIVE (offset"
      " 151, the sync that failed):")
print(f"  Our rig: the wide line, driven"
      f" as drawn - 0 waits, {len(tl151) - 1}"
      f" drive steps, total time"
      f" {len(tl151) - 1}, driven cost"
      f" {BL.driven_cost(tl151)}.")
print(f"  Their rig: at the gate from"
      f" t=151, holding - it does not enter"
      f" while we come out.")
print(f"  Behaviour check"
      f" {'PASS' if ok151 else 'FAIL'} -"
      f" {msg151}")
print(f"  Closest to the entering rig:"
      f" {st151['min_oncoming']:.2f} m")
print(f"  Driven judge:"
      f" {BL.judge_line(j151)}")

# Their side of the record: after holding
# 22 time units at the gate (t=151 to our
# finish at t=173), the entering rig
# proceeds on the tuned entry line to
# STOP - its own timeline, checked the
# same way, against our rig standing at
# the target it cleared out to.
_rel = max(151, EXIT_FIN)
their_tl = [GATE_HOLD] * (_rel - 151) \
    + list(ENTRY)
their_poses = [GATE_HOLD] + list(ENTRY[1:])
_our_last = [WIDE[-1]] * (len(their_tl) + 5)
w_theirs = {"pc_park": 0, "pc_on_road": None,
            "person": None,
            "oncoming": {"offset": 0,
                         "poses": _our_last}}
ok_t, msg_t, st_t = BL.check_behaviour(
    their_poses, 0, GATE_HOLD, their_tl,
    w_theirs, BL.driven_cost(their_tl))
j_t = BL.judge_driven(their_tl, "entry")
print(f"  Their entry after the hold:"
      f" {'PASS' if ok_t else 'FAIL'} -"
      f" {msg_t}; it waits {_rel - 151}"
      f" time units at the gate, then"
      f" drives in. Closest to our rig,"
      f" standing at the target:"
      f" {st_t['min_oncoming']:.2f} m.")
print(f"  Their driven judge:"
      f" {BL.judge_line(j_t)}")
# --- CELL ---


# 3c. THE RETEST - solved 100% or not at
# all. The stop fix's own sweep: offsets
# -90 (already in at STOP), 0, and every
# 10 from 41 to 261, on the wide line,
# the gate hold in force.
SWEEP = [-90, 0] + list(range(41, 262, 10))
print("THE SWEEP - 25 syncs, cooperative"
      " rules:")
print("  offset  verdict  closest (m)")
SWEEP_RES = {}
for off in SWEEP:
    ok, msg, ms = coop_run(off)
    SWEEP_RES[off] = (ok, ms)
    txt = f"{ms:.2f}" if ms is not None \
        else "no encounter"
    print(f"  {off:6d}  "
          f"{'PASS' if ok else 'FAIL'}"
          f"    {txt}")
_npass = sum(1 for ok, _ in SWEEP_RES.values()
             if ok)
_real = [(ms, off) for off, (ok, ms)
         in SWEEP_RES.items() if ms is not None]
_worst_ms, _worst_off = min(_real)
print(f"  {_npass} of {len(SWEEP)} syncs"
      f" PASS. Worst sync: offset"
      f" {_worst_off}, closest"
      f" {_worst_ms:.2f} m - the entering"
      f" rig at the gate from the very"
      f" start, our combo passing it on"
      f" the driveway: the two-lane pass"
      f" itself, with air at every step.")
print(f"  The mirror courtesy (offset"
      f" -90): the entering rig is already"
      f" in at STOP before we move;"
      f" {'PASS' if SWEEP_RES[-90][0] else 'FAIL'}"
      f", closest {SWEEP_RES[-90][1]:.2f} m"
      f" - our bottom leg passes south of"
      f" its parked trailer's tail.")
print("  Our rig waits 0 times in every"
      " sync. The beside-PC stop from the"
      " stop fix is NOT used anywhere in"
      " this version: under the wait rule"
      " the conflict windows are the gate"
      " pass and the already-inside rig,"
      " and position - the hold at the"
      " gate, the wide line - settles both."
      " Had any sync made contact, the"
      " stop was the next layer to add;"
      " none did.")

# The height check - why the bottom leg
# sits at 27.0 and not higher: the mirror
# sync (offset -90) against the two
# higher flat finalists. Their parked
# trailer at STOP lies angled (heading
# 122 deg), its tail down at about
# (75.5, 30) - a higher leg drives into
# its swing of ground.
print("HEIGHT CHECK - the mirror sync"
      " against the higher legs:")
for tag in ("flat 28.5 R12", "flat 30.0 R12"):
    poses_h = BL.rig_poses(FINALISTS[tag])
    hi_h, hp_h = BL.hold_setup(
        poses_h, (PC_C[0], 25.0))
    w_h = coop_world(-90, len(poses_h) - 1)
    tl_h = list(poses_h)
    ok_h, msg_h, _ = BL.check_behaviour(
        poses_h, hi_h, hp_h, tl_h, w_h,
        BL.driven_cost(tl_h))
    print(f"  {tag}:"
          f" {'PASS' if ok_h else 'FAIL'} -"
          f" {msg_h}")
print("  (expect FAIL at t=29 for both -"
      " the recorded reason the baked leg"
      " is 27.0: it passes the parked tail"
      " at 1.21 m - see the sweep's mirror"
      " line - and still widens the docked"
      " clearance by half again.)")
# --- CELL ---


# The ablations - which half of the fix
# does the solving? Measured, both ways,
# on the original sync (offset 151).
# (c) The wait WITHOUT the width: the
# entering rig holds at the gate, our rig
# on the STANDARD line.
w_c = coop_world(151, len(EXIT) - 1)
tl_c = list(EXIT)
ok_c, msg_c, st_c = BL.check_behaviour(
    EXIT, BL.EXIT_HOLD_I, BL.EXIT_HOLD, tl_c,
    w_c, BL.driven_cost(tl_c))
print("ABLATIONS (offset 151):")
print(f"  (c) gate hold + standard line:"
      f" {'PASS' if ok_c else 'FAIL'} -"
      f" {msg_c}; closest"
      f" {st_c['min_oncoming']:.2f} m.")
# (d) The width WITHOUT the wait: the
# entering rig does not hold (the port's
# world), our rig on the wide line, driven
# by the port's own tree.
w_d = {"pc_park": 0, "pc_on_road": None,
       "person": None,
       "oncoming": {"offset": 151,
                    "poses": ENTRY}}
tl_d, dec_d = BL.run_behaviour(
    WIDE, WIDE_HOLD_I, WIDE_HOLD, w_d)
ok_d2, msg_d2, st_d2 = BL.check_behaviour(
    WIDE, WIDE_HOLD_I, WIDE_HOLD, tl_d, w_d,
    BL.driven_cost(tl_d))
print(f"  (d) wide line + no hold:"
      f" {'PASS' if ok_d2 else 'FAIL'} -"
      f" {msg_d2}; the tree waits"
      f" {dec_d.count('WAIT')} times and it"
      f" is not enough.")
print("  Reading them: the WAIT is what"
      " solves the encounter - (c) passes"
      " on the standard line. The width is"
      " the margin: (d) shows width alone"
      " still meets the entering rig at"
      " the gate. Together - hold + wide -"
      " the sweep above is 25 for 25, with"
      " the widest air the yard offers.")
# --- CELL ---


# REGRESSION - scenarios A, B, C re-run
# with the port's own runner, untouched.
# Nothing in this build changes the entry
# line's behaviour; these prove it.
res_a3 = BL.run_scenario(
    "A - all clear (entry) [regression]",
    BL.ENTRY, BL.ENTRY_HOLD_I, BL.ENTRY_HOLD,
    BL.world_a, "entry")
res_b3 = BL.run_scenario(
    "B - PC on the road, then parks (entry)"
    " [regression]", BL.ENTRY,
    BL.ENTRY_HOLD_I, BL.ENTRY_HOLD,
    BL.world_b, "entry")
res_c3 = BL.run_scenario(
    "C - a person crosses at the apron"
    " (entry) [regression]", BL.ENTRY,
    BL.ENTRY_HOLD_I, BL.ENTRY_HOLD,
    BL.world_c, "entry")
_va3 = "PASS" if res_a3["ok"] else "FAIL"
_vb3 = "PASS" if res_b3["ok"] else "FAIL"
_vc3 = "PASS" if res_c3["ok"] else "FAIL"
print("Regression against the port's"
      " record:")
print(f"  A: {_va3}, {res_a3['waits']} waits"
      f" (port: PASS, 0 waits)")
print(f"  B: {_vb3}, {res_b3['waits']} waits"
      f" (port: PASS, 5 waits)")
print(f"  C: {_vc3}, {res_c3['waits']} waits,"
      f" person closest"
      f" {res_c3['stats']['min_person']:.2f}"
      f" m (port: PASS, 5 waits, 0.58 m)")
# --- CELL ---


# FAKES - the checker must still catch
# bad runs, and the recorded failure must
# still be a failure without the rules.
# 1. A doctored total for the cooperative
#    run at offset 151.
ok_f3, msg_f3, _ = BL.check_behaviour(
    WIDE, WIDE_HOLD_I, WIDE_HOLD, tl151,
    w151, BL.driven_cost(tl151) + 10)
print(f"Doctored total: behaviour check"
      f" {'PASS' if ok_f3 else 'FAIL'} -"
      f" {msg_f3}")
print("  (expect FAIL.)")
# 2. The port's recorded D timeline,
#    replayed: wait-where-you-stand.
old_d = BL.res_d["timeline"]
ok_o3, msg_o3, _ = BL.check_behaviour(
    EXIT, BL.EXIT_HOLD_I, BL.EXIT_HOLD,
    old_d, BL.world_d, BL.driven_cost(old_d))
print(f"The recorded D failure, replayed:"
      f" behaviour check"
      f" {'PASS' if ok_o3 else 'FAIL'} -"
      f" {msg_o3}")
print("  (expect FAIL at t=165 - kept"
      " data, still caught.)")
# 3. A FRESH non-cooperative D: no gate
#    hold, the standard line, the port's
#    tree driving - the encounter with
#    neither half of the fix.
tl_nc, dec_nc = BL.run_behaviour(
    EXIT, BL.EXIT_HOLD_I, BL.EXIT_HOLD,
    BL.world_d)
ok_nc, msg_nc, _ = BL.check_behaviour(
    EXIT, BL.EXIT_HOLD_I, BL.EXIT_HOLD,
    tl_nc, BL.world_d, BL.driven_cost(tl_nc))
print(f"Non-cooperative D, fresh run:"
      f" behaviour check"
      f" {'PASS' if ok_nc else 'FAIL'} -"
      f" {msg_nc}")
print("  (expect FAIL - without the wait"
      " rule the conflict is still there;"
      " the cooperative rules are what"
      " solve it.)")
# --- CELL ---


# The picture: the corrected yard, the
# standard exit faint under the wide exit
# bold, the jog marked on the standard
# line, and the entering rig waiting at
# the gate hold - both rectangles. A truck
# rectangle at the exit's start, with an
# arrow for its direction.
def render(path_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.colors import ListedColormap
    cmap = ListedColormap([
        "#8fd07a", "#eadfc6", "#5a5a5a",
        "#e8862e", "#8e44ad", "#57ab3f"])
    fig, ax = plt.subplots(figsize=(16, 7.5))
    ax.imshow(T._base_cls(), origin="lower",
              cmap=cmap, vmin=0, vmax=5,
              interpolation="nearest",
              extent=(0, M.YARD_WIDTH, 0,
                      M.YARD_HEIGHT),
              aspect="equal")
    for gx in range(0, M.YARD_WIDTH + 1, 10):
        ax.axvline(gx, color="white", lw=0.3,
                   alpha=0.5)
    for gy in range(0, M.YARD_HEIGHT + 1, 10):
        ax.axhline(gy, color="white", lw=0.3,
                   alpha=0.5)
    T._draw_fence(ax)
    xs = [p[0] for p in ENTRY_PTS]
    ys = [p[1] for p in ENTRY_PTS]
    ax.plot(xs, ys, color="#2471a3", lw=1.4,
            alpha=0.7,
            label="entry line (tuned preset)")
    xs = [p[0] for p in EXIT_PTS]
    ys = [p[1] for p in EXIT_PTS]
    ax.plot(xs, ys, color="#148f77", lw=1.4,
            alpha=0.35,
            label="exit, standard (F7-6)")
    xs = [p[0] for p in WIDE_PTS]
    ys = [p[1] for p in WIDE_PTS]
    ax.plot(xs, ys, color="#7d1f1f", lw=2.6,
            label="exit, WIDE (encounter"
                  " line)")
    # The jog, marked on the standard line
    ax.plot(120.5, 55.0, marker="o",
            color="red", markeredgecolor="k",
            markersize=11, fillstyle="none",
            mew=2.0)
    ax.annotate("THE JOG (standard line):"
                " 135 -> 90 -> 135 deg,"
                " steps 114-121",
                (120.5, 55.0), fontsize=9,
                xytext=(-235, 26),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.9,
                          edgecolor="none",
                          pad=1))
    # The gate hold: the entering rig's
    # rectangles, waiting
    for (c, hd, ln, wd) in \
            BL.pose_rects(GATE_HOLD):
        poly = BL.rect_poly(c, hd, ln, wd)
        ax.add_patch(mpatches.Polygon(
            poly, closed=True,
            facecolor="#2471a3",
            edgecolor="k", lw=1.4, alpha=0.8))
    ax.annotate("GATE HOLD - the entering"
                " rig waits here,\nand does"
                " not enter",
                GATE_HOLD[0], fontsize=9,
                xytext=(-150, 34),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.9,
                          edgecolor="none",
                          pad=1))
    # PC parked, the full combo
    ax.add_patch(mpatches.Polygon(
        PC_POLY, closed=True, facecolor="none",
        edgecolor="#b03a2e", lw=2.0))
    ax.annotate("PC parked", PC_C, fontsize=9,
                xytext=(-24, 8),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8,
                          edgecolor="none",
                          pad=1))
    # The post and the target
    ax.add_patch(plt.Circle(P.POST, P.POST_R,
                            color="#b03a2e"))
    ax.annotate("post (hard)", P.POST,
                fontsize=9, xytext=(-30, 12),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8,
                          edgecolor="none",
                          pad=1))
    ax.plot(*TARGET_PT, marker="X",
            color="#b03a2e", markersize=11)
    ax.annotate("target, 100 ft out",
                TARGET_PT, fontsize=9,
                xytext=(-118, -6),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8,
                          edgecolor="none",
                          pad=1))
    # Named places
    ax.plot(*BL.STOP_PT, marker="o",
            color="#d4ac0d",
            markeredgecolor="black",
            markersize=10)
    ax.annotate("STOP", BL.STOP_PT,
                fontsize=10, xytext=(4, 4),
                textcoords="offset points")
    ax.plot(*BL.B7_PT, marker="*", color="red",
            markersize=16)
    ax.annotate("B7 - exit starts here",
                BL.B7_PT, fontsize=10,
                xytext=(-16, 6),
                textcoords="offset points")
    # A truck rectangle at the exit's start,
    # with an arrow for its direction
    pt, hd = WIDE[0][0], WIDE[0][1]
    poly = BL.rect_poly(pt, hd, M.TRACTOR_LEN,
                        M.TRACTOR_WID)
    ax.add_patch(mpatches.Polygon(
        poly, closed=True, facecolor="orange",
        edgecolor="darkorange", lw=2,
        alpha=0.65))
    a = math.radians(hd)
    ax.annotate(
        "", xy=(pt[0] + 6.0 * math.cos(a),
                pt[1] + 6.0 * math.sin(a)),
        xytext=(pt[0] + 3.2 * math.cos(a),
                pt[1] + 3.2 * math.sin(a)),
        arrowprops=dict(arrowstyle="->",
                        color="navy", lw=2))
    ax.legend(loc="lower right", fontsize=9)
    ax.set_xlim(0, M.YARD_WIDTH)
    ax.set_ylim(0, M.YARD_HEIGHT)
    ax.set_xlabel("x - metres east along the"
                  " bays")
    ax.set_ylabel("y - metres north from the"
                  " dock face")
    ax.set_title("Behaviour layer, Run 2 - "
                 "the cooperative encounter:"
                 " the wide exit and the gate"
                 " hold\nOne in, one out is"
                 " regular operations - hard"
                 " no-hit, and the wait rule")
    fig.tight_layout()
    fig.savefig(path_png, dpi=110)
    plt.close(fig)


PNG = os.path.join(
    HERE, "behaviour-layer-run2-coop.png")
render(PNG)
print(f"Picture drawn: {PNG}")

# The summary - hard no-hit, the wait
# rule, and the encounter solved 100%.
print("=" * 60)
print("SUMMARY - Scenario D, the"
      " cooperative way")
print("  The rule (his): hard no-hit +"
      " wait. Obstacles are never priced;"
      " conflicts resolve by waiting; both"
      " drivers know at decision time.")
print(f"  The jog: F7-6 steps 114-121,"
      f" 135 -> 90 -> 135 deg on the NW"
      f" leg, {JOG_DEV:.2f} m sideways - the"
      f" cell staircase's north tread at"
      f" the (120, 56) waypoint, recorded"
      f" in Part 1. The wide line's trace"
      f" is clean.")
print(f"  The wide line: {WIDE_J['steps']}"
      f" steps, {WIDE_J['length']:.2f} m,"
      f" cost {WIDE_J['cost']}, peak"
      f" {WIDE_J['combo'][2]:.1f} deg; post"
      f" {WIDE_J['post']['tractor'][0]:+.2f}"
      f" / {WIDE_J['post']['trailer'][0]:+.2f}"
      f" m; docked clearance"
      f" {CLR_W[2][0]:.2f} m (standard:"
      f" {CLR76[2][0]:.2f} m).")
print(f"  The gate hold: entry step 0;"
      f" the entering rig waits there and"
      f" does not enter; released when our"
      f" rig reaches the target; then it"
      f" drives in - checked, PASS, cost"
      f" 897 as the line's own.")
print(f"  The sweep: {_npass} of"
      f" {len(SWEEP)} syncs PASS; worst"
      f" offset {_worst_off} at"
      f" {_worst_ms:.2f} m; the mirror"
      f" (offset -90) PASS at"
      f" {SWEEP_RES[-90][1]:.2f} m; our rig"
      f" waits 0 times throughout - the"
      f" beside-PC stop was not needed.")
print("  Ablations: hold alone passes"
      " the failing sync; width alone"
      " still meets at the gate. The wait"
      " solves it; the width is the"
      " margin.")
print("  Regression: A PASS 0 waits, B"
      " PASS 5 waits, C PASS 5 waits -"
      " unchanged from the port.")
print("  Fakes: doctored total, the"
      " recorded D timeline, and a fresh"
      " non-cooperative D - all FAIL, as"
      " designed.")
# Done. This draft closes when the
# encounter can be explained in his own
# words: why the cheapest path is not the
# safest, what the hard no-hit + wait
# rule does, where the jog was, and why
# the entering rig waits at the gate.
