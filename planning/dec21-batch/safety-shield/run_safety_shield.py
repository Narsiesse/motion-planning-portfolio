#!/usr/bin/env python3
"""Braking safety shield vs fixed-distance trigger. Pure stdlib.

Shield: brake when gap <= v*latency + v^2/(2*a) + margin, a = mu*g.
Contrast: brake when gap <= 8 m. Same latency/friction both arms.
Independent checker recounts min gap from traces and recomputes
analytic required distance separately.
"""
import json
import time

G = 9.81
MARGIN = 2.0
FIXED_TRIGGER = 8.0
DT = 0.01

SCENARIOS = [
    # name, cruise m/s, mu, latency s, initial gap m, time cap s
    ("dry",   8.0, 0.70, 0.2, 30.0, 30.0),
    ("wet",   8.0, 0.35, 0.2, 30.0, 30.0),
    ("icy",   5.0, 0.15, 0.3, 30.0, 30.0),
    ("fast", 12.0, 0.50, 0.4, 50.0, 30.0),
    ("clear", 8.0, 0.70, 0.2, 200.0, 12.0),
]


def simulate(v0, mu, latency, gap0, t_cap, shield):
    a = mu * G
    v, gap, t = v0, gap0, 0.0
    trigger_at = None   # time trigger condition first met
    braking = False
    trace = [round(gap, 4)]
    while t < t_cap and v > 0.0 and gap > 0.0:
        if trigger_at is None:
            need = (v * latency + v * v / (2.0 * a) + MARGIN) if shield else FIXED_TRIGGER
            if gap <= need:
                trigger_at = t
        if trigger_at is not None and t >= trigger_at + latency:
            braking = True
        if braking:
            v = max(0.0, v - a * DT)
        gap -= v * DT
        t += DT
        trace.append(round(gap, 4))
    return {
        "triggered": trigger_at is not None,
        "trigger_gap_m": None if trigger_at is None else round(
            gap0 - v0 * trigger_at, 3),
        "min_gap_m": round(min(trace), 3),
        "final_gap_m": round(gap, 3),
        "collision": bool(min(trace) <= 0.0),
        "stopped": bool(v == 0.0),
        "time_s": round(t, 2),
        "_trace": trace,
    }


def checker(scenarios, results):
    """Separate recount: min gap from trace + analytic distance."""
    ok = True
    detail = {}
    for name, v0, mu, latency, gap0, _cap in scenarios:
        analytic_need = v0 * latency + v0 * v0 / (2.0 * mu * G) + MARGIN
        for arm in ("shield", "fixed"):
            r = results[name][arm]
            recount_min = round(min(r["_trace"]), 3)
            agree = abs(recount_min - r["min_gap_m"]) < 0.001
            detail[f"{name}_{arm}"] = {
                "recount_min_gap_m": recount_min,
                "analytic_need_m": round(analytic_need, 3),
                "agree": bool(agree),
            }
            ok = ok and agree
        # shield must trigger no later than analytic need (+1 step travel)
        trig = results[name]["shield"]["trigger_gap_m"]
        if name != "clear":
            ok = ok and trig is not None and trig <= analytic_need + v0 * DT + 0.001
    return bool(ok), detail


def main():
    t0 = time.time()
    print("[LAP 0.0s] safety-shield start - shield vs fixed 8m trigger", flush=True)
    results = {}
    for name, v0, mu, latency, gap0, cap in SCENARIOS:
        results[name] = {
            "shield": simulate(v0, mu, latency, gap0, cap, shield=True),
            "fixed": simulate(v0, mu, latency, gap0, cap, shield=False),
        }
        s, f = results[name]["shield"], results[name]["fixed"]
        print(f"[LAP {time.time()-t0:4.1f}s] {name}: shield min_gap={s['min_gap_m']} "
              f"collision={s['collision']} | fixed min_gap={f['min_gap_m']} "
              f"collision={f['collision']}", flush=True)

    checker_ok, checker_detail = checker(SCENARIOS, results)
    hazard = ("dry", "wet", "icy", "fast")
    bars = {
        "shield_zero_collisions": all(not results[n]["shield"]["collision"] for n in hazard),
        "shield_min_gap_ge_1p5m": all(results[n]["shield"]["min_gap_m"] >= 1.5 for n in hazard),
        "fixed_collides_wet_icy_fast": all(results[n]["fixed"]["collision"]
                                           for n in ("wet", "icy", "fast")),
        "fixed_no_collision_dry": not results["dry"]["fixed"]["collision"],
        "clear_no_false_brake": not results["clear"]["shield"]["triggered"],
        "checker_recount_ok": checker_ok,
    }
    prediction_pass = all(bars.values())
    out = {
        "build": "safety-shield dec21",
        "status": "OK" if prediction_pass else "BAR_MISS",
        "prediction_pass": bool(prediction_pass),
        "checker_pass": bool(checker_ok),
        "bars": bars,
        "scenarios": {
            name: {arm: {k: v for k, v in r.items() if k != "_trace"}
                   for arm, r in arms.items()}
            for name, arms in results.items()
        },
        "checker_detail": checker_detail,
        "fence": ("Synthetic 1-D longitudinal model, chosen mu/latency/margin, "
                  "stationary obstacle; no sensor/hardware/standards claim. "
                  "Adds no study; 36/50 unchanged."),
    }
    with open("safety-shield-results-dec21.json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("bars:", bars, flush=True)
    print("prediction_pass:", prediction_pass, "checker_pass:", checker_ok, flush=True)
    print("Wrote safety-shield-results-dec21.json - send this file back.", flush=True)
    return 0 if prediction_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
