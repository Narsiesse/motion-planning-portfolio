"""Prediction multi-actor iteration - second actor added to the
residual-spike prediction arm. Seat: 3050 Windows. Prediction
registered Dec 21 2026 BEFORE seat run: PREDICTION.md. Generic
planning-under-uncertainty study; no company/site names.

One variable vs the Dec 21 spike build: actor count. Actor A is
the identical turn actor (x=35 north, east to x=47, north to
y=33, parked), identical tracker/noise seed, so the single-actor
spike arm must reproduce the seat-graded anchor (turn coverage
h=4 0.857, 58 steps, min 5.83 m) or the comparison is void.
Actor B is new: southbound x=55, y=28 -> 4, then parked, crossing
the ego gate->B7 corridor. Each actor gets its own alpha-beta
tracker, residual-spike state and forecast tube; planner blocks
the union of both tubes + both current 3x3 rings, replans A*
every step. Arms: single_spike (anchor), multi_baseline (both
actors, Dec 20 sigma), multi_spike (both actors, spike sigma).
True actor poses are checker-only. Ego may start inside a tube
and plan out; waits only if no path exists. Deterministic, pure
stdlib. Writes prediction-multi-results.json."""
import json, math, platform, random, sys
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

H = 4; SIG_OBS = 0.15; SIG_V = 0.15; ALPHA = 0.6; BETA = 0.3; WARM = 5
MAX_STEPS = 400; SEED = 20261220
THRESH = 0.60; GAIN = 1.2; DECAY = 0.85

def make_path_a():
    """Actor A truth (checker-only). Identical to spike build turn."""
    pts = [(35, 2)]; x, y = 35, 2
    while y < 24: y += 1; pts.append((x, y))
    while x < 47: x += 1; pts.append((x, y))
    while y < 33: y += 1; pts.append((x, y))
    return pts

def make_path_b():
    """Actor B truth (checker-only). Southbound crossing corridor."""
    pts = [(55, 28)]; x, y = 55, 28
    while y > 4: y -= 1; pts.append((x, y))
    return pts

ACTORS = {"A_turn": make_path_a, "B_south": make_path_b}

def ring3(c):
    return {(c[0]+dx, c[1]+dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}

def disc(c, r):
    return {(c[0]+dx, c[1]+dy) for dx in range(-r, r+1)
            for dy in range(-r, r+1) if math.hypot(dx, dy) <= r + 0.01}

def sigma_base(h):
    return math.sqrt(SIG_OBS**2 + (h * SIG_V)**2)

def sigma_eff(h, spike_state):
    return math.sqrt(sigma_base(h)**2 + (GAIN * spike_state * h)**2)

class Tracker:
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.px = self.py = self.vx = self.vy = None
        self.spike_state = 0.0; self.max_residual = 0.0
        self.max_spike = 0.0; self.spike_steps = 0
        self.max_tube_radius = 0
    def update(self, actor):
        obs = (actor[0] + self.rng.gauss(0, SIG_OBS),
               actor[1] + self.rng.gauss(0, SIG_OBS))
        residual = 0.0
        if self.px is None:
            self.px, self.py = obs; self.vx = self.vy = 0.0
        else:
            self.px += self.vx; self.py += self.vy
            rx, ry = obs[0] - self.px, obs[1] - self.py
            residual = math.hypot(rx, ry)
            self.px += ALPHA * rx; self.py += ALPHA * ry
            self.vx += BETA * rx; self.vy += BETA * ry
        self.spike_state = max(DECAY * self.spike_state,
                               max(0.0, residual - THRESH))
        self.max_residual = max(self.max_residual, residual)
        self.max_spike = max(self.max_spike, self.spike_state)
        if residual > THRESH:
            self.spike_steps += 1
        return residual

def run(actor_names, mode):
    """mode: 'baseline' (Dec 20 sigma) or 'spike' (inflated)."""
    paths = {n: ACTORS[n]() for n in actor_names}
    at = {n: (lambda p: lambda t: p[min(t, len(p) - 1)])(paths[n])
          for n in actor_names}
    trackers = {n: Tracker(SEED + i) for i, n in enumerate(actor_names)}
    ego = START; waits = 0; replans = 0
    trace = []; forecasts = []
    for t in range(MAX_STEPS):
        blocked = set(BLOCKED)
        actors_now = {}
        for n in actor_names:
            actor = at[n](t); actors_now[n] = actor
            tr = trackers[n]; residual = tr.update(actor)
            blocked |= ring3(actor)
            for h in range(1, H + 1):
                fx, fy = tr.px + tr.vx * h, tr.py + tr.vy * h
                s = sigma_base(h) if mode == "baseline" \
                    else sigma_eff(h, tr.spike_state)
                radius = max(1, math.ceil(2 * s))
                tr.max_tube_radius = max(tr.max_tube_radius, radius)
                blocked |= disc((round(fx), round(fy)), radius)
                if t >= WARM and t + h < len(paths[n]):
                    forecasts.append({
                        "actor": n, "t": t, "h": h,
                        "fx": round(fx, 4), "fy": round(fy, 4),
                        "sigma": round(s, 4),
                        "spike_state": round(tr.spike_state, 4),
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
                      "actors": {n: list(actors_now[n])
                                 for n in actor_names},
                      "actors_next": {n: list(at[n](t + 1))
                                      for n in actor_names}})
        ego = nxt
        if ego == B7:
            break
    return {"actors": actor_names, "mode": mode,
            "reached": ego == B7, "waits": waits, "replans": replans,
            "tracker_stats": {n: {
                "max_residual_cells": round(trackers[n].max_residual, 4),
                "max_spike_state": round(trackers[n].max_spike, 4),
                "spike_steps": trackers[n].spike_steps,
                "max_tube_radius_cells": trackers[n].max_tube_radius}
                for n in actor_names},
            "trace": trace, "forecasts": forecasts,
            "actor_paths": {n: [list(p) for p in paths[n]]
                            for n in actor_names}}

def check_arm(arm):
    """Independent checker from trace alone: collisions vs every
    actor (swap-crossing counts), static hits, min distance to
    nearest actor, steps."""
    coll = 0; static = 0; min_d = 1e9
    min_by_actor = {n: 1e9 for n in arm["actors"]}
    for s in arm["trace"]:
        ego = tuple(s["ego_next"]); prev = tuple(s["ego"])
        if ego in BLOCKED:
            static += 1
        for n in arm["actors"]:
            actor = tuple(s["actors"][n]); an = tuple(s["actors_next"][n])
            if ego == actor or ego == an or (prev == an and ego == actor):
                coll += 1
            d = min(math.hypot(ego[0]-actor[0], ego[1]-actor[1]),
                    math.hypot(ego[0]-an[0], ego[1]-an[1]))
            min_d = min(min_d, d)
            min_by_actor[n] = min(min_by_actor[n], d)
    return {"steps": len(arm["trace"]), "collisions": coll,
            "static_blocked_hits": static,
            "min_ego_actor_m": round(min_d, 2),
            "min_by_actor_m": {n: round(v, 2)
                               for n, v in min_by_actor.items()}}

def check_forecasts(arm):
    """Per-actor forecast error + 2-sigma coverage + sigma audit."""
    out = {}
    for n in arm["actors"]:
        path_true = [tuple(p) for p in arm["actor_paths"][n]]
        errs = {h: [] for h in range(1, H + 1)}
        cover = {h: [0, 0] for h in range(1, H + 1)}
        audit_ok = True
        for f in arm["forecasts"]:
            if f["actor"] != n:
                continue
            true = path_true[f["t"] + f["h"]]
            e = math.hypot(f["fx"] - true[0], f["fy"] - true[1])
            errs[f["h"]].append(e); cover[f["h"]][1] += 1
            if e <= 2 * f["sigma"]:
                cover[f["h"]][0] += 1
            expected = sigma_base(f["h"]) if arm["mode"] == "baseline" \
                else sigma_eff(f["h"], f["spike_state"])
            if abs(expected - f["sigma"]) > 0.001:
                audit_ok = False
        out[n] = {
            "err_mean_cells": {str(h): round(sum(v)/len(v), 3)
                               for h, v in errs.items()},
            "err_max_cells": {str(h): round(max(v), 2)
                              for h, v in errs.items()},
            "coverage_2sigma": {str(h): round(c[0]/c[1], 3)
                                for h, c in cover.items()},
            "forecasts_scored": {str(h): len(v)
                                 for h, v in errs.items()},
            "sigma_formula_audit_ok": audit_ok}
    return out

arms = {}
for key, names, mode in (
        ("single_spike", ["A_turn"], "spike"),
        ("multi_baseline", ["A_turn", "B_south"], "baseline"),
        ("multi_spike", ["A_turn", "B_south"], "spike")):
    arm = run(names, mode)
    arm["checker"] = check_arm(arm)
    arm["forecast_checker"] = check_forecasts(arm)
    arms[key] = arm

ss = arms["single_spike"]; mb = arms["multi_baseline"]
ms = arms["multi_spike"]

bars = {
    "all_arms_reach_b7":
        all(a["reached"] for a in arms.values()),
    "zero_collisions_all_arms":
        all(a["checker"]["collisions"] == 0 for a in arms.values()),
    "zero_static_hits_all_arms":
        all(a["checker"]["static_blocked_hits"] == 0
            for a in arms.values()),
    "sigma_formula_audit_all_arms":
        all(f["sigma_formula_audit_ok"]
            for a in arms.values()
            for f in a["forecast_checker"].values()),
    # Anchor: single-actor spike arm must reproduce the Dec 21
    # seat-graded spike result, or one-variable comparison void.
    "single_spike_reproduces_anchor_cov0p857_steps58_min5p83":
        abs(ss["forecast_checker"]["A_turn"]["coverage_2sigma"]["4"]
            - 0.857) <= 0.001
        and ss["checker"]["steps"] == 58
        and ss["checker"]["min_ego_actor_m"] == 5.83,
    # Forecast centres per actor identical baseline vs spike in
    # the multi arms: only sigma moves.
    "multi_forecast_centres_unchanged_err_mean_equal":
        all(mb["forecast_checker"][n]["err_mean_cells"][str(h)]
            == ms["forecast_checker"][n]["err_mean_cells"][str(h)]
            for n in ("A_turn", "B_south") for h in range(1, H + 1)),
    "multi_spike_coverage_h4_ge_0p85_both_actors":
        all(ms["forecast_checker"][n]["coverage_2sigma"]["4"] >= 0.85
            for n in ("A_turn", "B_south")),
    "multi_spike_min_ge_1p41m":
        ms["checker"]["min_ego_actor_m"] >= 1.41,
    "multi_spike_steps_le_single_plus_20":
        ms["checker"]["steps"] <= ss["checker"]["steps"] + 20,
    "multi_spike_steps_le_multi_baseline_plus_10":
        ms["checker"]["steps"] <= mb["checker"]["steps"] + 10,
}
prediction_pass = all(bars.values())
checker_pass = prediction_pass

summary = {k: {"actors": a["actors"], "mode": a["mode"],
               "reached": a["reached"], "waits": a["waits"],
               "replans": a["replans"],
               "tracker_stats": a["tracker_stats"],
               **a["checker"], "forecast": a["forecast_checker"]}
           for k, a in arms.items()}

trade = {
    "steps_single_spike_to_multi_spike": [
        ss["checker"]["steps"], ms["checker"]["steps"]],
    "waits_single_spike_to_multi_spike": [ss["waits"], ms["waits"]],
    "min_m_single_spike_to_multi_spike": [
        ss["checker"]["min_ego_actor_m"],
        ms["checker"]["min_ego_actor_m"]],
    "steps_multi_baseline_to_multi_spike": [
        mb["checker"]["steps"], ms["checker"]["steps"]],
    "min_m_multi_baseline_to_multi_spike": [
        mb["checker"]["min_ego_actor_m"],
        ms["checker"]["min_ego_actor_m"]],
    "coverage_h4_multi_baseline_to_spike": {
        n: [mb["forecast_checker"][n]["coverage_2sigma"]["4"],
            ms["forecast_checker"][n]["coverage_2sigma"]["4"]]
        for n in ("A_turn", "B_south")},
}

res = {
    "build": "prediction multi-actor iteration: second actor added "
             "to residual-spike prediction arm",
    "target_seat": "3050",
    "python": platform.python_version(),
    "platform": platform.platform(),
    "params": {"horizon_steps": H, "sigma_obs_cells": SIG_OBS,
               "sigma_v_cells_per_step": SIG_V, "alpha": ALPHA,
               "beta": BETA, "warmup_steps_excluded": WARM,
               "seed_actor_a": SEED, "seed_actor_b": SEED + 1,
               "spike_threshold_cells": THRESH,
               "spike_gain": GAIN, "spike_decay": DECAY,
               "ego": "gate (10,35) -> B7 (63,1), A* replan every step",
               "actor_a_turn":
                   "x=35 northbound y2->24, east to x=47, "
                   "north to y=33, parked (identical to spike build)",
               "actor_b_south":
                   "x=55 southbound y28->4, 1 cell/step, then parked"},
    "summary": summary,
    "trade": trade,
    "bars": bars,
    "prediction_pass": prediction_pass,
    "checker_pass": checker_pass,
    "fence": "Grid simulation, two actors, one seed pair, chosen "
             "noise/uncertainty/spike values, constant-velocity "
             "forecast centres, independent trackers (no data "
             "association problem - actor identities given). "
             "Scenario chosen at desk; seat run is reproduction, "
             "not an independent sample. Process evidence for "
             "planning under uncertainty, not hardware/field/"
             "equivalence.",
    "next_iteration": "Spike parameters held fixed across new "
                      "seeds/actor geometries (independence test); "
                      "then actor identity/data-association noise.",
    "arms": arms,
}
out = Path(__file__).resolve().parent / "prediction-multi-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(summary, indent=2))
print("trade:", json.dumps(trade, indent=2))
print("bars:", bars)
print("prediction_pass:", prediction_pass,
      "checker_pass:", checker_pass)
print("Wrote prediction-multi-results.json - send this file back.")
sys.exit(0 if checker_pass else 1)
