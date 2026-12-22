"""Frenet-frame lattice planner (homemade, synthetic, pure stdlib).

Plain words: instead of planning in x/y map coordinates, plan in road
coordinates. s = distance along the reference line (the lane centre line),
d = sideways offset from that line. A candidate trajectory is a smooth
polynomial for d over time (quintic: position, velocity, acceleration pinned
at both ends) paired with a polynomial for s over time (quartic: start
position/velocity/acceleration and end velocity/acceleration pinned).
Sample many end offsets d1, end speeds v1 and horizons T, throw out any
candidate that leaves the lane, breaks accel/jerk limits, or hits an
obstacle, and keep the cheapest survivor. If none survive, return no path
rather than a colliding one.

Reference line: circular arc, radius R = 60 m, so the Frenet-to-Cartesian
conversion is exercised on a curve, not just a straight.
Point(s, d) = ref(s) + d * left_normal(s).
"""
import math, json, time

t0 = time.time()
R_REF = 60.0          # reference arc radius, m
LANE_HALF = 3.5       # |d| limit, m
V0 = 8.0              # start speed along s, m/s
V_TARGET = 8.0        # desired end speed, m/s
VEH_HALF = 0.9        # vehicle half-width margin added to obstacle radius, m
DT = 0.1              # sample step, s
HORIZONS = [3.0, 4.0, 5.0]
D_TERMINALS = [round(-3.0 + 0.5 * i, 2) for i in range(13)]   # -3.0 .. 3.0
V_TERMINALS = [6.0, 8.0, 10.0]
# cost weights (chosen, disclosed): jerk comfort, time, end offset, end speed
W_JERK, W_TIME, W_OFFSET, W_SPEED = 0.1, 1.0, 2.0, 1.0
# feasibility limits (chosen, disclosed)
MAX_SPEED, MAX_ACCEL, MAX_JERK = 12.0, 3.0, 6.0


def ref_point(s, d):
    a = s / R_REF
    rx, ry = R_REF * math.sin(a), R_REF * (1.0 - math.cos(a))
    # tangent angle = a; left normal = (-sin a, cos a)
    return rx + d * (-math.sin(a)), ry + d * math.cos(a)


def lateral_quintic(d0, dd0, ddd0, d1, dd1, ddd1, T):
    """Coefficients a0..a5 of d(t); standard closed form."""
    a0, a1, a2 = d0, dd0, ddd0 / 2.0
    # solve the 3x3 terminal system by Cramer's rule via generic solver
    A = [[T**3, T**4, T**5],
         [3 * T**2, 4 * T**3, 5 * T**4],
         [6 * T, 12 * T**2, 20 * T**3]]
    b = [d1 - (a0 + a1 * T + a2 * T**2),
         dd1 - (a1 + 2 * a2 * T),
         ddd1 - 2 * a2]
    a3, a4, a5 = solve3(A, b)
    return [a0, a1, a2, a3, a4, a5]


def longitudinal_quartic(s0, v0, acc0, v1, acc1, T):
    """Coefficients b0..b4 of s(t); end position free, end vel/acc pinned."""
    b0, b1, b2 = s0, v0, acc0 / 2.0
    # 3*b3*T^2 + 4*b4*T^3 = v1 - (b1 + 2*b2*T)
    # 6*b3*T   + 12*b4*T^2 = acc1 - 2*b2
    A11, A12, r1 = 3 * T**2, 4 * T**3, v1 - (b1 + 2 * b2 * T)
    A21, A22, r2 = 6 * T, 12 * T**2, acc1 - 2 * b2
    det = A11 * A22 - A12 * A21
    b3 = (r1 * A22 - A12 * r2) / det
    b4 = (A11 * r2 - r1 * A21) / det
    return [b0, b1, b2, b3, b4]


def solve3(A, b):
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(3):
        p = max(range(c, 3), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(3):
            if r != c:
                f = M[r][c] / M[c][c]
                M[r] = [M[r][k] - f * M[c][k] for k in range(4)]
    return [M[i][3] / M[i][i] for i in range(3)]


def poly(c, t):
    return sum(ci * t**i for i, ci in enumerate(c))


def dpoly(c, t, order):
    out = 0.0
    for i in range(order, len(c)):
        coef = c[i]
        for k in range(order):
            coef *= (i - k)
        out += coef * t**(i - order)
    return out


def candidate(d1, v1, T, obstacles, min_end_s=0.0):
    """Build one candidate; return dict with feasibility + cost + trace."""
    dc = lateral_quintic(0.0, 0.0, 0.0, d1, 0.0, 0.0, T)
    sc = longitudinal_quartic(0.0, V0, 0.0, v1, 0.0, T)
    steps = int(round(T / DT))
    trace, jerk_sq, feasible, reason = [], 0.0, True, ""
    min_clear = None
    for i in range(steps + 1):
        t = i * DT
        s, d = poly(sc, t), poly(dc, t)
        sd, dd = dpoly(sc, t, 1), dpoly(dc, t, 1)
        sdd, ddd = dpoly(sc, t, 2), dpoly(dc, t, 2)
        sj, dj = dpoly(sc, t, 3), dpoly(dc, t, 3)
        jerk_sq += (sj * sj + dj * dj) * DT
        x, y = ref_point(s, d)
        trace.append([round(t, 2), round(s, 3), round(d, 3),
                      round(x, 3), round(y, 3)])
        if abs(d) > LANE_HALF:
            feasible, reason = False, "lane"
        if sd < 0.0 or sd > MAX_SPEED:
            feasible, reason = False, "speed"
        if abs(sdd) > MAX_ACCEL or abs(ddd) > MAX_ACCEL:
            feasible, reason = False, "accel"
        if abs(sj) > MAX_JERK or abs(dj) > MAX_JERK:
            feasible, reason = False, "jerk"
        for (ox, oy, orad) in obstacles:
            clear = math.hypot(x - ox, y - oy) - orad
            if min_clear is None or clear < min_clear:
                min_clear = clear
            if clear < VEH_HALF:
                feasible, reason = False, "collision"
    # horizon-coverage rule: a candidate that ends before clearing the
    # furthest obstacle has not solved the problem, it has postponed it
    if trace[-1][1] < min_end_s:
        feasible, reason = False, "horizon"
    cost = (W_JERK * jerk_sq + W_TIME * T + W_OFFSET * d1 * d1
            + W_SPEED * (v1 - V_TARGET) ** 2)
    return {"d1": d1, "v1": v1, "T": T, "feasible": feasible,
            "reason": reason, "cost": round(cost, 4),
            "jerk_integral": round(jerk_sq, 4),
            "min_clearance_m": (None if min_clear is None
                                else round(min_clear, 3)),
            "max_abs_d_m": round(max(abs(p[2]) for p in trace), 3),
            "end_s_m": trace[-1][1], "trace": trace}


def obstacle(s, d, radius):
    x, y = ref_point(s, d)
    return (round(x, 3), round(y, 3), radius)


# (obstacles, min_end_s): min_end_s = furthest obstacle s + 2 m
SCENARIOS = {
    "clear": ([], 0.0),
    "blocked_center": ([obstacle(18.0, 0.0, 1.0)], 20.0),
    "offset_obstacle": ([obstacle(18.0, 1.8, 1.0)], 20.0),
    "fully_blocked": ([obstacle(18.0, d, 1.4)
                       for d in (-3.0, -1.0, 1.0, 3.0)], 20.0),
}


def naive_centerline(obstacles, T=5.0):
    """Contrast arm: hold d = 0 at constant V0, no planning at all."""
    hits, min_clear = 0, None
    steps = int(round(T / DT))
    for i in range(steps + 1):
        s = V0 * i * DT
        x, y = ref_point(s, 0.0)
        for (ox, oy, orad) in obstacles:
            clear = math.hypot(x - ox, y - oy) - orad
            if min_clear is None or clear < min_clear:
                min_clear = clear
            if clear < VEH_HALF:
                hits += 1
    return {"collision_samples": hits,
            "min_clearance_m": (None if min_clear is None
                                else round(min_clear, 3))}


results = {}
for name, (obstacles, min_end_s) in SCENARIOS.items():
    cands = [candidate(d1, v1, T, obstacles, min_end_s)
             for T in HORIZONS for d1 in D_TERMINALS for v1 in V_TERMINALS]
    feasible = [c for c in cands if c["feasible"]]
    chosen = min(feasible, key=lambda c: c["cost"]) if feasible else None
    reasons = {}
    for c in cands:
        if not c["feasible"]:
            reasons[c["reason"]] = reasons.get(c["reason"], 0) + 1
    results[name] = {
        "obstacles_xyr": [list(o) for o in obstacles],
        "candidates": len(cands),
        "feasible": len(feasible),
        "rejection_reasons": reasons,
        "naive_centerline": naive_centerline(obstacles),
        "chosen": (None if chosen is None else
                   {k: v for k, v in chosen.items() if k != "trace"}),
        "chosen_trace_t_s_d_x_y": (None if chosen is None
                                   else chosen["trace"]),
    }
    ch = results[name]["chosen"]
    print(f"[LAP {time.time()-t0:.1f}s] {name}: candidates={len(cands)} "
          f"feasible={len(feasible)} rejected={reasons} "
          f"naive_hits={results[name]['naive_centerline']['collision_samples']} "
          + ("chosen=NONE (no path)" if ch is None else
             f"chosen d1={ch['d1']} v1={ch['v1']} T={ch['T']} "
             f"cost={ch['cost']} min_clear={ch['min_clearance_m']} "
             f"max|d|={ch['max_abs_d_m']} end_s={ch['end_s_m']}"),
          flush=True)

# ---- independent checker: recount from exported rounded traces/obstacles --
checker_ok = True
for name, r in results.items():
    trace = r["chosen_trace_t_s_d_x_y"]
    if trace is None:
        continue
    max_abs_d = round(max(abs(p[2]) for p in trace), 3)
    if abs(max_abs_d - r["chosen"]["max_abs_d_m"]) > 0.002:
        checker_ok = False
    if r["obstacles_xyr"]:
        min_clear = round(min(
            math.hypot(p[3] - ox, p[4] - oy) - orad
            for p in trace for (ox, oy, orad) in r["obstacles_xyr"]), 3)
        if abs(min_clear - r["chosen"]["min_clearance_m"]) > 0.002:
            checker_ok = False
        if min_clear < VEH_HALF:      # chosen must truly clear the margin
            checker_ok = False

clear_ch = results["clear"]["chosen"]
blocked_ch = results["blocked_center"]["chosen"]
offset_ch = results["offset_obstacle"]["chosen"]
bars = {
    "candidate_count_117_each": all(r["candidates"] == 117
                                    for r in results.values()),
    "clear_chosen_stays_centered": (clear_ch is not None
                                    and abs(clear_ch["d1"]) <= 0.5
                                    and clear_ch["max_abs_d_m"] <= 0.5),
    "naive_collides_blocked_center":
        results["blocked_center"]["naive_centerline"]["collision_samples"] > 0,
    "blocked_center_chosen_clears_margin": (
        blocked_ch is not None
        and blocked_ch["min_clearance_m"] >= VEH_HALF
        and blocked_ch["max_abs_d_m"] <= LANE_HALF),
    "naive_collides_offset":
        results["offset_obstacle"]["naive_centerline"]["collision_samples"] > 0,
    "offset_chosen_clears_margin": (
        offset_ch is not None
        and offset_ch["min_clearance_m"] >= VEH_HALF
        and offset_ch["max_abs_d_m"] <= LANE_HALF),
    "offset_shift_smaller_than_blocked_shift": (
        offset_ch is not None and blocked_ch is not None
        and abs(offset_ch["d1"]) < abs(blocked_ch["d1"])),
    "chosen_ends_past_obstacles": (
        blocked_ch is not None and blocked_ch["end_s_m"] >= 20.0
        and offset_ch is not None and offset_ch["end_s_m"] >= 20.0),
    "fully_blocked_returns_no_path":
        results["fully_blocked"]["chosen"] is None
        and results["fully_blocked"]["feasible"] == 0,
    "checker_recount_ok": checker_ok,
}
print("bars:", bars)
pp = all(bars.values())
print("prediction_pass:", pp, "checker_pass:", checker_ok)
out = {"results": results, "bars": bars, "prediction_pass": pp,
       "checker_pass": checker_ok,
       "params": {"R_ref_m": R_REF, "lane_half_m": LANE_HALF, "v0_mps": V0,
                  "veh_half_margin_m": VEH_HALF, "horizons_s": HORIZONS,
                  "d_terminals_m": D_TERMINALS, "v_terminals_mps": V_TERMINALS,
                  "weights": {"jerk": W_JERK, "time": W_TIME,
                              "offset": W_OFFSET, "speed": W_SPEED},
                  "limits": {"max_speed": MAX_SPEED, "max_accel": MAX_ACCEL,
                             "max_jerk": MAX_JERK}},
       "fence": ("Synthetic Frenet lattice on a chosen circular reference; "
                 "chosen weights/limits/obstacles; point vehicle plus "
                 "half-width margin; candidate set has no stop manoeuvre, "
                 "so fully_blocked no-path means no candidate in this set "
                 "survives, not that no path exists in the world; homemade "
                 "planner; no hardware/standards claim; adds no study, "
                 "36/50 unchanged.")}
with open("frenet-planner-results-dec21.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("Wrote frenet-planner-results-dec21.json - send this file back.")
