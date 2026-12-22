"""Toy prediction module - forecast a moving obstacle, plan under it.
Seat: 3050 Windows. Prediction registered Dec 20 2026 BEFORE seat
run: PREDICTION.md. No company names; generic degraded-condition /
planning-under-uncertainty study.

Module: alpha-beta tracker (alpha=0.6, beta=0.3) on noisy actor
observations (sigma_obs=0.15 cell, seeded), constant-velocity
forecast of the next H=4 states, uncertainty sigma_h =
sqrt(sigma_obs^2 + (h*sigma_v)^2), sigma_v=0.15 cell/step.
Planner: ego gate->B7 replans A* every step; prediction arm blocks
the forecast tube (disc radius ceil(2*sigma_h) around each forecast
cell) plus the actor's current 3x3 ring; reactive arm blocks only
the current ring. Ego may start inside the tube and plan out of it
(waiting inside a forecast tube lets the actor drive into a waiting
ego - the safety-buffer lesson); wait only if no path exists.
True actor pose is checker-only for grading; the planner sees
observations/forecasts only. Deterministic, pure stdlib.
Writes prediction-results.json."""
import json, math, platform, random, sys
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

H = 4; SIG_OBS = 0.15; SIG_V = 0.15; ALPHA = 0.6; BETA = 0.3; WARM = 5
MAX_STEPS = 400; SEED = 20261220

def make_path(kind):
    """Actor truth (checker-only). 1 cell/step, then parked."""
    pts = [(35, 2)]; x, y = 35, 2
    if kind == "straight":
        while y < 33: y += 1; pts.append((x, y))
    elif kind == "turn":
        while y < 24: y += 1; pts.append((x, y))
        while x < 47: x += 1; pts.append((x, y))
        while y < 33: y += 1; pts.append((x, y))
    return pts

def ring3(c):
    return {(c[0]+dx, c[1]+dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}

def disc(c, r):
    return {(c[0]+dx, c[1]+dy) for dx in range(-r, r+1)
            for dy in range(-r, r+1) if math.hypot(dx, dy) <= r + 0.01}

def sigma_h(h):
    return math.sqrt(SIG_OBS**2 + (h * SIG_V)**2)

def run(kind, mode):
    path_true = make_path(kind)
    actor_at = lambda t: path_true[min(t, len(path_true) - 1)]
    rng = random.Random(SEED)
    ego = START; waits = 0; replans = 0
    px = py = vx = vy = None
    trace = []; forecasts = []
    for t in range(MAX_STEPS):
        actor = actor_at(t)
        obs = (actor[0] + rng.gauss(0, SIG_OBS),
               actor[1] + rng.gauss(0, SIG_OBS))
        if px is None:
            px, py = obs; vx = vy = 0.0
        else:
            px += vx; py += vy
            rx, ry = obs[0] - px, obs[1] - py
            px += ALPHA * rx; py += ALPHA * ry
            vx += BETA * rx; vy += BETA * ry
        blocked = set(BLOCKED) | ring3(actor)
        if mode == "prediction":
            for h in range(1, H + 1):
                fx, fy = px + vx * h, py + vy * h
                blocked |= disc((round(fx), round(fy)),
                                max(1, math.ceil(2 * sigma_h(h))))
                # Score forecasts only after tracker warm-up and only
                # while the actor is still moving at t+h (a parked
                # actor ends the track; scoring past it would grade
                # the parking, not the forecast).
                if t >= WARM and t + h < len(path_true):
                    forecasts.append({"t": t, "h": h,
                                      "fx": round(fx, 4), "fy": round(fy, 4),
                                      "sigma": round(sigma_h(h), 4)})
        plan_blocked = blocked - {ego}
        path, cost, _ = astar(plan_blocked, ego, B7); replans += 1
        if not path:
            waits += 1; nxt = ego
        else:
            ok, reasons, _ = check_path(plan_blocked, path, ego, B7)
            assert ok, reasons
            nxt = path[1] if len(path) > 1 else ego
        trace.append({"t": t, "ego": list(ego), "ego_next": list(nxt),
                      "actor": list(actor), "actor_next": list(actor_at(t + 1))})
        ego = nxt
        if ego == B7:
            break
    return {"kind": kind, "mode": mode, "reached": ego == B7,
            "waits": waits, "replans": replans,
            "trace": trace, "forecasts": forecasts,
            "actor_path": [list(p) for p in path_true]}

def check_arm(arm):
    """Independent checker: recompute collisions, static hits, min
    distance, steps from the trace alone. Swap-crossing counts."""
    coll = 0; static = 0; min_d = 1e9
    for s in arm["trace"]:
        ego = tuple(s["ego_next"]); prev = tuple(s["ego"])
        actor = tuple(s["actor"]); an = tuple(s["actor_next"])
        if ego == actor or ego == an or (prev == an and ego == actor):
            coll += 1
        if ego in BLOCKED:
            static += 1
        d = min(math.hypot(ego[0]-actor[0], ego[1]-actor[1]),
                math.hypot(ego[0]-an[0], ego[1]-an[1]))
        min_d = min(min_d, d)
    return {"steps": len(arm["trace"]), "collisions": coll,
            "static_blocked_hits": static, "min_ego_actor_m": round(min_d, 2)}

def check_forecasts(arm):
    """Independent checker: forecast error + 2-sigma coverage per
    horizon, recomputed from recorded forecasts vs true actor path."""
    path_true = [tuple(p) for p in arm["actor_path"]]
    errs = {h: [] for h in range(1, H + 1)}
    cover = {h: [0, 0] for h in range(1, H + 1)}
    for f in arm["forecasts"]:
        true = path_true[f["t"] + f["h"]]
        e = math.hypot(f["fx"] - true[0], f["fy"] - true[1])
        errs[f["h"]].append(e); cover[f["h"]][1] += 1
        if e <= 2 * f["sigma"]:
            cover[f["h"]][0] += 1
    return {
        "err_mean_cells": {str(h): round(sum(v)/len(v), 3) for h, v in errs.items()},
        "err_max_cells": {str(h): round(max(v), 2) for h, v in errs.items()},
        "coverage_2sigma": {str(h): round(c[0]/c[1], 3) for h, c in cover.items()},
        "forecasts_scored": {str(h): len(v) for h, v in errs.items()},
    }

arms = {}
for kind in ("straight", "turn"):
    for mode in ("reactive", "prediction"):
        arm = run(kind, mode)
        arm["checker"] = check_arm(arm)
        if mode == "prediction":
            arm["forecast_checker"] = check_forecasts(arm)
        arms[f"{kind}_{mode}"] = arm

sp = arms["straight_prediction"]; sr = arms["straight_reactive"]
tp = arms["turn_prediction"]
sf = sp["forecast_checker"]; tf = tp["forecast_checker"]

bars = {
    "all_arms_reach_b7": all(a["reached"] for a in arms.values()),
    "zero_collisions_all_arms": all(a["checker"]["collisions"] == 0 for a in arms.values()),
    "zero_static_hits_all_arms": all(a["checker"]["static_blocked_hits"] == 0 for a in arms.values()),
    "straight_prediction_min_dist_ge_2m": sp["checker"]["min_ego_actor_m"] >= 2.0,
    "straight_prediction_min_dist_gt_reactive":
        sp["checker"]["min_ego_actor_m"] > sr["checker"]["min_ego_actor_m"],
    "straight_prediction_steps_le_reactive_plus_10":
        sp["checker"]["steps"] <= sr["checker"]["steps"] + 10,
    "straight_err_mean_h1_le_0p35": sf["err_mean_cells"]["1"] <= 0.35,
    "straight_err_mean_h4_le_0p70": sf["err_mean_cells"]["4"] <= 0.70,
    "straight_err_max_h4_le_1p25": sf["err_max_cells"]["4"] <= 1.25,
    "straight_coverage_2sigma_ge_0p85_all_h":
        all(v >= 0.85 for v in sf["coverage_2sigma"].values()),
    "turn_err_mean_h4_ge_2x_straight":
        tf["err_mean_cells"]["4"] >= 2 * sf["err_mean_cells"]["4"],
    "turn_coverage_h4_le_0p80": tf["coverage_2sigma"]["4"] <= 0.80,
}
prediction_pass = all(bars.values())
checker_pass = prediction_pass  # every bar above is checker-recomputed

summary = {k: {"reached": a["reached"], "waits": a["waits"],
               "replans": a["replans"], **a["checker"],
               **({"forecast": a["forecast_checker"]} if "forecast_checker" in a else {})}
           for k, a in arms.items()}

res = {
    "build": "toy prediction module: alpha-beta tracker + constant-velocity "
             "forecast + uncertainty tube, planner replans under it",
    "target_seat": "3050",
    "python": platform.python_version(),
    "platform": platform.platform(),
    "params": {"horizon_steps": H, "sigma_obs_cells": SIG_OBS,
               "sigma_v_cells_per_step": SIG_V, "alpha": ALPHA, "beta": BETA,
               "warmup_steps_excluded": WARM, "seed": SEED,
               "ego": "gate (10,35) -> B7 (63,1), A* replan every step",
               "actor_straight": "x=35 northbound y2->33, 1 cell/step, then parked",
               "actor_turn": "x=35 northbound y2->24, east to x=47, north to y=33, parked"},
    "summary": summary,
    "bars": bars,
    "prediction_pass": prediction_pass,
    "checker_pass": checker_pass,
    "fence": "Grid simulation, one actor, chosen noise/uncertainty values, "
             "constant-velocity forecast only. Process evidence for "
             "planning under uncertainty, not hardware/field/equivalence.",
    "next_iteration": "Maneuver-aware forecast: inflate sigma on tracker "
                      "residual spikes so the turn case covers; then "
                      "multi-actor.",
    "arms": arms,
}
out = Path(__file__).resolve().parent / "prediction-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(summary, indent=2))
print("bars:", bars)
print("prediction_pass:", prediction_pass, "checker_pass:", checker_pass)
print("Wrote prediction-results.json - send this file back.")
sys.exit(0 if checker_pass else 1)
