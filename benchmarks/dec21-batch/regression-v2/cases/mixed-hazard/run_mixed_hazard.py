"""Mixed actor + hazard interaction - hazards compound, waiting prices it.
Seat: 3050 Windows. Prediction registered Dec 20 2026 BEFORE seat
run: PREDICTION.md. No company names; generic degraded-condition
study.

Scenario (chosen values, labelled): ego gate (10,35) -> B7 (63,1),
A* replan every step. Hazard A: westbound actor along y=23 from
x=71, 1 cell/step, parks at x=5; planner blocks actor current 3x3
ring. Hazard B: unmapped snowbank wall x=40, y=8..31 except a gap
at y=22..24; truth-only until the ego sensor (range 3.0 m) discovers
a cell, then that cell plus a 1-cell buffer is blocked in the
planner (stale-map correction layer). Arms change one thing at a
time: nominal / actor only / snowbank only / mixed greedy (never
waits by choice) / mixed wait (hold while the actor is in the gap
corridor and ego is approaching it) / mixed naive (no sensor
correction, no actor ring - failing arm kept to price the layers).
True actor pose and full snowbank are checker-only for grading.
Deterministic, pure stdlib. Writes mixed-hazard-results.json."""
import json, math, platform, sys
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

MAX_STEPS = 400
SENSOR_RANGE = 3.0
SNOWBANK = {(40, y) for y in range(8, 32) if abs(y - 23) > 1}
ACTOR_START_X = 71; ACTOR_Y = 23; ACTOR_PARK_X = 5
GAP_X = 40; GAP_Y = 23

def actor_at(t):
    return (max(ACTOR_START_X - t, ACTOR_PARK_X), ACTOR_Y)

def ring(c, r=1):
    return {(c[0] + dx, c[1] + dy)
            for dx in range(-r, r + 1) for dy in range(-r, r + 1)}

def run(actor_on, bank_on, sense=True, actor_block=True, wait_policy=False):
    ego = START; waits = 0; replans = 0
    discovered = set(); discovery_events = []; trace = []
    for t in range(MAX_STEPS):
        actor = actor_at(t) if actor_on else None
        if bank_on and sense:
            for c in sorted(SNOWBANK - discovered):
                if math.hypot(ego[0] - c[0], ego[1] - c[1]) <= SENSOR_RANGE:
                    discovered.add(c)
                    discovery_events.append({"t": t, "cell": list(c),
                                             "ego": list(ego)})
        blocked = set(BLOCKED)
        if bank_on and sense:
            blocked |= discovered
            for c in discovered:
                blocked |= ring(c, 1)
        if actor and actor_block:
            blocked |= ring(actor, 1)
        plan_blocked = blocked - {ego}
        path, cost, _ = astar(plan_blocked, ego, B7); replans += 1
        hold = bool(wait_policy and actor
                    and abs(actor[0] - GAP_X) <= 4
                    and ego[0] < GAP_X and abs(ego[1] - GAP_Y) <= 6)
        if hold or not path:
            waits += 1; nxt = ego
        else:
            ok, reasons, _ = check_path(plan_blocked, path, ego, B7)
            assert ok, reasons
            nxt = path[1] if len(path) > 1 else ego
        trace.append({"t": t, "ego": list(ego), "ego_next": list(nxt),
                      "actor": list(actor) if actor else None,
                      "actor_next": list(actor_at(t + 1)) if actor_on else None,
                      "held": hold})
        ego = nxt
        if ego == B7:
            break
    return {"reached": ego == B7, "waits": waits, "replans": replans,
            "trace": trace, "discovery_events": discovery_events,
            "discovered_cells": sorted(list(c) for c in discovered)}

def check_arm(arm, actor_on, bank_on):
    """Independent checker: recompute collisions (incl. swap-crossing),
    static + snowbank hits, min distance, steps, waits from the trace
    alone; audit every discovery event was inside sensor range."""
    coll = 0; static = 0; bank_hits = 0; min_d = 1e9; waits = 0
    for s in arm["trace"]:
        ego = tuple(s["ego_next"]); prev = tuple(s["ego"])
        if ego == prev:
            waits += 1
        if actor_on:
            actor = tuple(s["actor"]); an = tuple(s["actor_next"])
            if ego == actor or ego == an or (prev == an and ego == actor):
                coll += 1
            min_d = min(min_d, math.hypot(ego[0] - actor[0], ego[1] - actor[1]),
                        math.hypot(ego[0] - an[0], ego[1] - an[1]))
        if ego in BLOCKED:
            static += 1
        if bank_on and ego in SNOWBANK:
            bank_hits += 1
    discovery_ok = all(
        math.hypot(e["ego"][0] - e["cell"][0],
                   e["ego"][1] - e["cell"][1]) <= SENSOR_RANGE + 1e-9
        and tuple(e["cell"]) in SNOWBANK
        for e in arm["discovery_events"])
    return {"steps": len(arm["trace"]), "waits": waits,
            "collisions": coll, "static_blocked_hits": static,
            "snowbank_hits": bank_hits,
            "min_ego_actor_m": round(min_d, 2) if actor_on else None,
            "discovered_cells": len(arm["discovered_cells"]),
            "discovery_audit_ok": discovery_ok}

ARMS = {
    "nominal":      dict(actor_on=False, bank_on=False),
    "actor_only":   dict(actor_on=True,  bank_on=False),
    "snowbank_only": dict(actor_on=False, bank_on=True),
    "mixed_greedy": dict(actor_on=True,  bank_on=True),
    "mixed_wait":   dict(actor_on=True,  bank_on=True, wait_policy=True),
    "mixed_naive":  dict(actor_on=True,  bank_on=True,
                         sense=False, actor_block=False),
}
arms = {}
for name, kw in ARMS.items():
    arm = run(**kw)
    arm["checker"] = check_arm(arm, kw["actor_on"], kw["bank_on"])
    arms[name] = arm

nom = arms["nominal"]["checker"]["steps"]
act = arms["actor_only"]["checker"]["steps"]
snw = arms["snowbank_only"]["checker"]["steps"]
gre = arms["mixed_greedy"]["checker"]
wai = arms["mixed_wait"]["checker"]
nai = arms["mixed_naive"]["checker"]
interaction = gre["steps"] - act - snw + nom
corrected = ["nominal", "actor_only", "snowbank_only",
             "mixed_greedy", "mixed_wait"]

bars = {
    "all_corrected_arms_reach_b7":
        all(arms[k]["reached"] for k in corrected),
    "zero_collisions_corrected_arms":
        all(arms[k]["checker"]["collisions"] == 0 for k in corrected),
    "zero_static_and_snowbank_hits_corrected_arms":
        all(arms[k]["checker"]["static_blocked_hits"] == 0
            and arms[k]["checker"]["snowbank_hits"] == 0 for k in corrected),
    "mixed_cost_superadditive_interaction_ge_5": interaction >= 5,
    "mixed_greedy_min_dist_ge_1p4m_squeeze_finding": gre["min_ego_actor_m"] >= 1.4,
    "wait_policy_min_dist_gt_greedy": wai["min_ego_actor_m"] > gre["min_ego_actor_m"],
    "wait_policy_buys_back_ge_5_steps_vs_greedy":
        gre["steps"] - wai["steps"] >= 5,
    "wait_policy_waits_le_12": wai["waits"] <= 12,
    "wait_policy_min_dist_ge_2m": wai["min_ego_actor_m"] >= 2.0,
    "discovery_audit_ok_all_arms":
        all(a["checker"]["discovery_audit_ok"] for a in arms.values()),
    "naive_arm_fails_prices_layers":
        nai["collisions"] + nai["snowbank_hits"] >= 1,
}
prediction_pass = all(bars.values())
checker_pass = prediction_pass  # every bar above is checker-recomputed

summary = {k: {"reached": a["reached"], **a["checker"]}
           for k, a in arms.items()}
res = {
    "build": "mixed actor + snowbank-wall hazard interaction: greedy "
             "replan vs wait-at-gap policy, naive arm kept",
    "target_seat": "3050",
    "python": platform.python_version(),
    "platform": platform.platform(),
    "params": {
        "ego": "gate (10,35) -> B7 (63,1), A* replan every step",
        "actor": "westbound y=23 from x=71, 1 cell/step, parks x=5; "
                 "planner blocks current 3x3 ring",
        "snowbank": "unmapped wall x=40, y=8..31, gap y=22..24; "
                    "sensor range 3.0 m discovery, then cell + "
                    "1-cell buffer blocked",
        "wait_policy": "hold while |actor_x-40|<=4 and ego west of "
                       "gap within 6 cells of gap row",
        "chosen_values": "wall/gap/actor timing/sensor range are "
                         "chosen scenario values, not measured",
    },
    "interaction_steps": interaction,
    "interaction_arithmetic":
        f"mixed_greedy {gre['steps']} - actor_only {act} "
        f"- snowbank_only {snw} + nominal {nom} = {interaction}",
    "summary": summary,
    "bars": bars,
    "prediction_pass": prediction_pass,
    "checker_pass": checker_pass,
    "fence": "Grid simulation, one actor, one chosen snowbank wall, "
             "reactive ring only (no forecast tube in this build). "
             "Process evidence that hazards compound and a wait "
             "policy prices the compound; not hardware/field/"
             "equivalence evidence.",
    "next_iteration": "Wait-vs-detour decision by predicted actor "
                      "clear time (forecast tube from prediction "
                      "module) instead of fixed corridor rule; then "
                      "two actors.",
    "arms": arms,
}
out = Path(__file__).resolve().parent / "mixed-hazard-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(summary, indent=2))
print("interaction_steps:", interaction, res["interaction_arithmetic"])
print("bars:", bars)
print("prediction_pass:", prediction_pass, "checker_pass:", checker_pass)
print("Wrote mixed-hazard-results.json - send this file back.")
sys.exit(0 if checker_pass else 1)
