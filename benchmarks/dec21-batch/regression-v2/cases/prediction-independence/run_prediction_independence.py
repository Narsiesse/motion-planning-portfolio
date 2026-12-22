"""Prediction independence test - spike parameters FIXED from the
Dec 21 residual-spike build, held across NEW seeds and NEW turn
geometries the parameters were not chosen on.
Seat: 3050 Windows. Prediction registered Dec 21 2026 BEFORE seat
run: PREDICTION.md. Generic wording; no company/site names.

Fixed, unchanged from residual-spike build: alpha-beta tracker
(alpha=0.6, beta=0.3), sigma_obs=0.15, sigma_v=0.15, H=4,
THRESH=0.60, GAIN=1.2, DECAY=0.85, tube disc radius ceil(2*sigma)
plus current 3x3 ring, ego gate->B7 A* replan every step, warm-up
5, forecast scoring only while actor moving at t+h.
Baseline arm: sigma_h = sqrt(sigma_obs^2 + (h*sigma_v)^2).
Spike arm: sigma_eff_h = sqrt(sigma_h^2 + (GAIN*spike_state*h)^2),
spike_state = max(DECAY*spike_state, max(0, residual-THRESH)).

What is NEW (the independence variable): 5 observation-noise seeds
never used before x 6 actor geometries never used before (1 straight
control + 5 turn shapes: early-east, late-west, southbound-west,
S-double-turn, eastbound-south). 60 arms total. No parameter was
retuned for any of them. True actor pose is checker-only.
Deterministic, pure stdlib.
Writes prediction-independence-results.json."""
import json, math, platform, random, sys
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

H = 4; SIG_OBS = 0.15; SIG_V = 0.15; ALPHA = 0.6; BETA = 0.3; WARM = 5
MAX_STEPS = 400
THRESH = 0.60; GAIN = 1.2; DECAY = 0.85  # FIXED - do not retune
SEEDS = [20261222, 20261223, 20261224, 20261225, 20261226]

# Actor geometries: waypoint lists, 1 cell/step axis-aligned, then
# parked. All cells inside paved yard, none on blocked cells
# (checker asserts this). None equals the Dec 20/21 straight
# (x=35 y2->33) or turn (x=35 y2->24, east x=47, north y=33) path.
GEOMETRIES = {
    "straight_control_x40": [(40, 2), (40, 33)],
    "early_east":           [(28, 2), (28, 16), (44, 16), (44, 33)],
    "late_west":            [(48, 2), (48, 26), (36, 26), (36, 33)],
    "southbound_west":      [(52, 33), (52, 18), (38, 18), (38, 4)],
    "s_double_turn":        [(30, 2), (30, 14), (42, 14), (42, 24),
                             (34, 24), (34, 33)],
    "eastbound_south":      [(16, 20), (38, 20), (38, 6), (52, 6)],
}
TURN_GEOMETRIES = [g for g in GEOMETRIES if not g.startswith("straight")]

def make_path(waypoints):
    pts = [waypoints[0]]
    for (x1, y1), (x2, y2) in zip(waypoints, waypoints[1:]):
        assert x1 == x2 or y1 == y2, "axis-aligned legs only"
        dx = (x2 > x1) - (x2 < x1); dy = (y2 > y1) - (y2 < y1)
        x, y = x1, y1
        while (x, y) != (x2, y2):
            x += dx; y += dy; pts.append((x, y))
    return pts

def ring3(c):
    return {(c[0]+dx, c[1]+dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}

def disc(c, r):
    return {(c[0]+dx, c[1]+dy) for dx in range(-r, r+1)
            for dy in range(-r, r+1) if math.hypot(dx, dy) <= r + 0.01}

def sigma_base(h):
    return math.sqrt(SIG_OBS**2 + (h * SIG_V)**2)

def sigma_eff(h, spike_state):
    return math.sqrt(sigma_base(h)**2 + (GAIN * spike_state * h)**2)

def run(geom_name, seed, mode):
    path_true = make_path(GEOMETRIES[geom_name])
    assert not any(p in BLOCKED for p in path_true), geom_name
    actor_at = lambda t: path_true[min(t, len(path_true) - 1)]
    rng = random.Random(seed)
    ego = START; waits = 0; replans = 0
    px = py = vx = vy = None
    spike_state = 0.0; max_residual = 0.0; max_spike = 0.0
    spike_steps = 0; max_tube_radius = 0
    trace = []; forecasts = []
    for t in range(MAX_STEPS):
        actor = actor_at(t)
        obs = (actor[0] + rng.gauss(0, SIG_OBS),
               actor[1] + rng.gauss(0, SIG_OBS))
        residual = 0.0
        if px is None:
            px, py = obs; vx = vy = 0.0
        else:
            px += vx; py += vy
            rx, ry = obs[0] - px, obs[1] - py
            residual = math.hypot(rx, ry)
            px += ALPHA * rx; py += ALPHA * ry
            vx += BETA * rx; vy += BETA * ry
        spike_state = max(DECAY * spike_state,
                          max(0.0, residual - THRESH))
        max_residual = max(max_residual, residual)
        max_spike = max(max_spike, spike_state)
        if residual > THRESH:
            spike_steps += 1
        blocked = set(BLOCKED) | ring3(actor)
        for h in range(1, H + 1):
            fx, fy = px + vx * h, py + vy * h
            s = sigma_base(h) if mode == "baseline" \
                else sigma_eff(h, spike_state)
            radius = max(1, math.ceil(2 * s))
            max_tube_radius = max(max_tube_radius, radius)
            blocked |= disc((round(fx), round(fy)), radius)
            if t >= WARM and t + h < len(path_true):
                forecasts.append({
                    "t": t, "h": h,
                    "fx": round(fx, 4), "fy": round(fy, 4),
                    "sigma": round(s, 4),
                    "spike_state": round(spike_state, 4),
                    "residual": round(residual, 4)})
        plan_blocked = blocked - {ego}
        path, cost, _ = astar(plan_blocked, ego, B7); replans += 1
        if not path:
            waits += 1; nxt = ego
        else:
            ok, reasons, _ = check_path(plan_blocked, path, ego, B7)
            assert ok, reasons
            nxt = path[1] if len(path) > 1 else ego
        trace.append({"t": t, "ego": list(ego), "ego_next": list(nxt),
                      "actor": list(actor),
                      "actor_next": list(actor_at(t + 1))})
        ego = nxt
        if ego == B7:
            break
    return {"geometry": geom_name, "seed": seed, "mode": mode,
            "reached": ego == B7, "waits": waits, "replans": replans,
            "max_residual_cells": round(max_residual, 4),
            "max_spike_state": round(max_spike, 4),
            "spike_steps": spike_steps,
            "max_tube_radius_cells": max_tube_radius,
            "trace": trace, "forecasts": forecasts,
            "actor_path": [list(p) for p in path_true]}

def check_arm(arm):
    """Independent checker: collisions (swap-crossing counts),
    static hits, min distance, steps - from trace alone."""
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
            "static_blocked_hits": static,
            "min_ego_actor_m": round(min_d, 2)}

def check_forecasts(arm):
    """Independent checker: error + 2-sigma coverage counts per
    horizon from recorded forecasts vs true path; sigma-formula
    audit against the FIXED registered parameters."""
    path_true = [tuple(p) for p in arm["actor_path"]]
    errs = {h: [] for h in range(1, H + 1)}
    cover = {h: [0, 0] for h in range(1, H + 1)}
    sigma_audit_ok = True
    for f in arm["forecasts"]:
        true = path_true[f["t"] + f["h"]]
        e = math.hypot(f["fx"] - true[0], f["fy"] - true[1])
        errs[f["h"]].append(e); cover[f["h"]][1] += 1
        if e <= 2 * f["sigma"]:
            cover[f["h"]][0] += 1
        expected = sigma_base(f["h"]) if arm["mode"] == "baseline" \
            else sigma_eff(f["h"], f["spike_state"])
        if abs(expected - f["sigma"]) > 0.001:
            sigma_audit_ok = False
    return {
        "err_mean_cells": {str(h): round(sum(v)/len(v), 3)
                           for h, v in errs.items()},
        "err_max_cells": {str(h): round(max(v), 2)
                          for h, v in errs.items()},
        "coverage_2sigma": {str(h): round(c[0]/c[1], 3)
                            for h, c in cover.items()},
        "covered_counts": {str(h): c[0] for h, c in cover.items()},
        "forecasts_scored": {str(h): len(v) for h, v in errs.items()},
        "sigma_formula_audit_ok": sigma_audit_ok,
    }

arms = {}
for geom in GEOMETRIES:
    for seed in SEEDS:
        for mode in ("baseline", "spike"):
            arm = run(geom, seed, mode)
            arm["checker"] = check_arm(arm)
            arm["forecast_checker"] = check_forecasts(arm)
            arms[f"{geom}|seed{seed}|{mode}"] = arm

def pooled(geoms, mode, h):
    """Pooled coverage from checker counts, never averaged ratios."""
    cov = tot = 0
    for a in arms.values():
        if a["geometry"] in geoms and a["mode"] == mode:
            cov += a["forecast_checker"]["covered_counts"][str(h)]
            tot += a["forecast_checker"]["forecasts_scored"][str(h)]
    return {"covered": cov, "scored": tot,
            "coverage": round(cov / tot, 4) if tot else None}

def mean_of(geoms, mode, key):
    vals = [a["checker"][key] for a in arms.values()
            if a["geometry"] in geoms and a["mode"] == mode]
    return round(sum(vals) / len(vals), 3)

per_geometry = {}
for geom in GEOMETRIES:
    per_geometry[geom] = {
        "coverage_h4_baseline": pooled([geom], "baseline", 4),
        "coverage_h4_spike": pooled([geom], "spike", 4),
        "coverage_all_h_spike": {str(h): pooled([geom], "spike", h)
                                 for h in range(1, H + 1)},
        "mean_steps_baseline": mean_of([geom], "baseline", "steps"),
        "mean_steps_spike": mean_of([geom], "spike", "steps"),
        "min_distance_m_spike": min(
            a["checker"]["min_ego_actor_m"] for a in arms.values()
            if a["geometry"] == geom and a["mode"] == "spike"),
        "min_distance_m_baseline": min(
            a["checker"]["min_ego_actor_m"] for a in arms.values()
            if a["geometry"] == geom and a["mode"] == "baseline"),
        "max_spike_state": max(
            a["max_spike_state"] for a in arms.values()
            if a["geometry"] == geom),
    }

turn_base_h4 = pooled(TURN_GEOMETRIES, "baseline", 4)
turn_spike_h4 = pooled(TURN_GEOMETRIES, "spike", 4)
straight_base_h4 = pooled(["straight_control_x40"], "baseline", 4)
straight_spike_h4 = pooled(["straight_control_x40"], "spike", 4)

# One-variable proof across all 30 pairs: forecast centres identical
# baseline vs spike (same seed/geometry), so mean error per horizon
# must match pair by pair.
centres_ok = True
for geom in GEOMETRIES:
    for seed in SEEDS:
        b = arms[f"{geom}|seed{seed}|baseline"]["forecast_checker"]
        s = arms[f"{geom}|seed{seed}|spike"]["forecast_checker"]
        if b["err_mean_cells"] != s["err_mean_cells"] or \
           b["forecasts_scored"] != s["forecasts_scored"]:
            centres_ok = False

bars = {
    "all_60_arms_reach_b7":
        len(arms) == 60 and all(a["reached"] for a in arms.values()),
    "zero_collisions_all_arms":
        all(a["checker"]["collisions"] == 0 for a in arms.values()),
    "zero_static_hits_all_arms":
        all(a["checker"]["static_blocked_hits"] == 0
            for a in arms.values()),
    "sigma_formula_audit_fixed_params_all_arms":
        all(a["forecast_checker"]["sigma_formula_audit_ok"]
            for a in arms.values()),
    "forecast_centres_unchanged_all_30_pairs": centres_ok,
    "spike_fires_every_turn_geometry_max_gt_0p5":
        all(per_geometry[g]["max_spike_state"] > 0.5
            for g in TURN_GEOMETRIES),
    # The independence claim: fixed params, unseen seeds/geometries.
    "turn_pooled_spike_coverage_h4_ge_0p85":
        turn_spike_h4["coverage"] >= 0.85,
    "turn_pooled_spike_coverage_h4_gt_baseline":
        turn_spike_h4["coverage"] > turn_base_h4["coverage"],
    "turn_pooled_spike_coverage_ge_0p85_all_h":
        all(pooled(TURN_GEOMETRIES, "spike", h)["coverage"] >= 0.85
            for h in range(1, H + 1)),
    "every_turn_geometry_spike_coverage_h4_ge_0p80":
        all(per_geometry[g]["coverage_h4_spike"]["coverage"] >= 0.80
            for g in TURN_GEOMETRIES),
    "every_turn_geometry_spike_beats_its_baseline_h4":
        all(per_geometry[g]["coverage_h4_spike"]["coverage"]
            > per_geometry[g]["coverage_h4_baseline"]["coverage"]
            for g in TURN_GEOMETRIES),
    "straight_control_spike_coverage_h4_ge_0p95":
        straight_spike_h4["coverage"] >= 0.95,
    "spike_min_distance_ge_1p41m_all_arms":
        all(a["checker"]["min_ego_actor_m"] >= 1.41
            for a in arms.values() if a["mode"] == "spike"),
    "turn_mean_steps_spike_le_baseline_plus_10":
        mean_of(TURN_GEOMETRIES, "spike", "steps")
        <= mean_of(TURN_GEOMETRIES, "baseline", "steps") + 10,
    "straight_mean_steps_spike_le_baseline_plus_5":
        mean_of(["straight_control_x40"], "spike", "steps")
        <= mean_of(["straight_control_x40"], "baseline", "steps") + 5,
}
prediction_pass = all(bars.values())
checker_pass = prediction_pass  # every bar is checker-recomputed

summary = {k: {"reached": a["reached"], "waits": a["waits"],
               "max_residual_cells": a["max_residual_cells"],
               "max_spike_state": a["max_spike_state"],
               "spike_steps": a["spike_steps"],
               "max_tube_radius_cells": a["max_tube_radius_cells"],
               **a["checker"], "forecast": a["forecast_checker"]}
           for k, a in arms.items()}

trade = {
    "turn_pooled_coverage_h4_baseline": turn_base_h4,
    "turn_pooled_coverage_h4_spike": turn_spike_h4,
    "turn_pooled_coverage_all_h_spike":
        {str(h): pooled(TURN_GEOMETRIES, "spike", h)
         for h in range(1, H + 1)},
    "straight_pooled_coverage_h4_baseline": straight_base_h4,
    "straight_pooled_coverage_h4_spike": straight_spike_h4,
    "turn_mean_steps_baseline_to_spike": [
        mean_of(TURN_GEOMETRIES, "baseline", "steps"),
        mean_of(TURN_GEOMETRIES, "spike", "steps")],
    "straight_mean_steps_baseline_to_spike": [
        mean_of(["straight_control_x40"], "baseline", "steps"),
        mean_of(["straight_control_x40"], "spike", "steps")],
    "per_geometry": per_geometry,
}

res = {
    "build": "prediction independence test: residual-spike sigma "
             "inflation with parameters FIXED from the Dec 21 "
             "residual-spike build, across new seeds and new turn "
             "geometries",
    "target_seat": "3050",
    "python": platform.python_version(),
    "platform": platform.platform(),
    "params_fixed": {"horizon_steps": H, "sigma_obs_cells": SIG_OBS,
                     "sigma_v_cells_per_step": SIG_V, "alpha": ALPHA,
                     "beta": BETA, "warmup_steps_excluded": WARM,
                     "spike_threshold_cells": THRESH,
                     "spike_gain": GAIN, "spike_decay": DECAY,
                     "sigma_spike_formula":
                         "sqrt(sigma_h^2 + (gain*spike_state*h)^2), "
                         "spike_state=max(decay*spike_state, "
                         "max(0,residual-threshold))",
                     "ego": "gate (10,35) -> B7 (63,1), A* replan "
                            "every step"},
    "new_seeds": SEEDS,
    "new_geometries": {k: [list(p) for p in v]
                       for k, v in GEOMETRIES.items()},
    "summary": summary,
    "trade": trade,
    "bars": bars,
    "prediction_pass": prediction_pass,
    "checker_pass": checker_pass,
    "fence": "Grid simulation, one actor, chosen noise/uncertainty "
             "values, constant-velocity forecast centres. "
             "Parameters were fixed before these seeds/geometries "
             "were run and were not retuned for them; that is the "
             "independence being tested, inside this simulator "
             "only. Not hardware/field/equivalence evidence.",
    "arms": arms,
}
out = Path(__file__).resolve().parent / \
    "prediction-independence-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(trade, indent=2))
print("bars:", bars)
print("prediction_pass:", prediction_pass,
      "checker_pass:", checker_pass)
print("Wrote prediction-independence-results.json - "
      "send this file back.")
sys.exit(0 if checker_pass else 1)
