# WISER RUN 4 - the Run 2 yard plus his THIRTEEN-trailer row, at his
# Dec 2, 2026 night-shift measurements (counted from the cab, on site).
# Run 3 (below, lineage) modelled the Feb 2022 still's four trailers at
# 0.5 m spacing; his ground truth replaced the photo: the entry-stretch
# row is THIRTEEN 53 ft reefers, gaps 2-4 ft (0.6-1.2 m), a solid row -
# no truck-passable gap. The four at the east end, on the bend, are the
# long-standing anchors that match the aerial photos.
# --- RUN 4 CHANGE RECORD (Dec 3, 2026, ~00:04 EST, his direction) ---
# His direction, in substance: do a new one with these trailers, using
# the pacing measurements, and see which route the planner picks now
# that the dials are right. Run 3 stands as the wrong-dials reading.
# Row: 13 units, same 3 m wide x 16 m long footprint as Run 3, band
# y 100..115, pitch 3.9 m = 3 m trailer + 0.9 m gap (3 ft, the middle
# of his 2-4 ft band). Anchored on Run 3's east end (last trailer at
# x 117..119, the bend anchors) and extended WEST: starts at x 70.
# Cross-check: his 25-pace average (two walks), building to first roof,
# is ~18.5 m at his height-estimated pace; the docked band's east edge
# is x 54, so a first roof near x 72 is what the pacing predicts - the
# row's west end at x 70 sits within ~2 m of it (labelled agreement,
# not a fit: the pitch and anchor were set before the comparison).
# East-end starts shift <=1 m vs Run 3 because tonight's 0.9 m gap
# replaces Dec 1's 0.5 m - his new dial, not a silent move.
# Planner, presets, checker, sweeps: IDENTICAL to Runs 2-3, so the only
# changed variable is the world. One addition: the A* path is also run
# through the trailer sweep and its corners printed, so a point-planner
# cheat (threading a 1-cell slot) is judged physically, not by cost.
# Built with AI assistance (Beulah), directed by Narsiesse - assistance
# labelled openly, per his standing rule.
#
# WISER RUN 3 - the Run 2 yard plus his four-trailer row (Dec 1, 2026).
# Run 2 basis: the yard rebuilt on the driver's own drawn line (Nov 17, 22:57).
# One road, a backwards L: in at the north gate, ~75 m in, turn at the trailers
# near the gate onto the long arm - the EAST lane by the trees - straight south
# past the bays (bays at about the halfway point), stop at about the 2/3 mark,
# back in turning right (west) across the apron into the EMPTY bay (the slot
# left open in the satellite photo, halfway down the docked row), timed dwell,
# pull out forward, continue south, foot turns west around the small building
# to the pressure-pad gate up the grade, out to the stop sign.
# Grid 1 m. Frame 206 x 157 m (his survey: 206.15 x 156.79 m).
# Fine-tune status: lane placement follows his field drawing over the aerial;
# positions are approximate at the metres level and get tuned with him.
# Add later (his list): the painted pedestrian path layer; tape measurements.
#
# --- RUN 3 CHANGE RECORD (Dec 1, 2026, ~22:12 EST, his direction from the cab) ---
# His direction, in substance: add the four trailers he identified in the
# Feb 2022 still as a blocked row - take the dimension used for the first
# trailer, multiply by four, estimate the spacing at 18 inches to 2 feet
# between trailers - placed so the A* diagonal across the apron dies and
# the only route left is his road. EXCEPTION he stated: do NOT block the
# wrap-around bay at the front entrance - the bay just as you come in on
# the left, the route that turns hard left a few metres inside the gate
# and wraps around the building. That access stays open: the row's west
# end starts 31 m east of GATE_IN, clear of the gate's left-turn area.
# Footprint choice: ONE trailer at 3 m wide x 16 m long. The file's docked
# blocks (15 m in x) are whole rows of trailers against the building, not
# a single trailer's footprint; a real 53 ft trailer is ~2.6 m x ~16.2 m,
# so 3 x 16 is the truer single-trailer unit. Long axis north-south -
# parked perpendicular along the corridor, as trailers stand at the elbow.
# Spacing: pitch 3.5 m = 3 m trailer + 0.5 m gap; 0.5 m is ~20 inches,
# inside his 18 in-2 ft band. On the 1 m grid each trailer fills the 3
# cells from the round-half-up of its real start, so the drawn gaps come
# out 0-1 cells and average his 0.5 m.
# Placement: y 100..115, trailers at x 106..108, 110..112, 113..115,
# 117..119 - centred on the Run 2 diagonal's midsection (112, 108), on the
# apron south of the entry corridor: the ground he says is occupied by
# trailers from ~20 m in to the turn.
# Width of the real row - his amendment (Dec 1, 22:15 EST), in his words:
# "The row may be wider. We're just using what we can there now. I know
# the row is wider." Four trailers is the minimum the Feb 2022 still
# supports, so four is what is modelled here. Per his ground truth the
# real row is WIDER than four, and that wider real-world row is what
# closes the one gap the Run 3 A* still threads: the 1-cell slot at
# x=116, between the third and fourth modelled trailers (see
# wiser-run3-note.md). The modelled row is NOT widened past four.
# Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

import heapq
import math

W, H = 206, 157
GRADE_COST = 5  # simulation number: each grade cell costs +5 (as in Run 1)

blocked = [[False] * W for _ in range(H)]
grade = [[False] * W for _ in range(H)]


def fill(x0, y0, x1, y1, grid):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < W and 0 <= y < H:
                grid[y][x] = True


# --- the yard (x east, y north) ---
# Plant building down the WEST side (116 m long in his survey; modelled 104 m).
fill(8, 44, 38, 148, blocked)
# Docked trailers along the east wall - EXCEPT the empty bay slot (y 92..100),
# the open bay in the satellite photo, halfway down the row. That is the target.
fill(40, 102, 54, 148, blocked)   # docked trailers north of the empty bay
fill(40, 56, 54, 90, blocked)     # docked trailers south of the empty bay
# Stored trailers near the trees, east side (the lane runs west of them).
fill(172, 96, 192, 132, blocked)
fill(172, 58, 192, 88, blocked)
# Run 3: his four-trailer row across the apron diagonal (change record at
# the top). Four single trailers, 3 wide x 16 long, pitch 3.5 m (0.5 m
# spacing, his 18 in-2 ft band); west end clear of the gate so the
# front-left wrap-around bay route stays open.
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
TURN = (150, 128)          # ~75 m in, at the trailers near the gate
BAY_DOOR = (39, 96)        # the empty bay, halfway down the docked row
DOCK = (47, 96)            # docked position, trailer rear at the door
STOP = (150, 66)           # past the bay (about the 2/3 mark), back-in stop
REJOIN = (150, 56)         # where the pull-out rejoins the lane
LANE_END = (150, 30)       # south end of the east lane
EXIT = (81, 2)             # just outside the pressure-pad gate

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


# His line, as drawn: in, turn, straight south on the east lane.
entry_preset = (_bezier((75, 150), (150, 147), (150, 110)) +
                [(150, y) for y in range(109, 65, -1)])
# The back-in: reverse from STOP, turning right (west) across the apron into
# the empty bay. Hand-set reverse preset, the Wiser standard (FROBI method).
backup_preset = [(150, 66), (136, 68), (120, 73), (103, 79), (86, 85),
                 (70, 90), (58, 94), (47, 96)]
# The pull-out: forward out of the bay, curving back to the lane.
pullout_preset = _bezier((47, 96), (128, 92), (150, 56))
# Out: south on the lane, foot west around the small building, gate, stop sign.
exit_preset = ([(150, y) for y in range(55, 35, -1)] +
               [(150, 30), (146, 20), (138, 13), (126, 9), (112, 7),
                (98, 6), (88, 4), (81, 2)])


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


def round_corners(waypoints, radius):
    """Replace sharp waypoint corners with sampled arcs (his rule: a turn
    failure is a code issue - replace sharp corners with an ARC)."""
    if len(waypoints) < 3:
        return waypoints
    out = [waypoints[0]]
    for i in range(1, len(waypoints) - 1):
        prev, corner, nxt = waypoints[i - 1], waypoints[i], waypoints[i + 1]
        v1 = (corner[0] - prev[0], corner[1] - prev[1])
        v2 = (nxt[0] - corner[0], nxt[1] - corner[1])
        l1 = math.hypot(*v1) or 1.0
        l2 = math.hypot(*v2) or 1.0
        u1 = (v1[0] / l1, v1[1] / l1)
        u2 = (v2[0] / l2, v2[1] / l2)
        cosang = max(-1.0, min(1.0, u1[0] * u2[0] + u1[1] * u2[1]))
        ang = math.acos(cosang)
        if ang < 0.05:
            out.append(corner)
            continue
        t = radius / math.tan(ang / 2)
        t = min(t, l1 * 0.8, l2 * 0.8)
        r = t * math.tan(ang / 2)
        p1 = (corner[0] - u1[0] * t, corner[1] - u1[1] * t)
        p2 = (corner[0] + u2[0] * t, corner[1] + u2[1] * t)
        # arc centre: from p1, perpendicular to u1, on the turn side
        side = 1 if (u1[0] * u2[1] - u1[1] * u2[0]) < 0 else -1
        cx, cy = p1[0] + (-u1[1]) * r * side, p1[1] + (u1[0]) * r * side
        a1 = math.atan2(p1[1] - cy, p1[0] - cx)
        a2 = math.atan2(p2[1] - cy, p2[0] - cx)
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        steps = max(3, int(abs(da) * r))
        for s in range(steps + 1):
            a = a1 + da * s / steps
            out.append((round(cx + r * math.cos(a)), round(cy + r * math.sin(a))))
    out.append(waypoints[-1])
    # de-duplicate consecutive repeats
    ded = [out[0]]
    for p in out[1:]:
        if p != ded[-1]:
            ded.append(p)
    return ded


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


def preset_cost(path, use_grade=True):
    total = 0
    for a, b in zip(path, path[1:]):
        d = g_cost(a, b)
        assert d in (10, 14), "preset steps must be single cells"
        total += d + step_cost(b, use_grade)
    return total


def heading_changes(path):
    angs = []
    for a, b in zip(path, path[1:]):
        angs.append(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return sum(abs((angs[i + 1] - angs[i] + 180) % 360 - 180)
               for i in range(len(angs) - 1))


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


entry_preset = expand(entry_preset)
backup_preset = expand(backup_preset)
pullout_preset = expand(round_corners(simplify(pullout_preset), 15))
exit_preset = expand(round_corners(simplify(exit_preset), 16))

print("GetDistance check (FROBI house numbers):",
      g_cost((0, 0), (3, 1)), g_cost((0, 0), (2, 2)), "(expect 34 28)")

ec = preset_cost(entry_preset)
print(f"ENTRY preset (his line): {len(entry_preset) - 1} steps, cost {ec}")
ap, ac = astar(GATE_IN, STOP)
print(f"ENTRY A* cheapest: {len(ap) - 1} steps, cost {ac}")
if ap:
    print("ENTRY A* corners:", simplify(ap))
    _apeak, _aclear = trailer_sweep(ap)
    print(f"COMBO SWEEP (entry A*): peak articulation {_apeak:.1f} deg, "
          f"min trailer-corner clearance {_aclear:.2f} m")
    _band = [p for p in ap if 100 <= p[1] <= 115 and 70 <= p[0] <= 119]
    print(f"A* cells inside the trailer-row band: {len(_band)}")

bc = preset_cost(backup_preset)
print(f"BACK-IN preset (reverse, from past the bay): "
      f"{len(backup_preset) - 1} steps, cost {bc} - docked at Bay (empty slot)")

pc = preset_cost(pullout_preset)
print(f"PULL-OUT preset: {len(pullout_preset) - 1} steps, cost {pc}")

xc = preset_cost(exit_preset)
print(f"EXIT preset: {len(exit_preset) - 1} steps, cost {xc} "
      f"(incl. grade steps at +{GRADE_COST})")
xc_flat = preset_cost(exit_preset, use_grade=False)
print(f"CHECKER: exit total with grade omitted = {xc_flat} "
      f"-> {'FAIL as designed' if xc_flat != xc else 'PROBLEM'}")

# Scenario B: pressure-pad gate shut - no way out.
saved = [(x, 6) for x in range(74, 89)]
for x, y in saved:
    blocked[y][x] = True
bp, _bc = astar(LANE_END, EXIT)
print(f"EXIT Scenario B (pad gate shut): "
      f"{'no path - correct' if bp is None else 'PATH FOUND - PROBLEM'}")
for x, y in saved:
    blocked[y][x] = False

peak, clear = trailer_sweep(entry_preset)
print(f"COMBO SWEEP (entry): peak articulation {peak:.1f} deg "
      f"(his line: 50), min trailer-corner clearance {clear:.2f} m")
peak2, clear2 = trailer_sweep(pullout_preset + exit_preset[1:])
print(f"COMBO SWEEP (pull-out + exit): peak articulation {peak2:.1f} deg, "
      f"min trailer-corner clearance {clear2:.2f} m")
rpeak, rclear = trailer_sweep(list(reversed(backup_preset)))
print(f"COMBO SWEEP (back-in, run in travel order): peak articulation "
      f"{rpeak:.1f} deg, min clearance {rclear:.2f} m")

# --- the map picture ---
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

fig, ax = plt.subplots(figsize=(10.3, 7.85))
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.set_aspect("equal")
ax.add_patch(Rectangle((0, 0), W, H, facecolor="#e8e2d0"))
for y in range(H):
    for x in range(W):
        if grade[y][x] and not blocked[y][x]:
            ax.add_patch(Rectangle((x, y), 1, 1, facecolor="#d9c9a8"))
_rects = [(8, 44, 38, 148, "#b9bdc4"), (40, 102, 54, 148, "#8f959d"),
          (40, 56, 54, 90, "#8f959d"), (172, 96, 192, 132, "#8f959d"),
          (172, 58, 192, 88, "#8f959d"), (58, 14, 76, 28, "#b9bdc4")]
_rects += [(s_, 100, s_ + 2, 115, "#5f646b") for s_ in ROW_STARTS]
for (x0, y0, x1, y1, c) in _rects:
    ax.add_patch(Rectangle((x0, y0), x1 - x0 + 1, y1 - y0 + 1, facecolor=c))
ax.add_patch(Rectangle((40, 92), 15, 9, facecolor="#f5f0dc",
                       edgecolor="#c9a227", linewidth=2))
for name, path, col, lw in (("entry (his line)", entry_preset, "#d62728", 2.2),
                            ("back-in (reverse)", backup_preset, "#9467bd", 2.2),
                            ("pull-out", pullout_preset, "#2ca02c", 2.2),
                            ("exit", exit_preset, "#1f77b4", 2.2)):
    xs, ys = zip(*path)
    ax.plot(xs, ys, color=col, linewidth=lw, label=name)
if ap:
    xs, ys = zip(*ap)
    ax.plot(xs, ys, color="#ff7f0e", linewidth=1.8, linestyle="--",
            label="A* cheapest")
for name, p in (("GATE IN", GATE_IN), ("TURN", TURN), ("STOP (2/3)", STOP),
                ("EMPTY BAY", DOCK), ("PAD GATE OUT", EXIT)):
    ax.plot(*p, "ko", markersize=5)
    ax.annotate(name, p, fontsize=8, xytext=(4, 4), textcoords="offset points")
ax.annotate("plant building", (23, 96), fontsize=9, ha="center", rotation=90)
ax.annotate("trees / stored trailers", (182, 140), fontsize=8, ha="center")
ax.annotate("grade up to the pad gate", (112, 8), fontsize=8, ha="center")
ax.annotate("his thirteen trailers (Run 4)", (94, 96), fontsize=8, ha="center")
ax.set_title("Wiser Run 4 - Run 2 line + his thirteen-trailer row")
ax.legend(loc="lower left", fontsize=8)
fig.tight_layout()
fig.savefig("wiser-run4.png", dpi=100)
print("map saved: wiser-run4.png")
