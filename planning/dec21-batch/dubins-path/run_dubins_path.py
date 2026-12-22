import json, math, time
t0 = time.time()
def log(m): print(f"[LAP {time.time()-t0:5.1f}s] {m}", flush=True)

# Dubins path: shortest forward-only path between two poses (x, y, heading)
# for a vehicle that cannot turn tighter than radius R. The optimum is always
# one of 6 families: LSL RSR LSR RSL (arc-straight-arc) or RLR LRL
# (arc-arc-arc). L = left arc at radius R, R = right arc, S = straight.
# Each family gives (t, p, q): first arc angle, middle (straight length / R
# or middle arc angle), last arc angle. Total length = R * (t + p + q).

def m2p(a): return a % (2 * math.pi)

def families(alpha, beta, d):
    # alpha/beta: start/goal heading relative to start->goal direction.
    # d: start-goal distance / R.
    sa, sb = math.sin(alpha), math.sin(beta)
    ca, cb = math.cos(alpha), math.cos(beta)
    cab = math.cos(alpha - beta)
    out = {}
    ps = 2 + d*d - 2*cab + 2*d*(sa - sb)
    if ps >= 0:
        tmp = math.atan2(cb - ca, d + sa - sb)
        out["LSL"] = (m2p(-alpha + tmp), math.sqrt(ps), m2p(beta - tmp))
    ps = 2 + d*d - 2*cab + 2*d*(sb - sa)
    if ps >= 0:
        tmp = math.atan2(ca - cb, d - sa + sb)
        out["RSR"] = (m2p(alpha - tmp), math.sqrt(ps), m2p(-beta + tmp))
    ps = -2 + d*d + 2*cab + 2*d*(sa + sb)
    if ps >= 0:
        p = math.sqrt(ps)
        tmp = math.atan2(-ca - cb, d + sa + sb) - math.atan2(-2, p)
        out["LSR"] = (m2p(-alpha + tmp), p, m2p(-beta + tmp))
    ps = -2 + d*d + 2*cab - 2*d*(sa + sb)
    if ps >= 0:
        p = math.sqrt(ps)
        tmp = math.atan2(ca + cb, d - sa - sb) - math.atan2(2, p)
        out["RSL"] = (m2p(alpha - tmp), p, m2p(beta - tmp))
    tmp = (6 - d*d + 2*cab + 2*d*(sa - sb)) / 8
    if abs(tmp) <= 1:
        p = m2p(2*math.pi - math.acos(tmp))
        t = m2p(alpha - math.atan2(ca - cb, d - sa + sb) + p/2)
        out["RLR"] = (t, p, m2p(alpha - beta - t + p))
    tmp = (6 - d*d + 2*cab + 2*d*(-sa + sb)) / 8
    if abs(tmp) <= 1:
        p = m2p(2*math.pi - math.acos(tmp))
        t = m2p(-alpha - math.atan2(ca - cb, d + sa - sb) + p/2)
        out["LRL"] = (t, p, m2p(beta - alpha - t + p))
    return out

def integrate(start, mode, tpq, R):
    # Exact endpoint of a family, segment by segment.
    x, y, th = start
    for seg, v in zip(mode, tpq):
        if seg == "S":
            x += v * R * math.cos(th); y += v * R * math.sin(th)
        elif seg == "L":
            cx, cy = x - R*math.sin(th), y + R*math.cos(th)
            th += v; x, y = cx + R*math.sin(th), cy - R*math.cos(th)
        else:
            cx, cy = x + R*math.sin(th), y - R*math.cos(th)
            th -= v; x, y = cx - R*math.sin(th), cy + R*math.cos(th)
    return x, y, th

def sample(start, mode, tpq, R, ds=0.5):
    # Walk the path in ds steps; return points with heading.
    x, y, th = start
    pts = [(x, y, th)]
    for seg, v in zip(mode, tpq):
        seg_len = v * R
        n = max(1, int(math.ceil(seg_len / ds)))
        for i in range(1, n + 1):
            frac = v * i / n
            if seg == "S":
                px, py, pth = x + frac*R*math.cos(th), y + frac*R*math.sin(th), th
            elif seg == "L":
                cx, cy = x - R*math.sin(th), y + R*math.cos(th)
                pth = th + frac; px, py = cx + R*math.sin(pth), cy - R*math.cos(pth)
            else:
                cx, cy = x + R*math.sin(th), y - R*math.cos(th)
                pth = th - frac; px, py = cx - R*math.sin(pth), cy + R*math.cos(pth)
            pts.append((px, py, pth))
        x, y, th = integrate((x, y, th), seg, (v,), R)
    return pts

def heading_err(a, b):
    return abs((a - b + math.pi) % (2*math.pi) - math.pi)

# name, start (x, y, deg), goal (x, y, deg), min turn radius R (m)
SCEN = [
    ("yard_turn_90",     (0, 0, 0), (40, 20, 90),   12),
    ("dock_lane_change", (0, 0, 0), (60, 7, 0),     15),
    ("uturn_bay",        (0, 0, 0), (30, -25, 180), 10),
    ("tight_close_goal", (0, 0, 0), (8, 8, 180),    12),
    ("behind_start",     (0, 0, 0), (-20, 15, -90), 10),
]

results = {}
for name, s_deg, g_deg, R in SCEN:
    start = (s_deg[0], s_deg[1], math.radians(s_deg[2]))
    goal = (g_deg[0], g_deg[1], math.radians(g_deg[2]))
    dx, dy = goal[0] - start[0], goal[1] - start[1]
    straight = math.hypot(dx, dy)
    d = straight / R
    theta = math.atan2(dy, dx)
    fams = families(start[2] - theta, goal[2] - theta, d)
    fam_rows = {}
    for mode, tpq in sorted(fams.items()):
        ex, ey, eth = integrate(start, mode, tpq, R)
        fam_rows[mode] = {
            "tpq": [round(v, 6) for v in tpq],
            "length_m": round(R * sum(tpq), 4),
            "endpoint_err_m": math.hypot(ex - goal[0], ey - goal[1]),
            "heading_err_rad": heading_err(eth, goal[2]),
        }
    best_mode = min(fams, key=lambda m: sum(fams[m]))
    best_len = R * sum(fams[best_mode])
    pts = sample(start, best_mode, fams[best_mode], R)
    # max curvature from sampled headings: |d_heading| / step length
    max_curv = 0.0
    for i in range(len(pts) - 1):
        step = math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1])
        if step > 1e-9:
            max_curv = max(max_curv, heading_err(pts[i+1][2], pts[i][2]) / step)
    results[name] = {
        "start": list(s_deg), "goal": list(g_deg), "R_m": R,
        "straight_m": round(straight, 4),
        "feasible_families": sorted(fams),
        "families": fam_rows,
        "best_mode": best_mode,
        "best_length_m": round(best_len, 4),
        "ratio_to_straight": round(best_len / straight, 4),
        "max_curvature_per_m": round(max_curv, 6),
        "curvature_limit_per_m": round(1.0 / R, 6),
        "sampled_endpoint_err_m": round(math.hypot(pts[-1][0] - goal[0], pts[-1][1] - goal[1]), 6),
        "path_xy": [[round(p[0], 3), round(p[1], 3)] for p in pts],
    }
    log(f"{name} R={R} best={best_mode} len={best_len:.2f} straight={straight:.2f} "
        f"ratio={best_len/straight:.3f} feasible={len(fams)}/6")

# Independent checker: recount from the exported rounded segment values.
checker_ok = True
for name, r in results.items():
    start = (r["start"][0], r["start"][1], math.radians(r["start"][2]))
    goal = (r["goal"][0], r["goal"][1], math.radians(r["goal"][2]))
    for mode, row in r["families"].items():
        ex, ey, eth = integrate(start, mode, row["tpq"], r["R_m"])
        if math.hypot(ex - goal[0], ey - goal[1]) > 1e-3: checker_ok = False
        if heading_err(eth, goal[2]) > 1e-3: checker_ok = False
        if abs(r["R_m"] * sum(row["tpq"]) - row["length_m"]) > 1e-3: checker_ok = False
    # sampled path: starts/ends at the poses, polyline length near best length
    p = r["path_xy"]
    if math.hypot(p[0][0] - r["start"][0], p[0][1] - r["start"][1]) > 1e-3: checker_ok = False
    if math.hypot(p[-1][0] - r["goal"][0], p[-1][1] - r["goal"][1]) > 0.02: checker_ok = False
    poly = sum(math.hypot(p[i+1][0]-p[i][0], p[i+1][1]-p[i][1]) for i in range(len(p)-1))
    if not (0.98 * r["best_length_m"] <= poly <= r["best_length_m"] + 0.02): checker_ok = False

bars = {
    "all_scenarios_solved": len(results) == len(SCEN),
    "every_feasible_family_hits_goal": all(
        row["endpoint_err_m"] < 1e-6 and row["heading_err_rad"] < 1e-6
        for r in results.values() for row in r["families"].values()),
    "best_ge_straight_all": all(r["best_length_m"] >= r["straight_m"] - 1e-9
                                 for r in results.values()),
    "best_le_every_feasible_all": all(
        r["best_length_m"] <= row["length_m"] + 1e-9
        for r in results.values() for row in r["families"].values()),
    "curvature_within_limit_all": all(
        r["max_curvature_per_m"] <= r["curvature_limit_per_m"] * 1.05
        for r in results.values()),
    "sampled_endpoint_lt_0p02m_all": all(
        r["sampled_endpoint_err_m"] < 0.02 for r in results.values()),
    "tight_close_winner_is_ccc": results["tight_close_goal"]["best_mode"] in ("RLR", "LRL"),
    "tight_close_ratio_gt_3": results["tight_close_goal"]["ratio_to_straight"] > 3.0,
    "lane_change_ratio_lt_1p01": results["dock_lane_change"]["ratio_to_straight"] < 1.01,
    "one_scenario_all_6_feasible": any(len(r["feasible_families"]) == 6
                                       for r in results.values()),
    "checker_recount_ok": checker_ok,
}
pred = all(bars.values())
print("bars:", bars)
print("prediction_pass:", pred, "checker_pass:", checker_ok)
out = {"build": "dubins-path dec21", "scenarios": results, "bars": bars,
       "prediction_pass": pred, "checker_pass": checker_ok,
       "fence": "Synthetic 2D Dubins paths, chosen poses/radii, forward-only, "
                "no obstacles, homemade solver; no hardware/standards claim; "
                "adds no study, 36/50 unchanged."}
with open("dubins-path-results-dec21.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("Wrote dubins-path-results-dec21.json - send this file back.")
