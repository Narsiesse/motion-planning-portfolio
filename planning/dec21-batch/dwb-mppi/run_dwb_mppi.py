"""DWB-style vs MPPI-style local controller comparison (synthetic, stdlib).

Same unicycle dynamics, same rollout cost (path-align/dist, obstacle
clearance, progress), same horizon and limits. One variable: optimizer.
DWB arm = dynamic-window velocity grid, constant (v,w) rollouts, pick best.
MPPI arm = sampled control sequences, exponential cost weighting, nominal
sequence update with smoothing. Reference kinds are the Nav2 local
controllers; this is a reimplementation of the methods, NOT the Nav2
plugins and no ROS claim. Desk-chosen parameters; seat = reproduction.
"""
import json, math, random, time

DT, H, VMAX, WMAX, GOALX = 0.1, 12, 1.8, 1.2, 48.0
SEED = 20261221

def path_y(x): return 2.0 * math.sin(x / 15.0)
def path_dy(x): return 2.0 / 15.0 * math.cos(x / 15.0)
GOAL = (GOALX, path_y(GOALX))

def rollout_cost(x, y, th, controls, obs):
    c, cx, cy, cth = 0.0, x, y, th
    for i, (v, w) in enumerate(controls):
        cth += w * DT; cx += v * math.cos(cth) * DT; cy += v * math.sin(cth) * DT
        d = cy - path_y(cx)
        c += 4.0 * d * d + 0.05 * w * w          # PathDist/PathAlign-style
        t = (i + 1) * DT
        for ox, oy, r, vx, vy in obs:            # obstacle clearance critic
            dx = cx - (ox + vx * t)
            if -3.0 < dx < 3.0:
                dy = cy - (oy + vy * t)
                clear = math.sqrt(dx * dx + dy * dy) - r - 0.35
                if clear < 0: c += 60.0 - 80.0 * clear
                elif clear < 1.0: c += 1.5 * (1.0 - clear) ** 2
    d = cy - path_y(cx)
    c += 6.0 * d * d - 6.0 * cx + 0.5 * math.hypot(cx - GOAL[0], cy - GOAL[1])
    return c

def run(kind, dynamic):
    rng = random.Random(SEED)
    x, y, th, v, w = 0.0, 0.0, math.atan(path_dy(0.0)), 0.0, 0.0
    # obstacles: [x, y, r, vx, vy]; dynamic actor crosses at x=26, triggered
    # when ego x > 18 (stationary and predicted stationary until triggered)
    obs = [[16.0, path_y(16.0) + 0.9, 0.5, 0.0, 0.0],
           [26.0, path_y(26.0) + (3.5 if dynamic else -0.9), 0.35 if dynamic else 0.5, 0.0, 0.0],
           [40.0, path_y(40.0) + 0.9, 0.5, 0.0, 0.0]]
    triggered = not dynamic
    trace, t, comp = [], 0.0, 0.0
    U = [[1.4, 0.0] for _ in range(H)]
    for _ in range(900):
        if math.hypot(x - GOAL[0], y - GOAL[1]) < 0.6:
            trace.append([round(t, 3), x, y, 0.0, 0.0, [o[:] for o in obs]])
            break
        if dynamic and not triggered and x > 18.0:
            obs[1][4] = -0.75; triggered = True
        dg = math.hypot(x - GOAL[0], y - GOAL[1])
        vcap = min(VMAX, max(0.4, dg * 0.6))
        cur = [tuple(o) for o in obs]
        t0 = time.perf_counter()
        if kind == "dwb":
            best, bc = (0.0, 0.0), 1e18
            vlo, vhi = max(0.0, v - 0.7), min(vcap, v + 0.7)
            wlo, whi = max(-WMAX, w - 1.0), min(WMAX, w + 1.0)
            for i in range(7):
                vv = vlo + i * (vhi - vlo) / 6
                for j in range(13):
                    ww = wlo + j * (whi - wlo) / 12
                    cc = rollout_cost(x, y, th, [(vv, ww)] * H, cur)
                    if cc < bc: bc, best = cc, (vv, ww)
            v, w = best
        else:
            N = 120; costs, samples = [], []
            for _n in range(N):
                seq = [(min(vcap, max(0.0, U[i][0] + rng.gauss(0, 0.3))),
                        min(WMAX, max(-WMAX, U[i][1] + rng.gauss(0, 0.35))))
                       for i in range(H)]
                samples.append(seq); costs.append(rollout_cost(x, y, th, seq, cur))
            cmin = min(costs)
            weights = [math.exp(-(c - cmin) / 0.8) for c in costs]
            sw = sum(weights)
            newU = [[min(vcap, max(0.0, sum(weights[n] * samples[n][i][0] for n in range(N)) / sw)),
                     min(WMAX, max(-WMAX, sum(weights[n] * samples[n][i][1] for n in range(N)) / sw))]
                    for i in range(H)]
            newU = [[0.6 * newU[i][0] + 0.4 * U[i][0],
                     0.6 * newU[i][1] + 0.4 * U[i][1]] for i in range(H)]
            U = newU[1:] + [newU[-1]]
            v, w = newU[0]
        comp += time.perf_counter() - t0
        th += w * DT; x += v * math.cos(th) * DT; y += v * math.sin(th) * DT; t += DT
        for o in obs: o[0] += o[3] * DT; o[1] += o[4] * DT
        trace.append([round(t, 3), x, y, v, w, [o[:] for o in obs]])
    return trace, comp

def metrics(trace, comp):
    end = trace[-1]
    return {
        "reached": math.hypot(end[1] - GOAL[0], end[2] - GOAL[1]) < 0.6,
        "stopped": end[3] == 0.0 and end[4] == 0.0,
        "time_s": round(end[0], 2),
        "max_crosstrack_m": round(max(abs(p[2] - path_y(p[1])) for p in trace), 3),
        "min_clearance_m": round(min(math.hypot(p[1] - o[0], p[2] - o[1]) - o[2] - 0.35
                                     for p in trace for o in p[5]), 3),
        "mean_abs_dw": round(sum(abs(trace[i][4] - trace[i-1][4])
                                 for i in range(1, len(trace))) / max(1, len(trace) - 1), 4),
        "compute_ms_per_step": round(1000.0 * comp / len(trace), 2),
        "steps": len(trace),
    }

def checker(trace, m):
    """Independent recount from trace only."""
    ct = max(abs(p[2] - 2.0 * math.sin(p[1] / 15.0)) for p in trace)
    mc = min(math.hypot(p[1] - o[0], p[2] - o[1]) - o[2] - 0.35
             for p in trace for o in p[5])
    dw = sum(abs(trace[i][4] - trace[i-1][4]) for i in range(1, len(trace))) / max(1, len(trace) - 1)
    return (abs(ct - m["max_crosstrack_m"]) < 0.002 and
            abs(mc - m["min_clearance_m"]) < 0.002 and
            abs(dw - m["mean_abs_dw"]) < 0.0002)

def main():
    arms, checks = {}, {}
    for scen, dyn in (("static", False), ("dynamic", True)):
        for kind in ("dwb", "mppi"):
            trace, comp = run(kind, dyn)
            m = metrics(trace, comp)
            arms[f"{scen}_{kind}"] = m
            checks[f"{scen}_{kind}"] = checker(trace, m)
            print(f"{scen}_{kind}", m)
    bars = {
        "both_reach_stop_static": all(arms[f"static_{k}"]["reached"] and arms[f"static_{k}"]["stopped"] for k in ("dwb", "mppi")),
        "both_reach_stop_dynamic": all(arms[f"dynamic_{k}"]["reached"] and arms[f"dynamic_{k}"]["stopped"] for k in ("dwb", "mppi")),
        "zero_hits_all": all(m["min_clearance_m"] > 0 for m in arms.values()),
        "crosstrack_lt_1m_all": all(m["max_crosstrack_m"] < 1.0 for m in arms.values()),
        "dwb_compute_lt_mppi": arms["static_dwb"]["compute_ms_per_step"] < arms["static_mppi"]["compute_ms_per_step"],
        "dwb_crosstrack_lt_mppi_static": arms["static_dwb"]["max_crosstrack_m"] < arms["static_mppi"]["max_crosstrack_m"],
        "mppi_clearance_gt_dwb_static": arms["static_mppi"]["min_clearance_m"] > arms["static_dwb"]["min_clearance_m"],
        "mppi_clearance_gt_dwb_dynamic": arms["dynamic_mppi"]["min_clearance_m"] > arms["dynamic_dwb"]["min_clearance_m"],
        "checker_recount_ok": all(checks.values()),
    }
    out = {"arms": arms, "bars": bars,
           "prediction_pass": all(bars.values()), "checker_pass": bars["checker_recount_ok"],
           "fence": "synthetic method reimplementation, same cost/dynamics; not Nav2 plugins, no ROS/hardware claim"}
    print("bars:", bars)
    print("prediction_pass:", out["prediction_pass"], "checker_pass:", out["checker_pass"])
    with open("dwb-mppi-results-dec21.json", "w") as f:
        json.dump(out, f, indent=2)
    print("Wrote dwb-mppi-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
