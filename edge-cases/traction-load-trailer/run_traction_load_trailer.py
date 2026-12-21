"""Traction / load / trailer matrix, FROBI gate->B7.

Degraded-conditions study (Dec 20, 2026): variable traction (ice, packed snow, mud, uneven gravel) and
load/trailer configurations (bobtail, empty, loaded) as control
challenges. This pack studies that problem in grid sim. No hardware,
field, or equivalence claim.

Design, one variable per arm vs baseline: surface mu, load factor,
or trailer presence. Same yard, same A* path gate (10,35)->B7
(63,1), same speed/accel policy, same checker.
  baseline            dry  mu=0.80, load 1.0, bobtail
  icy_empty_bobtail   ice  mu=0.25, load 1.0, bobtail
  dry_loaded_bobtail  dry  mu=0.80, load 1.6, bobtail
  dry_empty_trailer   dry  mu=0.80, load 1.0, trailer L=5 m
  icy_loaded_trailer  ice  mu=0.25, load 1.6, trailer L=5 m

Policy fixed before run: speed cap scales with sqrt(mu) and
1/sqrt(load), trailer cap 2.2 m/s; accel/brake limit uses 35% of
the friction budget, a_max = 0.35*mu*g/load. Ego follows the
planned path by arc length (dt=0.5 s), braking to goal. Trailer
axle uses standard trailer kinematics
  d(theta_t)/dt = (v/L) * sin(theta_ego - theta_t)
with hitch at the ego point. Fence: 1-D arc-length following, no
lateral slip/steering dynamics; path kink at the diagonal turn
makes articulation an upper-bound style number, not a vehicle claim.

Prediction registered Dec 20 2026 BEFORE seat run: PREDICTION.md.
Deterministic, pure stdlib. Writes traction-load-trailer-results.json.
"""
import json
import math
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar

DT = 0.5
G = 9.81
FRICTION_BUDGET = 0.35
TRAILER_CAP = 2.2
ARMS = {
    "baseline_dry_empty_bobtail": {"mu": 0.80, "load": 1.0, "trailer_l": 0.0},
    "icy_empty_bobtail": {"mu": 0.25, "load": 1.0, "trailer_l": 0.0},
    "dry_loaded_bobtail": {"mu": 0.80, "load": 1.6, "trailer_l": 0.0},
    "dry_empty_trailer": {"mu": 0.80, "load": 1.0, "trailer_l": 5.0},
    "icy_loaded_trailer": {"mu": 0.25, "load": 1.6, "trailer_l": 5.0},
}

_path, _cost, _exp = astar(BLOCKED, START, B7)
PTS = [(float(x), float(y)) for x, y in _path]
SEG = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(PTS, PTS[1:])]
TOTAL = sum(SEG)


def pos_at(s):
    s = max(0.0, min(TOTAL, s))
    acc = 0.0
    for i, d in enumerate(SEG):
        if acc + d >= s:
            f = (s - acc) / d if d else 0.0
            return (PTS[i][0] + f * (PTS[i + 1][0] - PTS[i][0]),
                    PTS[i][1] + f * (PTS[i + 1][1] - PTS[i][1]))
        acc += d
    return PTS[-1]


def heading_at(s):
    p1 = pos_at(min(TOTAL, s + 0.1))
    p0 = pos_at(max(0.0, s - 0.1))
    return math.atan2(p1[1] - p0[1], p1[0] - p0[0])


def run_arm(cfg):
    mu, load, trailer_l = cfg["mu"], cfg["load"], cfg["trailer_l"]
    vcap = 3.0 * math.sqrt(mu / 0.8) / math.sqrt(load)
    if trailer_l:
        vcap = min(vcap, TRAILER_CAP)
    amax = FRICTION_BUDGET * mu * G / load
    s, v, t = 0.0, 0.0, 0.0
    theta_t = heading_at(0.0)
    trace = []
    while s < TOTAL - 1e-9 and t < 1000:
        v_allow = min(vcap, math.sqrt(2 * amax * max(TOTAL - s, 0.0)) + 0.05)
        if v < v_allow:
            v = min(v_allow, v + amax * DT)
        else:
            v = max(v_allow, v - amax * DT)
        s = min(TOTAL, s + v * DT)
        t += DT
        h = heading_at(s)
        trailer_pos = None
        articulation = None
        if trailer_l:
            theta_t += (v / trailer_l) * math.sin(h - theta_t) * DT
            articulation = abs(math.degrees(h - theta_t))
            p = pos_at(s)
            trailer_pos = [round(p[0] - trailer_l * math.cos(theta_t), 3),
                           round(p[1] - trailer_l * math.sin(theta_t), 3)]
        p = pos_at(s)
        trace.append({
            "t": round(t, 2), "s_m": round(s, 3), "v_mps": round(v, 3),
            "ego": [round(p[0], 3), round(p[1], 3)],
            "trailer": trailer_pos,
            "articulation_deg": (round(articulation, 2)
                                 if articulation is not None else None),
        })
    return trace, vcap, amax


def check_trace(trace, vcap, amax):
    """Independent checker: recomputes from trace only."""
    reasons = []
    if not trace or trace[-1]["s_m"] < TOTAL - 0.01:
        reasons.append("did not reach B7 arc length")
    ego_hits = trailer_hits = 0
    prev_s, prev_v = 0.0, 0.0
    for row in trace:
        if row["s_m"] < prev_s - 1e-9:
            reasons.append(f"t={row['t']} arc length went backwards")
        if row["v_mps"] > vcap + 0.01:
            reasons.append(f"t={row['t']} v {row['v_mps']} > cap {vcap:.2f}")
        if abs(row["v_mps"] - prev_v) / DT > amax + 0.05:
            reasons.append(f"t={row['t']} accel over a_max")
        if (round(row["ego"][0]), round(row["ego"][1])) in BLOCKED:
            ego_hits += 1
        if row["trailer"] and (round(row["trailer"][0]),
                                round(row["trailer"][1])) in BLOCKED:
            trailer_hits += 1
        prev_s, prev_v = row["s_m"], row["v_mps"]
    return reasons, ego_hits, trailer_hits


arms = {}
for name, cfg in ARMS.items():
    trace, vcap, amax = run_arm(cfg)
    reasons, ego_hits, trailer_hits = check_trace(trace, vcap, amax)
    artic = [r["articulation_deg"] for r in trace
             if r["articulation_deg"] is not None]
    arms[name] = {
        "config": cfg,
        "vcap_mps": round(vcap, 3),
        "amax_mps2": round(amax, 3),
        "stopping_distance_from_vcap_m": round(vcap ** 2 / (2 * amax), 3),
        "time_s": trace[-1]["t"],
        "steps_dt0p5": len(trace),
        "max_v_mps": max(r["v_mps"] for r in trace),
        "ego_blocked_hits": ego_hits,
        "trailer_blocked_hits": trailer_hits,
        "max_articulation_deg": max(artic) if artic else None,
        "reached_b7": trace[-1]["s_m"] >= TOTAL - 0.01,
        "checker_reasons": reasons,
        "checker_pass": not reasons and ego_hits == 0 and trailer_hits == 0,
    }

base_t = arms["baseline_dry_empty_bobtail"]["time_s"]
comb_t = arms["icy_loaded_trailer"]["time_s"]
bars = {
    "all_arms_reach_b7": all(a["reached_b7"] for a in arms.values()),
    "zero_ego_and_trailer_hits_all_arms": all(
        a["ego_blocked_hits"] == 0 and a["trailer_blocked_hits"] == 0
        for a in arms.values()),
    "icy_slower_than_dry": arms["icy_empty_bobtail"]["time_s"] > base_t,
    "loaded_slower_than_empty": arms["dry_loaded_bobtail"]["time_s"] > base_t,
    "trailer_slower_than_bobtail": arms["dry_empty_trailer"]["time_s"] > base_t,
    "icy_loaded_trailer_slowest": comb_t == max(
        a["time_s"] for a in arms.values()),
    "combined_time_le_2p5x_baseline": comb_t <= 2.5 * base_t,
    "stopping_distance_le_2m_all_arms": all(
        a["stopping_distance_from_vcap_m"] <= 2.0 for a in arms.values()),
    "max_articulation_le_50deg": all(
        (a["max_articulation_deg"] or 0) <= 50 for a in arms.values()),
    "independent_checker_pass": all(a["checker_pass"] for a in arms.values()),
}

res = {
    "target_seat": "3050",
    "route": "FROBI gate->B7",
    "path_length_m": round(TOTAL, 3),
    "one_variable": ("per arm vs baseline: mu, load factor, or trailer; "
                     "yard/path/policy/checker fixed"),
    "policy": ("vcap=3.0*sqrt(mu/0.8)/sqrt(load), trailer cap 2.2 m/s; "
               "amax=0.35*mu*g/load; dt=0.5 s arc-length following"),
    "arms": arms,
    "trade": {
        "baseline_time_s": base_t,
        "icy_loaded_trailer_time_s": comb_t,
        "combined_time_ratio": round(comb_t / base_t, 3),
        "hits_bought": sum(a["ego_blocked_hits"] + a["trailer_blocked_hits"]
                           for a in arms.values()),
    },
    "bars": bars,
    "prediction_pass": all(bars.values()),
    "checker_pass": all(a["checker_pass"] for a in arms.values()),
}
out = Path(__file__).resolve().parent / "traction-load-trailer-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(res, indent=2))
print("Wrote traction-load-trailer-results.json - send this file back.")
