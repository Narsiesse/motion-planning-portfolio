# Wiser Run 1 — first real-scale build
# Site: known site to the driver (Yard B, in the
# private record). Portfolio name: Yard B.
# Frame: 206 x 157 m, 1 m grid, x east, y north. Survey dimensions are
# his (206.15 x 156.79 m; plant building 116.40 m long).
# Positions of gates, bays and lanes are v1 PLACEMENTS from his photos
# and story (Nov 11) — APPROXIMATE, to be fine-tuned with him.
# Bays 23, 24, 25, 26 at the back; 24 is the usual available bay.
# Both gates modelled: entrance (the avenue, FOB) and exit
# (up the grade, FOB + pressure pad).
# House pattern: A* planner + his preset route, checker re-adds
# everything, footprint + articulation sweep on the combo.

import heapq
import math

W, H = 206, 157  # metres, x east, y north

# ---------- obstacles (v1 placements, approximate) ----------
blocked = set()

def block_rect(x0, x1, y0, y1):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            blocked.add((x, y))

# boundary fence, with two gate gaps on the north edge
for x in range(W):
    blocked.add((x, 0))
    blocked.add((x, H - 1))
for y in range(H):
    blocked.add((0, y))
    blocked.add((W - 1, y))

ENTRANCE_GATE = (160, H - 1)   # north edge, off the avenue, FOB
EXIT_GATE = (10, H - 1)        # north edge west end, up the grade, FOB + pad
# gate gaps 10 m wide (assumed from the FROBI gate tape, 10.22 m —
# Wiser's own gate widths are a measurement still to take)
for gx in range(155, 166):
    blocked.discard((gx, H - 1))
for gx in range(5, 16):
    blocked.discard((gx, H - 1))

# plant building, NW block, 116 m long (his survey figure)
block_rect(24, 139, 118, 150)
# dock building strip along the south edge
block_rect(104, 200, 1, 6)
# north trailer rows, NE (parked trailers)
for (tx0, ty0) in [(176, 128), (176, 140), (188, 128), (188, 140)]:
    block_rect(tx0, tx0 + 10, ty0, ty0 + 2)
# trailers docked in bays 23, 25, 26 (recesses north of the dock strip)
BAYS = {23: 114, 24: 128, 25: 142, 26: 156}  # door centre x per bay
for bay, cx in BAYS.items():
    if bay == 24:
        continue  # target bay, empty
    block_rect(cx - 1, cx + 1, 7, 18)  # docked trailer, 3 wide, 12 long

DOCK_FACE_Y = 19          # front face of a docked trailer / dock line
TARGET_BAY = 24
STOP = (BAYS[TARGET_BAY], 40)          # in front of Bay 24, heading west
DOCKED = (BAYS[TARGET_BAY], DOCK_FACE_Y)  # tractor ref when backed in
GRADE_X = 10                            # west road, exit leg
GRADE_Y0, GRADE_Y1 = 90, 150            # the uphill stretch (simulation)
GRADE_EXTRA = 50                        # +5.0 cost units per step (x10 scale)

# ---------- planner (Lague-style A*, octile) ----------
def get_distance(a, b):
    dx = abs(a[0] - b[0])
    dy = abs(a[1] - b[1])
    if dx > dy:
        return 14 * dy + 10 * (dx - dy)
    return 14 * dx + 10 * (dy - dx)

def neighbours(node):
    x, y = node
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            n = (x + dx, y + dy)
            if 0 <= n[0] < W and 0 <= n[1] < H and n not in blocked:
                yield n

def step_cost(a, b, prev_dir, grade_on):
    base = 14 if (a[0] != b[0] and a[1] != b[1]) else 10
    bend = 0
    d = (b[0] - a[0], b[1] - a[1])
    if prev_dir is not None and d != prev_dir:
        bend = 6
    grade = GRADE_EXTRA if (grade_on and b[0] == GRADE_X
                            and GRADE_Y0 <= b[1] <= GRADE_Y1) else 0
    return base + bend + grade

def astar(start, goal, grade_on=False, extra_blocked=frozenset()):
    open_heap = []
    heapq.heappush(open_heap, (get_distance(start, goal), 0, start, None))
    came = {start: None}
    g = {start: 0}
    dirs = {start: None}
    while open_heap:
        f, gc, node, _ = heapq.heappop(open_heap)
        if gc > g.get(node, math.inf):
            continue
        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = came[node]
            return list(reversed(path)), g[goal]
        for n in neighbours(node):
            if n in extra_blocked:
                continue
            c = step_cost(node, n, dirs[node], grade_on)
            ng = gc + c
            if ng < g.get(n, math.inf):
                g[n] = ng
                came[n] = node
                dirs[n] = (n[0] - node[0], n[1] - node[1])
                heapq.heappush(open_heap,
                               (ng + get_distance(n, goal), ng, n, None))
    return None, None

def path_cost(path, grade_on=False):
    total = 0
    prev = None
    for a, b in zip(path, path[1:]):
        total += step_cost(a, b, prev, grade_on)
        prev = (b[0] - a[0], b[1] - a[1])
    return total

def straight_line(p, q):
    # waypoint straight line, 8-connected steps
    pts = [p]
    x, y = p
    while (x, y) != q:
        x += (q[0] > x) - (q[0] < x)
        y += (q[1] > y) - (q[1] < y)
        pts.append((x, y))
    return pts

def join(*legs):
    out = []
    for leg in legs:
        out.extend(leg[1:] if out else leg)
    return out

def arc_leg(cx, cy, r, a0_deg, a1_deg):
    # quarter-turn sampled every 3 deg, rounded to grid cells, deduped —
    # a real swing, not a knife-edge corner
    pts = []
    steps = int(abs(a1_deg - a0_deg) / 3)
    for i in range(steps + 1):
        a = math.radians(a0_deg + (a1_deg - a0_deg) * i / steps)
        p = (round(cx + r * math.cos(a)), round(cy + r * math.sin(a)))
        if not pts or pts[-1] != p:
            pts.append(p)
    return pts

# ---------- his preset routes ----------
# entry: south on the gate lane, wide right swing (R18 arc) onto the
# dock lane, west to STOP in front of Bay 24
entry_preset = join(
    straight_line(ENTRANCE_GATE, (160, 58)),
    arc_leg(142, 58, 18, 0, -90),
    straight_line((142, 40), STOP),
)
backup_path = straight_line(STOP, DOCKED)
# exit: pull out north, left swing onto the dock lane west, right swing
# onto the west road, north up the grade to the exit gate
exit_preset = join(
    straight_line(DOCKED, (128, 58)),
    arc_leg(110, 58, 18, 0, -90),
    straight_line((110, 40), (28, 40)),
    arc_leg(28, 58, 18, -90, -180),
    straight_line((10, 58), EXIT_GATE),
)

# ---------- checker ----------
def check(path, reported, grade_on=False):
    if path is None:
        return "NO PATH"
    for a, b in zip(path, path[1:]):
        if max(abs(a[0] - b[0]), abs(a[1] - b[1])) > 1:
            return "FAIL (jump)"
        if b in blocked:
            return "FAIL (through obstacle)"
    return "PASS" if path_cost(path, grade_on) == reported else "FAIL (cost)"

# ---------- combo footprint + articulation sweep ----------
HITCH_L = 12.0  # hitch to trailer axle, m

def sweep(path):
    """Trailer follows the tractor reference point. Tractor heading is
    the path tangent over a +-3 step window (a real tractor cannot
    flicker heading step to step on a grid staircase). Returns peak
    articulation (deg), min corner clearance (m), and where the
    minimum clearance occurred."""
    theta_t = None
    axle = None
    peak = 0.0
    min_clear = math.inf
    min_at = None
    obs = list(blocked)
    for i, p in enumerate(path):
        if i == 0:
            continue
        a = path[max(0, i - 3)]
        b = path[min(len(path) - 1, i + 3)]
        heading = math.atan2(b[1] - a[1], b[0] - a[0])
        if theta_t is None:
            theta_t = heading
            axle = (p[0] - HITCH_L * math.cos(theta_t),
                    p[1] - HITCH_L * math.sin(theta_t))
        else:
            # trailer axle chases the hitch: direction from the OLD axle
            # to the new hitch sets the trailer heading, then the axle
            # is re-placed HITCH_L behind the hitch along that heading
            theta_t = math.atan2(p[1] - axle[1], p[0] - axle[0])
            axle = (p[0] - HITCH_L * math.cos(theta_t),
                    p[1] - HITCH_L * math.sin(theta_t))
        art = abs(math.degrees(heading - theta_t))
        art = min(art, 360.0 - art)
        peak = max(peak, art)
        # trailer corners (13 long x 3 wide, centred on axle, theta_t)
        cx, cy = axle
        for lx, ly in [(5.0, 1.5), (5.0, -1.5), (-8.0, 1.5), (-8.0, -1.5)]:
            wx = cx + lx * math.cos(theta_t) - ly * math.sin(theta_t)
            wy = cy + lx * math.sin(theta_t) + ly * math.cos(theta_t)
            for (ox, oy) in obs:
                d = math.hypot(wx - ox, wy - oy)
                if d < min_clear:
                    min_clear = d
                    min_at = (p, (ox, oy))
    return peak, min_clear, min_at

# ---------- run ----------
print("GetDistance checks: 3 across 1 up =", get_distance((0, 0), (3, 1)),
      "| 2 across 2 up =", get_distance((0, 0), (2, 2)), "(expect 34 / 28)")

entry_astar, entry_astar_cost = astar(ENTRANCE_GATE, STOP)
entry_preset_cost = path_cost(entry_preset)
print("\nENTRY (gate -> STOP in front of Bay 24)")
print("  preset:", len(entry_preset) - 1, "steps, cost", entry_preset_cost,
      "| checker:", check(entry_preset, entry_preset_cost))
print("  A*    :", len(entry_astar) - 1, "steps, cost", entry_astar_cost,
      "| checker:", check(entry_astar, entry_astar_cost))

backup_cost = path_cost(backup_path)
straight = all(p[0] == STOP[0] for p in backup_path)
print("\nBACK-UP (STOP -> Bay 24, straight south)")
print("  steps:", len(backup_path) - 1, "cost", backup_cost,
      "| straight:", straight, "| checker:", check(backup_path, backup_cost))

exit_a_cost = path_cost(exit_preset, grade_on=True)
grade_steps = sum(1 for p in exit_preset[1:]
                  if p[0] == GRADE_X and GRADE_Y0 <= p[1] <= GRADE_Y1)
print("\nEXIT Scenario A (gate open, pull out -> west road -> up the grade)")
print("  preset:", len(exit_preset) - 1, "steps, cost", exit_a_cost,
      "| grade steps:", grade_steps,
      "| checker:", check(exit_preset, exit_a_cost, grade_on=True))
print("  doctored total (grade left out):",
      check(exit_preset, path_cost(exit_preset, grade_on=False),
            grade_on=True), "(expect FAIL)")

exit_b, _ = astar(DOCKED, EXIT_GATE, grade_on=True,
                  extra_blocked=frozenset({EXIT_GATE}))
print("\nEXIT Scenario B (exit gate shut, no FOB / no pad):",
      "no path" if exit_b is None else "PATH FOUND (unexpected)")

peak, clear, min_at = sweep(entry_preset)
print("\nCOMBO SWEEP on the entry preset (trailer follow, hitch 12 m)")
print("  peak articulation: %.1f deg (line to judge: 50)" % peak)
print("  min trailer-corner clearance: %.2f m at truck %s, obstacle %s"
      % (clear, min_at[0], min_at[1]))
print("\nPositions approximate, fine-tune with the driver.")

# ---------- picture ----------
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    fig, ax = plt.subplots(figsize=(10.3, 7.85))
    ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=2))
    ax.add_patch(Rectangle((24, 118), 116, 33, color="0.6"))
    ax.text(82, 134, "PLANT BUILDING", ha="center", fontsize=9)
    ax.add_patch(Rectangle((104, 1), 97, 6, color="0.6"))
    for bay, cx in BAYS.items():
        if bay != 24:
            ax.add_patch(Rectangle((cx - 1.5, 7), 3, 12, color="0.45"))
        else:
            ax.add_patch(Rectangle((cx - 3, 7), 6, 12, fill=False, lw=1.5))
        ax.text(cx, 22, str(bay), ha="center", fontsize=9)
    ax.text(BAYS[24], 12, "BAY 24", ha="center", fontsize=8, color="white",
            bbox=dict(facecolor="black", pad=1))
    for (tx0, ty0) in [(176, 128), (176, 140), (188, 128), (188, 140)]:
        ax.add_patch(Rectangle((tx0, ty0), 11, 3, color="0.45"))
    ex = [p[0] for p in entry_preset]
    ey = [p[1] for p in entry_preset]
    ax.plot(ex, ey, color="tab:blue", lw=1.6, label="Entry preset")
    arc = arc_leg(142, 58, 18, 0, -90)
    ax.plot([p[0] for p in arc], [p[1] for p in arc], color="magenta",
            lw=3, label="The swing (arc)")
    ax.plot([p[0] for p in backup_path], [p[1] for p in backup_path],
            color="tab:orange", lw=2, label="Back-up into Bay 24")
    ax.plot([p[0] for p in exit_preset], [p[1] for p in exit_preset],
            color="tab:green", lw=1.2, ls="--", label="Exit preset")
    # truck at the start: rectangle just inside the entrance gate,
    # arrow showing the direction of travel (south, into the yard)
    ax.add_patch(Rectangle((158.75, 145), 2.5, 7, fill=False, lw=2))
    ax.annotate("", xy=(160, 141), xytext=(160, 153),
                arrowprops=dict(arrowstyle="->", lw=2))
    ax.plot(*STOP, marker="s", color="red", ms=7)
    ax.text(STOP[0] + 3, STOP[1], "STOP", fontsize=9)
    ax.text(160, 152, "ENTRANCE GATE (FOB)", ha="center", fontsize=9)
    ax.text(26, 152, "EXIT GATE (FOB + PAD)", ha="center", fontsize=9)
    ax.text(14, 105, "WEST ROAD\n(grade)", fontsize=8)
    ax.set_xlim(-4, 210)
    ax.set_ylim(-4, 164)
    ax.set_aspect("equal")
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title("Wiser Run 1 (positions approximate)")
    fig.savefig("wiser-run1.png", dpi=110)
    print("picture saved: wiser-run1.png")
except ImportError:
    print("matplotlib not available — picture skipped")
