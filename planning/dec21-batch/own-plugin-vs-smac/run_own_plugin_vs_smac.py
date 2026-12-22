#!/usr/bin/env python3
"""Own global-planner plugin vs Smac-like Hybrid A* reference, same costmaps.

Own plugin: Nav2-style GlobalPlanner lifecycle (configure/activate/
create_plan) mocked in pure stdlib -- clearance-weighted grid A* +
line-of-sight shortcut + Chaikin smoothing, footprint clearance checked.
Reference: Hybrid A* reimplementation in the Smac style (motion primitives,
reverse / non-straight / change-direction penalties, heading bins).
Fence: this is NOT the real Smac planner and NOT a ROS/Nav2 plugin binary;
no ROS on this seat. It grades the planning approach head-to-head on
identical synthetic costmaps. Desk-chosen scenarios; seat = reproduction.
"""
import heapq, json, math, time
from collections import deque

W, H, RES = 120, 80, 0.5          # 60 m x 40 m costmap
CLEAR_MIN = 0.75                  # footprint clearance radius, m
WHEELBASE = 3.8

# obstacle rectangles (x0, y0, x1, y1) in metres, start/goal (x, y, theta)
SCENARIOS = {
    "gate": dict(
        rects=[(29.5, 0, 30.5, 16), (29.5, 24, 30.5, 40)],
        start=(5, 20, 0.0), goal=(55, 20)),
    "slalom": dict(
        rects=[(15, 14, 18, 26), (27, 4, 30, 16), (39, 24, 42, 36)],
        start=(5, 20, 0.0), goal=(55, 20)),
    "parked_row": dict(
        rects=[(18, 17, 23, 20), (28, 17, 33, 20), (38, 17, 43, 20),
               (23, 26, 33, 28.5)],
        start=(5, 18.5, 0.0), goal=(55, 18.5)),
    "offset_walls": dict(
        rects=[(20, 12, 21, 40), (40, 0, 41, 28)],
        start=(5, 8, 0.0), goal=(55, 32)),
}

def rect_dist(x, y, r):
    dx = max(r[0] - x, 0.0, x - r[2]); dy = max(r[1] - y, 0.0, y - r[3])
    return math.hypot(dx, dy)

def clearance(x, y, rects):
    if x < 0 or y < 0 or x > W * RES or y > H * RES:
        return 0.0
    return min(rect_dist(x, y, r) for r in rects)

def build_costmap(rects):
    """Clearance (m) per cell centre, BFS-free: analytic rect distance."""
    return [[clearance((i + .5) * RES, (j + .5) * RES, rects)
             for i in range(W)] for j in range(H)]

# ---------------------------------------------------------------- own plugin
class OwnPlannerPlugin:
    """Mock of the Nav2 GlobalPlanner plugin lifecycle + own algorithm."""
    def __init__(self):
        self.state = "unconfigured"; self.costmap = None; self.rects = None
    def configure(self, costmap, rects):
        self.costmap, self.rects = costmap, rects; self.state = "inactive"
    def activate(self):
        assert self.state == "inactive"; self.state = "active"
    def deactivate(self):
        self.state = "inactive"
    def create_plan(self, start, goal):
        assert self.state == "active", "create_plan before activate"
        cm = self.costmap
        si, sj = int(start[0] / RES), int(start[1] / RES)
        gi, gj = int(goal[0] / RES), int(goal[1] / RES)
        open_h = [(0.0, si, sj)]; g = {(si, sj): 0.0}; came = {}
        expansions = 0; found = None
        while open_h:
            _, i, j = heapq.heappop(open_h); expansions += 1
            if (i, j) == (gi, gj):
                found = (i, j); break
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di == dj == 0:
                        continue
                    ni, nj = i + di, j + dj
                    if not (0 <= ni < W and 0 <= nj < H):
                        continue
                    c = cm[nj][ni]
                    if c < CLEAR_MIN:
                        continue
                    step = RES * math.hypot(di, dj)
                    # clearance-weighted cost: hug nothing, prefer open water
                    w = step * (1.0 + 2.0 * math.exp(-(c - CLEAR_MIN) / 1.0))
                    ng = g[(i, j)] + w
                    if ng < g.get((ni, nj), 1e18):
                        g[(ni, nj)] = ng; came[(ni, nj)] = (i, j)
                        h = RES * math.hypot(gi - ni, gj - nj)
                        heapq.heappush(open_h, (ng + h, ni, nj))
        if found is None:
            return None, expansions
        cells = [found]
        while cells[-1] in came:
            cells.append(came[cells[-1]])
        cells.reverse()
        pts = [(start[0], start[1])] + \
              [((i + .5) * RES, (j + .5) * RES) for i, j in cells[1:-1]] + \
              [(goal[0], goal[1])]
        pts = self._shortcut(pts)
        pts = self._smooth(pts)
        return pts, expansions
    def _los(self, a, b):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.1))
        return all(clearance(a[0] + (b[0] - a[0]) * k / n,
                             a[1] + (b[1] - a[1]) * k / n,
                             self.rects) >= CLEAR_MIN for k in range(n + 1))
    def _shortcut(self, pts):
        out = [pts[0]]; i = 0
        while i < len(pts) - 1:
            j = len(pts) - 1
            while j > i + 1 and not self._los(pts[i], pts[j]):
                j -= 1
            out.append(pts[j]); i = j
        return out
    def _smooth(self, pts):
        for _ in range(2):
            if len(pts) < 3:
                break
            new = [pts[0]]
            for a, b in zip(pts, pts[1:]):
                new.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
                new.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
            new.append(pts[-1])
            if all(self._los(a, b) for a, b in zip(new, new[1:])):
                pts = new
            else:
                break
        return pts

# ------------------------------------------------------- Smac-like reference
def smac_like_plan(rects, start, goal):
    """Hybrid A*: primitives + reverse/non-straight/change-dir penalties."""
    steers = (-0.45, -0.225, 0.0, 0.225, 0.45)
    step = 1.2
    def key(x, y, th):
        # 5-deg heading bins: coarser bins prune turning primitives away
        return (int(x / RES), int(y / RES), int((th % (2 * math.pi)) /
                                                 (2 * math.pi) * 72) % 72)
    sx, sy, sth = start
    open_h = [(math.hypot(goal[0] - sx, goal[1] - sy), 0.0, sx, sy, sth, 1, None)]
    best = {key(sx, sy, sth): 0.0}; nodes = []; expansions = 0
    goal_node = None
    while open_h and expansions < 80000:
        _, gc, x, y, th, direction, parent = heapq.heappop(open_h)
        expansions += 1
        node = (x, y, th, parent); nodes.append(node); nid = len(nodes) - 1
        if math.hypot(goal[0] - x, goal[1] - y) < 1.0:
            goal_node = nid; break
        for rev, steer_set in ((1, steers), (-1, (-0.3, 0.0, 0.3))):
            for steer in steer_set:
                nx, ny, nth, ok = x, y, th, True
                for s in range(4):                      # arc substeps
                    d = rev * step / 4
                    nth += d / WHEELBASE * math.tan(steer)
                    nx += d * math.cos(nth); ny += d * math.sin(nth)
                    if clearance(nx, ny, rects) < CLEAR_MIN:
                        ok = False; break
                if not ok:
                    continue
                cost = step
                if rev < 0:
                    cost *= 2.5                          # reverse penalty
                if steer != 0.0:
                    cost *= 1.15                         # non-straight penalty
                if rev != direction:
                    cost += 1.0                          # change-direction
                ng = gc + cost; k = key(nx, ny, nth)
                if ng < best.get(k, 1e18) - 1e-9:
                    best[k] = ng
                    h = math.hypot(goal[0] - nx, goal[1] - ny)
                    heapq.heappush(open_h, (ng + h, ng, nx, ny, nth, rev, nid))
    if goal_node is None:
        return None, expansions
    pts = []; nid = goal_node
    while nid is not None:
        x, y, th, parent = nodes[nid]; pts.append((x, y)); nid = parent
    pts.reverse(); pts.append((goal[0], goal[1]))
    return pts, expansions

# ------------------------------------------------------------------- metrics
def metrics(pts, rects):
    length = sum(math.hypot(b[0] - a[0], b[1] - a[1])
                 for a, b in zip(pts, pts[1:]))
    min_clear = 1e9; headings = []
    for a, b in zip(pts, pts[1:]):
        n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.1))
        for k in range(n + 1):
            min_clear = min(min_clear, clearance(
                a[0] + (b[0] - a[0]) * k / n,
                a[1] + (b[1] - a[1]) * k / n, rects))
        if math.hypot(b[0] - a[0], b[1] - a[1]) > 0.05:
            headings.append(math.atan2(b[1] - a[1], b[0] - a[0]))
    turn = 0.0
    for a, b in zip(headings, headings[1:]):
        d = abs((b - a + math.pi) % (2 * math.pi) - math.pi); turn += d
    return dict(length_m=round(length, 3),
                min_clearance_m=round(min_clear, 3),
                total_turn_rad=round(turn, 3), points=len(pts))

def checker_recount(pts, rects, claimed):
    """Independent recount: analytic rect distance, fresh sampling."""
    length = 0.0; min_clear = 1e9
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1]); length += seg
        for k in range(41):
            x = a[0] + (b[0] - a[0]) * k / 40
            y = a[1] + (b[1] - a[1]) * k / 40
            for r in rects:
                min_clear = min(min_clear, rect_dist(x, y, r))
    return (abs(length - claimed["length_m"]) < 0.02 * max(1.0, length)
            and min_clear > 0.0
            and abs(min_clear - claimed["min_clearance_m"]) < 0.15)

def main():
    results = {}; chk_ok = True; lifecycle_ok = True
    for name, sc in SCENARIOS.items():
        rects, start, goal = sc["rects"], sc["start"], sc["goal"]
        cm = build_costmap(rects)
        plugin = OwnPlannerPlugin()
        try:
            plugin.create_plan(start, goal); lifecycle_ok = False
        except AssertionError:
            pass                                        # gate fires pre-activate
        plugin.configure(cm, rects); plugin.activate()
        t0 = time.perf_counter()
        own_pts, own_exp = plugin.create_plan(start, goal)
        own_ms = (time.perf_counter() - t0) * 1000
        plugin.deactivate()
        t0 = time.perf_counter()
        smac_pts, smac_exp = smac_like_plan(rects, start, goal)
        smac_ms = (time.perf_counter() - t0) * 1000
        entry = {}
        for label, pts, exp, ms in (("own_plugin", own_pts, own_exp, own_ms),
                                    ("smac_like", smac_pts, smac_exp, smac_ms)):
            if pts is None:
                entry[label] = dict(success=False, expansions=exp)
                chk_ok = False
            else:
                m = metrics(pts, rects)
                ok = checker_recount(pts, rects, m); chk_ok = chk_ok and ok
                entry[label] = dict(success=True, expansions=exp,
                                    runtime_ms=round(ms, 1), **m)
        results[name] = entry
        print(name, entry)
    own = [r["own_plugin"] for r in results.values()]
    smac = [r["smac_like"] for r in results.values()]
    bars = {
        "both_succeed_all_scenarios":
            all(r["success"] for r in own + smac),
        "plugin_lifecycle_gate_fires": lifecycle_ok,
        "own_length_within_10pct_of_smac_like":
            all(o.get("length_m", 1e18) <= 1.10 * s.get("length_m", 0)
                for o, s in zip(own, smac)),
        "own_min_clearance_ge_0p6m":
            all(o.get("min_clearance_m", 0) >= 0.6 for o in own),
        "smac_like_min_clearance_ge_0p6m":
            all(s.get("min_clearance_m", 0) >= 0.6 for s in smac),
        "own_total_turn_le_1p5x_smac_like":
            all(o.get("total_turn_rad", 1e18) <= 1.5 * max(s.get("total_turn_rad", 0), 0.1)
                for o, s in zip(own, smac)),
        "own_expansions_lt_smac_like_total":
            sum(o["expansions"] for o in own)
            < sum(s["expansions"] for s in smac),
        "checker_recount_ok": chk_ok,
    }
    out = dict(status="OK" if all(bars.values()) else "BAR_MISS",
               scenarios=results, bars=bars, checker_pass=chk_ok,
               prediction_pass=all(bars.values()),
               fence="own plugin lifecycle mocked in stdlib, Smac-like "
                     "Hybrid A* reimplementation, not real Smac/ROS; "
                     "synthetic costmaps, desk-chosen scenarios")
    print("bars:", bars)
    print("prediction_pass:", out["prediction_pass"], "checker_pass:", chk_ok)
    with open("own-plugin-vs-smac-results-dec21.json", "w") as f:
        json.dump(out, f, indent=2)
    print("Wrote own-plugin-vs-smac-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
