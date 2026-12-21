"""Weather / light / snow-edge detection matrix, FROBI gate->B7.

Degraded-conditions study (Dec 20, 2026): snow/sleet/ice/moisture changing the environment, low visual
structure, and obscured edges/lane cues reducing perception
contrast. This pack studies that problem in grid sim. No hardware,
field, sensor, or equivalence claim.

Design, one variable per arm vs baseline: weather/light condition,
which sets hazard detection range, edge confidence, and the fixed
policy response. Same yard, same start gate (10,35) -> B7 (63,1),
same A* planner, same checker. A snowbank/debris hazard sits on the
planned diagonal at (42,22),(43,21); it enters the planner's
perceived blocked set only when the ego is within detection range.
  clear_day  range 12 m, confidence 0.95, drive every step
  night      range  7 m, confidence 0.80, drive every step
  glare      range  5 m, confidence 0.65, crawl (move every 2nd step)
  snow_edge  range  3 m, confidence 0.50, crawl (move every 2nd step)

Policy fixed before run: confidence < 0.70 -> crawl speed; hazard
first detected at <= 5 m (late, low confidence) -> add a 1-cell
uncertainty buffer around the hazard for the detour. Detection
ranges/confidences are chosen scenario values, not measured sensor
values; the graded claim is the policy trade, not the sensor model.

Prediction registered Dec 20 2026 BEFORE seat run: PREDICTION.md.
Deterministic, pure stdlib. Writes weather-light-snow-edge-results.json.
"""
import json
import math
from pathlib import Path
from yard_core import BLOCKED, START, B7, astar

HAZARD = {(42, 22), (43, 21)}
LATE_DETECTION_M = 5.0
CRAWL_CONFIDENCE = 0.70
CONDS = {
    "clear_day": {"range_m": 12.0, "confidence": 0.95},
    "night": {"range_m": 7.0, "confidence": 0.80},
    "glare": {"range_m": 5.0, "confidence": 0.65},
    "snow_edge": {"range_m": 3.0, "confidence": 0.50},
}
MAX_STEPS = 400


def run_arm(cfg):
    crawl = 2 if cfg["confidence"] < CRAWL_CONFIDENCE else 1
    true = START
    trace = []
    detected_at = None
    buffer_on = False
    replans = 0
    for t in range(1, MAX_STEPS + 1):
        if true == B7:
            break
        dist = min(math.hypot(true[0] - h[0], true[1] - h[1]) for h in HAZARD)
        if dist <= cfg["range_m"] and detected_at is None:
            detected_at = round(dist, 2)
            buffer_on = dist <= LATE_DETECTION_M
        perceived = set(BLOCKED)
        if detected_at is not None:
            perceived |= HAZARD
            if buffer_on:
                for hx, hy in HAZARD:
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            perceived.add((hx + dx, hy + dy))
                perceived.discard(B7)
        if crawl > 1 and t % crawl == 0:
            trace.append({
                "t": t, "true": list(true), "action": "hold_crawl",
                "next_true": list(true),
                "hazard_dist_m": round(dist, 2),
                "hazard_perceived": detected_at is not None,
                "buffer_on": buffer_on, "planner_called": False,
            })
            continue
        path, _cost, _exp = astar(perceived - {true}, true, B7)
        replans += 1
        assert path, f"no path t={t} true={true}"
        nxt = path[1] if len(path) > 1 else true
        trace.append({
            "t": t, "true": list(true), "action": "move",
            "next_true": list(nxt),
            "hazard_dist_m": round(dist, 2),
            "hazard_perceived": detected_at is not None,
            "buffer_on": buffer_on, "planner_called": True,
        })
        true = nxt
    return trace, replans, detected_at, buffer_on


def check_trace(trace, cfg):
    """Independent checker: recomputes legality from trace only."""
    reasons = []
    if not trace or trace[-1]["next_true"] != list(B7):
        reasons.append("true pose did not reach B7")
    hits = 0
    prev_next = list(START)
    for row in trace:
        if row["true"] != prev_next:
            reasons.append(f"t={row['t']} true pose discontinuity")
        step = max(abs(row["next_true"][0] - row["true"][0]),
                   abs(row["next_true"][1] - row["true"][1]))
        if row["action"] == "hold_crawl" and step != 0:
            reasons.append(f"t={row['t']} crawl hold but moved")
        if row["action"] == "move" and step != 1:
            reasons.append(f"t={row['t']} move step {step} != 1")
        if tuple(row["next_true"]) in BLOCKED or \
                tuple(row["next_true"]) in HAZARD:
            hits += 1
        # Perception audit: inside range, hazard must be perceived.
        if row["hazard_dist_m"] <= cfg["range_m"] and \
                not row["hazard_perceived"]:
            reasons.append(f"t={row['t']} hazard in range, not perceived")
        if row["action"] == "move" and not row["planner_called"]:
            reasons.append(f"t={row['t']} move without planner")
        if row["action"] == "hold_crawl" and row["planner_called"]:
            reasons.append(f"t={row['t']} planner called during crawl hold")
        prev_next = row["next_true"]
    return reasons, hits


arms = {}
for name, cfg in CONDS.items():
    trace, replans, detected_at, buffer_on = run_arm(cfg)
    reasons, hits = check_trace(trace, cfg)
    arms[name] = {
        "config": cfg,
        "crawl_divisor": 2 if cfg["confidence"] < CRAWL_CONFIDENCE else 1,
        "reached_b7": bool(trace and trace[-1]["next_true"] == list(B7)),
        "steps": len(trace),
        "moves": sum(1 for r in trace if r["action"] == "move"),
        "crawl_waits": sum(1 for r in trace if r["action"] == "hold_crawl"),
        "replans": replans,
        "hazard_detected_at_m": detected_at,
        "uncertainty_buffer_on": buffer_on,
        "min_hazard_dist_m": min(r["hazard_dist_m"] for r in trace),
        "true_blocked_or_hazard_hits": hits,
        "checker_reasons": reasons,
        "checker_pass": not reasons and hits == 0,
    }

clear = arms["clear_day"]
snow = arms["snow_edge"]
bars = {
    "all_arms_reach_b7": all(a["reached_b7"] for a in arms.values()),
    "zero_hits_all_arms": all(
        a["true_blocked_or_hazard_hits"] == 0 for a in arms.values()),
    "snow_detected_later_than_clear": (
        snow["hazard_detected_at_m"] < clear["hazard_detected_at_m"]),
    "late_detection_buffer_on_glare_and_snow": (
        arms["glare"]["uncertainty_buffer_on"]
        and snow["uncertainty_buffer_on"]
        and not clear["uncertainty_buffer_on"]),
    "buffered_arms_keep_2m_hazard_clearance": (
        arms["glare"]["min_hazard_dist_m"] >= 2.0
        and snow["min_hazard_dist_m"] >= 2.0),
    "snow_and_glare_slower_than_clear": (
        snow["steps"] > clear["steps"]
        and arms["glare"]["steps"] > clear["steps"]),
    "snow_step_cost_le_2p2x_clear": snow["steps"] <= 2.2 * clear["steps"],
    "independent_checker_pass": all(a["checker_pass"] for a in arms.values()),
}

res = {
    "target_seat": "3050",
    "route": "FROBI gate->B7",
    "hazard_cells": sorted(list(c) for c in HAZARD),
    "one_variable": ("weather/light condition (range, confidence); "
                     "yard/planner/policy/checker fixed"),
    "policy": ("confidence<0.70 crawl every 2nd step; first detection "
               "<=5 m adds 1-cell uncertainty buffer"),
    "arms": arms,
    "trade": {
        "clear_steps": clear["steps"],
        "snow_steps": snow["steps"],
        "snow_step_ratio": round(snow["steps"] / clear["steps"], 3),
        "hits_bought": sum(a["true_blocked_or_hazard_hits"]
                           for a in arms.values()),
    },
    "bars": bars,
    "prediction_pass": all(bars.values()),
    "checker_pass": all(a["checker_pass"] for a in arms.values()),
}
out = Path(__file__).resolve().parent / "weather-light-snow-edge-results.json"
with open(out, "w") as f:
    json.dump(res, f, indent=2)
print(json.dumps(res, indent=2))
print("Wrote weather-light-snow-edge-results.json - send this file back.")
