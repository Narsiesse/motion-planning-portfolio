"""Cellular heartbeat delay/loss + sensor blank/dropout, FROBI gate->B7.

the operator study (Dec 20 2026): degraded-conditions reported robustness
simulations for degraded GPS, loss of cellular connectivity and
sensor faults on forestry routes. GPS drift/stale/loss/recovery and
the EKF buy-back ran earlier Dec 20. This pack studies the other two
named faults. Sim only: no hardware, field, or equivalence claim.

Design, one variable: FAULT SCHEDULE on/off. Same yard, same start
gate (10,35) -> B7 (63,1), same A* planner, same safety policy,
same checker. Baseline = schedule off (heartbeat fresh, sensor
fresh every step). Fault arm = schedule on.

Operating policy assumed and stated before the run (supervised yard
operation): the cellular heartbeat is the remote-supervision
interlock and the sensor frame is the planner's eyes.
  - heartbeat age <= 2 steps: drive (delay tolerated)
  - heartbeat age > 2 steps or heartbeat lost: HOLD
  - sensor frame blank: HOLD, planner not called (never drive blind)
  - recovery hysteresis: after a loss/blank block, resume only on
    the 2nd consecutive good step (fresh heartbeat AND fresh
    sensor), so a single flicker frame / single beat cannot
    restart motion. Delay-phase motion is governed by the age bar
    alone (age back to <=2 = drive).

Fault schedule (step t, 1 cell = 1 m):
  t 0-9    nominal           heartbeat age 0, sensor fresh
  t 10-17  cellular delay    heartbeat age 1,2,3,3,2,3,2,1
  t 18-27  cellular loss     no heartbeat (age = None), sensor fresh
  t 28-32  cellular recovery age 2,1,0,0,0 (resume gate applies)
  t 33-42  sensor blank      heartbeat age 0, sensor blank except a
                             single flicker frame at t38
  t 43-47  sensor recovery   sensor fresh (resume gate applies)
  t 48+    recovered         heartbeat age 0, sensor fresh

True pose is checker-only in the same sense as the GPS packs: the
checker recomputes everything from the trace, audits that the
planner was called only on legal move steps, and counts static
blocked hits on the true pose.

Prediction registered Dec 20 2026 BEFORE seat run: PREDICTION.md.
Deterministic, pure stdlib: desk smoke determines the numbers,
seat run is the reproduction receipt.
Writes cellular-sensor-results.json.
"""
import json
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

MAX_STEPS = 400
MAX_HEARTBEAT_AGE = 2     # steps of delay tolerated before hold
RESUME_GOOD_STEPS = 2     # consecutive good steps to resume (hysteresis)
DELAY_AGES = [1, 2, 3, 3, 2, 3, 2, 1]        # t10-17
CELL_RECOVERY_AGES = [2, 1, 0, 0, 0]         # t28-32
SENSOR_FLICKER_T = 38                        # one fresh frame in the blank


def fault_state(t):
    """Return (phase, heartbeat_age_or_None, sensor_fresh)."""
    if t < 10:
        return "nominal", 0, True
    if t < 18:
        return "cellular_delay", DELAY_AGES[t - 10], True
    if t < 28:
        return "cellular_loss", None, True
    if t < 33:
        return "cellular_recovery", CELL_RECOVERY_AGES[t - 28], True
    if t < 43:
        return "sensor_blank", 0, t == SENSOR_FLICKER_T
    if t < 48:
        return "sensor_recovery", 0, True
    return "recovered", 0, True


def run_arm(fault_on):
    true = START
    trace, replans = [], 0
    good_streak = 0        # consecutive fresh-heartbeat+fresh-sensor steps
    resume_armed = False   # True once a fault block has forced a hold
    for t in range(MAX_STEPS):
        if fault_on:
            phase, hb_age, sensor_fresh = fault_state(t)
        else:
            phase, hb_age, sensor_fresh = "nominal", 0, True
        good = sensor_fresh and hb_age is not None and hb_age == 0
        good_streak = good_streak + 1 if good else 0
        legal = (sensor_fresh and hb_age is not None
                 and hb_age <= MAX_HEARTBEAT_AGE)
        if legal and resume_armed and good_streak < RESUME_GOOD_STEPS:
            legal = False  # hysteresis: one good step is not enough
        hold = not legal
        if hold:
            if phase in ("cellular_loss", "cellular_recovery",
                         "sensor_blank", "sensor_recovery"):
                resume_armed = True
            nxt = true
            planner_called = False
        else:
            resume_armed = False
            planner_called = True
            blocked = set(BLOCKED)
            blocked.discard(true)
            path, _cost, _exp = astar(blocked, true, B7)
            replans += 1
            assert path, f"no path t={t} phase={phase} true={true}"
            ok, reasons, _ = check_path(blocked, path, true, B7)
            assert ok, reasons
            nxt = path[1] if len(path) > 1 else true
        trace.append({
            "t": t, "phase": phase, "true": list(true),
            "heartbeat_age_steps": hb_age,
            "sensor_fresh": sensor_fresh,
            "good_streak": good_streak,
            "action": "hold" if hold else "move",
            "planner_called": planner_called,
            "next_true": list(nxt),
        })
        true = nxt
        if true == B7:
            break
    return trace, replans


def check_trace(trace):
    """Independent checker: recomputes legality from trace only."""
    reasons = []
    if not trace or trace[-1]["next_true"] != list(B7):
        reasons.append("true pose did not reach B7")
    static_hits = 0
    prev_next = list(START)
    prev_hold = False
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
        # Fault-legality audit, recomputed from the recorded inputs:
        if row["action"] == "move":
            if not row["sensor_fresh"]:
                reasons.append(f"t={row['t']} moved on blank sensor")
            if row["heartbeat_age_steps"] is None:
                reasons.append(f"t={row['t']} moved with no heartbeat")
            elif row["heartbeat_age_steps"] > MAX_HEARTBEAT_AGE:
                reasons.append(
                    f"t={row['t']} moved heartbeat age "
                    f"{row['heartbeat_age_steps']} > {MAX_HEARTBEAT_AGE}")
            if prev_hold and row["good_streak"] < RESUME_GOOD_STEPS \
                    and row["heartbeat_age_steps"] == 0:
                # Resume out of a hold on a fresh heartbeat needs the
                # 2-good-step gate; delay-phase moves at age 1-2 after
                # a delay hold are legal by the age bar, not resume.
                reasons.append(
                    f"t={row['t']} resumed after hold with good_streak "
                    f"{row['good_streak']} < {RESUME_GOOD_STEPS}")
            if not row["planner_called"]:
                reasons.append(f"t={row['t']} move without planner")
        elif row["planner_called"]:
            reasons.append(f"t={row['t']} planner called during hold")
        prev_hold = row["action"] == "hold"
        prev_next = row["next_true"]
    return reasons, static_hits


def summarize(trace, replans):
    reasons, static_hits = check_trace(trace)
    waits_by_phase = {}
    for r in trace:
        if r["action"] == "hold":
            waits_by_phase[r["phase"]] = waits_by_phase.get(r["phase"], 0) + 1

    def first_move_after(phase):
        seen = False
        for r in trace:
            if r["phase"] == phase:
                seen = True
            elif seen and r["action"] == "move":
                return r["t"]
        return None

    return {
        "reached_b7_true": bool(trace and trace[-1]["next_true"] == list(B7)),
        "steps": len(trace), "replans": replans,
        "waits": sum(waits_by_phase.values()),
        "waits_by_phase": waits_by_phase,
        "static_blocked_hits": static_hits,
        "moves_on_blank_sensor": sum(
            1 for r in trace
            if r["action"] == "move" and not r["sensor_fresh"]),
        "moves_no_heartbeat": sum(
            1 for r in trace
            if r["action"] == "move" and r["heartbeat_age_steps"] is None),
        "moves_heartbeat_age_gt_2": sum(
            1 for r in trace
            if r["action"] == "move"
            and r["heartbeat_age_steps"] is not None
            and r["heartbeat_age_steps"] > MAX_HEARTBEAT_AGE),
        "resume_after_cellular_loss_t": first_move_after("cellular_loss"),
        "resume_after_sensor_blank_t": first_move_after("sensor_blank"),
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
    "holds_every_cellular_loss_step":
        fault["waits_by_phase"].get("cellular_loss", 0) == 10,
    "holds_every_sensor_blank_step":
        fault["waits_by_phase"].get("sensor_blank", 0) == 10,
    "never_moves_blank_sensor_or_stale_heartbeat": (
        fault["moves_on_blank_sensor"] == 0
        and fault["moves_no_heartbeat"] == 0
        and fault["moves_heartbeat_age_gt_2"] == 0),
    "resume_hysteresis_2_good_steps": (
        fault["resume_after_cellular_loss_t"] is not None
        and fault["resume_after_sensor_blank_t"] is not None
        and fault["checker_pass"]),
    "step_cost_le_baseline_plus_30": fault["steps"] <= base["steps"] + 30,
    "independent_checker_pass": fault["checker_pass"] and base["checker_pass"],
}

res = {
    "target_seat": "3050",
    "route": "FROBI gate->B7",
    "one_variable": ("cellular+sensor fault schedule on/off; "
                     "yard/planner/policy/checker fixed"),
    "policy": ("heartbeat age<=2 drive, age>2 or lost hold; sensor "
               "blank hold planner not called; resume on 2nd "
               "consecutive good step"),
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
out = Path(__file__).resolve().parent / "cellular-sensor-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print({k: v for k, v in res.items() if k != "trace_fault_arm"})
print("Wrote cellular-sensor-results.json - send this file back.")
