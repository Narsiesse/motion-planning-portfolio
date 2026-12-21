#!/usr/bin/env python3
"""SITL transfer: same pure-pursuit controller, ideal direct interface vs
software-in-the-loop interface (command delay, actuator rate limit + lag,
10 Hz noisy feedback, dropouts, link loss). Mitigation = state prediction
forward by delay+age, gain derate, longer lookahead, speed cap, watchdog stop
on stale feedback. Pure stdlib. Synthetic SITL, chosen impairments,
no hardware/vehicle/HIL claim. Desk-chosen parameters; seat = reproduction."""
import json, math, random

DT = 0.02; T = 80.0; L = 3.8; X_GOAL = 140.0; STEER_RATE = 0.6
def y_ref(x): return 3.0 * math.sin(x / 20.0)

def simulate(delay=0.0, noise=0.0, windows=(), mitigated=False, sitl=True, seed=7):
    rng = random.Random(seed)
    x = y = th = v = 0.0; delta = 0.0; a_act = 0.0
    queue = []; fb = None; fb_t = -9.0; next_fb = 0.0
    watchdog = 0; was_stale = False; blind = 0.0
    max_ct = max_lat = max_drate = 0.0; trace = []; delays = []
    steer_rate = STEER_RATE if sitl else 99.0
    jerk = 2.5 if sitl else 99.0; tau = 0.12 if sitl else 0.0
    cruise = 4.2 if mitigated else 5.0; t = 0.0
    for i in range(int(T / DT)):
        t = i * DT
        if t >= next_fb - 1e-9:  # 10 Hz feedback, frozen during dropout windows
            next_fb += 0.1
            if not any(a < t < b for a, b in windows):
                fb = (x + rng.gauss(0, noise), y + rng.gauss(0, noise),
                      th + rng.gauss(0, noise * 0.3), v); fb_t = t
        if fb is None: fb = (x, y, th, v); fb_t = t
        age = t - fb_t; fx, fy, fth, fv = fb
        if mitigated:  # predict state forward by command delay + feedback age
            h = delay + age
            fx += fv * math.cos(fth) * h; fy += fv * math.sin(fth) * h
        stale = age > 0.45
        if stale and not was_stale and mitigated: watchdog += 1
        was_stale = stale
        la = 6.0 if mitigated else 4.5
        xl = fx + la; yl = y_ref(xl)
        alpha = math.atan2(yl - fy, max(1.0, xl - fx)) - fth
        gain = 0.75 if mitigated else 1.0
        delta_cmd = max(-0.5, min(0.5, gain * math.atan2(2 * L * math.sin(alpha), la)))
        v_tgt = min(cruise, math.sqrt(max(0.0, 2 * 1.0 * max(0.0, X_GOAL - fx))))
        if mitigated and age > 0.25: v_tgt = min(v_tgt, 1.0)
        if mitigated and stale: v_tgt = 0.0  # watchdog stop
        a_cmd = max(-2.5, min(1.8, 1.2 * (v_tgt - fv)))
        queue.append((t + delay, delta_cmd, a_cmd, t))
        due = [c for c in queue if c[0] <= t + 1e-9]
        if due:
            _, dc, ac, issued = due[-1]; delays.append(t - issued)
            queue = [c for c in queue if c[0] > t + 1e-9]
        else:
            dc, ac = delta, a_act
        dd = (dc - delta) * (DT / (tau + DT)) if tau > 0 else dc - delta
        dd = max(-steer_rate * DT, min(steer_rate * DT, dd))
        delta += dd; max_drate = max(max_drate, abs(dd) / DT)
        a_act += max(-jerk * DT, min(jerk * DT, ac - a_act))
        yaw = v / L * math.tan(delta) if v > 0.05 else 0.0
        v = max(0.0, v + a_act * DT); th += yaw * DT
        x += v * math.cos(th) * DT; y += v * math.sin(th) * DT
        if age > 0.45: blind += v * DT  # distance travelled on stale feedback
        max_lat = max(max_lat, abs(v * yaw))
        max_ct = max(max_ct, abs(y - y_ref(x)))
        if i % 5 == 0:
            trace.append([round(t, 2), round(x, 3), round(y, 3), round(v, 3),
                          round(delta, 4), round(age, 2)])
        if x >= X_GOAL - 0.5 and v < 0.15: break
    return dict(final_x=round(x, 3), final_y=round(y, 3), reached=x >= X_GOAL - 2.0,
                stopped=v < 0.15, max_crosstrack_m=round(max_ct, 3),
                max_lat_accel=round(max_lat, 3), time_s=round(t, 2),
                watchdog_events=watchdog, blind_m=round(blind, 2),
                mean_cmd_delay_s=round(sum(delays) / max(1, len(delays)), 3),
                max_steer_rate=round(max_drate, 3), trace=trace)

ARMS = {
    "ideal_direct":            dict(sitl=False),
    "sitl_nominal":            dict(delay=0.12, noise=0.03),
    "sitl_degraded_unmitigated": dict(delay=0.36, noise=0.10,
                                      windows=((8.0, 8.7), (16.0, 16.5))),
    "sitl_degraded_mitigated":   dict(delay=0.36, noise=0.10, mitigated=True,
                                      windows=((8.0, 8.7), (16.0, 16.5))),
    "sitl_linkloss_unmitigated": dict(delay=0.12, noise=0.03,
                                      windows=((14.0, 17.0),)),
    "sitl_linkloss_mitigated":   dict(delay=0.12, noise=0.03, mitigated=True,
                                      windows=((14.0, 17.0),)),
}

def checker(arms):
    """Independent recount from traces: crosstrack, blind distance, steer rate."""
    ok = True; recount = {}
    for name, r in arms.items():
        ct = max(abs(row[2] - y_ref(row[1])) for row in r["trace"])
        blind = sum(row[3] * 0.1 for row in r["trace"] if row[5] > 0.45)
        rate = max(abs(r["trace"][k + 1][4] - r["trace"][k][4]) / 0.1
                   for k in range(len(r["trace"]) - 1))
        recount[name] = dict(ct=round(ct, 3), blind_m=round(blind, 2),
                             steer_rate=round(rate, 3))
        ok &= ct <= r["max_crosstrack_m"] + 0.05
        ok &= abs(blind - r["blind_m"]) <= 0.6
        if name != "ideal_direct": ok &= rate <= STEER_RATE + 0.05
    return ok, recount

def main():
    arms = {name: simulate(**kw) for name, kw in ARMS.items()}
    chk_ok, recount = checker(arms)
    a = arms
    bars = {
        "ideal_reaches_stops_ct_lt_1m":
            a["ideal_direct"]["reached"] and a["ideal_direct"]["stopped"]
            and a["ideal_direct"]["max_crosstrack_m"] < 1.0,
        "sitl_nominal_reaches_stops_ct_lt_1p5m":
            a["sitl_nominal"]["reached"] and a["sitl_nominal"]["stopped"]
            and a["sitl_nominal"]["max_crosstrack_m"] < 1.5,
        "cmd_delay_measured_in_loop":
            abs(a["sitl_nominal"]["mean_cmd_delay_s"] - 0.12) <= 0.03
            and abs(a["sitl_degraded_unmitigated"]["mean_cmd_delay_s"] - 0.36) <= 0.03,
        "actuator_rate_respected_sitl":
            all(a[n]["max_steer_rate"] <= STEER_RATE + 0.01
                for n in a if n != "ideal_direct"),
        "degraded_unmitigated_ct_gt_3x_nominal":
            a["sitl_degraded_unmitigated"]["max_crosstrack_m"]
            > 3 * a["sitl_nominal"]["max_crosstrack_m"],
        "degraded_mitigated_recovers":
            a["sitl_degraded_mitigated"]["max_crosstrack_m"]
            < a["sitl_degraded_unmitigated"]["max_crosstrack_m"]
            and a["sitl_degraded_mitigated"]["max_crosstrack_m"] < 1.5
            and a["sitl_degraded_mitigated"]["reached"]
            and a["sitl_degraded_mitigated"]["stopped"],
        "linkloss_mitigated_blind_lt_unmitigated":
            a["sitl_linkloss_mitigated"]["blind_m"]
            < a["sitl_linkloss_unmitigated"]["blind_m"],
        "linkloss_watchdog_stops_and_resumes":
            a["sitl_linkloss_mitigated"]["watchdog_events"] >= 1
            and a["sitl_linkloss_mitigated"]["reached"]
            and a["sitl_linkloss_mitigated"]["stopped"],
        "checker_recount_ok": chk_ok,
    }
    out = dict(status="OK" if all(bars.values()) else "BAR_MISS",
               arms={n: {k: v for k, v in r.items() if k != "trace"}
                     for n, r in arms.items()},
               checker_recount=recount, bars=bars,
               checker_pass=chk_ok, prediction_pass=all(bars.values()),
               fence="synthetic SITL, chosen impairments, no hardware/HIL claim")
    for n, r in out["arms"].items(): print(n, r)
    print("bars:", bars)
    print("prediction_pass:", out["prediction_pass"], "checker_pass:", chk_ok)
    with open("sitl-transfer-results-dec21.json", "w") as f:
        json.dump(out, f, indent=2)
    print("Wrote sitl-transfer-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
