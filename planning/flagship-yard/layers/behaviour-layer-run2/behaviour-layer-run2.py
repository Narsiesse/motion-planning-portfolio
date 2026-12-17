# Behaviour layer - Yard A - RUN 2 (corrected map)
# A food distribution
# yard known to the driver. This is the Run 1
# behaviour layer (behaviour-layer-frobi) ported
# onto the corrected yard: the SAME decider, the
# SAME four scenarios, the SAME wait rules - now
# driven over Run 2's lines and judged against
# Run 2's true geometry.
#
# WHAT CHANGED FROM RUN 1 (the map, nothing else):
# - Run 1's yard was a 20 x 12 rough grid whose
#   grass was never placed - everything unlisted
#   defaulted to grass, and the "to scale" claim
#   was wrong (found in the Nov 13 resurvey).
# - Run 2's yard is the corrected map: one open
#   paved lot, pavement by default, grass only
#   where measured (frobi-map-run2.py).
# - Run 1's truck was one cell. Run 2's rig is
#   the full combo: a 6 x 2.6 m tractor and a
#   16.15 m trailer that follows it. The tree's
#   questions are now asked about rectangles,
#   not cells - the questions are the same.
#
# THE LINES (Run 2's settled builds, reused):
# - ENTRY: the tuned preset (trial 217) - gate,
#   slight turn to fence-parallel, one wide R20
#   arc, south leg, west leg, north arc into
#   STOP. 91 steps, cost 897, NO ISSUES.
# - EXIT: the standing exit (F7-6) - out of the
#   bay, up the east side, around the top, west
#   past the gate post to the target 100 ft out
#   on the driveway. 180 steps, cost 1741; the
#   post is a hard disc, missed by the trailer
#   by 0.04 m on that line.
# The back-up STOP -> B7 belongs to the entry
# build. It is NOT in this layer - Run 1's layer
# was enter + turn only, and so is this one.
# The only reverse at this yard is that back-up.
# Nothing in this layer reverses, ever: a wait
# is a STOP - the rig holds its pose, then
# resumes the same line.
#
# THE TREE (ported as-is from Run 1): three
# yes/no questions, asked every step:
# 1. way_clear - is PC off the road by now?
# 2. person_clear - is no person in the space I
#    am about to drive into (now or next step)?
# 3. oncoming_clear - is no oncoming rig in that
#    space (now or next step)?
# Any no means WAIT. All yes means GO. One
# exception, ported too: if the oncoming rig
# blocks the next step AND the truck is at the
# hold point beside PC, the truck steps aside
# into HOLD, waits there, and RETURNs when the
# line is clear - because waiting on the road
# would block the oncoming rig's way.
#
# GROUND TRUTH - the wait rules, his words
# (Nov 12, 04:17, filed in
# frobi-exit-encounter-scenarios-nov12.md):
# - PC on the road means wait until PC parks
#   (his Layer 1).
# - One in, one out: the exiting truck goes
#   parallel to PC, stops beside PC, and waits
#   for the entering truck; and the reverse.
# - About to enter B7, a person walks by or a
#   truck drives by: the main truck waits,
#   then goes.
#
# JUDGING (the Run 2 lessons, carried forward):
# - Clearances are judged to the TRUE lines,
#   not raster cells. Fence-raster contacts are
#   counted and named, not violations.
# - Grass, curb and the post are HARD. The
#   articulation peak is reported as measured
#   against the 50 deg line - a line to judge,
#   not a wall. Wide arcs beat kinks; the
#   trailer's corners are usually binding.
#
# Files reused, none changed: frobi-map-run2.py
# (the map), run2-tuned-preset-nov13.py (the
# entry), run2-tuned-gate-variants-nov13.py (the
# gate moved back to its open position),
# run2-tuned-exit-nov13.py (the corner scan),
# run2-exit-post-nov13.py (the exit extension,
# the post), run2-exit-post-fixed-nov13.py (the
# standing exit F7-6 and its knobs).
# --- CELL ---
import importlib.util
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LAYERS = os.path.dirname(HERE)


def _load(name, fname):
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(LAYERS, fname))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# One load chain, so there is ONE map instance -
# the tuned layer's, gate moved back:
# fixed -> post run -> tuned exit -> gate
# variants -> tuned preset -> the map.
FX = _load("fx", "run2-exit-post-fixed-nov13.py")
P = FX.P          # the post run (post, scans)
E = FX.E          # the tuned exit (corner scan)
T = FX.T          # the tuned preset (the entry)
M = FX.M          # the corrected map, gate open

START_PT = M.START_PT
STOP_PT = M.STOP_PT
B7_PT = M.B7_PT
PC_C = M.PC_CENTRE

# The entry line: the tuned preset, as settled.
ENTRY_PTS = T.build_tuned_preset()
ENTRY_J = T.true_judge(ENTRY_PTS)

# The standing exit: F7-6's knobs, as recorded
# in the fix-the-rest pass (pass 5.78, settle
# (14, 4.6), pass shift +2.0, swerve 3, R 8).
EXIT_PTS, PASS_PT, TARGET_PT = FX.build(
    amp=3.0, radius=8.0, pass_off=5.78,
    tgt_off=4.4, settles=((14.0, 4.6),),
    early_along=84.0, pass_shift=2.0,
    swerve_frac=0.5)
EXIT_J, EXIT_SEAM = FX.full_judge(EXIT_PTS,
                                  PASS_PT)
POST = P.POST

print("Lines loaded.")
print(f"  entry (tuned preset): "
      f"{ENTRY_J['steps']} steps, cost "
      f"{ENTRY_J['cost']}, NO ISSUES "
      f"{ENTRY_J['pass']}")
print(f"  exit (standing F7-6): "
      f"{EXIT_J['steps']} steps, cost "
      f"{EXIT_J['cost']}, post trailer "
      f"{EXIT_J['post']['trailer'][0]:+.2f} m")
print(f"  post at ({POST[0]:.2f}, {POST[1]:.2f})"
      f" - a hard disc, radius {P.POST_R:.2f} m")
print(f"  target 100 ft out: "
      f"({TARGET_PT[0]:.2f}, {TARGET_PT[1]:.2f})")
# --- CELL ---


# Rig poses on a line: at every point, the
# tractor's pose (point, heading) and the
# trailer's pose behind it (the map's own
# trailer-follow model - the trailer centre
# rides the line a lag behind the tractor).
# Early on a line the trailer has not entered
# yet (its poses are None) - at the gate the
# trailer is still out on the road, the gate
# straddle the post run named.
def rig_poses(pts):
    """Takes in: a line's points.
    Does: pairs every point with its heading and
    the trailer's pose from the follow model.
    Produces: a list of (point, heading,
    trailer point, trailer heading)."""
    heads = M.headings_of(pts)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    return list(zip(pts, heads, t_pts, t_heads))


ENTRY = rig_poses(ENTRY_PTS)
EXIT = rig_poses(EXIT_PTS)


def pose_rects(pose):
    """Takes in: one rig pose.
    Does: lists the rig's rectangles as
    (centre, heading, length, width) - the
    tractor, and the trailer when it has one.
    Produces: that list."""
    pt, hd, tpt, thd = pose
    out = [(pt, hd, M.TRACTOR_LEN, M.TRACTOR_WID)]
    if tpt is not None:
        out.append((tpt, thd, M.TRAILER_LEN,
                    M.TRAILER_WID))
    return out


def _cycle(corners):
    """M.rect_corners order walked as a boundary:
    [0], [1], [3], [2] (the tuned exit's order)."""
    return [corners[0], corners[1], corners[3],
            corners[2]]


def rect_poly(centre, hd, ln, wd):
    """One rectangle as a boundary polygon."""
    return _cycle(M.rect_corners(centre[0],
                                 centre[1], hd,
                                 ln, wd))


def _seg_seg(a, b, c, d):
    """Distance between segments a-b and c-d."""
    def pt_seg(p, s, e):
        return P._pt_seg(p[0], p[1], s[0], s[1],
                         e[0], e[1])
    def cross(o, p, q):
        return ((p[0] - o[0]) * (q[1] - o[1])
                - (p[1] - o[1]) * (q[0] - o[0]))
    d1 = cross(c, d, a)
    d2 = cross(c, d, b)
    d3 = cross(a, b, c)
    d4 = cross(a, b, d)
    if ((d1 > 0) != (d2 > 0)) and \
            ((d3 > 0) != (d4 > 0)):
        return 0.0
    return min(pt_seg(a, c, d), pt_seg(b, c, d),
               pt_seg(c, a, b), pt_seg(d, a, b))


def rects_overlap(pa, pb):
    """Separating-axis test on two polygons."""
    for poly in (pa, pb):
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            ax, ay = -(y2 - y1), x2 - x1
            da = [x * ax + y * ay for x, y in pa]
            db = [x * ax + y * ay for x, y in pb]
            if max(da) < min(db) or \
                    max(db) < min(da):
                return False
    return True


def rect_dist(pa, pb):
    """Distance between two rectangle polygons:
    0.0 when they overlap or touch."""
    if rects_overlap(pa, pb):
        return 0.0
    best = 1e9
    for i in range(len(pa)):
        for k in range(len(pb)):
            d = _seg_seg(
                pa[i], pa[(i + 1) % len(pa)],
                pb[k], pb[(i + 1) % len(pb)])
            if d < best:
                best = d
    return best


def point_rect_dist(px, py, cx, cy, hd, ln,
                    wd):
    """Distance from a point to one rectangle:
    negative when the point is inside. Uses
    this file's own boundary polygon - the
    post run's point-to-rect helper tests
    inside-ness against a diagonal kite, not
    the rectangle, so it is NOT reused here
    (it scored a person at a rig's centre as
    1.3 m clear - caught in this port's first
    run, when the straight-through fake
    passed). The post scan itself is kept
    as-is: its points are always outside."""
    poly = rect_poly((cx, cy), hd, ln, wd)
    signs = []
    d = 1e9
    for i in range(len(poly)):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % len(poly)]
        signs.append((bx - ax) * (py - ay)
                     - (by - ay) * (px - ax))
        s = P._pt_seg(px, py, ax, ay, bx, by)
        if s < d:
            d = s
    if all(s >= 0 for s in signs) or \
            all(s <= 0 for s in signs):
        return -d
    return d


def poses_dist(pose_a, pose_b):
    """The closest distance between two rigs -
    every rectangle of one against every
    rectangle of the other."""
    best = 1e9
    for ra in pose_rects(pose_a):
        pa = rect_poly(*ra)
        for rb in pose_rects(pose_b):
            d = rect_dist(pa, rect_poly(*rb))
            if d < best:
                best = d
    return best


# The hold points, beside PC (his rule): the
# line point nearest PC's span on the leg that
# runs by PC, stepped 4.0 m aside toward PC -
# off the driven line, on the open lot. The
# RULE is his words; the exact point is the
# model's, as Run 1's HOLD cell was.
def hold_setup(poses, near):
    """Takes in: a line's poses and a point to
    be near. Finds the pose nearest that point,
    and the hold pose 4.0 m from it toward PC.
    Produces: (hold index, hold pose)."""
    idx = min(range(len(poses)),
              key=lambda i: math.hypot(
                  poses[i][0][0] - near[0],
                  poses[i][0][1] - near[1]))
    pt, hd, tpt, thd = poses[idx]
    ux = PC_C[0] - pt[0]
    uy = PC_C[1] - pt[1]
    n = math.hypot(ux, uy)
    off = (4.0 * ux / n, 4.0 * uy / n)
    hold = ((pt[0] + off[0], pt[1] + off[1]), hd,
            None if tpt is None else
            (tpt[0] + off[0], tpt[1] + off[1]),
            thd)
    return idx, hold


# Entry: the south leg passes PC's east end -
# the hold sits on that leg, beside PC.
ENTRY_HOLD_I, ENTRY_HOLD = hold_setup(
    ENTRY, (113.0, 49.0))
# Exit: the bottom leg runs parallel to PC -
# the hold sits on that leg, under PC's span.
EXIT_HOLD_I, EXIT_HOLD = hold_setup(
    EXIT, (PC_C[0], 25.0))

print("Hold points beside PC:")
print(f"  entry: line step {ENTRY_HOLD_I} at "
      f"({ENTRY[ENTRY_HOLD_I][0][0]:.1f}, "
      f"{ENTRY[ENTRY_HOLD_I][0][1]:.1f}); hold "
      f"pose ({ENTRY_HOLD[0][0]:.1f}, "
      f"{ENTRY_HOLD[0][1]:.1f})")
print(f"  exit: line step {EXIT_HOLD_I} at "
      f"({EXIT[EXIT_HOLD_I][0][0]:.1f}, "
      f"{EXIT[EXIT_HOLD_I][0][1]:.1f}); hold "
      f"pose ({EXIT_HOLD[0][0]:.1f}, "
      f"{EXIT_HOLD[0][1]:.1f})")
print("Tree ready. Three questions, every step:")
print("way clear, person clear, oncoming clear.")
print("Any no means WAIT. All yes means GO.")
# --- CELL ---


# The behaviour tree - the decisions on top of
# the lines, ported from Run 1. The world is a
# small dict:
# - "pc_park": the time PC parks (0 = parked
#   from the start; B = on the road until 5).
# - "pc_on_road": where PC sits while it is on
#   the road - (centre, heading) - or None.
# - "person": a list of points, one per time,
#   or None if nobody is walking. A list that
#   runs out keeps its last point.
# - "oncoming": {"offset", "poses"} or None -
#   another rig driving its own line; before
#   its offset time it is not in the world yet
#   (it is still out at the gate), and a list
#   that runs out keeps its last pose.
def person_at(world, t):
    """Where the person is at time t, or None."""
    cells = world["person"]
    if cells is None:
        return None
    if t >= len(cells):
        return cells[-1]
    return cells[t]


def oncoming_at(world, t):
    """The oncoming rig's pose at time t,
    or None if it is not in the world yet."""
    onc = world["oncoming"]
    if onc is None:
        return None
    i = t - onc["offset"]
    if i < 0:
        return None
    poses = onc["poses"]
    if i >= len(poses):
        return poses[-1]
    return poses[i]


def way_clear(world, t):
    """Question 1: is PC off the road by now?"""
    return t >= world["pc_park"]


def person_block(pose, world, t):
    """Question 2, for one pose: is the person
    in the space this pose puts the rig in -
    inside a rectangle, or within 0.5 m of one
    (the rig stops with its nose clear of the
    person, not on top of them) - now or at
    the next time?"""
    for tt in (t, t + 1):
        pp = person_at(world, tt)
        if pp is None:
            continue
        for (c, hd, ln, wd) in pose_rects(pose):
            d = point_rect_dist(pp[0], pp[1],
                                c[0], c[1], hd,
                                ln, wd)
            if d < 0.5:
                return True
    return False


def oncoming_block(pose, world, t):
    """Question 3, for one pose: would this
    pose's rig touch the oncoming rig - now
    or at the next time?"""
    for tt in (t, t + 1):
        op = oncoming_at(world, tt)
        if op is None:
            continue
        if poses_dist(pose, op) <= 0.0:
            return True
    return False


def pose_clear(pose, world, t):
    """All three questions for one pose."""
    if not way_clear(world, t):
        return False
    if person_block(pose, world, t):
        return False
    if oncoming_block(pose, world, t):
        return False
    return True


def decide(at_hold, i, poses, hold_i, hold_pose,
           world, t):
    """Takes in: whether the rig is stepped
    aside, the current line index, the line's
    poses, the hold index and pose, the world,
    the time. Runs the tree - the root is a
    fallback, branches in Run 1's order:
    1. at the hold, line clear - RETURN.
    2. next step blocked by the oncoming, and
       the rig is at the hold point - HOLD.
    3. next step blocked - WAIT.
    4. all clear - GO.
    Produces: (action, pose). Action is GO,
    WAIT, HOLD, or RETURN."""
    if at_hold:
        if pose_clear(poses[i], world, t):
            return "RETURN", poses[i]
        return "WAIT", hold_pose
    if i + 1 >= len(poses):
        return "WAIT", poses[i]
    nxt = poses[i + 1]
    if not way_clear(world, t):
        return "WAIT", poses[i]
    blocked_by_oncoming = oncoming_block(
        nxt, world, t)
    blocked_by_person = person_block(
        nxt, world, t)
    if blocked_by_oncoming and i == hold_i:
        return "HOLD", hold_pose
    if blocked_by_oncoming or blocked_by_person:
        return "WAIT", poses[i]
    return "GO", nxt


def run_behaviour(poses, hold_i, hold_pose,
                  world, max_time=None):
    """Takes in: a line's poses, its hold index
    and pose, the world, a time cap.
    Does: walks the line one step a time unit,
    asking the tree at every step. A WAIT holds
    the pose; the clock runs, the line does
    not. Produces: (timeline, decisions) - one
    rig pose per time, one decision per step."""
    if max_time is None:
        max_time = 3 * len(poses) + 100
    timeline = [poses[0]]
    decisions = []
    i = 0
    at_hold = False
    for t in range(max_time):
        if i == len(poses) - 1 and not at_hold:
            break
        action, pose = decide(at_hold, i, poses,
                              hold_i, hold_pose,
                              world, t)
        decisions.append(action)
        timeline.append(pose)
        if action == "GO":
            i += 1
        elif action == "HOLD":
            at_hold = True
        elif action == "RETURN":
            at_hold = False
    return timeline, decisions


def count_steps(decisions):
    """Counts the drive steps and the wait
    steps. HOLD and RETURN are drive steps -
    the rig moves. WAIT is a wait step.
    Produces: (drive steps, wait steps)."""
    waits = sum(1 for d in decisions
                if d == "WAIT")
    return len(decisions) - waits, waits


def wait_runs(timeline, decisions):
    """The waits, grouped: (start time, end
    time, point) for each run of WAITs.
    Produces: that list."""
    out = []
    start = None
    for t, d in enumerate(decisions):
        if d == "WAIT" and start is None:
            start = t
        if d != "WAIT" and start is not None:
            out.append((start, t - 1,
                        timeline[start][0]))
            start = None
    if start is not None:
        out.append((start, len(decisions) - 1,
                    timeline[start][0]))
    return out


def log_decisions(timeline, decisions):
    """Prints the decisions grouped into runs -
    one line per run, not one line per step."""
    start = 0
    for t in range(1, len(decisions) + 1):
        if t == len(decisions) or \
                decisions[t] != decisions[start]:
            act = decisions[start]
            a = timeline[start][0]
            b = timeline[t][0]
            if act == "WAIT":
                print(f"  t={start}-{t - 1}: WAIT "
                      f"at ({a[0]:.1f}, {a[1]:.1f})")
            elif act in ("HOLD", "RETURN"):
                print(f"  t={start}: {act} to "
                      f"({b[0]:.1f}, {b[1]:.1f})")
            else:
                print(f"  t={start}-{t - 1}: GO "
                      f"({a[0]:.1f}, {a[1]:.1f}) "
                      f"to ({b[0]:.1f}, "
                      f"{b[1]:.1f})")
            start = t


def driven_len(timeline):
    """The driven length: the timeline's points
    in order, repeats (waits) counting zero."""
    total = 0.0
    for k in range(1, len(timeline)):
        a = timeline[k - 1][0]
        b = timeline[k][0]
        total += math.hypot(b[0] - a[0],
                            b[1] - a[1])
    return total


def driven_cost(timeline):
    """The driven cost, priced the Run 2 way:
    10 per metre of driven length."""
    return int(round(10 * driven_len(timeline)))
# --- CELL ---


# The checker - a second pair of eyes. It does
# NOT trust the tree or the timeline. For a run
# it checks: the timeline starts at the line's
# start and ends at its end; every step is one
# line step, a wait in place, or the hold pair
# (aside / return) - never a jump; the rig's
# rectangles never touch PC (on the road while
# PC is on the road, parked after), the person,
# or the oncoming rig, at any time; the rig
# never advances while PC is on the road; and
# the driven cost adds up to the reported one.
# It also measures the closest the rig ever
# came to the person and to the oncoming rig.
FACE_HD = math.degrees(math.atan2(
    M.FACE_DIR[1], M.FACE_DIR[0]))
PC_PARKED_POSE = ((PC_C, FACE_HD, None, None))


def pc_pose_at(world, t):
    """PC as a rig pose at time t: on the road
    (its placed pose) while t < pc_park, parked
    after - Run 1's pc_cells_at, as rectangles."""
    if world["pc_on_road"] is not None and \
            t < world["pc_park"]:
        c, hd = world["pc_on_road"]
        return (c, hd, None, None)
    return PC_PARKED_POSE


def check_behaviour(poses, hold_i, hold_pose,
                    timeline, world, reported):
    """Takes in: the line's poses, its hold
    index and pose, the driven timeline, the
    world, and a reported driven cost.
    Produces: (True, msg, stats) or
    (False, reason, stats)."""
    stats = {"min_person": None,
             "min_oncoming": None}
    if not timeline:
        return False, "no timeline", stats
    if timeline[0][0] != poses[0][0]:
        return False, "does not start at " \
            "the line's start", stats
    if timeline[-1][0] != poses[-1][0]:
        return False, "does not end at " \
            "the line's end", stats
    # Walk the timeline, tracking the line
    # index - and refuse any step that is not
    # one line step, a wait, or the hold pair.
    idxs = [0]
    at_hold = False
    for k in range(1, len(timeline)):
        i = idxs[-1]
        a = timeline[k - 1][0]
        b = timeline[k][0]
        if at_hold:
            if b == a:
                idxs.append(i)
            elif b == poses[i][0]:
                idxs.append(i)
                at_hold = False
            else:
                return False, f"time {k}: left " \
                    f"the hold to {b}", stats
        elif b == a:
            idxs.append(i)
        elif b == hold_pose[0] and i == hold_i:
            idxs.append(i)
            at_hold = True
        elif i + 1 < len(poses) and \
                b == poses[i + 1][0]:
            idxs.append(i + 1)
        else:
            return False, f"time {k - 1}-{k}: " \
                f"jumps from {a} to {b} - not " \
                f"one step", stats
    # At every time: the rig never touches PC,
    # the person, or the oncoming rig; and it
    # never advances while PC is on the road.
    for t, pose in enumerate(timeline):
        pc = pc_pose_at(world, t)
        if poses_dist(pose, pc) <= 0.0:
            return False, f"time {t}: the rig " \
                f"touches PC", stats
        pp = person_at(world, t)
        if pp is not None:
            for (c, hd, ln, wd) in \
                    pose_rects(pose):
                d = point_rect_dist(
                    pp[0], pp[1], c[0], c[1],
                    hd, ln, wd)
                if d < 0.0:
                    return False, f"time {t}: " \
                        f"the person is inside " \
                        f"the rig", stats
                if stats["min_person"] is None \
                        or d < stats["min_person"]:
                    stats["min_person"] = d
        op = oncoming_at(world, t)
        if op is not None:
            d = poses_dist(pose, op)
            if d <= 0.0:
                return False, f"time {t}: the " \
                    f"rig touches the oncoming " \
                    f"rig", stats
            if stats["min_oncoming"] is None \
                    or d < stats["min_oncoming"]:
                stats["min_oncoming"] = d
        if t + 1 < len(timeline) and \
                not way_clear(world, t) and \
                idxs[t + 1] > idxs[t]:
            return False, f"time {t}: advanced " \
                f"while PC is on the road", stats
    total = driven_cost(timeline)
    if total != reported:
        return False, f"reported total " \
            f"{reported}, measured total " \
            f"{total}", stats
    waits = sum(1 for k in range(1, len(timeline))
                if timeline[k][0]
                == timeline[k - 1][0])
    drives = len(timeline) - 1 - waits
    return True, f"OK - {drives} drive steps, " \
        f"{waits} waits, total {total}", stats


# The full checker set on a driven result, the
# Run 2 way: the corner scan against TRUE
# geometry (the straight fence lines, the real
# grass, the hard obstacles - fence-raster
# contacts counted and named, the docked-start
# artefact counted and named), the turn and
# fold checks, the articulation peak as
# measured, and the continuous route checker.
def judge_driven(timeline, kind):
    """Takes in: a driven timeline and its kind
    ('entry' or 'exit').
    Produces: a dict of the checker results."""
    pts = [e[0] for e in timeline]
    heads = [e[1] for e in timeline]
    s = E.corner_scan(pts, heads)
    tok, _ = M.turn_check(heads)
    dok, _ = M.fold_check(heads)
    t_pts, t_heads = M.trailer_follow(pts, heads)
    peak = 0.0
    peak_i = None
    for i, (hd, th) in enumerate(zip(heads,
                                     t_heads)):
        if th is None:
            continue
        a = M.articulation(hd, th)
        if a > peak:
            peak, peak_i = a, i
    ln = driven_len(timeline)
    cok, cmsg = M.check_continuous(
        pts, ln, pts[0], pts[-1])
    out = {"scan": s, "turn": tok, "fold": dok,
           "peak": peak, "peak_i": peak_i,
           "route": cok, "route_msg": cmsg}
    if kind == "exit":
        out["post"] = P.post_scan(pts, heads)
        out["seam"] = P.seam_scan(pts, heads)
    return out


def judge_line(j):
    """One printed line for a driven judge."""
    s = j["scan"]
    txt = (f"route {j['route']}, turn "
           f"{j['turn']}, fold {j['fold']}; "
           f"peak {j['peak']:.1f} deg; grass "
           f"{s['grass']}, hard {s['hard']}, "
           f"outside {s['outside']}, curb "
           f"{s['curb']}; jog worst tractor "
           f"{s['jog_tractor'][0]:+.2f} m, "
           f"trailer {s['jog_trailer'][0]:+.2f} "
           f"m; fence-raster contacts "
           f"{len(s['raster'])} (named); "
           f"artefact contacts "
           f"{len(s['artefact'])} (named)")
    if "post" in j:
        txt += (f"; POST tractor "
                f"{j['post']['tractor'][0]:+.2f} "
                f"m, trailer "
                f"{j['post']['trailer'][0]:+.2f} "
                f"m; corners past the 7.0 m "
                f"road edge {len(j['seam'])}")
    return txt


def run_scenario(name, poses, hold_i, hold_pose,
                 world, kind):
    """Runs one scenario end to end: the tree
    drives, the checker checks, the driven
    result is judged. Prints the record.
    Produces: a results dict for the summary."""
    timeline, decisions = run_behaviour(
        poses, hold_i, hold_pose, world)
    drives, waits = count_steps(decisions)
    cost = driven_cost(timeline)
    ok, msg, stats = check_behaviour(
        poses, hold_i, hold_pose, timeline,
        world, cost)
    if kind == "branch":
        j = {}
    else:
        j = judge_driven(timeline, kind)
    print(f"Scenario {name}:")
    print("  Behaviour log:")
    log_decisions(timeline, decisions)
    print(f"  Drive steps: {drives}, wait "
          f"steps: {waits}, total time: "
          f"{len(timeline) - 1}, driven cost: "
          f"{cost}")
    print(f"  Behaviour check "
          f"{'PASS' if ok else 'FAIL'} - {msg}")
    if kind == "branch":
        print("  (No driven judge: the step "
              "aside is a one-step lateral move,"
              " as Run 1's HOLD was one cell - "
              "its heading numbers would not "
              "mean anything.)")
    else:
        print(f"  Driven judge: {judge_line(j)}")
    if stats["min_person"] is not None:
        print(f"  Closest to the person: "
              f"{stats['min_person']:.2f} m")
    if stats["min_oncoming"] is not None:
        print(f"  Closest to the oncoming "
              f"rig: {stats['min_oncoming']:.2f}"
              f" m")
    return {"timeline": timeline,
            "decisions": decisions,
            "drives": drives, "waits": waits,
            "cost": cost, "ok": ok, "msg": msg,
            "judge": j, "stats": stats,
            "waits_at": wait_runs(timeline,
                                  decisions)}
# --- CELL ---


# Scenario A - all clear, on the ENTRY line.
# PC parked, no person, no oncoming rig. The
# tree asks its three questions at every step
# and every answer is yes - GO all the way.
# Predict first: how many waits does a clear
# yard need?
world_a = {"pc_park": 0, "pc_on_road": None,
           "person": None, "oncoming": None}
res_a = run_scenario("A - all clear (entry)",
                     ENTRY, ENTRY_HOLD_I,
                     ENTRY_HOLD, world_a, "entry")
# --- CELL ---


# Scenario B - PC on the road at first, on the
# ENTRY line. PC sits on the bend - on the
# south leg the entry drives - for the first
# 5 time units, then parks in its space. The
# plan is the same as Scenario A; the behaviour
# is different: the tree asks "way clear?" and
# the answer is no, so the rig waits at the
# gate. Predict first: how many waits - and
# does the drive change once PC parks?
_bi = min((i for i in range(len(ENTRY))
           if abs(ENTRY[i][0][0] - 113.0) < 0.6),
          key=lambda i: abs(ENTRY[i][0][1]
                            - 52.0))
PC_ROAD = (ENTRY[_bi][0], ENTRY[_bi][1])
world_b = {"pc_park": 5, "pc_on_road": PC_ROAD,
           "person": None, "oncoming": None}
print(f"Scenario B setup: PC on the road at "
      f"({PC_ROAD[0][0]:.1f}, {PC_ROAD[0][1]:.1f})"
      f", heading {PC_ROAD[1]:.0f} deg - on the "
      f"south leg, the bend the entry drives - "
      f"until time 5, then parked.")
res_b = run_scenario(
    "B - PC on the road, then parks (entry)",
    ENTRY, ENTRY_HOLD_I, ENTRY_HOLD, world_b,
    "entry")
# --- CELL ---


# Scenario C - a person crosses, on the ENTRY
# line, at the STOP apron: about to enter B7,
# a person walks by (his Scenario 2). The
# person stands north of the west leg, crosses
# it slowly - on the line's crossing point for
# 3 time units, then walks on south toward
# the bays. Run 1 timed the person onto the
# cell for the three times ending when the
# truck reached it; here the same keying is
# used, but "reached it" is when the rig's
# BODY reaches the point - the nose of the
# 6 m tractor gets there at about time 65,
# well before its centre (step 67-68) does.
# Predict first: how many waits, and where?
_ci = min(range(len(ENTRY)),
          key=lambda i: math.hypot(
              ENTRY[i][0][0] - 85.0,
              ENTRY[i][0][1] - 35.0))
# The crossing point is ON the west leg,
# midway between line steps _ci and _ci + 1 -
# the person crosses the line itself, not a
# sampled point on it.
CROSS = ((ENTRY[_ci][0][0]
          + ENTRY[_ci + 1][0][0]) / 2.0,
         (ENTRY[_ci][0][1]
          + ENTRY[_ci + 1][0][1]) / 2.0)
T0 = _ci - 2
person_c = []
for _t in range(240):
    if _t < T0:
        person_c.append((CROSS[0],
                         CROSS[1] + 3.0))
    elif _t <= T0 + 2:
        person_c.append(CROSS)
    else:
        _s = min(6.0, float(_t - (T0 + 2)))
        person_c.append((CROSS[0],
                         CROSS[1] - _s))
world_c = {"pc_park": 0, "pc_on_road": None,
           "person": person_c, "oncoming": None}
print(f"Scenario C setup: the crossing point "
      f"is ({CROSS[0]:.1f}, {CROSS[1]:.1f}) on "
      f"the west leg, between line steps {_ci} "
      f"and {_ci + 1}; the person is on it at "
      f"times {T0}, {T0 + 1}, {T0 + 2}.")
res_c = run_scenario(
    "C - a person crosses at the apron (entry)",
    ENTRY, ENTRY_HOLD_I, ENTRY_HOLD, world_c,
    "entry")
# --- CELL ---


# Scenario D - one in, one out (his Scenario
# 1). OUR rig exits on the standing exit line;
# an ENTERING rig comes in on the entry line
# at the same time. The two lines share only
# the gate and the corridor - so the entering
# rig is timed to be in the corridor as ours
# comes through the gate: it reaches the gate
# (its step 1) as ours reaches its gate leg
# (step 152) - offset 151. Predict first: do
# they meet, and what does the tree do?
world_d = {"pc_park": 0, "pc_on_road": None,
           "person": None,
           "oncoming": {"offset": 151,
                        "poses": ENTRY}}
res_d = run_scenario(
    "D - one in, one out (exit)",
    EXIT, EXIT_HOLD_I, EXIT_HOLD, world_d,
    "exit")
# --- CELL ---


# The checker must also CATCH bad reports, and
# the ported HOLD branch must be proven to
# fire. Run 1's three fakes, ported, plus one
# synthetic branch check.
# 1. A doctored total for Scenario C.
ok_f, msg_f, _ = check_behaviour(
    ENTRY, ENTRY_HOLD_I, ENTRY_HOLD,
    res_c["timeline"], world_c,
    res_c["cost"] + 10)
print(f"Doctored total: behaviour check "
      f"{'PASS' if ok_f else 'FAIL'} - {msg_f}")
print("  (expect FAIL - the measured total "
      "is the real one.)")
# 2. No waits in Scenario C - the rig drives
# the bare line straight through the person.
# Predict first: at what time does it meet
# the person?
bare_c = list(ENTRY)
ok_m, msg_m, _ = check_behaviour(
    ENTRY, ENTRY_HOLD_I, ENTRY_HOLD, bare_c,
    world_c, driven_cost(bare_c))
print(f"No wait, straight through: behaviour "
      f"check {'PASS' if ok_m else 'FAIL'} - "
      f"{msg_m}")
print("  (expect FAIL - the person is in "
      "the rig's space at the crossing.)")
# 3. A timeline that jumps two line steps.
fake_jump = [ENTRY[0], ENTRY[2], ENTRY[-1]]
ok_j, msg_j, _ = check_behaviour(
    ENTRY, ENTRY_HOLD_I, ENTRY_HOLD, fake_jump,
    world_a, 0)
print(f"Jumping route: behaviour check "
      f"{'PASS' if ok_j else 'FAIL'} - {msg_j}")
print("  (expect FAIL - step 0 to step 2 is "
      "not one step.)")
# 4. Branch check (synthetic, not a yard
# scenario): an oncoming rig stopped ON the
# entry line two steps past the hold point,
# trailer straight behind it, appears exactly
# as our rig reaches the hold point, stays 4
# time units, then has left the yard (the far
# pose). The tree must step aside (HOLD),
# wait at the hold, RETURN, and finish -
# proving the ported branch works here.
_h = ENTRY_HOLD_I
_sp, _shd = ENTRY[_h + 2][0], ENTRY[_h + 2][1]
_sa = math.radians(_shd)
_stp = (_sp[0] - 9.575 * math.cos(_sa),
        _sp[1] - 9.575 * math.sin(_sa))
SYNTH_RIG = (_sp, _shd, _stp, _shd)
FAR_RIG = ((200.0, 20.0), 0.0, None, None)
synth = [None] * (_h + 1) + [SYNTH_RIG] * 4 \
    + [FAR_RIG] * 400
world_s = {"pc_park": 0, "pc_on_road": None,
           "person": None,
           "oncoming": {"offset": 0,
                        "poses": synth}}
res_s = run_scenario(
    "branch check - HOLD/RETURN (synthetic)",
    ENTRY, ENTRY_HOLD_I, ENTRY_HOLD, world_s,
    "branch")
print(f"  HOLD fired: "
      f"{'HOLD' in res_s['decisions']}; RETURN "
      f"fired: {'RETURN' in res_s['decisions']}"
      f" (expect True, True).")
# --- CELL ---


# The picture: the corrected yard, both lines,
# the events, and where the rig waited. The
# fence is drawn as the straight line it is
# (the v6 template), never as raster cells.
# Each truck is a rectangle at its line's
# start, with an arrow for its direction.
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
    # The two lines
    xs = [p[0] for p in ENTRY_PTS]
    ys = [p[1] for p in ENTRY_PTS]
    ax.plot(xs, ys, color="#2471a3", lw=2.0,
            label="entry line (tuned preset)")
    xs = [p[0] for p in EXIT_PTS]
    ys = [p[1] for p in EXIT_PTS]
    ax.plot(xs, ys, color="#148f77", lw=2.0,
            label="exit line (standing F7-6)")
    # PC on the road (Scenario B's placement)
    poly = rect_poly(PC_ROAD[0], PC_ROAD[1],
                     M.COMBO_LEN, M.TRAILER_WID)
    ax.add_patch(mpatches.Polygon(
        poly, closed=True, facecolor="none",
        edgecolor="#b03a2e", lw=2.0,
        linestyle="--"))
    ax.annotate("PC on the road (B)",
                PC_ROAD[0], fontsize=9,
                xytext=(6, 6),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8, edgecolor="none",
                          pad=1))
    # The person's crossing (Scenario C)
    ax.plot(*CROSS, marker="s", color="magenta",
            markersize=9)
    ax.annotate("person crosses (C)", CROSS,
                fontsize=9, xytext=(-70, 8),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8, edgecolor="none",
                          pad=1))
    # The hold points beside PC
    for hp, tag in ((ENTRY_HOLD, "hold (entry)"),
                    (EXIT_HOLD, "hold (exit)")):
        ax.plot(hp[0][0], hp[0][1], marker="D",
                color="cyan", markeredgecolor="k",
                markersize=8)
        ax.annotate(tag, hp[0], fontsize=9,
                    xytext=(6, -12),
                    textcoords="offset points",
                    bbox=dict(facecolor="white",
                              alpha=0.8,
                              edgecolor="none",
                              pad=1))
    # Where the rig waited, per scenario
    seen = []
    for tag, res in (("A", res_a), ("B", res_b),
                     ("C", res_c), ("D", res_d)):
        for (t0, t1, pt) in res["waits_at"]:
            key = (tag, round(pt[0]), round(pt[1]))
            if key in seen:
                continue
            seen.append(key)
            ax.plot(pt[0], pt[1], marker="o",
                    color="darkorange",
                    markeredgecolor="k",
                    markersize=9)
            ax.annotate(
                f"WAIT {tag} t={t0}-{t1}", pt,
                fontsize=9, xytext=(6, 6),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.85,
                          edgecolor="none", pad=1))
    # The post and the target
    ax.add_patch(plt.Circle(POST, P.POST_R,
                            color="#b03a2e"))
    ax.annotate("post (hard)", POST, fontsize=9,
                xytext=(-30, 10),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8, edgecolor="none",
                          pad=1))
    ax.plot(*TARGET_PT, marker="X",
            color="#b03a2e", markersize=11)
    ax.annotate("target, 100 ft out", TARGET_PT,
                fontsize=9, xytext=(-40, -14),
                textcoords="offset points",
                bbox=dict(facecolor="white",
                          alpha=0.8, edgecolor="none",
                          pad=1))
    # Named places
    ax.plot(*START_PT, marker="s", color="white",
            markeredgecolor="black", markersize=9)
    ax.plot(*STOP_PT, marker="o", color="#d4ac0d",
            markeredgecolor="black", markersize=10)
    ax.plot(*B7_PT, marker="*", color="red",
            markersize=16)
    ax.annotate("START / gate", START_PT,
                fontsize=10, xytext=(-52, -14),
                textcoords="offset points")
    ax.annotate("STOP", STOP_PT, fontsize=10,
                xytext=(4, 4),
                textcoords="offset points")
    ax.annotate("B7", B7_PT, fontsize=10,
                xytext=(-16, 4),
                textcoords="offset points")
    ax.annotate("PC parked", PC_C, fontsize=10,
                xytext=(-24, -14),
                textcoords="offset points")
    # A truck rectangle at each line's start,
    # with an arrow for the direction of travel
    for poses in (ENTRY, EXIT):
        pt, hd = poses[0][0], poses[0][1]
        poly = rect_poly(pt, hd, M.TRACTOR_LEN,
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
    ax.set_xlabel("x - metres east along the "
                  "bays")
    ax.set_ylabel("y - metres north from the "
                  "dock face")
    ax.set_title("Behaviour layer on the "
                 "corrected yard (Run 2) - the "
                 "four scenarios,\nthe events, "
                 "and where the rig waited")
    fig.tight_layout()
    fig.savefig(path_png, dpi=110)
    plt.close(fig)


import os as _os
PNG = _os.path.join(HERE,
                    "behaviour-layer-run2.png")
render(PNG)
print(f"Picture drawn: {PNG}")

# The summary - Run 1's verdict pattern against
# Run 2's, on the record. Any count that moved
# is a finding, with its geometry reason in the
# README - never forced to match.
print("=" * 60)
print("SUMMARY - Run 1 (rough grid) vs Run 2 "
      "(corrected yard)")
print("  A: Run 1 - PASS, 0 waits. Run 2 - "
      f"{'PASS' if res_a['ok'] else 'FAIL'}, "
      f"{res_a['waits']} waits, cost "
      f"{res_a['cost']}.")
print("  B: Run 1 - PASS, 5 waits (PC on the "
      "road). Run 2 - "
      f"{'PASS' if res_b['ok'] else 'FAIL'}, "
      f"{res_b['waits']} waits, cost "
      f"{res_b['cost']}.")
print("  C: Run 1 - PASS, 2 waits (person). "
      "Run 2 - "
      f"{'PASS' if res_c['ok'] else 'FAIL'}, "
      f"{res_c['waits']} waits, cost "
      f"{res_c['cost']}.")
print("  D: Run 1 - PASS, HOLD + 2 waits "
      "(oncoming). Run 2 - "
      f"{'PASS' if res_d['ok'] else 'FAIL'}, "
      f"{res_d['waits']} waits, HOLD fired: "
      f"{'HOLD' in res_d['decisions']}, cost "
      f"{res_d['cost']}.")
print(f"  Fakes: doctored total "
      f"{'PASS' if ok_f else 'FAIL'}, "
      f"straight-through "
      f"{'PASS' if ok_m else 'FAIL'}, jump "
      f"{'PASS' if ok_j else 'FAIL'} "
      f"(Run 1: all FAIL).")
print(f"  Branch check (synthetic): HOLD "
      f"fired {'HOLD' in res_s['decisions']},"
      f" RETURN fired "
      f"{'RETURN' in res_s['decisions']}, "
      f"checker "
      f"{'PASS' if res_s['ok'] else 'FAIL'}.")
# Done. This draft closes when the four
# scenarios can be explained in his own words:
# what the tree asks at every step, why the
# counts moved where they moved, and why the
# hold sits beside PC.
