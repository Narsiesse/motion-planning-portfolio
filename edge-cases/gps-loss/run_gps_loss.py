"""GPS drift -> stale -> loss -> recovery, FROBI gate->B7 yard.
the operator study (Dec 20 2026): degraded-conditions reported robustness
simulations for degraded GPS, cellular loss and sensor faults on
forestry routes. This studies the PROBLEM in sim only. No hardware,
field, or equivalence claim.

Design, one variable: FAULT SCHEDULE on/off. Same yard, same start
gate (10,35) -> B7 (63,1), same A* planner, same safety policy,
same checker. Baseline = schedule off. Fault arm = schedule on.

True pose is CHECKER-ONLY. The planner only ever receives the
believed pose (rounded to a grid cell). The commanded delta from
the believed-pose plan is applied to the true pose, so pose error
becomes route error exactly as it would on the truck.

Fault schedule (step t, 1 cell = 1 m):
  t 0-9    nominal    believed = true
  t 10-19  drift      believed slides south 0.1 m/step to -1.0 m
                      (south chosen: Dec 20 localization seat run
                      showed 0.30 m passes all directions, 1.0 m
                      south FAILS, north most forgiving)
  t 20-29  stale      believed frozen at last fix, timestamp age grows
  t 30-39  loss       no fix at all, believed = None
  t 40-44  recovery   fix returns, offset decays -0.8 .. 0.0 m
  t 45+    recovered  believed = true

Safety policy (fixed in both arms, stated before run):
  - drift: keep driving while reported sigma <= 1.0 m
  - stale: one grace step (detection latency), then HOLD
  - loss: HOLD every step, never drive blind
  - recovery: HOLD until sigma <= 0.30 m (the proven-pass bar),
    then resume (hysteresis: stop bar 1.0, resume bar 0.30)

Prediction registered Dec 20 2026 BEFORE seat run: PREDICTION.md.
Deterministic, pure stdlib: desk smoke determines the numbers,
seat run is the reproduction receipt. Writes gps-loss-results.json.
"""
import json, math
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

MAX_STEPS = 400
STOP_SIGMA_M = 1.0      # localization: 1.0 m south failed checker
RESUME_SIGMA_M = 0.30   # localization: 0.30 m passed all directions
STALE_GRACE_STEPS = 1   # one repeated command before hold


def fault_state(t, true, last_believed):
    """Return (phase, believed_float_or_None, sigma_m, fix_age_steps)."""
    if t < 10:
        return "nominal", (float(true[0]), float(true[1])), 0.0, 0
    if t < 20:  # drift south 0.1 m/step
        off = -0.1 * (t - 9)
        return "drift", (float(true[0]), true[1] + off), abs(off), 0
    if t < 30:  # stale: frozen last fix, age grows
        return "stale", last_believed, 1.0 + 0.1 * (t - 19), t - 19
    if t < 40:  # loss: no fix
        return "loss", None, float("inf"), t - 29
    if t < 45:  # recovery: offset decays to zero
        off = -1.0 + 0.2 * (t - 39)
        return "recovery", (float(true[0]), true[1] + off), abs(off), 0
    return "recovered", (float(true[0]), float(true[1])), 0.0, 0


def must_hold(phase, sigma, age):
    if phase == "loss":
        return True
    if phase == "stale" and age > STALE_GRACE_STEPS:
        return True
    if phase == "recovery" and sigma > RESUME_SIGMA_M:
        return True
    if phase == "drift" and sigma > STOP_SIGMA_M:
        return True
    return False


def run_arm(fault_on):
    true = START
    last_believed = (float(START[0]), float(START[1]))
    trace, replans = [], 0
    for t in range(MAX_STEPS):
        if fault_on:
            phase, believed, sigma, age = fault_state(t, true, last_believed)
        else:
            phase, believed, sigma, age = (
                "nominal", (float(true[0]), float(true[1])), 0.0, 0)
        if believed is not None and phase != "stale":
            last_believed = believed
        hold = must_hold(phase, sigma, age)
        planner_cell = None
        if hold:
            nxt = true
        else:
            # Planner sees believed pose ONLY, never true pose.
            planner_cell = (round(believed[0]), round(believed[1]))
            blocked = set(BLOCKED)
            blocked.discard(planner_cell)
            path, _cost, _exp = astar(blocked, planner_cell, B7)
            replans += 1
            assert path, f"no path t={t} phase={phase} believed={believed}"
            ok, reasons, _ = check_path(blocked, path, planner_cell, B7)
            assert ok, reasons
            delta = ((path[1][0] - planner_cell[0],
                      path[1][1] - planner_cell[1])
                     if len(path) > 1 else (0, 0))
            nxt = (true[0] + delta[0], true[1] + delta[1])
        err = (math.hypot(true[0] - believed[0], true[1] - believed[1])
               if believed is not None else None)
        trace.append({
            "t": t, "phase": phase, "true": list(true),
            "believed": list(believed) if believed else None,
            "planner_cell": list(planner_cell) if planner_cell else None,
            "sigma_m": None if sigma == float("inf") else round(sigma, 2),
            "fix_age_steps": age,
            "action": "hold" if hold else "move",
            "error_m": round(err, 3) if err is not None else None,
            "next_true": list(nxt),
        })
        true = nxt
        if true == B7:
            break
    return trace, replans


def check_trace(trace):
    """Independent checker: recomputes from trace only."""
    reasons = []
    if not trace or trace[-1]["next_true"] != list(B7):
        reasons.append("true pose did not reach B7")
    static_hits = 0
    prev_next = list(START)
    for row in trace:
        if row["true"] != prev_next:
            reasons.append(f"t={row['t']} true pose discontinuity")
        step = max(abs(row["next_true"][0] - row["true"][0]),
                   abs(row["next_true"][1] - row["true"][1]))
        if row["action"] == "hold" and step != 0:
            reasons.append(f"t={row['t']} hold but moved")
        if row["action"] == "move" and step != 1:
            reasons.append(f"t={row['t']} move step {step} != 1")
        if tuple(row["next_true"]) in BLOCKED:
            static_hits += 1
        # Planner-input audit: planner cell must come from believed,
        # and planner must never be called during loss/hold.
        if row["action"] == "move":
            if row["believed"] is None:
                reasons.append(f"t={row['t']} moved with no fix")
            elif row["planner_cell"] != [round(row["believed"][0]),
                                          round(row["believed"][1])]:
                reasons.append(f"t={row['t']} planner cell != believed")
        elif row["planner_cell"] is not None:
            reasons.append(f"t={row['t']} planner called during hold")
        prev_next = row["next_true"]
    return reasons, static_hits


def summarize(trace, replans):
    reasons, static_hits = check_trace(trace)
    moving_err = [r["error_m"] for r in trace
                  if r["action"] == "move" and r["error_m"] is not None]
    held_err = [r["error_m"] for r in trace
                if r["action"] == "hold" and r["error_m"] is not None]
    waits_by_phase = {}
    for r in trace:
        if r["action"] == "hold":
            waits_by_phase[r["phase"]] = waits_by_phase.get(r["phase"], 0) + 1
    resume = next((r for r in trace if r["phase"] in ("recovery", "recovered")
                   and r["action"] == "move"), None)
    return {
        "reached_b7_true": bool(trace and trace[-1]["next_true"] == list(B7)),
        "steps": len(trace), "replans": replans,
        "waits": sum(waits_by_phase.values()),
        "waits_by_phase": waits_by_phase,
        "static_blocked_hits": static_hits,
        "max_error_moving_m": round(max(moving_err), 3) if moving_err else None,
        "max_error_held_m": round(max(held_err), 3) if held_err else None,
        "resume_t": resume["t"] if resume else None,
        "resume_error_m": resume["error_m"] if resume else None,
        "checker_reasons": reasons,
        "checker_pass": not reasons and static_hits == 0,
    }


base_trace, base_replans = run_arm(fault_on=False)
fault_trace, fault_replans = run_arm(fault_on=True)
base = summarize(base_trace, base_replans)
fault = summarize(fault_trace, fault_replans)

bars = {
    "reaches_b7_true_pose": fault["reached_b7_true"],
    "zero_static_hits": fault["static_blocked_hits"] == 0,
    "holds_every_loss_step": fault["waits_by_phase"].get("loss", 0) == 10,
    "max_error_while_moving_le_1p5m": (
        fault["max_error_moving_m"] is not None
        and fault["max_error_moving_m"] <= 1.5),
    "resume_error_le_0p30m": (
        fault["resume_error_m"] is not None
        and fault["resume_error_m"] <= RESUME_SIGMA_M),
    "step_cost_le_baseline_plus_30": fault["steps"] <= base["steps"] + 30,
    "independent_checker_pass": fault["checker_pass"] and base["checker_pass"],
}

res = {
    "target_seat": "3050",
    "route": "FROBI gate->B7",
    "one_variable": "GPS fault schedule on/off; yard/planner/policy/checker fixed",
    "true_pose": "checker only; planner receives believed pose only",
    "baseline_nominal": base,
    "fault_arm": fault,
    "trade": {
        "extra_steps": fault["steps"] - base["steps"],
        "extra_steps_pct": round(
            100.0 * (fault["steps"] - base["steps"]) / base["steps"], 1),
        "waits": fault["waits"],
        "static_hits_bought": fault["static_blocked_hits"],
    },
    "bars": bars,
    "prediction_pass": all(bars.values()),
    "checker_pass": fault["checker_pass"] and base["checker_pass"],
    "trace_fault_arm": fault_trace,
}
out = Path(__file__).resolve().parent / "gps-loss-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print({k: v for k, v in res.items() if k != "trace_fault_arm"})
print("Wrote gps-loss-results.json - send this file back.")
