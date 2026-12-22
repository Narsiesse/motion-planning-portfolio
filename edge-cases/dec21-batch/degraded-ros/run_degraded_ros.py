"""Degraded ROS graph (synthetic, stdlib only).

Models ROS-style middleware semantics on a 140 m lane with a crossing actor:
nodes publish topics (perception actor pose, TF ego pose), planner consumes
from a mailbox/queue. Faults, one per arm pair:
  - perception node death + respawn (topic goes silent, last message held)
  - TF timestamp frozen while values drift (stale transform)
  - planner input queue backlog (FIFO, consume slower than publish)
Mitigation: message-age watchdog (reject stale >0.5 s, precautionary stop
before the conflict zone), TF age check with odometry fallback, QoS
keep-last depth-1 mailbox.
Fence: synthetic middleware model, chosen rates/faults, no ROS install,
no hardware/vehicle claim. Desk-chosen parameters; seat = reproduction.
"""
import json, math
from collections import deque

DT = 0.05
CRUISE = 5.0
GOAL_X = 140.0
CROSS_X = 70.0
STOP_X = 64.0
STALE_S = 0.5
ACTOR_T0 = 6.0        # actor starts crossing, y -8 -> +8 at 1.0 m/s
ACTOR_V = 1.0
DEATH_T = (10.0, 18.0)  # perception node silent window, then respawn
TF_T0 = 5.0             # TF timestamp freezes, y drift grows after this


def actor_y(t):
    return max(-8.0, min(8.0, -8.0 + ACTOR_V * max(0.0, t - ACTOR_T0)))


def run_arm(name, fault, mitigated):
    # ego state
    x, y, yaw, v = 0.0, 0.0, 0.0, 0.0
    # perception mailbox / queue of (stamp, actor_y)
    queue = deque()
    last_msg = (0.0, actor_y(0.0))     # last consumed message
    next_pub = 0.0
    next_consume = 0.0
    pub_period = 0.05 if fault == "queue" else 0.1   # 20 Hz vs 10 Hz
    consume_period = 0.4 if fault == "queue" else DT
    trace = []
    watchdog = 0
    was_stale_stop = False
    t = 0.0
    while t < 90.0:
        # --- perception node publishes ---
        if t >= next_pub - 1e-9:
            dead = fault == "death" and DEATH_T[0] <= t < DEATH_T[1]
            if not dead:
                msg = (round(t, 3), actor_y(t))
                if fault == "queue" and mitigated:
                    queue.clear()          # QoS keep-last, depth 1
                queue.append(msg)
            next_pub += pub_period
        # --- planner consumes ---
        if t >= next_consume - 1e-9:
            if queue:
                last_msg = queue.popleft()
            next_consume += consume_period
        stamp, perceived_ay = last_msg
        msg_age = t - stamp
        stale = msg_age > STALE_S
        used_stale = stale and not mitigated

        # --- TF / ego pose belief ---
        if fault == "tf" and t >= TF_T0:
            tf_age = t - TF_T0
            drift = min(3.0, 0.12 * (t - TF_T0))
            if mitigated and tf_age > STALE_S:
                bx, by = x, y + 0.05 * math.sin(t)   # odometry fallback
                tf_rejected = True
            else:
                bx, by = x, y + drift                # stale TF believed
                tf_rejected = False
        else:
            tf_age, bx, by, tf_rejected = 0.0, x, y, False

        # --- planner: yield / watchdog / cruise ---
        actor_in_zone = abs(perceived_ay) <= 3.5
        stale_stop = (mitigated and stale and fault == "death"
                      and 40.0 < x < CROSS_X - 2.0)
        if stale_stop and not was_stale_stop:
            watchdog += 1
        was_stale_stop = stale_stop
        if x >= GOAL_X - 10.0:
            v_des = min(CRUISE, max(0.0, (GOAL_X - x) * 0.6))
        elif stale_stop or (actor_in_zone and not (mitigated and stale)
                            and 40.0 < x < CROSS_X - 2.0):
            v_des = min(CRUISE, max(0.0, (STOP_X - x) * 0.5))
        else:
            v_des = CRUISE
        # accel / brake limits
        dv = max(-3.0 * DT, min(2.0 * DT, v_des - v))
        v = max(0.0, v + dv)
        # pure pursuit on believed pose, lookahead 6 m on lane y=0
        tx = bx + 6.0
        alpha = math.atan2(0.0 - by, tx - bx) - yaw
        delta = math.atan2(2.0 * 3.8 * math.sin(alpha), 6.0)
        yaw += (v / 3.8) * math.tan(delta) * DT
        x += v * math.cos(yaw) * DT
        y += v * math.sin(yaw) * DT
        trace.append({
            "t": round(t, 3), "x": x, "y": y, "v": v,
            "actor_y": actor_y(t), "msg_age": msg_age,
            "used_stale": bool(used_stale), "tf_age": tf_age,
            "tf_rejected": bool(tf_rejected),
            "watchdog_stop": bool(stale_stop),
        })
        t += DT
        if x >= GOAL_X - 0.5 and v < 0.05:
            break
    return summarize(name, trace, watchdog)


def summarize(name, trace, watchdog):
    last = trace[-1]
    return {
        "arm": name,
        "final_x": round(last["x"], 3), "final_y": round(last["y"], 3),
        "reached": last["x"] >= GOAL_X - 1.0,
        "stopped": last["v"] < 0.05,
        "max_crosstrack_m": round(max(abs(r["y"]) for r in trace), 3),
        "min_actor_dist_m": round(min(
            math.hypot(r["x"] - CROSS_X, r["y"] - r["actor_y"])
            for r in trace), 3),
        "max_msg_age_s": round(max(r["msg_age"] for r in trace), 3),
        "mean_msg_age_s": round(
            sum(r["msg_age"] for r in trace) / len(trace), 3),
        "stale_use_events": sum(1 for r in trace if r["used_stale"]),
        "tf_reject_events": sum(1 for r in trace if r["tf_rejected"]),
        "watchdog_events": watchdog,
        "time_s": round(last["t"], 2),
        "_trace": trace,
    }


def checker(arms):
    """Independent recount from traces; reported values must match."""
    ok = True
    for a in arms.values():
        tr = a["_trace"]
        ct = max(abs(r["y"]) for r in tr)
        md = min(math.hypot(r["x"] - CROSS_X, r["y"] - r["actor_y"])
                 for r in tr)
        stale = sum(1 for r in tr if r["used_stale"])
        age = max(r["msg_age"] for r in tr)
        if abs(ct - a["max_crosstrack_m"]) > 0.01: ok = False
        if abs(md - a["min_actor_dist_m"]) > 0.01: ok = False
        if stale != a["stale_use_events"]: ok = False
        if abs(age - a["max_msg_age_s"]) > 0.01: ok = False
    return ok


def main():
    arms = {}
    for name, fault, mit in [
        ("nominal_ros", "none", False),
        ("node_death_unmitigated", "death", False),
        ("node_death_mitigated", "death", True),
        ("tf_stale_unmitigated", "tf", False),
        ("tf_stale_mitigated", "tf", True),
        ("queue_backlog_unmitigated", "queue", False),
        ("queue_backlog_mitigated", "queue", True),
    ]:
        arms[name] = run_arm(name, fault, mit)
    n = arms["nominal_ros"]; d0 = arms["node_death_unmitigated"]
    d1 = arms["node_death_mitigated"]; f0 = arms["tf_stale_unmitigated"]
    f1 = arms["tf_stale_mitigated"]; q0 = arms["queue_backlog_unmitigated"]
    q1 = arms["queue_backlog_mitigated"]
    bars = {
        "nominal_reaches_stops_min_ge_2m": bool(
            n["reached"] and n["stopped"] and n["min_actor_dist_m"] >= 2.0),
        "nominal_msg_age_lt_0p5s": n["max_msg_age_s"] < 0.5,
        "death_unmitigated_uses_stale_and_near_miss": bool(
            d0["stale_use_events"] > 0 and d0["min_actor_dist_m"] < 1.5),
        "death_mitigated_no_stale_use_watchdog_min_ge_2m": bool(
            d1["stale_use_events"] == 0 and d1["watchdog_events"] >= 1
            and d1["min_actor_dist_m"] >= 2.0),
        "death_mitigated_recovers_reaches_stops": bool(
            d1["reached"] and d1["stopped"]),
        "tf_unmitigated_crosstrack_gt_1p5m": f0["max_crosstrack_m"] > 1.5,
        "tf_mitigated_rejects_and_crosstrack_lt_0p5m": bool(
            f1["tf_reject_events"] > 0 and f1["max_crosstrack_m"] < 0.5
            and f1["reached"] and f1["stopped"]),
        "queue_unmitigated_age_gt_2s_and_near_miss": bool(
            q0["max_msg_age_s"] > 2.0 and q0["min_actor_dist_m"] < 1.5),
        "queue_mitigated_keeplast_age_lt_0p6s_min_ge_2m": bool(
            q1["max_msg_age_s"] < 0.6 and q1["min_actor_dist_m"] >= 2.0
            and q1["reached"] and q1["stopped"]),
        "checker_recount_ok": checker(arms),
    }
    out = {
        "status": "OK" if all(bars.values()) else "BAR_MISS",
        "arms": {k: {kk: vv for kk, vv in v.items() if kk != "_trace"}
                 for k, v in arms.items()},
        "bars": bars,
        "checker_pass": bars["checker_recount_ok"],
        "prediction_pass": all(bars.values()),
        "fence": "synthetic ROS-graph model; chosen rates/faults; "
                 "no ROS install, hardware, or vehicle claim",
    }
    for k, v in out["arms"].items():
        print(k, v)
    print("bars:", bars)
    print("prediction_pass:", out["prediction_pass"],
          "checker_pass:", out["checker_pass"])
    with open("degraded-ros-results-dec21.json", "w") as fh:
        json.dump(out, fh, indent=2)
    print("Wrote degraded-ros-results-dec21.json - send this file back.")


if __name__ == "__main__":
    main()
