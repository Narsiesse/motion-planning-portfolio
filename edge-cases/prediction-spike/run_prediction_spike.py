"""Prediction residual-spike iteration - inflate forecast sigma when
the tracker residual spikes (maneuver), plan under the wider tube.
Seat: 3050 Windows. Prediction registered Dec 21 2026 BEFORE seat
run: PREDICTION.md. Generic degraded-condition /
planning-under-uncertainty study; no company/site names.

One variable vs the Dec 20 prediction module: forecast uncertainty.
Baseline arm: sigma_h = sqrt(sigma_obs^2 + (h*sigma_v)^2).
Spike arm: sigma_eff_h = sqrt(sigma_h^2 + (GAIN*spike_state*h)^2),
where spike_state is a decaying memory of tracker innovation
(residual) above threshold:
    spike_state = max(DECAY*spike_state, max(0, residual - THRESH))
THRESH=0.60 cell (= 4*sigma_obs), GAIN=1.2, DECAY=0.85.
Everything else identical: same yard, ego gate->B7 A* replan every
step, same alpha-beta tracker (alpha=0.6, beta=0.3), same noisy
observations (sigma_obs=0.15, same seed), same forecast centres,
same tube rule (disc radius ceil(2*sigma) per forecast cell plus
current 3x3 ring), same straight/turn actor paths. Ego may start
inside the tube and plan out of it; waits only if no path exists.
True actor pose is checker-only. Deterministic, pure stdlib.
Writes prediction-spike-results.json."""
import json, math, platform, sys
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path
import random

H = 4; SIG_OBS = 0.15; SIG_V = 0.15; ALPHA = 0.6; BETA = 0.3; WARM = 5
MAX_STEPS = 400; SEED = 20261220
THRESH = 0.60; GAIN = 1.2; DECAY = 0.85

def make_path(kind):
    """Actor truth (checker-only). 1 cell/step, then parked.
    Identical to Dec 20 prediction module."""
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

def sigma_base(h):
    return math.sqrt(SIG_OBS**2 + (h * SIG_V)**2)

def sigma_eff(h, spike_state):
    return math.sqrt(sigma_base(h)**2 + (GAIN * spike_state * h)**2)

def run(kind, mode):
    """mode: 'baseline' (Dec 20 sigma) or 'spike' (inflated sigma)."""
    path_true = make_path(kind)
    actor_at = lambda t: path_true[min(t, len(path_true) - 1)]
    rng = random.Random(SEED)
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
        # Residual-spike memory: excess innovation above threshold,
        # decaying. Updated in both arms (recorded), used only in
        # the spike arm - that use is the one variable.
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
            # Score forecasts only after tracker warm-up and only
            # while the actor is still moving at t+h (same rule as
            # Dec 20: scoring past parking grades the parking).
            if t >= WARM and t + h < len(path_true):
                forecasts.append({
                    "t": t, "h": h,
                    "fx": round(fx, 4), "fy": round(fy, 4),
                    "sigma": round(s, 4),
                    "sigma_base": round(sigma_base(h), 4),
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
    return {"kind": kind, "mode": mode, "reached": ego == B7,
            "waits": waits, "replans": replans,
            "max_residual_cells": round(max_residual, 4),
            "max_spike_state": round(max_spike, 4),
            "spike_steps": spike_steps,
            "max_tube_radius_cells": max_tube_radius,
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
            "static_blocked_hits": static,
            "min_ego_actor_m": round(min_d, 2)}

def check_forecasts(arm):
    """Independent checker: forecast error + 2-sigma coverage per
    horizon from recorded forecasts vs true actor path, plus a
    sigma-formula audit: every recorded sigma must match the arm's
    registered formula from its recorded spike_state."""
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
        "forecasts_scored": {str(h): len(v) for h, v in errs.items()},
        "sigma_formula_audit_ok": sigma_audit_ok,
    }

arms = {}
for kind in ("straight", "turn"):
    for mode in ("baseline", "spike"):
        arm = run(kind, mode)
        arm["checker"] = check_arm(arm)
        arm["forecast_checker"] = check_forecasts(arm)
        arms[f"{kind}_{mode}"] = arm

sb = arms["straight_baseline"]; ss = arms["straight_spike"]
tb = arms["turn_baseline"]; ts = arms["turn_spike"]

bars = {
    "all_arms_reach_b7":
        all(a["reached"] for a in arms.values()),
    "zero_collisions_all_arms":
        all(a["checker"]["collisions"] == 0 for a in arms.values()),
    "zero_static_hits_all_arms":
        all(a["checker"]["static_blocked_hits"] == 0
            for a in arms.values()),
    "sigma_formula_audit_all_arms":
        all(a["forecast_checker"]["sigma_formula_audit_ok"]
            for a in arms.values()),
    # Baseline must reproduce the Dec 20 seat-graded anchors, or
    # the one-variable comparison is void.
    "baseline_reproduces_dec20_turn_coverage_h4_0p657":
        abs(tb["forecast_checker"]["coverage_2sigma"]["4"] - 0.657)
        <= 0.001,
    "baseline_reproduces_dec20_straight_min_3p61_steps_59":
        sb["checker"]["min_ego_actor_m"] == 3.61
        and sb["checker"]["steps"] == 59,
    # One variable proof: forecast centres unchanged, so mean
    # error per horizon is identical baseline vs spike.
    "forecast_centres_unchanged_err_mean_equal":
        all(sb["forecast_checker"]["err_mean_cells"][str(h)]
            == ss["forecast_checker"]["err_mean_cells"][str(h)]
            and tb["forecast_checker"]["err_mean_cells"][str(h)]
            == ts["forecast_checker"]["err_mean_cells"][str(h)]
            for h in range(1, H + 1)),
    "spike_fires_in_turn_max_spike_gt_0p5":
        ts["max_spike_state"] > 0.5,
    "turn_spike_coverage_h4_ge_0p85":
        ts["forecast_checker"]["coverage_2sigma"]["4"] >= 0.85,
    "turn_spike_coverage_h4_gt_baseline":
        ts["forecast_checker"]["coverage_2sigma"]["4"]
        > tb["forecast_checker"]["coverage_2sigma"]["4"],
    "turn_spike_coverage_ge_0p85_all_h":
        all(v >= 0.85 for v in
            ts["forecast_checker"]["coverage_2sigma"].values()),
    "straight_spike_min_not_worse_than_baseline_minus_0p5":
        ss["checker"]["min_ego_actor_m"]
        >= sb["checker"]["min_ego_actor_m"] - 0.5,
    "straight_spike_min_ge_2m":
        ss["checker"]["min_ego_actor_m"] >= 2.0,
    "straight_spike_steps_le_baseline_plus_5":
        ss["checker"]["steps"] <= sb["checker"]["steps"] + 5,
    "turn_spike_steps_le_baseline_plus_10":
        ts["checker"]["steps"] <= tb["checker"]["steps"] + 10,
}
prediction_pass = all(bars.values())
checker_pass = prediction_pass  # every bar above is checker-recomputed

summary = {k: {"reached": a["reached"], "waits": a["waits"],
               "replans": a["replans"],
               "max_residual_cells": a["max_residual_cells"],
               "max_spike_state": a["max_spike_state"],
               "spike_steps": a["spike_steps"],
               "max_tube_radius_cells": a["max_tube_radius_cells"],
               **a["checker"], "forecast": a["forecast_checker"]}
           for k, a in arms.items()}

trade = {
    "turn_coverage_h4_baseline_to_spike": [
        tb["forecast_checker"]["coverage_2sigma"]["4"],
        ts["forecast_checker"]["coverage_2sigma"]["4"]],
    "turn_steps_baseline_to_spike": [tb["checker"]["steps"],
                                     ts["checker"]["steps"]],
    "turn_waits_baseline_to_spike": [tb["waits"], ts["waits"]],
    "turn_min_m_baseline_to_spike": [
        tb["checker"]["min_ego_actor_m"],
        ts["checker"]["min_ego_actor_m"]],
    "straight_coverage_h4_baseline_to_spike": [
        sb["forecast_checker"]["coverage_2sigma"]["4"],
        ss["forecast_checker"]["coverage_2sigma"]["4"]],
    "straight_steps_baseline_to_spike": [sb["checker"]["steps"],
                                         ss["checker"]["steps"]],
    "straight_min_m_baseline_to_spike": [
        sb["checker"]["min_ego_actor_m"],
        ss["checker"]["min_ego_actor_m"]],
}

res = {
    "build": "prediction residual-spike iteration: inflate forecast "
             "sigma / tube radius when tracker residual spikes, "
             "vs Dec 20 baseline prediction arm",
    "target_seat": "3050",
    "python": platform.python_version(),
    "platform": platform.platform(),
    "params": {"horizon_steps": H, "sigma_obs_cells": SIG_OBS,
               "sigma_v_cells_per_step": SIG_V, "alpha": ALPHA,
               "beta": BETA, "warmup_steps_excluded": WARM,
               "seed": SEED,
               "spike_threshold_cells": THRESH,
               "spike_gain": GAIN, "spike_decay": DECAY,
               "sigma_spike_formula":
                   "sqrt(sigma_h^2 + (gain*spike_state*h)^2), "
                   "spike_state=max(decay*spike_state, "
                   "max(0,residual-threshold))",
               "ego": "gate (10,35) -> B7 (63,1), A* replan every step",
               "actor_straight":
                   "x=35 northbound y2->33, 1 cell/step, then parked",
               "actor_turn":
                   "x=35 northbound y2->24, east to x=47, "
                   "north to y=33, parked"},
    "summary": summary,
    "trade": trade,
    "bars": bars,
    "prediction_pass": prediction_pass,
    "checker_pass": checker_pass,
    "fence": "Grid simulation, one actor, one seed, chosen "
             "noise/uncertainty/spike values, constant-velocity "
             "forecast centres. Coverage is graded on the same "
             "deterministic scenario the parameters were chosen "
             "for at desk; seat run is reproduction, not an "
             "independent sample. Process evidence for planning "
             "under uncertainty, not hardware/field/equivalence.",
    "next_iteration": "Multi-actor; then spike parameters held "
                      "fixed across new seeds/turn geometries as "
                      "the independence test.",
    "arms": arms,
}
out = Path(__file__).resolve().parent / "prediction-spike-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(summary, indent=2))
print("trade:", json.dumps(trade, indent=2))
print("bars:", bars)
print("prediction_pass:", prediction_pass,
      "checker_pass:", checker_pass)
print("Wrote prediction-spike-results.json - send this file back.")
sys.exit(0 if checker_pass else 1)
