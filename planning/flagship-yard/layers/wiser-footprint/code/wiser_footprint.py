# WISER FOOTPRINT-AWARE PLANNING - the second yard's entry problem,
# rebuilt with the planner respecting the full-size combo footprint.
# Runs 2-4 (wiser-run2/3/4) planned the entry with a POINT A*: one cell
# is the whole truck. Run 4's own record convicts that planner: on the
# measured yard (13 reefers, pitch 3.9 m) its cheapest route is a dogleg
# that runs the row's north edge and threads the 1-cell slot at x=116 -
# and the Run 4 trailer sweep grades that dogleg at peak articulation
# 51.7 deg (over the 50 deg line) and 0.11 m minimum trailer-corner
# clearance. A point fits through a 3 ft gap; a truck-and-trailer does
# not. His ruling (Dec 3, 2026): a point planner is useless for a real
# truck; the full-size footprint version is a build, not a question.
#
# THIS BUILD - the only changed variable is the PLANNER:
# - The yard is byte-for-byte the Run 4 world (same fills, same measured
#   row: 13 units, 3 m x 16 m, band y 100..115, pitch 3.9 m = 3 m unit +
#   0.9 m gap, the middle of his measured 2-4 ft band, anchored on the
#   east end at x 117..119 and extended west to x 70 - Run 4 note).
# - The point A* and the Run 4 trailer sweep are carried over VERBATIM
#   and re-run first, so the record's numbers (92 steps / cost 1188,
#   sweep 51.7 deg / 0.11 m) are reproduced in this package, not quoted
#   from memory.
# - The footprint planner is an A* over (cell, travel direction, trailer
#   heading bucket) whose state carries the trailer axle position
#   (chase model, hitch-to-axle 12.0 m - the Run 4 sweep's own model).
#   Every candidate pose is checked with the FULL combo footprint:
#   tractor rectangle 6.0 m x 2.6 m and trailer rectangle 16.15 m x
#   2.6 m (the yard line's house dimensions, planner-finds-the-turn),
#   sampled on a 0.75 m grid (templates in 32 heading bins), grown by a
#   stated 0.4 m planner safety margin on every side (see PLANNER_MARGIN
#   below - added after the first desk run's single contact pose). A
#   pose is rejected if any sample lands in a blocked cell, or if the
#   articulation (backward-chord tractor heading vs trailer heading)
#   exceeds a 45 deg PLANNING margin - 5 deg under his 50 deg bar, so
#   the post-hoc swept grade has room to differ from the planner's
#   instantaneous reading. Moves: 8-neighbour, no corner cutting,
#   heading change at most 45 deg per step, forward only - the point
#   A*'s own move rules plus the footprint.
# - The swept grader is the honest instrument the point planner never
#   faced: the combo is swept CONTINUOUSLY along a path (poses every
#   <=0.25 m, axle chase per sub-pose, tractor heading = the Run 4
#   sweep's +-3-step path tangent), and at every pose BOTH rectangles
#   are tested against the blocked cells as unit squares (cell (x, y)
#   = the square centred at (x, y), half-side 0.5 m): exact
#   rectangle-to-square distance (SAT overlap test + vertex distances).
#   It reports peak articulation, minimum clearance, and every
#   footprint contact. It grades all three entry paths the same way:
#   the point planner's dogleg, his preset road, and the footprint
#   planner's path - so the comparison is one instrument, three paths,
#   plus the Run 4 sweep's own numbers beside them.
#
# Bars, untouched from the record: articulation line 50 deg (his);
# the question is whether a footprint-respecting planner finds a path
# at all, and what the swept footprint honestly gives on it.
#
# Built with AI assistance (Beulah), directed, run, and reviewed by
# Narsiesse - assistance labelled openly, per his standing rule.

import heapq
import json
import math
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
OUT = os.path.join(PKG, "run-output")

W, H = 206, 157
GRADE_COST = 5  # simulation number: each grade cell costs +5 (as in Run 1)

blocked = [[False] * W for _ in range(H)]
grade = [[False] * W for _ in range(H)]


def fill(x0, y0, x1, y1, grid):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < W and 0 <= y < H:
                grid[y][x] = True


# --- the yard (x east, y north) - IDENTICAL to wiser-run4.py ---
# Plant building down the WEST side (116 m long in his survey; modelled 104 m).
fill(8, 44, 38, 148, blocked)
# Docked trailers along the east wall - EXCEPT the empty bay slot (y 92..100),
# the open bay in the satellite photo, halfway down the row. That is the target.
fill(40, 102, 54, 148, blocked)   # docked trailers north of the empty bay
fill(40, 56, 54, 90, blocked)     # docked trailers south of the empty bay
# Stored trailers near the trees, east side (the lane runs west of them).
fill(172, 96, 192, 132, blocked)
fill(172, 58, 192, 88, blocked)
# Run 4: his measured thirteen-trailer row - 13 units, 3 wide x 16 long,
# pitch 3.9 m (0.9 m gap, the middle of his 2-4 ft band), anchored on the
# east end (last trailer x 117..119) and extended west from x 70.
ROW_STARTS = sorted(int(117 - 3.9 * _i + 0.5) for _i in range(13))
for _s in ROW_STARTS:
    fill(_s, 100, _s + 2, 115, blocked)
# The small detached building at the south end - the foot rounds it.
fill(58, 14, 76, 28, blocked)
# Trees / frame edges.
fill(198, 0, 205, 156, blocked)
fill(120, 0, 205, 6, blocked)
# Fences: north fence with the entrance gap (x 66..84); south fence with the
# exit gap (x 74..88). Both gates always closed, FOB - modelled open here.
fill(0, 156, 65, 156, blocked)
fill(85, 156, 205, 156, blocked)
fill(0, 6, 73, 6, blocked)
fill(89, 6, 197, 6, blocked)
# The grade: the rise at the south foot, up to the pressure-pad gate.
fill(60, 7, 165, 20, grade)

GATE_IN = (75, 150)        # just inside the entrance gate
STOP = (150, 66)           # past the bay (about the 2/3 mark), back-in stop

BLOCKED_NP = np.array(blocked, dtype=bool)

# --- combo dimensions (house numbers, planner-finds-the-turn) ---
TRACTOR_LEN = 6.0
TRACTOR_WID = 2.6
TRAILER_LEN = 16.15
TRAILER_WID = 2.6
HITCH_TO_AXLE = 12.0       # the Run 4 sweep's chase distance
ARTIC_LIMIT = 50.0         # his line
ARTIC_PLAN = 45.0          # planning margin: 5 deg under the line


# ---------------------------------------------------------------------
# Point A* + trailer sweep - VERBATIM from wiser-run4.py (the record's
# own machinery, re-run here so the record is reproduced, not quoted).
# ---------------------------------------------------------------------
def neighbours(p):
    x, y = p
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (1, -1), (-1, 1), (-1, -1)):
        nx, ny = x + dx, y + dy
        if 0 <= nx < W and 0 <= ny < H and not blocked[ny][nx]:
            if dx and dy and (blocked[y][nx] or blocked[ny][x]):
                continue  # no corner cutting
            yield (nx, ny), (14 if dx and dy else 10)


def g_cost(a, b):
    """Octile distance - the FROBI house heuristic (Step 1 of the C++ block)."""
    dx, dy = abs(a[0] - b[0]), abs(a[1] - b[1])
    return 14 * min(dx, dy) + 10 * abs(dx - dy)


def step_cost(p, use_grade=True):
    return GRADE_COST if (use_grade and grade[p[1]][p[0]]) else 0


def astar(start, goal, use_grade=True):
    openh = [(g_cost(start, goal), 0, start, None)]
    came, gbest = {}, {start: 0}
    while openh:
        _, g, cur, par = heapq.heappop(openh)
        if cur in came:
            continue
        came[cur] = par
        if cur == goal:
            path = []
            while cur:
                path.append(cur)
                cur = came[cur]
            return list(reversed(path)), g
        for nb, base in neighbours(cur):
            ng = g + base + step_cost(nb, use_grade)
            if ng < gbest.get(nb, 1 << 60):
                gbest[nb] = ng
                heapq.heappush(openh, (ng + g_cost(nb, goal), ng, nb, cur))
    return None, None


def trailer_sweep(path, hitch_to_axle=12.0):
    """Trailer-follow sweep (Run 1 fixes in: axle chases the hitch; heading
    measured as the +-3-step path tangent). Returns peak articulation in
    degrees and the minimum trailer-corner clearance to a blocked cell."""
    pts = [(float(x), float(y)) for x, y in path]
    hx, hy = pts[0]
    # Trailer starts aligned with the direction of travel (as a combo
    # arrives), not pointing west - otherwise the first steps spike.
    dx0, dy0 = pts[1][0] - hx, pts[1][1] - hy
    d0 = math.hypot(dx0, dy0) or 1.0
    ax, ay = hx - dx0 / d0 * hitch_to_axle, hy - dy0 / d0 * hitch_to_axle
    peak = 0.0
    min_clear = 1e9
    for i in range(1, len(pts)):
        hx, hy = pts[i]
        dx, dy = hx - ax, hy - ay
        dist = math.hypot(dx, dy)
        if dist > 1e-9:
            ax, ay = hx - dx / dist * hitch_to_axle, hy - dy / dist * hitch_to_axle
        lo = pts[max(0, i - 3)]
        hi = pts[min(len(pts) - 1, i + 3)]
        theta_t = math.atan2(hi[1] - lo[1], hi[0] - lo[0])
        theta_r = math.atan2(hy - ay, hx - ax)
        art = abs((math.degrees(theta_t - theta_r) + 180) % 360 - 180)
        peak = max(peak, art)
        for cx, cy in ((ax - 1.5, ay - 1.25), (ax - 1.5, ay + 1.25),
                       (ax + 1.5, ay - 1.25), (ax + 1.5, ay + 1.25)):
            gx, gy = int(round(cx)), int(round(cy))
            for yy in range(max(0, gy - 6), min(H, gy + 7)):
                for xx in range(max(0, gx - 6), min(W, gx + 7)):
                    if blocked[yy][xx]:
                        min_clear = min(min_clear,
                                        math.hypot(cx - xx, cy - yy))
    return peak, min_clear


def simplify(waypoints):
    if len(waypoints) < 3:
        return waypoints
    out = [waypoints[0]]
    for i in range(1, len(waypoints) - 1):
        a, b, c = out[-1], waypoints[i], waypoints[i + 1]
        cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if cross != 0:
            out.append(b)
    out.append(waypoints[-1])
    return out


def _bezier(p0, p1, p2, n=80):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        p = (round(x), round(y))
        if not pts or p != pts[-1]:
            pts.append(p)
    return pts


def expand(waypoints):
    """Waypoint list -> full single-cell path (Bresenham line per segment,
    so a shallow diagonal stays a diagonal instead of stepping)."""
    out = [waypoints[0]]
    for a, b in zip(waypoints, waypoints[1:]):
        x, y = a
        dx, dy = abs(b[0] - x), abs(b[1] - y)
        sx = 1 if b[0] > x else -1
        sy = 1 if b[1] > y else -1
        err = dx - dy
        while (x, y) != b:
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
            out.append((x, y))
    return out


# His line, as drawn (verbatim construction from wiser-run4.py).
entry_preset = expand(_bezier((75, 150), (150, 147), (150, 110)) +
                      [(150, y) for y in range(109, 65, -1)])


def preset_cost(path, use_grade=True):
    total = 0
    for a, b in zip(path, path[1:]):
        d = g_cost(a, b)
        assert d in (10, 14), "preset steps must be single cells"
        total += d + step_cost(b, use_grade)
    return total


# ---------------------------------------------------------------------
# The footprint planner.
# ---------------------------------------------------------------------
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
DIR_ANG = [math.degrees(math.atan2(dy, dx)) for dx, dy in DIRS]
NBINS = 32


def _build_templates(length, wid, front):
    """Sample-point offsets of a rectangle (origin at the hitch, +x along
    the unit's heading, the unit extending `front` ahead of the origin
    and length-front behind it), on a 0.75 m grid, in 32 heading bins."""
    back = length - front
    ss = np.arange(-back, front + 1e-9, 0.75)
    tt = np.arange(-wid / 2, wid / 2 + 1e-9, 0.75)
    base = np.array([(s, t) for s in ss for t in tt], dtype=float)
    temps = []
    for b in range(NBINS):
        a = math.radians(b * 360.0 / NBINS)
        ux, uy = math.cos(a), math.sin(a)
        temps.append(np.stack([base[:, 0] * ux - base[:, 1] * uy,
                               base[:, 0] * uy + base[:, 1] * ux], axis=1))
    return temps


# Planner safety inflation: the planning check grows both rectangles by
# PLANNER_MARGIN on every side. The planner's heading is the path as
# travelled so far; the swept grader's heading is the centred tangent -
# the margin is what keeps that honest difference from becoming a
# contact (first desk run without it: 1 contact pose, tractor nose over
# the row's east-end corner - recorded in the build note).
PLANNER_MARGIN = 0.4
# Tractor: hitch 1.0 m ahead of its rear, 5.0 m of tractor ahead of it.
TR_T = _build_templates(TRACTOR_LEN + 2 * PLANNER_MARGIN,
                        TRACTOR_WID + 2 * PLANNER_MARGIN, 5.0 + PLANNER_MARGIN)
# Trailer: front face at the hitch, body extending 16.15 m behind it.
TL_T = _build_templates(TRAILER_LEN + 2 * PLANNER_MARGIN,
                        TRAILER_WID + 2 * PLANNER_MARGIN, PLANNER_MARGIN)


def _bin_of(deg):
    return int(round(deg / (360.0 / NBINS))) % NBINS


def footprint_free(hx, hy, tractor_head, ax, ay):
    """Planning check: every 0.75 m sample of BOTH rectangles must land
    outside every blocked cell square (and inside the frame)."""
    thead = math.degrees(math.atan2(hy - ay, hx - ax))
    for offs in (TR_T[_bin_of(tractor_head)], TL_T[_bin_of(thead)]):
        cx = np.floor(offs[:, 0] + hx + 0.5).astype(int)
        cy = np.floor(offs[:, 1] + hy + 0.5).astype(int)
        if (cx < 0).any() or (cx >= W).any() or (cy < 0).any() or (cy >= H).any():
            return False
        if BLOCKED_NP[cy, cx].any():
            return False
    return True


def _chase(ax, ay, hx, hy):
    dx, dy = hx - ax, hy - ay
    d = math.hypot(dx, dy)
    if d < 1e-9:
        return ax, ay
    return hx - dx / d * HITCH_TO_AXLE, hy - dy / d * HITCH_TO_AXLE


def footprint_astar(start, goal):
    """A* over (cell, direction, trailer-heading bucket); each node
    carries its trailer axle position from the chase model. Returns
    (path, cost, expansions)."""
    nodes = [(start, None, (start[0] - HITCH_TO_AXLE, float(start[1])), 0, -1)]
    openh = [(g_cost(start, goal), 0, 0)]
    best = {}
    expansions = 0
    while openh:
        _, g, ni = heapq.heappop(openh)
        pos, di, axle, gg, par = nodes[ni]
        thead = math.degrees(math.atan2(pos[1] - axle[1], pos[0] - axle[0]))
        key = (pos, di, round(thead / 30) % 12)
        if best.get(key, 1 << 60) <= gg:
            continue
        best[key] = gg
        if pos == goal:
            path = []
            while ni != -1:
                path.append(nodes[ni][0])
                ni = nodes[ni][4]
            return list(reversed(path)), gg, expansions
        expansions += 1
        for nd in range(8):
            if di is not None and min((nd - di) % 8, (di - nd) % 8) > 1:
                continue  # heading change at most 45 deg per step
            dx, dy = DIRS[nd]
            nb = (pos[0] + dx, pos[1] + dy)
            if not (0 <= nb[0] < W and 0 <= nb[1] < H):
                continue
            if blocked[nb[1]][nb[0]]:
                continue
            if dx and dy and (blocked[pos[1]][nb[0]] or blocked[nb[1]][pos[0]]):
                continue  # no corner cutting (the point A*'s own rule)
            if di is None:
                naxle = (pos[0] - HITCH_TO_AXLE * math.cos(math.radians(DIR_ANG[nd])),
                         pos[1] - HITCH_TO_AXLE * math.sin(math.radians(DIR_ANG[nd])))
            else:
                naxle = axle
            naxle = _chase(naxle[0], naxle[1], nb[0], nb[1])
            # Backward-chord tractor heading (the path travelled, ~3 m).
            anc, steps = nodes[ni], 0
            while anc[4] != -1 and steps < 3:
                anc = nodes[anc[4]]
                steps += 1
            ap = anc[0]
            chord = (math.degrees(math.atan2(nb[1] - ap[1], nb[0] - ap[0]))
                     if nb != ap else DIR_ANG[nd])
            thead2 = math.degrees(math.atan2(nb[1] - naxle[1], nb[0] - naxle[0]))
            art = abs((chord - thead2 + 180) % 360 - 180)
            if art > ARTIC_PLAN:
                continue
            # Footprint orientation: the step's own travel direction for
            # the tractor (the nose points where this step goes), the
            # chased axle line for the trailer.
            if not footprint_free(nb[0], nb[1], DIR_ANG[nd],
                                  naxle[0], naxle[1]):
                continue
            ng = gg + (14 if dx and dy else 10) + step_cost(nb)
            nodes.append((nb, nd, naxle, ng, ni))
            heapq.heappush(openh, (ng + g_cost(nb, goal), ng, len(nodes) - 1))
    return None, None, expansions


# ---------------------------------------------------------------------
# The swept-footprint grader (exact rectangles vs blocked squares).
# ---------------------------------------------------------------------
def _rect_corners(cx, cy, heading_deg, length, wid, front):
    a = math.radians(heading_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    back = length - front
    return [(cx + ux * s + vx * t, cy + uy * s + vy * t)
            for s, t in ((front, wid / 2), (front, -wid / 2),
                         (-back, -wid / 2), (-back, wid / 2))]


def _pt_seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x1, py - y1)
    t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def _pt_poly_dist(px, py, poly):
    return min(_pt_seg_dist(px, py, *poly[i], *poly[(i + 1) % len(poly)])
               for i in range(len(poly)))


def _polys_intersect(p1, p2):
    for poly in (p1, p2):
        for i in range(len(poly)):
            x1, y1 = poly[i]
            x2, y2 = poly[(i + 1) % len(poly)]
            ax, ay = -(y2 - y1), (x2 - x1)
            pr1 = [x * ax + y * ay for x, y in p1]
            pr2 = [x * ax + y * ay for x, y in p2]
            if max(pr1) < min(pr2) - 1e-12 or max(pr2) < min(pr1) - 1e-12:
                return False
    return True


def _rect_square_dist(rect, sx, sy):
    sq = [(sx - 0.5, sy - 0.5), (sx + 0.5, sy - 0.5),
          (sx + 0.5, sy + 0.5), (sx - 0.5, sy + 0.5)]
    if _polys_intersect(rect, sq):
        return 0.0
    d = min(_pt_poly_dist(px, py, sq) for px, py in rect)
    return min(d, min(_pt_poly_dist(px, py, rect) for px, py in sq))


def _ang_lerp(a1, a2, t):
    d = (a2 - a1 + 180) % 360 - 180
    return a1 + d * t


def swept_grade(path):
    """Sweep the full combo along the path: poses every <=0.25 m, axle
    chase per sub-pose, tractor heading = +-3-step path tangent (the
    Run 4 sweep's convention). Exact rectangle-to-blocked-square
    distance at every pose for BOTH units."""
    pts = [(float(x), float(y)) for x, y in path]
    tang = []
    for i in range(len(pts)):
        lo = pts[max(0, i - 3)]
        hi = pts[min(len(pts) - 1, i + 3)]
        tang.append(math.degrees(math.atan2(hi[1] - lo[1], hi[0] - lo[0])))
    dx0, dy0 = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
    d0 = math.hypot(dx0, dy0) or 1.0
    ax, ay = pts[0][0] - dx0 / d0 * HITCH_TO_AXLE, pts[0][1] - dy0 / d0 * HITCH_TO_AXLE
    peak = 0.0
    peak_at = None
    min_clear = float("inf")
    min_at = None
    contacts = 0
    first_contact = None
    poses = 0

    def grade_pose(hx, hy, tractor_head):
        nonlocal peak, peak_at, min_clear, min_at, contacts, first_contact, poses
        poses += 1
        thead = math.degrees(math.atan2(hy - ay, hx - ax))
        art = abs((tractor_head - thead + 180) % 360 - 180)
        if art > peak:
            peak, peak_at = art, (round(hx, 1), round(hy, 1))
        tcx = hx - math.cos(math.radians(thead)) * (TRAILER_LEN / 2)
        tcy = hy - math.sin(math.radians(thead)) * (TRAILER_LEN / 2)
        rects = (("tractor", _rect_corners(hx, hy, tractor_head,
                                           TRACTOR_LEN, TRACTOR_WID, 5.0)),
                 ("trailer", _rect_corners(tcx, tcy, thead,
                                           TRAILER_LEN, TRAILER_WID,
                                           TRAILER_LEN / 2)))
        pose_hit = False
        for unit, rect in rects:
            xs = [p[0] for p in rect]
            ys = [p[1] for p in rect]
            margin = 6.0 if min_clear == float("inf") else min(6.0, min_clear + 1.0)
            x0 = max(0, int(math.floor(min(xs) - margin)))
            x1 = min(W - 1, int(math.ceil(max(xs) + margin)))
            y0 = max(0, int(math.floor(min(ys) - margin)))
            y1 = min(H - 1, int(math.ceil(max(ys) + margin)))
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    if not blocked[yy][xx]:
                        continue
                    d = _rect_square_dist(rect, xx, yy)
                    if d < min_clear:
                        min_clear, min_at = d, (unit, (round(hx, 1), round(hy, 1)))
                    if d == 0.0 and not pose_hit:
                        pose_hit = True
                        if first_contact is None:
                            first_contact = (unit, (round(hx, 1), round(hy, 1)),
                                             (xx, yy))
        if pose_hit:
            contacts += 1

    grade_pose(pts[0][0], pts[0][1], tang[0])
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        seg = math.hypot(x2 - x1, y2 - y1)
        nsub = max(1, int(math.ceil(seg / 0.25)))
        for k in range(1, nsub + 1):
            t = k / nsub
            hx, hy = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            ax, ay = _chase(ax, ay, hx, hy)
            grade_pose(hx, hy, _ang_lerp(tang[i], tang[i + 1], t))
    return {"peak_articulation_deg": round(peak, 1),
            "peak_at_hitch": peak_at,
            "min_clearance_m": (round(min_clear, 2)
                                if min_clear != float("inf") else None),
            "min_clearance_at": min_at,
            "contact_poses": contacts,
            "poses_graded": poses,
            "first_contact": first_contact}


# ---------------------------------------------------------------------
# Map picture (SVG, pure python - no plotting dependency).
# ---------------------------------------------------------------------
def write_map(fp_path, dogleg):
    s = 4
    rects = [(8, 44, 38, 148, "#b9bdc4"), (40, 102, 54, 148, "#8f959d"),
             (40, 56, 54, 90, "#8f959d"), (172, 96, 192, 132, "#8f959d"),
             (172, 58, 192, 88, "#8f959d"), (58, 14, 76, 28, "#b9bdc4")]
    rects += [(st, 100, st + 2, 115, "#5f646b") for st in ROW_STARTS]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*s}" '
           f'height="{H*s}" viewBox="0 0 {W*s} {H*s}">',
           f'<rect width="{W*s}" height="{H*s}" fill="#e8e2d0"/>']
    for (x0, y0, x1, y1, c) in rects:
        out.append(f'<rect x="{x0*s}" y="{(H-1-y1)*s}" '
                   f'width="{(x1-x0+1)*s}" height="{(y1-y0+1)*s}" fill="{c}"/>')
    for path, col, dash in ((entry_preset, "#d62728", ""),
                            (dogleg, "#ff7f0e", ' stroke-dasharray="6 4"'),
                            (fp_path, "#0b6e00", "")):
        pts = " ".join(f"{x*s},{(H-y)*s}" for x, y in path)
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" '
                   f'stroke-width="2.5"{dash}/>')
    out.append('<text x="8" y="16" font-size="13">red = his preset road; '
               'orange dashed = point A* dogleg (Run 4); green = footprint '
               'planner</text>')
    out.append("</svg>")
    with open(os.path.join(OUT, "wiser-footprint-map.svg"), "w") as f:
        f.write("\n".join(out))


def main():
    os.makedirs(OUT, exist_ok=True)
    summary = {"package": "wiser-footprint", "scenario": "Run 4 entry, "
               "GATE_IN (75, 150) -> STOP (150, 66), 13 measured reefers, "
               "pitch 3.9 m", "articulation_line_deg": ARTIC_LIMIT}

    print("GetDistance check (FROBI house numbers):",
          g_cost((0, 0), (3, 1)), g_cost((0, 0), (2, 2)), "(expect 34 28)")

    # 1 - the record, reproduced with its own machinery.
    ec = preset_cost(entry_preset)
    print(f"ENTRY preset (his line): {len(entry_preset) - 1} steps, cost {ec}")
    ap, ac = astar(GATE_IN, STOP)
    print(f"ENTRY point A* cheapest: {len(ap) - 1} steps, cost {ac}")
    print("ENTRY point A* corners:", simplify(ap))
    pk, cl = trailer_sweep(ap)
    print(f"COMBO SWEEP (entry point A*, Run 4 instrument): peak articulation "
          f"{pk:.1f} deg, min trailer-corner clearance {cl:.2f} m")
    band = [p for p in ap if 100 <= p[1] <= 115 and 70 <= p[0] <= 119]
    print(f"Point A* cells inside the trailer-row band: {len(band)}")
    summary["point_planner_record"] = {
        "steps": len(ap) - 1, "cost": ac, "corners": simplify(ap),
        "run4_sweep_peak_deg": round(pk, 1), "run4_sweep_min_clear_m": round(cl, 2),
        "cells_in_row_band": len(band)}

    # 2 - the footprint planner on the same scenario.
    t0 = time.time()
    fp, fc, expansions = footprint_astar(GATE_IN, STOP)
    dt = time.time() - t0
    if fp is None:
        print("FOOTPRINT PLANNER: no path found")
        summary["footprint_planner"] = {"path_found": False,
                                         "expansions": expansions}
    else:
        print(f"FOOTPRINT A*: {len(fp) - 1} steps, cost {fc} "
              f"({expansions} expansions, {dt:.1f} s)")
        print("FOOTPRINT A* corners:", simplify(fp))
        pk2, cl2 = trailer_sweep(fp)
        print(f"COMBO SWEEP (footprint path, Run 4 instrument): peak "
              f"articulation {pk2:.1f} deg, min trailer-corner clearance "
              f"{cl2:.2f} m")
        summary["footprint_planner"] = {
            "path_found": True, "steps": len(fp) - 1, "cost": fc,
            "corners": simplify(fp), "expansions": expansions,
            "run4_sweep_peak_deg": round(pk2, 1),
            "run4_sweep_min_clear_m": round(cl2, 2)}

    # 3 - one honest instrument for all three paths: the swept footprint.
    for name, path in (("point A* dogleg", ap), ("his preset road", entry_preset),
                       ("footprint planner", fp)):
        if path is None:
            continue
        g = swept_grade(path)
        print(f"SWEPT FOOTPRINT ({name}): peak articulation "
              f"{g['peak_articulation_deg']:.1f} deg, min clearance "
              f"{g['min_clearance_m']:.2f} m, contact poses "
              f"{g['contact_poses']} of {g['poses_graded']}")
        if g["first_contact"]:
            print(f"  first contact: {g['first_contact'][0]} at hitch "
                  f"{g['first_contact'][1]} vs blocked cell "
                  f"{g['first_contact'][2]}")
        summary.setdefault("swept_footprint", {})[name] = g

    if fp is not None:
        write_map(fp, ap)
        print("map saved: run-output/wiser-footprint-map.svg")
    with open(os.path.join(OUT, "wiser_footprint_summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("summary written: run-output/wiser_footprint_summary.json")
    _fp_grade = summary.get("swept_footprint", {}).get("footprint planner", {})
    _ok = (ap and ac == 1188 and abs(pk - 51.7) < 0.05 and fp is not None
           and _fp_grade.get("contact_poses") == 0
           and _fp_grade.get("peak_articulation_deg", 99) <= ARTIC_LIMIT)
    print("SMOKE PASS" if _ok else "SMOKE FAIL")


if __name__ == "__main__":
    main()
