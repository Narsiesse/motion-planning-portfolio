import heapq, json, math, time

T0 = time.time()
W, H = 70, 44
START, GOAL = (3, 22), (66, 22)
SCENARIOS = {
    "clutter": [(20, 8, 24, 30), (40, 14, 45, 36), (55, 5, 58, 22)],
    "narrow_gap": [(34, 0, 36, 29), (34, 38, 36, 43)],
}
RADII = [0, 1, 2, 3, 4]

def obstacle_cells(rects):
    cells = set()
    for x0, y0, x1, y1 in rects:
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                cells.add((x, y))
    return cells

def inflate(cells, r):
    if r == 0:
        return set(cells)
    out = set()
    for x, y in cells:
        for dx in range(-r, r + 1):
            for dy in range(-r, r + 1):
                out.add((x + dx, y + dy))
    return out

def astar(blocked):
    if START in blocked or GOAL in blocked:
        return None
    def h(p):
        return math.hypot(p[0] - GOAL[0], p[1] - GOAL[1])
    open_heap = [(h(START), 0.0, START)]
    came, gscore = {START: None}, {START: 0.0}
    while open_heap:
        _, g, p = heapq.heappop(open_heap)
        if g > gscore.get(p, 1e18):
            continue
        if p == GOAL:
            path = []
            while p is not None:
                path.append(p)
                p = came[p]
            return path[::-1]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                q = (p[0] + dx, p[1] + dy)
                if not (0 <= q[0] < W and 0 <= q[1] < H) or q in blocked:
                    continue
                if dx and dy and ((p[0] + dx, p[1]) in blocked or (p[0], p[1] + dy) in blocked):
                    continue
                ng = g + math.hypot(dx, dy)
                if ng < gscore.get(q, 1e18):
                    gscore[q] = ng
                    came[q] = p
                    heapq.heappush(open_heap, (ng + h(q), ng, q))
    return None

def path_length(path):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))

def min_clearance(path, cells):
    return min(math.hypot(p[0] - c[0], p[1] - c[1]) for p in path for c in cells)

results = {}
for name, rects in SCENARIOS.items():
    cells = obstacle_cells(rects)
    results[name] = {"rects": rects, "radii": {}}
    for r in RADII:
        path = astar(inflate(cells, r))
        if path is None:
            entry = {"reached": False, "length_m": None, "min_clearance_m": None, "path": []}
        else:
            entry = {
                "reached": True,
                "length_m": round(path_length(path), 3),
                "min_clearance_m": round(min_clearance(path, cells), 3),
                "path": [list(p) for p in path],
            }
        results[name]["radii"][str(r)] = entry
        print("[LAP %5.1fs] %s r=%d reached=%s length=%s clearance=%s" % (
            time.time() - T0, name, r, entry["reached"], entry["length_m"], entry["min_clearance_m"]), flush=True)

# Independent checker: recount length/clearance/collision from exported paths only.
checker_ok = True
for name, data in results.items():
    cells = obstacle_cells([tuple(x) for x in data["rects"]])
    for r, e in data["radii"].items():
        if not e["reached"]:
            if e["path"]:
                checker_ok = False
            continue
        path = [tuple(p) for p in e["path"]]
        if path[0] != START or path[-1] != GOAL:
            checker_ok = False
        if any(p in cells for p in path):
            checker_ok = False
        if abs(round(path_length(path), 3) - e["length_m"]) > 0.001:
            checker_ok = False
        if abs(round(min_clearance(path, cells), 3) - e["min_clearance_m"]) > 0.001:
            checker_ok = False
        for a, b in zip(path, path[1:]):
            if max(abs(b[0] - a[0]), abs(b[1] - a[1])) != 1:
                checker_ok = False

def get(scen, r, key):
    return results[scen]["radii"][str(r)][key]

bars = {
    "r0_to_r3_reach_both": all(get(s, r, "reached") for s in SCENARIOS for r in (0, 1, 2, 3)),
    "r4_blocks_narrow_gap": not get("narrow_gap", 4, "reached"),
    "clearance_r3_gt_r0_both": all(get(s, 3, "min_clearance_m") > get(s, 0, "min_clearance_m") for s in SCENARIOS),
    "clearance_monotonic_r0_r3_both": all(
        get(s, r + 1, "min_clearance_m") >= get(s, r, "min_clearance_m")
        for s in SCENARIOS for r in (0, 1, 2)),
    "length_r3_ge_r0_both": all(get(s, 3, "length_m") >= get(s, 0, "length_m") for s in SCENARIOS),
    "checker_recount_ok": checker_ok,
}
prediction_pass = all(bars.values())
print("bars:", bars)
print("prediction_pass:", prediction_pass, "checker_pass:", checker_ok)
out = {
    "build": "costmap-inflation dec21",
    "grid": [W, H], "start": list(START), "goal": list(GOAL),
    "results": results, "bars": bars,
    "prediction_pass": prediction_pass, "checker_pass": checker_ok,
    "fence": "Synthetic 2D grid, 1 m cells, chosen rectangles, Chebyshev inflation, homemade A*; "
             "no sensor/hardware/standards claim; adds no study, 36/50 unchanged.",
}
with open("costmap-inflation-results-dec21.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("Wrote costmap-inflation-results-dec21.json - send this file back.")
