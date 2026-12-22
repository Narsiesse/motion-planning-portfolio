import json, math, random, time

T0 = time.time()
DT = 0.1
STEPS = 1200            # 120 s
V_TRUE = 2.0
ODOM_V_SIG = 0.08
ODOM_W_SIG = 0.02
ODOM_W_BIAS = 0.005     # rad/s, unmodelled by dead reckoning and EKF predict
PREDICT_V_SIG = 0.15    # process noise inflated over raw odom noise to cover
PREDICT_W_SIG = 0.06    # the unmodelled bias (see PREDICTION.md design note)
RANGE_SIG = 0.15
BEARING_SIG = 0.02
GPS_SIG = 1.2
LANDMARKS = [(x, y) for x in range(-20, 161, 20) for y in range(-60, 81, 20)]
GATE_CHI2 = 9.21        # 99% gate, 2 dof

def wrap(a):
    while a > math.pi: a -= 2 * math.pi
    while a < -math.pi: a += 2 * math.pi
    return a

def omega_true(t):
    return 0.18 * math.sin(0.08 * t)

def gen_streams(seed, outlier=False):
    """One shared noise/measurement stream per scenario, reused by every arm."""
    rng = random.Random(seed)
    true = [0.0, 0.0, 0.0]
    trues, odom, gps, meas = [], [], [], []
    last_gps = (0.0, 0.0)
    for k in range(STEPS):
        t = k * DT
        w = omega_true(t)
        trues.append(list(true))
        odom.append((V_TRUE + rng.gauss(0, ODOM_V_SIG),
                     w + ODOM_W_BIAS + rng.gauss(0, ODOM_W_SIG)))
        if k % 10 == 0:
            last_gps = (true[0] + rng.gauss(0, GPS_SIG),
                        true[1] + rng.gauss(0, GPS_SIG))
        gps.append(last_gps)
        step_meas = []
        if k % 5 == 0:
            near = sorted(LANDMARKS,
                          key=lambda lm: (lm[0]-true[0])**2 + (lm[1]-true[1])**2)[:4]
            for lm in near:
                dx, dy = lm[0]-true[0], lm[1]-true[1]
                r = math.hypot(dx, dy)
                if r > 35.0:
                    continue
                rm = r + rng.gauss(0, RANGE_SIG)
                bm = wrap(math.atan2(dy, dx) - true[2] + rng.gauss(0, BEARING_SIG))
                if outlier and rng.random() < 0.08:
                    rm += 8.0
                    bm = wrap(bm + 0.8)
                step_meas.append((lm, rm, bm))
        meas.append(step_meas)
        true[0] += V_TRUE * math.cos(true[2]) * DT
        true[1] += V_TRUE * math.sin(true[2]) * DT
        true[2] = wrap(true[2] + w * DT)
    return trues, odom, gps, meas

def predict(state, P, v, w):
    x, y, th = state
    state = [x + v * math.cos(th) * DT, y + v * math.sin(th) * DT, wrap(th + w * DT)]
    F = [[1, 0, -v * math.sin(th) * DT],
         [0, 1,  v * math.cos(th) * DT],
         [0, 0, 1]]
    # P = F P F^T + G Q G^T
    FP = [[sum(F[i][k] * P[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    Pn = [[sum(FP[i][k] * F[j][k] for k in range(3)) for j in range(3)] for i in range(3)]
    G = [[math.cos(th) * DT, 0], [math.sin(th) * DT, 0], [0, DT]]
    q = [PREDICT_V_SIG**2, PREDICT_W_SIG**2]
    for i in range(3):
        for j in range(3):
            Pn[i][j] += sum(G[i][k] * q[k] * G[j][k] for k in range(2))
    return state, Pn

def update(state, P, lm, rm, bm, gated):
    dx, dy = lm[0]-state[0], lm[1]-state[1]
    r = max(math.hypot(dx, dy), 1e-6)
    innov = [rm - r, wrap(bm - wrap(math.atan2(dy, dx) - state[2]))]
    H = [[-dx/r, -dy/r, 0.0],
         [dy/(r*r), -dx/(r*r), -1.0]]
    HP = [[sum(H[i][k] * P[k][j] for k in range(3)) for j in range(3)] for i in range(2)]
    S = [[sum(HP[i][k] * H[j][k] for k in range(3)) for j in range(2)] for i in range(2)]
    S[0][0] += RANGE_SIG**2
    S[1][1] += BEARING_SIG**2
    det = S[0][0]*S[1][1] - S[0][1]*S[1][0]
    if abs(det) < 1e-12:
        return state, P, False
    Sinv = [[S[1][1]/det, -S[0][1]/det], [-S[1][0]/det, S[0][0]/det]]
    maha = sum(innov[i] * sum(Sinv[i][j] * innov[j] for j in range(2)) for i in range(2))
    if gated and maha > GATE_CHI2:
        return state, P, True   # rejected by gate
    PHt = [[sum(P[i][k] * H[j][k] for k in range(3)) for j in range(2)] for i in range(3)]
    K = [[sum(PHt[i][k] * Sinv[k][j] for k in range(2)) for j in range(2)] for i in range(3)]
    state = [state[i] + sum(K[i][j] * innov[j] for j in range(2)) for i in range(3)]
    state[2] = wrap(state[2])
    KH = [[sum(K[i][k] * H[k][j] for k in range(2)) for j in range(3)] for i in range(3)]
    Pn = [[P[i][j] - sum(KH[i][k] * P[k][j] for k in range(3)) for j in range(3)]
          for i in range(3)]
    Pn = [[0.5*(Pn[i][j] + Pn[j][i]) for j in range(3)] for i in range(3)]
    return state, Pn, False

def run_arm(trues, odom, gps, meas, mode, dropout=None):
    """mode: ekf (gated), ekf_ungated, dead_reckoning, gps_only"""
    state = [0.5, -0.4, 0.05]
    P = [[0.25, 0, 0], [0, 0.25, 0], [0, 0, 0.04]]
    trace, rejected = [], 0
    for k in range(STEPS):
        if mode == "gps_only":
            trace.append([round(gps[k][0], 4), round(gps[k][1], 4)])
        else:
            trace.append([round(state[0], 4), round(state[1], 4)])
        v, w = odom[k]
        state, P = predict(state, P, v, w)
        if mode in ("ekf", "ekf_ungated"):
            if dropout and dropout[0] <= k * DT < dropout[1]:
                continue
            for lm, rm, bm in meas[k]:
                state, P, rej = update(state, P, lm, rm, bm, gated=(mode == "ekf"))
                rejected += 1 if rej else 0
    return trace, rejected

def rms_endpoint(trues, trace):
    se = sum((trace[k][0]-trues[k][0])**2 + (trace[k][1]-trues[k][1])**2
             for k in range(STEPS))
    end = math.hypot(trace[-1][0]-trues[-1][0], trace[-1][1]-trues[-1][1])
    return math.sqrt(se / STEPS), end

SCENARIOS = [
    ("nominal", 11, False, None, ["ekf", "dead_reckoning", "gps_only"]),
    ("landmark_dropout", 22, False, (40.0, 80.0), ["ekf", "dead_reckoning"]),
    ("outliers", 33, True, None, ["ekf", "ekf_ungated"]),
]

def main():
    print(f"[LAP {time.time()-T0:5.1f}s] ekf-localization start - EKF vs dead reckoning vs GPS-only")
    results, traces = {}, {}
    for name, seed, outlier, dropout, arms in SCENARIOS:
        trues, odom, gps, meas = gen_streams(seed, outlier)
        traces[name] = {"true": [[round(p[0], 4), round(p[1], 4)] for p in trues]}
        results[name] = {}
        for arm in arms:
            trace, rejected = run_arm(trues, odom, gps, meas, arm, dropout)
            rms, end = rms_endpoint(trues, trace)
            traces[name][arm] = trace
            results[name][arm] = {"rms_m": round(rms, 4), "endpoint_m": round(end, 4),
                                  "gate_rejected": rejected}
            print(f"[LAP {time.time()-T0:5.1f}s] {name} {arm} rms={rms:.3f} "
                  f"endpoint={end:.3f} rejected={rejected}")
    n, d, o = results["nominal"], results["landmark_dropout"], results["outliers"]
    bars = {
        "ekf_rms_lt_0p5_nominal": n["ekf"]["rms_m"] < 0.5,
        "ekf_rms_lt_dead_reckoning_nominal": n["ekf"]["rms_m"] < n["dead_reckoning"]["rms_m"],
        "ekf_rms_lt_gps_only_nominal": n["ekf"]["rms_m"] < n["gps_only"]["rms_m"],
        "dropout_ekf_rms_lt_dead_reckoning": d["ekf"]["rms_m"] < d["dead_reckoning"]["rms_m"],
        "dropout_ekf_endpoint_lt_1m": d["ekf"]["endpoint_m"] < 1.0,
        "gated_rms_lt_0p5_outliers": o["ekf"]["rms_m"] < 0.5,
        "gated_rms_lt_ungated_outliers": o["ekf"]["rms_m"] < o["ekf_ungated"]["rms_m"],
        "gate_rejected_some_outliers": o["ekf"]["gate_rejected"] > 0,
    }
    # Independent checker: recount RMS/endpoint from exported rounded traces only.
    checker_ok = True
    for name, seed, outlier, dropout, arms in SCENARIOS:
        tr = traces[name]["true"]
        for arm in arms:
            trace = traces[name][arm]
            se = sum((trace[k][0]-tr[k][0])**2 + (trace[k][1]-tr[k][1])**2
                     for k in range(len(tr)))
            rms = math.sqrt(se / len(tr))
            end = math.hypot(trace[-1][0]-tr[-1][0], trace[-1][1]-tr[-1][1])
            if abs(rms - results[name][arm]["rms_m"]) > 0.01: checker_ok = False
            if abs(end - results[name][arm]["endpoint_m"]) > 0.01: checker_ok = False
    bars["checker_recount_ok"] = checker_ok
    prediction_pass = all(bars.values())
    print("bars:", bars)
    print(f"prediction_pass: {prediction_pass} checker_pass: {checker_ok}")
    out = {"build": "ekf-localization dec21", "results": results, "bars": bars,
           "prediction_pass": prediction_pass, "checker_pass": checker_ok,
           "traces": traces,
           "fence": "Synthetic 2D, known landmark map, chosen noise/bias/seeds, homemade EKF; "
                    "no sensor/hardware/standards claim; adds no study, 36/50 unchanged."}
    with open("ekf-localization-results-dec21.json", "w", encoding="utf-8") as f:
        json.dump(out, f)
    print("Wrote ekf-localization-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
