import json, math, time

# Curvature-aware speed profile vs constant-speed arm.
# Path: straights and constant-radius curves, sampled every ds metres.
# v_limit(s) = min(v_max, sqrt(a_lat_max / |kappa(s)|))
# Forward pass enforces accel limit, backward pass enforces decel limit,
# start and end speed zero. Checker recounts from exported rounded speeds.

DS = 0.5
V_MAX = 5.0
A_ACCEL = 1.2
A_DECEL = 1.8
A_LAT = 1.5
CONST_V = 1.5  # safe everywhere incl tightest curve, but slow on straights

# (length_m, radius_m or None for straight)
SEGMENTS = [(60.0, None), (31.4, 10.0), (80.0, None), (23.6, 6.0),
            (70.0, None), (47.1, 15.0), (50.0, None)]

def build_samples():
    kappa = []
    for length, radius in SEGMENTS:
        n = int(round(length / DS))
        k = 0.0 if radius is None else 1.0 / radius
        kappa.extend([k] * n)
    return kappa

def profile(kappa):
    n = len(kappa)
    vlim = [V_MAX if k == 0 else min(V_MAX, math.sqrt(A_LAT / k)) for k in kappa]
    v = vlim[:]
    v[0] = 0.0
    for i in range(1, n):  # forward accel
        v[i] = min(v[i], math.sqrt(v[i-1]**2 + 2 * A_ACCEL * DS))
    v[-1] = 0.0
    for i in range(n - 2, -1, -1):  # backward decel
        v[i] = min(v[i], math.sqrt(v[i+1]**2 + 2 * A_DECEL * DS))
    return v, vlim

def travel_time(v):
    t = 0.0
    for i in range(len(v) - 1):
        avg = 0.5 * (v[i] + v[i+1])
        if avg > 1e-9:
            t += DS / avg
    return t

def main():
    t0 = time.time()
    print("[LAP 0.0s] speed-profile start - curvature-aware vs constant", flush=True)
    kappa = build_samples()
    v, vlim = profile(kappa)
    total_m = len(kappa) * DS
    t_prof = travel_time(v)
    t_const = total_m / CONST_V
    # violations recounted on full precision
    lat_viol = sum(1 for i in range(len(v)) if kappa[i] > 0 and v[i]**2 * kappa[i] > A_LAT + 1e-9)
    accel_viol = sum(1 for i in range(1, len(v)) if v[i]**2 - v[i-1]**2 > 2 * A_ACCEL * DS + 1e-9)
    decel_viol = sum(1 for i in range(1, len(v)) if v[i-1]**2 - v[i]**2 > 2 * A_DECEL * DS + 1e-9)
    vmax_seen = max(v)
    tight_v = min(v[i] for i in range(len(v)) if kappa[i] > 0.16)  # R=6 curve
    print(f"[LAP {time.time()-t0:.1f}s] path={total_m:.1f}m profile_time={t_prof:.1f}s const_time={t_const:.1f}s vmax={vmax_seen:.2f} tight_curve_v={tight_v:.2f}", flush=True)
    print(f"[LAP {time.time()-t0:.1f}s] violations lat={lat_viol} accel={accel_viol} decel={decel_viol} start_v={v[0]:.2f} end_v={v[-1]:.2f}", flush=True)

    exported = [round(x, 4) for x in v]
    # independent checker: recount from exported rounded speeds only
    c_lat = sum(1 for i in range(len(exported)) if kappa[i] > 0 and exported[i]**2 * kappa[i] > A_LAT + 0.01)
    c_acc = sum(1 for i in range(1, len(exported)) if exported[i]**2 - exported[i-1]**2 > 2 * A_ACCEL * DS + 0.01)
    c_dec = sum(1 for i in range(1, len(exported)) if exported[i-1]**2 - exported[i]**2 > 2 * A_DECEL * DS + 0.01)
    c_time = travel_time(exported)
    checker_ok = (c_lat == 0 and c_acc == 0 and c_dec == 0
                  and abs(c_time - t_prof) < 0.5 and exported[0] == 0.0 and exported[-1] == 0.0)

    bars = {
        "zero_lateral_violations": lat_viol == 0,
        "zero_accel_violations": accel_viol == 0,
        "zero_decel_violations": decel_viol == 0,
        "starts_and_stops_at_zero": v[0] == 0.0 and v[-1] == 0.0,
        "reaches_cruise_on_straight": vmax_seen >= 4.9,
        "slows_for_tight_curve": tight_v <= math.sqrt(A_LAT * 6.0) + 0.01,
        "faster_than_constant_arm": t_prof < 0.7 * t_const,
        "checker_recount_ok": checker_ok,
    }
    prediction_pass = all(bars.values())
    print("bars:", bars)
    print("prediction_pass:", prediction_pass, "checker_pass:", checker_ok)
    result = {
        "build": "speed-profile dec21",
        "path_m": round(total_m, 2),
        "profile_time_s": round(t_prof, 3),
        "constant_time_s": round(t_const, 3),
        "constant_v_mps": CONST_V,
        "v_max_seen_mps": round(vmax_seen, 3),
        "tight_curve_v_mps": round(tight_v, 3),
        "violations": {"lateral": lat_viol, "accel": accel_viol, "decel": decel_viol},
        "params": {"ds_m": DS, "v_max_mps": V_MAX, "a_accel": A_ACCEL,
                   "a_decel": A_DECEL, "a_lat_max": A_LAT},
        "bars": bars,
        "prediction_pass": prediction_pass,
        "checker_pass": checker_ok,
        "fence": "Synthetic 1-D path timing, chosen limits/curvatures, homemade forward-backward profile; no vehicle/hardware/standards claim; adds no study, 36/50 unchanged.",
    }
    with open("speed-profile-results-dec21.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
    print("Wrote speed-profile-results-dec21.json - send this file back.")

if __name__ == "__main__":
    main()
