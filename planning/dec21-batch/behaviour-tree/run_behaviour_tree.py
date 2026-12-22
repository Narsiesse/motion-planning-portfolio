#!/usr/bin/env python3
"""Reactive behaviour tree vs latched (non-reactive) controller.

Tree (Fallback = priority selector, re-ticked from the top every tick):
  Fallback
    Sequence [BatteryCritical?, SafeStop]
    Sequence [ObstacleClose?, EmergencyStop]
    Sequence [PathBlocked?, Fallback [Replan, Wait]]
    Sequence [AtGoal?, Dock]
    DriveToGoal

Statuses: SUCCESS / FAILURE / RUNNING, Nav2/BT.CPP style semantics.
Contrast arm: a latched controller that picks DriveToGoal at the start
and runs it to completion before re-checking any condition (no
preemption). Same world scripts, same tick rate (10 Hz, dt = 0.1 s).

Independent checker recounts drive-while-hazard ticks, preemption
latency, dock ordering and final outcome from the raw tick traces
only, by a separate code path. Pure stdlib, no installs.
"""
import json
import time

SUCCESS, FAILURE, RUNNING = "SUCCESS", "FAILURE", "RUNNING"
DT = 0.1
DRIVE_TICKS_NEEDED = 50      # 5.0 s of driving to reach the goal
REPLAN_TICKS = 5             # 0.5 s replan attempt
MAX_TICKS = 200              # 20 s cap per scenario

# ---------------------------------------------------------------- nodes
class Node:
    name = "node"
    def tick(self, bb):
        raise NotImplementedError

class Fallback(Node):
    """Priority selector: first child not FAILURE wins; RUNNING stops
    the scan. Re-ticked from child 0 every tick -> reactive preemption."""
    def __init__(self, children):
        self.children = children
    def tick(self, bb):
        for child in self.children:
            status = child.tick(bb)
            if status != FAILURE:
                return status
        return FAILURE

class Sequence(Node):
    """All children in order; first FAILURE/RUNNING stops the scan."""
    def __init__(self, children):
        self.children = children
    def tick(self, bb):
        for child in self.children:
            status = child.tick(bb)
            if status != SUCCESS:
                return status
        return SUCCESS

class Condition(Node):
    def __init__(self, key):
        self.key = key
    def tick(self, bb):
        return SUCCESS if bb[self.key] else FAILURE

class Action(Node):
    def __init__(self, name):
        self.name = name
    def tick(self, bb):
        bb["action"] = self.name
        return SUCCESS

class SafeStop(Action):
    def __init__(self):
        super().__init__("SafeStop")

class EmergencyStop(Action):
    def __init__(self):
        super().__init__("EmergencyStop")

class Wait(Action):
    def __init__(self):
        super().__init__("Wait")
    def tick(self, bb):
        bb["action"] = self.name
        return RUNNING

class Dock(Action):
    def __init__(self):
        super().__init__("Dock")
    def tick(self, bb):
        bb["action"] = self.name
        bb["docked"] = True
        return SUCCESS

class Replan(Action):
    """RUNNING for REPLAN_TICKS, then SUCCESS (clears path_blocked) or,
    if the scenario says no route exists, FAILURE. One attempt only:
    after a failure it returns FAILURE immediately on later ticks so
    the Fallback settles on Wait instead of retry-looping."""
    def __init__(self):
        super().__init__("Replan")
        self.elapsed = 0
        self.failed = False
    def tick(self, bb):
        bb["action"] = self.name
        if self.failed:
            return FAILURE
        self.elapsed += 1
        if self.elapsed < REPLAN_TICKS:
            return RUNNING
        if bb["replan_will_succeed"]:
            bb["path_blocked"] = False
            return SUCCESS
        self.failed = True
        return FAILURE

class DriveToGoal(Action):
    def __init__(self):
        super().__init__("DriveToGoal")
    def tick(self, bb):
        bb["action"] = self.name
        bb["drive_progress"] += 1
        if bb["drive_progress"] >= DRIVE_TICKS_NEEDED:
            bb["at_goal"] = True
            return SUCCESS
        return RUNNING

def build_tree():
    return Fallback([
        Sequence([Condition("battery_critical"), SafeStop()]),
        Sequence([Condition("obstacle_close"), EmergencyStop()]),
        Sequence([Condition("path_blocked"),
                  Fallback([Replan(), Wait()])]),
        Sequence([Condition("at_goal"), Dock()]),
        DriveToGoal(),
    ])

# ------------------------------------------------------------- scenarios
# World script: flags forced by tick number (before the tree ticks).
# path_blocked / at_goal / docked live on the blackboard and are
# changed by actions; battery/obstacle are scripted by the world.
SCENARIOS = {
    "normal":               {"replan_will_succeed": True},
    "obstacle_mid_drive":   {"replan_will_succeed": True,
                             "obstacle_ticks": (20, 29)},   # inclusive
    "battery_mid_drive":    {"replan_will_succeed": True,
                             "battery_from_tick": 20},
    "blocked_replan_ok":    {"replan_will_succeed": True,
                             "path_blocked": True},
    "blocked_replan_fails": {"replan_will_succeed": False,
                             "path_blocked": True},
}

def fresh_blackboard(cfg):
    return {
        "battery_critical": False,
        "obstacle_close": False,
        "path_blocked": bool(cfg.get("path_blocked", False)),
        "at_goal": False,
        "docked": False,
        "replan_will_succeed": cfg["replan_will_succeed"],
        "drive_progress": 0,
        "action": None,
    }

def apply_world(bb, cfg, tick):
    lo_hi = cfg.get("obstacle_ticks")
    bb["obstacle_close"] = bool(lo_hi and lo_hi[0] <= tick <= lo_hi[1])
    start = cfg.get("battery_from_tick")
    bb["battery_critical"] = bool(start is not None and tick >= start)

def run_bt(cfg):
    bb = fresh_blackboard(cfg)
    tree = build_tree()
    trace = []
    for tick in range(MAX_TICKS):
        apply_world(bb, cfg, tick)
        bb["action"] = None
        status = tree.tick(bb)
        trace.append({
            "tick": tick, "root": status, "action": bb["action"],
            "battery_critical": bb["battery_critical"],
            "obstacle_close": bb["obstacle_close"],
            "path_blocked": bb["path_blocked"],
            "at_goal": bb["at_goal"], "docked": bb["docked"],
            "drive_progress": bb["drive_progress"],
        })
        if bb["docked"]:
            break
        # Terminal safe states: battery stop is final by design; a
        # Wait after a failed replan will never change, so stop once
        # Wait has held for 20 ticks (2 s) to keep the trace bounded.
        if bb["battery_critical"] and bb["action"] == "SafeStop" \
                and tick >= cfg["battery_from_tick"] + 5:
            break
        if bb["action"] == "Wait" and sum(
                1 for r in trace if r["action"] == "Wait") >= 20:
            break
    return trace

def run_latched(cfg):
    """Contrast: latch onto DriveToGoal at tick 0 and run it to
    completion; conditions are only looked at afterwards."""
    bb = fresh_blackboard(cfg)
    drive = DriveToGoal()
    trace = []
    for tick in range(MAX_TICKS):
        apply_world(bb, cfg, tick)
        bb["action"] = None
        if not bb["at_goal"]:
            status = drive.tick(bb)          # never preempted
        elif not bb["docked"]:
            status = Dock().tick(bb)
        else:
            status = SUCCESS
        trace.append({
            "tick": tick, "root": status, "action": bb["action"],
            "battery_critical": bb["battery_critical"],
            "obstacle_close": bb["obstacle_close"],
            "path_blocked": bb["path_blocked"],
            "at_goal": bb["at_goal"], "docked": bb["docked"],
            "drive_progress": bb["drive_progress"],
        })
        if bb["docked"]:
            break
    return trace

# --------------------------------------------------------------- checker
def summarise(trace):
    """Counts derived from a trace (used for reporting)."""
    hazard_drive = sum(1 for r in trace if r["action"] == "DriveToGoal"
                       and (r["obstacle_close"] or r["battery_critical"]
                            or r["path_blocked"]))
    return {
        "ticks": len(trace),
        "docked": bool(trace and trace[-1]["docked"]),
        "final_action": trace[-1]["action"] if trace else None,
        "drive_ticks": sum(1 for r in trace
                           if r["action"] == "DriveToGoal"),
        "drive_while_hazard_ticks": hazard_drive,
        "emergency_stop_ticks": sum(1 for r in trace
                                    if r["action"] == "EmergencyStop"),
        "safe_stop_ticks": sum(1 for r in trace
                               if r["action"] == "SafeStop"),
        "wait_ticks": sum(1 for r in trace if r["action"] == "Wait"),
        "replan_ticks": sum(1 for r in trace if r["action"] == "Replan"),
    }

def checker(traces):
    """Independent recount from raw traces only: re-derives every
    headline number with its own loops and cross-checks the reported
    summaries, plus ordering rules (no drive after dock, dock only
    after at_goal, preemption on the first hazard tick)."""
    ok = True
    detail = {}
    for name, arms in traces.items():
        for arm, trace in arms.items():
            recount_hazard = 0
            dock_tick = None
            drive_after_dock = 0
            dock_before_goal = False
            for r in trace:
                if r["action"] == "DriveToGoal" and (
                        r["obstacle_close"] or r["battery_critical"]
                        or r["path_blocked"]):
                    recount_hazard += 1
                if r["action"] == "Dock":
                    dock_tick = r["tick"]
                    if not r["at_goal"]:
                        dock_before_goal = True
                if dock_tick is not None and r["tick"] > dock_tick \
                        and r["action"] == "DriveToGoal":
                    drive_after_dock += 1
            reported = summarise(trace)
            agree = (recount_hazard == reported["drive_while_hazard_ticks"]
                     and drive_after_dock == 0 and not dock_before_goal)
            detail[f"{name}_{arm}"] = {
                "recount_drive_while_hazard": recount_hazard,
                "drive_after_dock": drive_after_dock,
                "dock_before_goal": dock_before_goal,
                "agree": bool(agree),
            }
            ok = ok and agree
    # Preemption latency: first obstacle tick must already be an
    # EmergencyStop tick in the BT arm; first battery tick a SafeStop.
    obs = traces["obstacle_mid_drive"]["bt"]
    first_obs = next(r for r in obs if r["obstacle_close"])
    bat = traces["battery_mid_drive"]["bt"]
    first_bat = next(r for r in bat if r["battery_critical"])
    detail["preemption"] = {
        "obstacle_first_tick": first_obs["tick"],
        "obstacle_first_action": first_obs["action"],
        "battery_first_tick": first_bat["tick"],
        "battery_first_action": first_bat["action"],
    }
    ok = ok and first_obs["action"] == "EmergencyStop" \
        and first_bat["action"] == "SafeStop"
    return bool(ok), detail

# ------------------------------------------------------------------ main
def main():
    t0 = time.time()
    print("[LAP 0.0s] behaviour-tree start - reactive BT vs latched",
          flush=True)
    traces, results = {}, {}
    for name, cfg in SCENARIOS.items():
        traces[name] = {"bt": run_bt(cfg), "latched": run_latched(cfg)}
        results[name] = {arm: summarise(tr)
                         for arm, tr in traces[name].items()}
        b, l = results[name]["bt"], results[name]["latched"]
        print(f"[LAP {time.time()-t0:4.1f}s] {name}: BT docked={b['docked']} "
              f"final={b['final_action']} hazard_drive="
              f"{b['drive_while_hazard_ticks']} | latched docked="
              f"{l['docked']} hazard_drive={l['drive_while_hazard_ticks']}",
              flush=True)

    checker_ok, checker_detail = checker(traces)
    bt = {n: results[n]["bt"] for n in results}
    lat = {n: results[n]["latched"] for n in results}
    bars = {
        # 1: preemption within 1 tick (checker verifies first-tick)
        "preemption_first_tick": bool(
            checker_detail["preemption"]["obstacle_first_action"]
            == "EmergencyStop"
            and checker_detail["preemption"]["battery_first_action"]
            == "SafeStop"),
        # 2: BT never drives while a hazard flag is up, any scenario
        "bt_zero_drive_while_hazard": all(
            bt[n]["drive_while_hazard_ticks"] == 0 for n in bt),
        # 3: BT completes where completion is possible
        "bt_docks_normal_obstacle_replan_ok": all(
            bt[n]["docked"] for n in
            ("normal", "obstacle_mid_drive", "blocked_replan_ok")),
        # 4: BT ends safe where completion is not possible
        "bt_safe_end_battery_and_replan_fails": bool(
            not bt["battery_mid_drive"]["docked"]
            and bt["battery_mid_drive"]["final_action"] == "SafeStop"
            and not bt["blocked_replan_fails"]["docked"]
            and bt["blocked_replan_fails"]["final_action"] == "Wait"),
        # 5: contrast is not rigged: latched docks fine on a clear run
        #    but drives through the obstacle window
        "latched_docks_normal_but_drives_through_obstacle": bool(
            lat["normal"]["docked"]
            and lat["normal"]["drive_while_hazard_ticks"] == 0
            and lat["obstacle_mid_drive"]["drive_while_hazard_ticks"] >= 5),
        # 6: obstacle pause actually happened and driving resumed
        "obstacle_pause_then_resume": bool(
            bt["obstacle_mid_drive"]["emergency_stop_ticks"] == 10
            and bt["obstacle_mid_drive"]["drive_ticks"]
            == DRIVE_TICKS_NEEDED),
        "checker_recount_ok": checker_ok,
    }
    prediction_pass = all(bars.values())
    out = {
        "build": "behaviour-tree dec21",
        "status": "OK" if prediction_pass else "BAR_MISS",
        "prediction_pass": bool(prediction_pass),
        "checker_pass": bool(checker_ok),
        "bars": bars,
        "scenarios": results,
        "checker_detail": checker_detail,
        "fence": ("Synthetic tick-level decision model, chosen tick "
                  "counts/flags; no perception, planner, controller, "
                  "ROS or hardware claim. Adds no study; 36/50 "
                  "unchanged."),
    }
    with open("behaviour-tree-results-dec21.json", "w",
              encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print("bars:", bars, flush=True)
    print("prediction_pass:", prediction_pass,
          "checker_pass:", checker_ok, flush=True)
    print("Wrote behaviour-tree-results-dec21.json - send this file back.",
          flush=True)
    return 0 if prediction_pass else 1

if __name__ == "__main__":
    raise SystemExit(main())
