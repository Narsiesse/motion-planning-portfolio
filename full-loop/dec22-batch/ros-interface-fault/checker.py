"""Independent checker: recounts bars from trace fields only.

Never reads runner verdicts. Bars registered in PREDICTION.md before seat.
"""
from interface_core import ARMS, FAULT_WINDOW, STALE_AGE_S

LO, HI = FAULT_WINDOW


def check_arm(arm, rec):
    c = rec["consumer"]
    tr = c["transitions"]
    stops = [x for x in tr if x["to"] == "STOP" and x["reason"] == "watchdog"]
    drives = [x for x in tr if x["to"] == "DRIVE"]
    bars = {}
    trace = c.get("trace", [])
    recount_used = sum(1 for r in trace
                       if r["accepted"] and r["age"] > STALE_AGE_S)
    recount_rejected = sum(1 for r in trace if not r["accepted"])
    recount_fresh = sum(1 for r in trace if r["accepted"])
    bars["trace_present"] = len(trace) > 0
    bars["stale_used_zero"] = recount_used == 0
    bars["counters_match_trace"] = (
        recount_rejected == c["stale_rejected"]
        and recount_fresh == c["fresh_accepted"])
    bars["reached_drive"] = len(drives) >= 1 and drives[0]["t"] < LO
    bars["final_state_drive"] = c["final_state"] == "DRIVE"
    bars["fresh_accepted_positive"] = c["fresh_accepted"] > 100
    if arm == "nominal":
        bars["no_watchdog_stop"] = len(stops) == 0
        bars["no_stale_rejected"] = c["stale_rejected"] == 0
    else:
        # watchdog must fire after fault starts, within 2.0 s of window open
        bars["watchdog_fires_in_window"] = any(
            LO <= s["t"] <= LO + 2.0 for s in stops)
        # recovery: a DRIVE transition after fault window closes
        bars["recovers_after_window"] = any(d["t"] >= HI for d in drives)
        if arm in ("delay", "stale_stamp"):
            bars["stale_rejected_positive"] = c["stale_rejected"] > 0
        if arm == "drop_burst":
            bars["injector_dropped_positive"] = rec["injector"]["dropped"] > 0
    return bars


def check_all(arms):
    per_arm = {}
    for arm in ARMS:
        if arm not in arms:
            per_arm[arm] = {"present": False}
        else:
            per_arm[arm] = check_arm(arm, arms[arm])
    ok = all(all(v.values()) for v in per_arm.values())
    return {"bars": per_arm, "checker_pass": ok}
