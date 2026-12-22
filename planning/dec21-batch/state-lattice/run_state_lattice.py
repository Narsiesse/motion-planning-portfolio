"""State-lattice planner vs 8-connected grid A* (synthetic, stdlib only).

Reference kind: Nav2 Smac State Lattice planner (motion primitives over a
discretized (x, y, heading) state space). This is a reimplementation of the
method kind, NOT the Nav2 plugin: no ROS, costmap, vehicle, or hardware
claim. Forward-only primitives, desk-chosen yard/obstacles/parameters;
the 3050 seat run is a reproduction, not an independent sample.

One variable: planner kind. Same yard, obstacles, start/goal, vehicle
radius, collision check, and Euclidean heuristic in both arms.
  grid arm    = A* on 1 m cells, 8-connected, cost = step length.
                Heading is not in the state, so turns are free and sharp.
  lattice arm = A* on (1 m cell, 16 headings = 22.5 deg steps). Edges are
                motion primitives: straights (2 m, 4 m) and constant-
                curvature arcs (4 m, heading change +-22.5 / +-45 deg,
                i.e. radius 10.2 m / 5.1 m). Cost = length + 0.3*|dtheta|.
                Goal also requires the exact goal heading step. End poses stay
                continuous; only the visited key snaps to (cell, heading),
                which is why lattice length can beat the 1 m grid here.
An independent checker resamples both returned traces and recounts length,
min clearance, max curvature, and final heading error from scratch.
"""
import heapq, json, math, time

W, H, RADIUS = 64.0, 40.0, 0.9          # yard metres, vehicle disc radius
NHEAD = 16
DTH = 2 * math.pi / NHEAD               # 22.5 deg
PRIMS = [(2.0, 0), (4.0, 0), (4.0, 1), (4.0, -1), (4.0, 2), (4.0, -2)]
# (arc length m, heading steps); curvature = steps*DTH/length <= 0.196 /m

SCENARIOS = {
    "open_yard": dict(start=(4.0, 8.0, 0.0), goal=(58.0, 32.0, 0.0),
                      rects=[(18, 14, 26, 22), (36, 6, 44, 16), (38, 26, 48, 34)]),
    "narrow_gate": dict(start=(4.0, 8.0, 0.0), goal=(58.0, 32.0, 0.0),
                        rects=[(30, 0, 32, 16), (30, 24, 32, 40),
                               (14, 24, 22, 32), (44, 10, 52, 18)]),
    "dock_turn": dict(start=(6.0, 6.0, 0.0), goal=(50.0, 32.0, math.pi / 2),
                      rects=[(20, 16, 34, 24), (42, 8, 54, 18), (12, 28, 24, 36)]),
}

def clearance(x, y, rects):
    """Distance from point to nearest rect (0 inside), minus vehicle radius."""
    best = 1e9
    for x1, y1, x2, y2 in rects:
        dx = max(x1 - x, 0.0, x - x2)
        dy = max(y1 - y, 0.0, y - y2)
        best = min(best, math.hypot(dx, dy))
    return best - RADIUS

def free(x, y, rects):
    return RADIUS <= x <= W - RADIUS and RADIUS <= y <= H - RADIUS \
        and clearance(x, y, rects) > 0.0

def ang_err(a, b):
    return abs((a - b + math.pi) % (2 * math.pi) - math.pi)

# ---------------- grid A* arm ----------------
def plan_grid(sc):
    sx, sy, _ = sc["start"]; gx, gy, _ = sc["goal"]; rects = sc["rects"]
    start = (round(sx), round(sy)); goal = (round(gx), round(gy))
    dirs = [(dx, dy, math.hypot(dx, dy)) for dx in (-1, 0, 1) for dy in (-1, 0, 1)
            if dx or dy]
    openh = [(math.hypot(gx - sx, gy - sy), 0.0, start)]
    came, gbest, expansions = {start: None}, {start: 0.0}, 0
    while openh:
        _, g, cell = heapq.heappop(openh)
        if g > gbest.get(cell, 1e18) + 1e-9:
            continue
        expansions += 1
        if math.hypot(cell[0]-gx, cell[1]-gy) < 2.5:  # same goal tolerance as lattice
            path, c = [], cell
            while c is not None:
                path.append((float(c[0]), float(c[1]))); c = came[c]
            return list(reversed(path)), expansions
        for dx, dy, step in dirs:
            nb = (cell[0] + dx, cell[1] + dy)
            if not free(nb[0], nb[1], rects):
                continue
            if dx and dy and not (free(cell[0] + dx, cell[1], rects)
                                  and free(cell[0], cell[1] + dy, rects)):
                continue  # no corner cutting
            ng = g + step
            if ng < gbest.get(nb, 1e18) - 1e-9:
                gbest[nb] = ng; came[nb] = cell
                heapq.heappush(openh, (ng + math.hypot(gx - nb[0], gy - nb[1]), ng, nb))
    return None, expansions

# ---------------- state-lattice arm ----------------
def primitive(x, y, th, length, steps):
    """Exact constant-curvature arc; returns (end pose, sampled trace)."""
    dth = steps * DTH
    trace, n = [], max(2, int(length / 0.5))
    for i in range(1, n + 1):
        s = length * i / n
        if steps == 0:
            px, py = x + s * math.cos(th), y + s * math.sin(th)
        else:
            k = dth / length
            px = x + (math.sin(th + k * s) - math.sin(th)) / k
            py = y - (math.cos(th + k * s) - math.cos(th)) / k
        trace.append((px, py))
    return (trace[-1][0], trace[-1][1], th + dth), trace

def plan_lattice(sc):
    sx, sy, sth = sc["start"]; gx, gy, gth = sc["goal"]; rects = sc["rects"]
    h0 = round(sth / DTH) % NHEAD
    start = (sx, sy, h0 * DTH)
    def key(p): return (round(p[0]), round(p[1]), round(p[2] / DTH) % NHEAD)
    openh = [(math.hypot(gx - sx, gy - sy), 0.0, 0, start)]
    came, gbest, expansions, counter = {key(start): None}, {key(start): 0.0}, 0, 0
    poses = {key(start): start}
    while openh and expansions < 200000:
        _, g, _, pose = heapq.heappop(openh)
        if g > gbest.get(key(pose), 1e18) + 1e-9:
            continue
        expansions += 1
        if math.hypot(pose[0] - gx, pose[1] - gy) < 2.5 \
                and ang_err(pose[2], gth) <= 1e-9:  # exact goal heading step
            # rebuild trace by walking parents, re-rolling each primitive
            chain, k = [], key(pose)
            while came[k] is not None:
                prev_k, prim = came[k]
                chain.append((poses[prev_k], prim)); k = prev_k
            trace = [(sx, sy)]
            for prev, (length, steps) in reversed(chain):
                _, seg = primitive(prev[0], prev[1], prev[2], length, steps)
                trace.extend(seg)
            return trace, expansions
        for length, steps in PRIMS:
            end, seg = primitive(pose[0], pose[1], pose[2], length, steps)
            if not all(free(px, py, rects) for px, py in seg):
                continue
            ng = g + length + 0.3 * abs(steps * DTH)
            k = key(end)
            if ng < gbest.get(k, 1e18) - 1e-9:
                gbest[k] = ng; came[k] = (key(pose), (length, steps)); poses[k] = end
                counter += 1
                heapq.heappush(openh, (ng + math.hypot(gx - end[0], gy - end[1]),
                                       ng, counter, end))
    return None, expansions

# ---------------- independent checker ----------------
def check(trace, sc):
    """Recount from the trace alone: dense resample, clearance, curvature."""
    if not trace:
        return dict(reached=False, length_m=None, min_clearance_m=None,
                    max_curvature_per_m=None, final_heading_err_deg=None)
    pts = [trace[0]]
    for (x1, y1), (x2, y2) in zip(trace, trace[1:]):
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / 0.1))
        pts.extend((x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n)
                   for i in range(1, n + 1))
    length = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))
    min_clear = min(clearance(x, y, sc["rects"]) for x, y in pts)
    heads = [math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(trace, trace[1:])
             if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-6]
    segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(trace, trace[1:])
            if math.hypot(b[0] - a[0], b[1] - a[1]) > 1e-6]
    max_curv = 0.0
    for i in range(1, len(heads)):
        dth = abs((heads[i] - heads[i - 1] + math.pi) % (2 * math.pi) - math.pi)
        max_curv = max(max_curv, dth / (0.5 * (segs[i] + segs[i - 1])))
    gx, gy, gth = sc["goal"]
    return dict(
        reached=math.hypot(trace[-1][0] - gx, trace[-1][1] - gy) < 2.5,
        length_m=round(length, 2),
        min_clearance_m=round(min_clear, 3),
        max_curvature_per_m=round(max_curv, 3),
        final_heading_err_deg=round(math.degrees(ang_err(heads[-1], gth)), 1)
        if heads else None,
    )

def main():
    arms = {}
    for name, sc in SCENARIOS.items():
        for arm, planner in (("grid", plan_grid), ("lattice", plan_lattice)):
            t0 = time.perf_counter()
            trace, expansions = planner(sc)
            ms = (time.perf_counter() - t0) * 1000.0
            m = check(trace, sc)
            m.update(expansions=expansions, compute_ms=round(ms, 1),
                     trace_points=len(trace) if trace else 0)
            arms[f"{name}_{arm}"] = m
            print(f"{name:12s} {arm:8s} reached={m['reached']} "
                  f"len={m['length_m']} clear={m['min_clearance_m']} "
                  f"maxcurv={m['max_curvature_per_m']} "
                  f"headerr={m['final_heading_err_deg']} "
                  f"exp={expansions} ms={m['compute_ms']}")
    lat = [v for k, v in arms.items() if k.endswith("_lattice")]
    grd = [v for k, v in arms.items() if k.endswith("_grid")]
    bars = {
        "all_reach": all(v["reached"] for v in arms.values()),
        "zero_collisions_checker": all(v["min_clearance_m"] > 0 for v in arms.values()),
        "lattice_curvature_bounded_le_0.21": all(
            v["max_curvature_per_m"] <= 0.21 for v in lat),
        "grid_curvature_sharper_every_scenario": all(
            arms[f"{n}_grid"]["max_curvature_per_m"]
            > arms[f"{n}_lattice"]["max_curvature_per_m"] for n in SCENARIOS),
        "lattice_final_heading_le_22.5deg": all(
            v["final_heading_err_deg"] <= 22.5 for v in lat),
        "lattice_length_within_15pct_of_grid": all(
            arms[f"{n}_lattice"]["length_m"] <= 1.15 * arms[f"{n}_grid"]["length_m"]
            for n in SCENARIOS),
        "lattice_length_le_grid_every_scenario": all(
            arms[f"{n}_lattice"]["length_m"] <= arms[f"{n}_grid"]["length_m"]
            for n in SCENARIOS),
    }
    out = dict(arms=arms, bars=bars, prediction_pass=all(bars.values()),
               fence="synthetic method reimplementation, forward-only "
                     "primitives, chosen yard; not the Nav2 Smac plugin, "
                     "no ROS/vehicle/hardware claim")
    with open("state-lattice-results-dec21.json", "w") as f:
        json.dump(out, f, indent=2)
    print("BARS", json.dumps(bars))
    print("PREDICTION_PASS", out["prediction_pass"])
    print("wrote state-lattice-results-dec21.json")

if __name__ == "__main__":
    main()
