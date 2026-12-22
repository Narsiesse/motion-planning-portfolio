#!/usr/bin/env python3
"""One-loop integration pack (3050, pure stdlib, synthetic).

Sensor -> probabilistic prediction -> planner (A*) -> controller
(pure pursuit + yield) -> independent checker, in ONE run, four
scenarios. This ties the separately graded pieces into one loop
story. Synthetic chosen parameters; no hardware, sensor, or
real-world claim. 36/50 unchanged; adds no study.
"""
import heapq, json, math, random, time

START = (5.0, 40.0)
GOAL = (115.0, 40.0)
OBSTACLES = [(40.0, 28.0, 55.0, 38.0), (70.0, 42.0, 85.0, 52.0)]  # x0,y0,x1,y1
GRID_W, GRID_H = 121, 81
INFLATE = 2.0
DT = 0.1
V_CRUISE = 2.0
LOOKAHEAD = 3.0
YIELD_P = 0.25
ACTOR_X = 62.0

# Pre-registered bars (see PREDICTION.md). Miss stands.
BARS = {
    "endpoint_lt_1m_all": 1.0,
    "min_clearance_gt_0p4m_all": 0.4,
    "min_actor_gt_1p5m_crossing": 1.5,
    "crosstrack_lt_2p5m_all": 2.5,
    "time_lt_180s_all": 180.0,
    "yield_gt_0p5s_crossing": 0.5,
}


def blocked(x, y):
    for (x0, y0, x1, y1) in OBSTACLES:
        if x0 - INFLATE <= x <= x1 + INFLATE and y0 - INFLATE <= y <= y1 + INFLATE:
            return True
    return False


def astar():
    s = (int(START[0]), int(START[1])); g = (int(GOAL[0]), int(GOAL[1]))
    openh = [(0.0, s)]; came = {s: None}; cost = {s: 0.0}
    while openh:
        _, cur = heapq.heappop(openh)
        if cur == g:
            break
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            nxt = (cur[0]+dx, cur[1]+dy)
            if not (0 <= nxt[0] < GRID_W and 0 <= nxt[1] < GRID_H):
                continue
            if blocked(nxt[0], nxt[1]) and nxt != g:
                continue
            nc = cost[cur] + math.hypot(dx, dy)
            if nxt not in cost or nc < cost[nxt]:
                cost[nxt] = nc; came[nxt] = cur
                h = math.hypot(g[0]-nxt[0], g[1]-nxt[1])
                heapq.heappush(openh, (nc + h, nxt))
    path = []; cur = g
    while cur is not None:
        path.append((float(cur[0]), float(cur[1]))); cur = came.get(cur)
    path.reverse()
    return path


def los_clear(a, b):
    n = max(2, int(math.hypot(b[0]-a[0], b[1]-a[1]) / 0.5))
    for i in range(n + 1):
        t = i / n
        if blocked(a[0] + t*(b[0]-a[0]), a[1] + t*(b[1]-a[1])):
            return False
    return True


def simplify(path):
    out = [path[0]]; i = 0
    while i < len(path) - 1:
        j = len(path) - 1
        while j > i + 1 and not los_clear(path[i], path[j]):
            j -= 1
        out.append(path[j]); i = j
    return out


def seg_dist(p, a, b):
    vx, vy = b[0]-a[0], b[1]-a[1]
    wx, wy = p[0]-a[0], p[1]-a[1]
    L2 = vx*vx + vy*vy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, (wx*vx + wy*vy) / L2))
    return math.hypot(wx - t*vx, wy - t*vy), t


def crosstrack(p, ref):
    return min(seg_dist(p, ref[i], ref[i+1])[0] for i in range(len(ref)-1))


def rect_clearance(p):
    best = 1e9
    for (x0, y0, x1, y1) in OBSTACLES:
        dx = max(x0 - p[0], 0.0, p[0] - x1)
        dy = max(y0 - p[1], 0.0, p[1] - y1)
        d = math.hypot(dx, dy)
        if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
            d = -min(p[0]-x0, x1-p[0], p[1]-y0, y1-p[1])
        best = min(best, d)
    return best


def predict_collision_p(veh, heading, speed, actor, actor_vy, rng, samples=200):
    """Monte Carlo: fraction of sampled actor futures that come within
    3 m of the vehicle future position over a 3 s horizon."""
    hits = 0
    for _ in range(samples):
        vy = actor_vy + rng.gauss(0, 0.25)
        vx = rng.gauss(0, 0.15)
        hit = False
        for k in range(1, 31):
            t = k * DT
            ax, ay = actor[0] + vx*t, actor[1] + vy*t
            px = veh[0] + math.cos(heading)*speed*t
            py = veh[1] + math.sin(heading)*speed*t
            if math.hypot(ax-px, ay-py) < 3.0:
                hit = True; break
        hits += 1 if hit else 0
    return hits / samples


def run_scenario(name, ref, crossing=False, dropout=False, drift=False,
                 drift_corrected=True, seed=7):
    rng = random.Random(seed)
    x, y = START; heading = 0.0; speed = 0.0
    actor = [ACTOR_X, 18.0]; actor_vy = 1.2; actor_active = False
    last_actor_obs = None; obs_age = 0.0
    traj = []; t = 0.0; yield_s = 0.0; min_actor = 1e9
    drift_off = 0.0; max_speed_dropout = 0.0
    wp = 1
    while t < 300.0:
        # --- sensor layer: actor observation, dropout holds last ---
        if crossing and x > 30.0:
            actor_active = True
        if actor_active:
            actor[1] += actor_vy * DT
        in_dropout = dropout and 25.0 <= t < 27.0
        if actor_active and not in_dropout:
            last_actor_obs = (actor[0] + rng.gauss(0, 0.1),
                              actor[1] + rng.gauss(0, 0.1))
            obs_age = 0.0
        else:
            obs_age += DT
        # --- localization layer: drift grows, correction resets ---
        if drift:
            drift_off += 0.005 * DT * 10  # 0.05 m/s lateral report drift
            if drift_corrected and int(t / DT) % 100 == 0 and t > 0:
                drift_off = 0.0
        rep = (x, y + drift_off)
        # --- prediction layer ---
        p_coll = 0.0
        if crossing and last_actor_obs is not None and actor[1] < 62.0:
            p_coll = predict_collision_p(rep, heading, max(speed, 0.5),
                                         last_actor_obs, actor_vy, rng)
        # --- controller: pure pursuit + yield + dropout speed cap ---
        while wp < len(ref) - 1 and math.hypot(ref[wp][0]-rep[0],
                                               ref[wp][1]-rep[1]) < LOOKAHEAD:
            wp += 1
        target = ref[wp]
        # lookahead point along remaining path
        for i in range(wp, len(ref)):
            if math.hypot(ref[i][0]-rep[0], ref[i][1]-rep[1]) >= LOOKAHEAD:
                target = ref[i]; break
        else:
            target = ref[-1]
        desired = math.atan2(target[1]-rep[1], target[0]-rep[0])
        dh = (desired - heading + math.pi) % (2*math.pi) - math.pi
        heading += max(-0.6*DT, min(0.6*DT, 2.0*dh*DT*5))
        v_cmd = V_CRUISE
        if p_coll > YIELD_P and abs(actor[1] - y) < 14.0 and actor[0] > x:
            v_cmd = 0.0; yield_s += DT
        if in_dropout:
            v_cmd = min(v_cmd, 0.8)
            max_speed_dropout = max(max_speed_dropout, speed) if t >= 26.0 else max_speed_dropout
        dist_goal = math.hypot(GOAL[0]-x, GOAL[1]-y)
        if dist_goal < 6.0:
            v_cmd = min(v_cmd, max(0.3, dist_goal * 0.4))
        speed += max(-1.5*DT, min(1.0*DT, v_cmd - speed))
        x += math.cos(heading) * speed * DT
        y += math.sin(heading) * speed * DT
        t += DT
        if actor_active:
            min_actor = min(min_actor, math.hypot(actor[0]-x, actor[1]-y))
        traj.append([round(t, 2), round(x, 3), round(y, 3),
                     round(actor[0], 3), round(actor[1], 3) if actor_active else -1.0])
        if dist_goal < 0.5:
            break
    endpoint = math.hypot(GOAL[0]-x, GOAL[1]-y)
    return {
        "name": name, "time_s": round(t, 1), "endpoint_m": round(endpoint, 3),
        "max_crosstrack_m": round(max(crosstrack((r[1], r[2]), ref) for r in traj), 3),
        "min_clearance_m": round(min(rect_clearance((r[1], r[2])) for r in traj), 3),
        "min_actor_m": round(min_actor, 3) if min_actor < 1e8 else None,
        "yield_s": round(yield_s, 2),
        "max_speed_dropout_mps": round(max_speed_dropout, 3),
        "traj": traj,
    }


def checker(scenarios, ref):
    """Independent recount from saved trajectories only."""
    ok = True; recount = {}
    for s in scenarios:
        traj = s["traj"]
        ep = math.hypot(GOAL[0]-traj[-1][1], GOAL[1]-traj[-1][2])
        ct = max(crosstrack((r[1], r[2]), ref) for r in traj)
        cl = min(rect_clearance((r[1], r[2])) for r in traj)
        ma = min((math.hypot(r[3]-r[1], r[4]-r[2]) for r in traj if r[4] >= 0),
                 default=None)
        recount[s["name"]] = {"endpoint_m": round(ep, 3),
                              "max_crosstrack_m": round(ct, 3),
                              "min_clearance_m": round(cl, 3),
                              "min_actor_m": round(ma, 3) if ma else None}
        if abs(ep - s["endpoint_m"]) > 0.01 or abs(ct - s["max_crosstrack_m"]) > 0.01 \
           or abs(cl - s["min_clearance_m"]) > 0.01:
            ok = False
        if ma is not None and s["min_actor_m"] is not None \
           and abs(ma - s["min_actor_m"]) > 0.01:
            ok = False
    return ok, recount


def main():
    t0 = time.time()
    print("[LAP 0.0s] one-loop start - sensor/prediction/planner/controller/checker")
    ref = simplify(astar())
    ref_len = sum(math.hypot(ref[i+1][0]-ref[i][0], ref[i+1][1]-ref[i][1])
                  for i in range(len(ref)-1))
    print("[LAP %.1fs] planner A* reference: %d waypoints, %.1f m"
          % (time.time()-t0, len(ref), ref_len))
    scenarios = []
    specs = [
        ("nominal", {}),
        ("crossing_actor", {"crossing": True}),
        ("sensor_dropout", {"crossing": True, "dropout": True}),
        ("localization_drift_corrected", {"drift": True, "drift_corrected": True}),
        ("localization_drift_uncorrected", {"drift": True, "drift_corrected": False}),
    ]
    for name, kw in specs:
        s = run_scenario(name, ref, **kw)
        scenarios.append(s)
        print("[LAP %.1fs] %s endpoint=%.3f crosstrack=%.3f clearance=%.3f "
              "actor=%s yield=%.2fs time=%.1fs"
              % (time.time()-t0, name, s["endpoint_m"], s["max_crosstrack_m"],
                 s["min_clearance_m"], s["min_actor_m"], s["yield_s"], s["time_s"]))
    core = [s for s in scenarios if s["name"] != "localization_drift_uncorrected"]
    uncorr = scenarios[-1]; corr = scenarios[-2]
    bars = {
        "endpoint_lt_1m_all": all(s["endpoint_m"] < BARS["endpoint_lt_1m_all"] for s in core),
        "min_clearance_gt_0p4m_all": all(s["min_clearance_m"] > BARS["min_clearance_gt_0p4m_all"] for s in core),
        "min_actor_gt_1p5m_crossing": scenarios[1]["min_actor_m"] > BARS["min_actor_gt_1p5m_crossing"],
        "crosstrack_lt_2p5m_all": all(s["max_crosstrack_m"] < BARS["crosstrack_lt_2p5m_all"] for s in core),
        "time_lt_180s_all": all(s["time_s"] < BARS["time_lt_180s_all"] for s in core),
        "yield_gt_0p5s_crossing": scenarios[1]["yield_s"] > BARS["yield_gt_0p5s_crossing"],
        "dropout_speed_capped": scenarios[2]["max_speed_dropout_mps"] <= 1.6,
        "drift_correction_helps": corr["max_crosstrack_m"] < uncorr["max_crosstrack_m"],
    }
    chk_ok, recount = checker(scenarios, ref)
    bars["checker_recount_ok"] = chk_ok
    prediction_pass = all(bars.values())
    print("bars:", bars)
    print("prediction_pass:", prediction_pass, "checker_pass:", chk_ok)
    out = {
        "status": "OK" if prediction_pass else "BAR_MISS",
        "prediction_pass": prediction_pass, "checker_pass": chk_ok,
        "bars": bars, "registered_bars": BARS,
        "reference_waypoints": len(ref), "reference_length_m": round(ref_len, 1),
        "scenarios": [{k: v for k, v in s.items() if k != "traj"} for s in scenarios],
        "checker_recount": recount,
        "fence": "Synthetic one-loop integration, chosen parameters, "
                 "homemade A*/MC/pure-pursuit. No hardware, sensor, "
                 "learned-model, or real-world claim. 36/50 unchanged.",
    }
    with open("one-loop-results-dec21.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print("Wrote one-loop-results-dec21.json - send this file back.")
    print("RUN FINISHED - send one-loop-results-dec21.json")


if __name__ == "__main__":
    main()
