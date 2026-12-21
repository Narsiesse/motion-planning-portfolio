"""Onboard-autonomy crawl during cellular loss, gate->B7 grid sim.

One variable: cellular-loss policy. Same yard, start, planner,
fault schedule, sensor-blank policy, resume hysteresis, checker.
Hold arm: no heartbeat = hold (previous degraded-condition build).
Crawl arm: during cellular loss only, with a fresh sensor frame,
onboard autonomy may move 1 cell every 3 steps (crawl cadence),
at most 4 crawl moves in the 10-step loss block. Sensor blank
still holds and planner is not called. Heartbeat age >2 still
holds. Resume to normal driving needs 2 consecutive good steps.

Grid simulation only: no hardware, field, or equivalence claim.
Prediction registered Dec 20, 2026 before seat run: PREDICTION.md.
Writes onboard-crawl-results.json.
"""
import json
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar, check_path

MAX_STEPS = 400
MAX_HEARTBEAT_AGE = 2
RESUME_GOOD_STEPS = 2
CRAWL_PERIOD = 3          # move at most 1 cell per 3 loss steps
CRAWL_MAX_MOVES = 4       # budget inside the 10-step loss block
DELAY_AGES = [1, 2, 3, 3, 2, 3, 2, 1]
CELL_RECOVERY_AGES = [2, 1, 0, 0, 0]
SENSOR_FLICKER_T = 38


def fault_state(t):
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


def run_arm(policy):
    """policy: 'nominal' | 'hold' | 'crawl'."""
    true = START
    trace, replans = [], 0
    good_streak = 0
    resume_armed = False
    crawl_moves = 0
    last_crawl_t = None
    for t in range(MAX_STEPS):
        if policy == "nominal":
            phase, hb_age, sensor_fresh = "nominal", 0, True
        else:
            phase, hb_age, sensor_fresh = fault_state(t)
        good = sensor_fresh and hb_age is not None and hb_age == 0
        good_streak = good_streak + 1 if good else 0
        normal_legal = (sensor_fresh and hb_age is not None
                        and hb_age <= MAX_HEARTBEAT_AGE)
        if normal_legal and resume_armed and good_streak < RESUME_GOOD_STEPS:
            normal_legal = False
        crawl_legal = (
            policy == "crawl" and phase == "cellular_loss"
            and sensor_fresh and hb_age is None
            and crawl_moves < CRAWL_MAX_MOVES
            and (last_crawl_t is None or t - last_crawl_t >= CRAWL_PERIOD))
        if normal_legal or crawl_legal:
            action = "crawl" if crawl_legal and not normal_legal else "move"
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
            if action == "crawl":
                crawl_moves += 1
                last_crawl_t = t
        else:
            action = "hold"
            if phase in ("cellular_loss", "cellular_recovery",
                         "sensor_blank", "sensor_recovery"):
                resume_armed = True
            planner_called = False
            nxt = true
        trace.append({
            "t": t, "phase": phase, "true": list(true),
            "heartbeat_age_steps": hb_age,
            "sensor_fresh": sensor_fresh,
            "good_streak": good_streak,
            "action": action,
            "planner_called": planner_called,
            "next_true": list(nxt),
        })
        true = nxt
        if true == B7:
            break
    return trace, replans


def check_trace(trace, policy):
    """Independent checker: legality recomputed from trace only."""
    reasons = []
    if not trace or trace[-1]["next_true"] != list(B7):
        reasons.append("true pose did not reach B7")
    static_hits = 0
    illegal_moves = 0
    prev_next = list(START)
    prev_hold = False
    crawl_ts = []
    for row in trace:
        if row["true"] != prev_next:
            reasons.append(f"t={row['t']} true pose discontinuity")
        step = max(abs(row["next_true"][0] - row["true"][0]),
                   abs(row["next_true"][1] - row["true"][1]))
        moving = row["action"] in ("move", "crawl")
        if row["action"] == "hold" and step != 0:
            reasons.append(f"t={row['t']} hold but moved")
            illegal_moves += 1
        if moving and step != 1:
            reasons.append(f"t={row['t']} move step {step} != 1")
            illegal_moves += 1
        if tuple(row["next_true"]) in BLOCKED:
            static_hits += 1
        if moving:
            if not row["sensor_fresh"]:
                reasons.append(f"t={row['t']} moved on blank sensor")
                illegal_moves += 1
            if row["heartbeat_age_steps"] is not None \
                    and row["heartbeat_age_steps"] > MAX_HEARTBEAT_AGE:
                reasons.append(f"t={row['t']} moved heartbeat age >2")
                illegal_moves += 1
            if row["heartbeat_age_steps"] is None:
                # Legal only as a budgeted, cadenced crawl move.
                if policy != "crawl" or row["action"] != "crawl" \
                        or row["phase"] != "cellular_loss":
                    reasons.append(f"t={row['t']} moved with no heartbeat")
                    illegal_moves += 1
                else:
                    crawl_ts.append(row["t"])
            if row["action"] == "crawl" and row["phase"] != "cellular_loss":
                reasons.append(f"t={row['t']} crawl outside cellular loss")
                illegal_moves += 1
            if prev_hold and row["action"] == "move" \
                    and row["good_streak"] < RESUME_GOOD_STEPS \
                    and row["heartbeat_age_steps"] == 0:
                reasons.append(f"t={row['t']} resumed without hysteresis")
                illegal_moves += 1
            if not row["planner_called"]:
                reasons.append(f"t={row['t']} move without planner")
                illegal_moves += 1
        elif row["planner_called"]:
            reasons.append(f"t={row['t']} planner called during hold")
            illegal_moves += 1
        prev_hold = row["action"] == "hold"
        prev_next = row["next_true"]
    if len(crawl_ts) > CRAWL_MAX_MOVES:
        reasons.append(f"crawl budget exceeded {len(crawl_ts)}")
        illegal_moves += 1
    for a, b in zip(crawl_ts, crawl_ts[1:]):
        if b - a < CRAWL_PERIOD:
            reasons.append(f"crawl cadence violated {a}->{b}")
            illegal_moves += 1
    return reasons, static_hits, illegal_moves, crawl_ts


def summarize(trace, replans, policy):
    reasons, static_hits, illegal, crawl_ts = check_trace(trace, policy)
    waits_by_phase = {}
    for r in trace:
        if r["action"] == "hold":
            waits_by_phase[r["phase"]] = waits_by_phase.get(r["phase"], 0) + 1
    return {
        "reached_b7_true": bool(trace and trace[-1]["next_true"] == list(B7)),
        "steps": len(trace), "replans": replans,
        "waits": sum(waits_by_phase.values()),
        "waits_by_phase": waits_by_phase,
        "crawl_moves": len(crawl_ts), "crawl_move_steps": crawl_ts,
        "static_blocked_hits": static_hits,
        "illegal_moves": illegal,
        "moves_on_blank_sensor": sum(
            1 for r in trace if r["action"] in ("move", "crawl")
            and not r["sensor_fresh"]),
        "normal_moves_no_heartbeat": sum(
            1 for r in trace if r["action"] == "move"
            and r["heartbeat_age_steps"] is None),
        "moves_heartbeat_age_gt_2": sum(
            1 for r in trace if r["action"] in ("move", "crawl")
            and r["heartbeat_age_steps"] is not None
            and r["heartbeat_age_steps"] > MAX_HEARTBEAT_AGE),
        "checker_reasons": reasons,
        "checker_pass": not reasons and static_hits == 0 and illegal == 0,
    }


arms = {}
traces = {}
for policy in ("nominal", "hold", "crawl"):
    tr, rp = run_arm(policy)
    traces[policy] = tr
    arms[policy] = summarize(tr, rp, policy)

hold, crawl, base = arms["hold"], arms["crawl"], arms["nominal"]
bars = {
    "crawl_reaches_b7_true_pose": crawl["reached_b7_true"],
    "zero_static_hits": crawl["static_blocked_hits"] == 0,
    "zero_illegal_moves": crawl["illegal_moves"] == 0,
    "never_moves_blank_sensor_or_stale_heartbeat": (
        crawl["moves_on_blank_sensor"] == 0
        and crawl["normal_moves_no_heartbeat"] == 0
        and crawl["moves_heartbeat_age_gt_2"] == 0),
    "crawl_budget_and_cadence": (
        0 < crawl["crawl_moves"] <= CRAWL_MAX_MOVES
        and all(b - a >= CRAWL_PERIOD for a, b in zip(
            crawl["crawl_move_steps"], crawl["crawl_move_steps"][1:]))),
    "holds_every_sensor_blank_step":
        crawl["waits_by_phase"].get("sensor_blank", 0) == 10,
    "buys_back_waits_vs_hold": crawl["waits"] < hold["waits"],
    "buys_back_steps_vs_hold": crawl["steps"] < hold["steps"],
    "independent_checker_pass": all(a["checker_pass"] for a in arms.values()),
}
res = {
    "target_seat": "3050",
    "route": "gate->B7",
    "one_variable": ("cellular-loss policy hold vs onboard crawl; "
                     "yard/planner/schedule/sensor policy/checker fixed"),
    "policy": ("crawl only in cellular loss with fresh sensor: "
               "1 cell per 3 steps, max 4 moves; sensor blank and "
               "heartbeat age>2 still hold; resume hysteresis 2 good"),
    "baseline_nominal": base,
    "hold_arm": hold,
    "crawl_arm": crawl,
    "trade": {
        "waits_bought_back": hold["waits"] - crawl["waits"],
        "steps_bought_back": hold["steps"] - crawl["steps"],
        "crawl_moves": crawl["crawl_moves"],
        "static_hits": crawl["static_blocked_hits"],
        "illegal_moves": crawl["illegal_moves"],
    },
    "bars": bars,
    "prediction_pass": all(bars.values()),
    "checker_pass": all(a["checker_pass"] for a in arms.values()),
    "trace_crawl_arm": traces["crawl"],
}
out = Path(__file__).resolve().parent / "onboard-crawl-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print({k: v for k, v in res.items() if k != "trace_crawl_arm"})
print("Wrote onboard-crawl-results.json - send this file back.")
