"""Particle filter localization (3050 seat pack, dec21).

Synthetic 2D: robot drives a square loop, odometry has a scale error and a
yaw bias, 8 known asymmetric landmarks give noisy range-only measurements.
Four arms on shared noise streams per seed (5 seeds, paired):
  dead_reckoning   odometry only, drifts
  pf50             particle filter, 50 particles, tracked init
  pf500            particle filter, 500 particles, tracked init
  pf2000_global    particle filter, 2000 particles spread over the whole
                   40x40 m map (global localization, no starting pose),
                   with roughening jitter + 5% uniform injection on resample
Pure stdlib, no installs. Writes particle-filter-results-dec21.json.
"""
import json
import math
import random
import time

T0 = time.time()
LANDMARKS = [(2, 3), (38, 6), (6, 37), (35, 34),
             (21, 2), (17, 39), (3, 19), (39, 23)]  # asymmetric on purpose
WAYPOINTS = [(35, 5), (35, 35), (5, 35), (5, 5), (35, 5)]
DT = 0.5            # s per step
V_TRUE = 1.2        # m/s
STEPS = 160         # 80 s
SEEDS = [11, 22, 33, 44, 55]
RANGE_SIGMA = 0.25  # measurement noise, m
FILTER_SIGMA = 0.5  # likelihood sigma used by the filter (inflated, see PREDICTION.md)
LATE_FROM = 60      # global arm judged on steps >= 60 (after convergence)


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def generate(seed):
    """True trajectory + biased noisy odometry + noisy landmark ranges."""
    rng = random.Random(seed)
    x, y, th = 5.0, 5.0, 0.0
    wi = 0
    true, odom, meas = [], [], []
    for _ in range(STEPS):
        true.append((x, y, th))
        meas.append([math.hypot(x - lx, y - ly) + rng.gauss(0, RANGE_SIGMA)
                     for lx, ly in LANDMARKS])
        tx, ty = WAYPOINTS[wi]
        if math.hypot(tx - x, ty - y) < 1.0 and wi < len(WAYPOINTS) - 1:
            wi += 1
            tx, ty = WAYPOINTS[wi]
        herr = wrap(math.atan2(ty - y, tx - x) - th)
        omega = max(-0.4, min(0.4, 1.5 * herr))
        # odometry the robot believes: 2% fast, +0.006 rad/s yaw bias, noise
        odom.append((V_TRUE * 1.02 + rng.gauss(0, 0.06),
                     omega + 0.006 + rng.gauss(0, 0.02)))
        x += V_TRUE * math.cos(th) * DT
        y += V_TRUE * math.sin(th) * DT
        th = wrap(th + omega * DT)
    return true, odom, meas


def run_dead_reckoning(true, odom):
    x, y, th = true[0]
    est = []
    for v, omega in odom:
        est.append((x, y))
        x += v * math.cos(th) * DT
        y += v * math.sin(th) * DT
        th = wrap(th + omega * DT)
    return est


def run_particle_filter(true, odom, meas, n, seed, global_init):
    rng = random.Random(seed * 1000 + n + (7 if global_init else 0))
    if global_init:
        particles = [[rng.uniform(0, 40), rng.uniform(0, 40),
                      rng.uniform(-math.pi, math.pi)] for _ in range(n)]
    else:
        particles = [[true[0][0] + rng.gauss(0, 0.5),
                      true[0][1] + rng.gauss(0, 0.5),
                      true[0][2] + rng.gauss(0, 0.1)] for _ in range(n)]
    weights = [1.0 / n] * n
    est = []
    ess_min = float(n)
    resamples = 0
    inv = 1.0 / (2 * FILTER_SIGMA * FILTER_SIGMA)
    for s in range(STEPS):
        # weight each particle by how well its predicted ranges match
        logw = []
        for i, p in enumerate(particles):
            ll = 0.0
            for (lx, ly), z in zip(LANDMARKS, meas[s]):
                d = math.hypot(p[0] - lx, p[1] - ly) - z
                ll -= d * d * inv
            logw.append(math.log(weights[i] + 1e-300) + ll)
        m = max(logw)
        weights = [math.exp(v - m) for v in logw]
        tot = sum(weights)
        weights = [w / tot for w in weights]
        est.append((sum(w * p[0] for w, p in zip(weights, particles)),
                    sum(w * p[1] for w, p in zip(weights, particles))))
        ess = 1.0 / sum(w * w for w in weights)  # effective sample size
        ess_min = min(ess_min, ess)
        if ess < n / 2:  # degeneracy: systematic resample
            resamples += 1
            start = rng.random() / n
            cum = weights[0]
            idx = 0
            new_particles = []
            for k in range(n):
                u = start + k / n
                while u > cum and idx < n - 1:
                    idx += 1
                    cum += weights[idx]
                new_particles.append(list(particles[idx]))
            particles = new_particles
            weights = [1.0 / n] * n
            if global_init:
                # roughening + injection so a wrong early mode cannot lock in
                for p in particles:
                    p[0] += rng.gauss(0, 0.2)
                    p[1] += rng.gauss(0, 0.2)
                    p[2] = wrap(p[2] + rng.gauss(0, 0.08))
                for _ in range(n // 20):
                    particles[rng.randrange(n)] = [
                        rng.uniform(0, 40), rng.uniform(0, 40),
                        rng.uniform(-math.pi, math.pi)]
        if s < STEPS - 1:  # propagate with noisy odometry (motion model)
            v, omega = odom[s]
            for p in particles:
                vv = v + rng.gauss(0, 0.08)
                oo = omega + rng.gauss(0, 0.03)
                p[0] += vv * math.cos(p[2]) * DT
                p[1] += vv * math.sin(p[2]) * DT
                p[2] = wrap(p[2] + oo * DT)
    return est, ess_min, resamples


def error_stats(true, est):
    errs = [math.hypot(t[0] - e[0], t[1] - e[1]) for t, e in zip(true, est)]
    late = errs[LATE_FROM:]
    return {
        "rms_m": round(math.sqrt(sum(e * e for e in errs) / len(errs)), 3),
        "late_rms_m": round(math.sqrt(sum(e * e for e in late) / len(late)), 3),
        "final_m": round(errs[-1], 3),
        "max_m": round(max(errs), 3),
    }


ARMS = [("dead_reckoning", None, False), ("pf50", 50, False),
        ("pf500", 500, False), ("pf2000_global", 2000, True)]

results = {}
for seed in SEEDS:
    true, odom, meas = generate(seed)
    entry = {"true_xy": [[round(t[0], 3), round(t[1], 3)] for t in true],
             "arms": {}}
    for name, n, global_init in ARMS:
        if n is None:
            est = run_dead_reckoning(true, odom)
            extra = {}
        else:
            est, ess_min, resamples = run_particle_filter(
                true, odom, meas, n, seed, global_init)
            extra = {"ess_min": round(ess_min, 1), "resamples": resamples}
        stats = error_stats(true, est)
        stats.update(extra)
        stats["est_xy"] = [[round(e[0], 3), round(e[1], 3)] for e in est]
        entry["arms"][name] = stats
        print("[LAP %5.1fs] seed=%d %-14s rms=%s late_rms=%s final=%s %s" % (
            time.time() - T0, seed, name, stats["rms_m"],
            stats["late_rms_m"], stats["final_m"],
            ("ess_min=%s resamples=%d" % (extra["ess_min"], extra["resamples"]))
            if extra else ""), flush=True)
    results[str(seed)] = entry

# Independent checker: recount every stat from the exported rounded traces only.
checker_ok = True
for entry in results.values():
    true_xy = entry["true_xy"]
    for stats in entry["arms"].values():
        recount = error_stats(true_xy, stats["est_xy"])
        for key in ("rms_m", "late_rms_m", "final_m", "max_m"):
            if abs(recount[key] - stats[key]) > 0.002:
                checker_ok = False


def mean_stat(arm, key):
    vals = [results[str(s)]["arms"][arm][key] for s in SEEDS]
    return round(sum(vals) / len(vals), 3)


summary = {arm: {key: mean_stat(arm, key)
                 for key in ("rms_m", "late_rms_m", "final_m", "max_m")}
           for arm, _, _ in ARMS}
print("summary (mean over %d seeds):" % len(SEEDS), json.dumps(summary))

bars = {
    "dead_reckoning_drifts_mean_rms_gt_2m":
        summary["dead_reckoning"]["rms_m"] > 2.0,
    "pf500_mean_rms_lt_0p3m": summary["pf500"]["rms_m"] < 0.3,
    "pf500_mean_rms_lt_dead_reckoning_over_10":
        summary["pf500"]["rms_m"] < summary["dead_reckoning"]["rms_m"] / 10,
    "pf50_mean_rms_gt_pf500_contrast":
        summary["pf50"]["rms_m"] > summary["pf500"]["rms_m"],
    "pf50_still_works_mean_rms_lt_0p4m": summary["pf50"]["rms_m"] < 0.4,
    "global_every_seed_late_rms_lt_0p4m": all(
        results[str(s)]["arms"]["pf2000_global"]["late_rms_m"] < 0.4
        for s in SEEDS),
    "global_mean_late_rms_lt_0p25m":
        summary["pf2000_global"]["late_rms_m"] < 0.25,
    "global_every_seed_final_lt_0p5m": all(
        results[str(s)]["arms"]["pf2000_global"]["final_m"] < 0.5
        for s in SEEDS),
    "pf500_resampling_fired_every_seed": all(
        results[str(s)]["arms"]["pf500"]["resamples"] > 0
        and results[str(s)]["arms"]["pf500"]["ess_min"] < 250
        for s in SEEDS),
    "checker_recount_ok": checker_ok,
}
prediction_pass = all(bars.values())
print("bars:", bars)
print("prediction_pass:", prediction_pass, "checker_pass:", checker_ok)

out = {
    "build": "particle-filter localization dec21",
    "setup": {
        "landmarks": LANDMARKS, "waypoints": WAYPOINTS, "dt_s": DT,
        "v_true_mps": V_TRUE, "steps": STEPS, "seeds": SEEDS,
        "range_sigma_m": RANGE_SIGMA, "filter_sigma_m": FILTER_SIGMA,
        "odom": "2% fast, +0.006 rad/s yaw bias, v noise 0.06, omega noise 0.02",
        "late_from_step": LATE_FROM,
    },
    "summary_mean_over_seeds": summary,
    "results": results,
    "bars": bars,
    "prediction_pass": prediction_pass,
    "checker_pass": checker_ok,
    "fence": "Synthetic 2D, known asymmetric landmark map, range-only "
             "measurements, chosen noise/bias/seeds, homemade particle "
             "filter; no sensor/hardware/standards claim; adds no study, "
             "36/50 unchanged.",
}
with open("particle-filter-results-dec21.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print("Wrote particle-filter-results-dec21.json - send this file back.")
