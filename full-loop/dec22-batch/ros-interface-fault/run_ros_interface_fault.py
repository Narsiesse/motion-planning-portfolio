#!/usr/bin/env python3
"""ROS 2 interface + fault injection, VM seat. Simulation only.

Synthetic publishers -> fault injector -> consumer (reject stale, watchdog
stop, recover), all real rclpy nodes on sensor-data QoS. Census gate:
missing ROS stack writes BLOCKED JSON, installs nothing. Results JSON
always written. Independent checker recounts bars from trace.
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interface_core import (ARMS, ARM_DURATION_S, DELAY_S, DRIVE_SPEED,
                            RATE_HZ, STALE_SHIFT_S, TOPICS, ConsumerLogic,
                            fault_action)
from checker import check_all

RESULTS = "ros-interface-fault-results-dec22.json"


def simulate_arm(arm):
    """Desk simulation of the same logic (self-test only, not the claim)."""
    logic = ConsumerLogic(0.0)
    inj = {"published": 0, "dropped": 0, "delayed": 0, "staled": 0}
    pending = []  # (release_t, topic, stamp)
    t = 0.0
    step = 1.0 / RATE_HZ
    while t <= ARM_DURATION_S:
        for topic in TOPICS:
            inj["published"] += 1
            act = fault_action(arm, t)
            if act == "drop":
                inj["dropped"] += 1
            elif act == "delay":
                inj["delayed"] += 1
                pending.append((t + DELAY_S, topic, t))
            elif act == "stale":
                inj["staled"] += 1
                logic.on_message(topic, t - STALE_SHIFT_S, t)
            else:
                logic.on_message(topic, t, t)
        due = [p for p in pending if p[0] <= t]
        pending = [p for p in pending if p[0] > t]
        for _, topic, stamp in due:
            logic.on_message(topic, stamp, t)
        logic.tick(t)
        t = round(t + step, 6)
    return {"consumer": logic.summary(), "injector": inj}


def self_test():
    arms = {arm: simulate_arm(arm) for arm in ARMS}
    verdict = check_all(arms)
    checks = [("sim_all_arms_pass", verdict["checker_pass"])]
    # negative controls: checker must fail these
    bad = json.loads(json.dumps(arms))
    bad["nominal"]["consumer"]["trace"].append({"topic": "lidar", "age": 2.0, "accepted": True})
    checks.append(("neg_stale_used_fails", not check_all(bad)["checker_pass"]))
    bad2 = json.loads(json.dumps(arms))
    bad2["drop_burst"]["consumer"]["transitions"] = [
        x for x in bad2["drop_burst"]["consumer"]["transitions"]
        if x["to"] != "STOP"]
    checks.append(("neg_no_watchdog_fails",
                   not check_all(bad2)["checker_pass"]))
    bad3 = json.loads(json.dumps(arms))
    bad3["delay"]["consumer"]["final_state"] = "STOP"
    checks.append(("neg_no_recovery_fails",
                   not check_all(bad3)["checker_pass"]))
    for name, ok in checks:
        print(("PASS " if ok else "FAIL ") + name)
    print("SELF-TEST %d/%d" % (sum(ok for _, ok in checks), len(checks)))
    return all(ok for _, ok in checks)


def stamp_s(msg):
    st = msg.header.stamp
    return st.sec + st.nanosec / 1e9


def run_arm_ros(arm):
    import rclpy
    from rclpy.executors import MultiThreadedExecutor
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from geometry_msgs.msg import Twist
    from sensor_msgs.msg import Image, Imu, LaserScan, NavSatFix
    from std_msgs.msg import String

    TYPES = {"lidar": LaserScan, "camera": Image,
             "gnss": NavSatFix, "imu": Imu}
    t0 = time.monotonic()
    inj_counts = {"published": 0, "dropped": 0, "delayed": 0, "staled": 0}
    logic = ConsumerLogic(time.time())  # wall clock: header stamps are epoch

    pub_node = Node("synthetic_publishers")
    inj_node = Node("fault_injector")
    con_node = Node("interface_consumer")

    def make_msg(topic, node):
        now = node.get_clock().now().to_msg()
        if topic == "lidar":
            m = LaserScan()
            m.angle_min, m.angle_max = -1.57, 1.57
            m.angle_increment = 3.14 / 35
            m.range_min, m.range_max = 0.1, 50.0
            m.ranges = [10.0] * 36
        elif topic == "camera":
            m = Image()
            m.height, m.width = 4, 4
            m.encoding, m.step = "mono8", 4
            m.data = bytes(16)
        elif topic == "gnss":
            m = NavSatFix()
            m.latitude, m.longitude, m.altitude = 43.0, -80.0, 300.0
        else:
            m = Imu()
            m.orientation.w = 1.0
        m.header.stamp = now
        m.header.frame_id = topic + "_link"
        return m

    raw_pubs = {t: pub_node.create_publisher(
        TYPES[t], "/raw/" + t, qos_profile_sensor_data) for t in TOPICS}

    def publish_all():
        for topic in TOPICS:
            raw_pubs[topic].publish(make_msg(topic, pub_node))
            inj_counts["published"] += 1
    pub_node.create_timer(1.0 / RATE_HZ, publish_all)

    out_pubs = {t: inj_node.create_publisher(
        TYPES[t], "/interface/" + t, qos_profile_sensor_data)
        for t in TOPICS}
    pending = []
    import threading as _th
    inj_lock = _th.Lock()

    def make_cb(topic):
        def cb(msg):
            rel = time.monotonic() - t0
            act = fault_action(arm, rel)
            if act == "drop":
                inj_counts["dropped"] += 1
            elif act == "delay":
                inj_counts["delayed"] += 1
                with inj_lock:
                    pending.append((time.monotonic() + DELAY_S, topic, msg))
            elif act == "stale":
                inj_counts["staled"] += 1
                import rclpy.time
                old = inj_node.get_clock().now() - rclpy.time.Duration(
                    seconds=STALE_SHIFT_S)
                msg.header.stamp = old.to_msg()
                out_pubs[topic].publish(msg)
            else:
                out_pubs[topic].publish(msg)
        return cb
    for topic in TOPICS:
        inj_node.create_subscription(
            TYPES[topic], "/raw/" + topic, make_cb(topic),
            qos_profile_sensor_data)

    def release():
        now = time.monotonic()
        with inj_lock:
            due = [p for p in pending if p[0] <= now]
            pending[:] = [p for p in pending if p[0] > now]
        for _, topic, msg in due:
            out_pubs[topic].publish(msg)
    inj_node.create_timer(0.05, release)

    cmd_pub = con_node.create_publisher(Twist, "/interface/cmd_vel", 10)
    state_pub = con_node.create_publisher(String, "/interface/state", 10)

    def make_con_cb(topic):
        def cb(msg):
            logic.on_message(topic, stamp_s(msg), time.time())
        return cb
    for topic in TOPICS:
        con_node.create_subscription(
            TYPES[topic], "/interface/" + topic, make_con_cb(topic),
            qos_profile_sensor_data)

    def watchdog():
        state = logic.tick(time.time())
        cmd = Twist()
        cmd.linear.x = DRIVE_SPEED if state == "DRIVE" else 0.0
        cmd_pub.publish(cmd)
        s = String()
        s.data = state
        state_pub.publish(s)
    con_node.create_timer(0.05, watchdog)

    executor = MultiThreadedExecutor()
    for node in (pub_node, inj_node, con_node):
        executor.add_node(node)
    import threading
    thread = threading.Thread(target=executor.spin, daemon=True)
    thread.start()
    print("arm %s running %.0f s" % (arm, ARM_DURATION_S), flush=True)
    time.sleep(ARM_DURATION_S)
    executor.shutdown()
    thread.join(timeout=5)
    for node in (pub_node, inj_node, con_node):
        node.destroy_node()
    return {"consumer": logic.summary(), "injector": inj_counts}


def main():
    if "--self-test" in sys.argv:
        return 0 if self_test() else 1
    result = {"pack": "ros-interface-fault-dec22", "simulation_only": True,
              "fence": "synthetic publishers, no drivers, no hardware claim; "
                       "36/50 and graded 9987.4 m unchanged"}
    try:
        import rclpy
    except Exception as exc:  # census gate, installs nothing
        result.update(status="BLOCKED_MISSING_STACK", error=str(exc))
        with open(RESULTS, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2)
        print("STATUS: BLOCKED_MISSING_STACK")
        return 0
    arms = {}
    try:
        rclpy.init()
        for arm in ARMS:
            arms[arm] = run_arm_ros(arm)
            c = arms[arm]["consumer"]
            print("arm %s done: final=%s stale_rejected=%d watchdog=%d"
                  % (arm, c["final_state"], c["stale_rejected"],
                     c["watchdog_fires"]), flush=True)
            time.sleep(1.0)
    except Exception as exc:
        result.update(status="BLOCKED_ERROR", error=repr(exc), arms=arms)
        with open(RESULTS, "w", encoding="utf-8") as fh:
            json.dump(result, fh, indent=2)
        print("STATUS: BLOCKED_ERROR", repr(exc))
        return 0
    finally:
        try:
            rclpy.shutdown()
        except Exception:
            pass
    verdict = check_all(arms)
    result.update(status="OK" if verdict["checker_pass"] else "BAR_MISS",
                  arms=arms, bars=verdict["bars"],
                  checker_pass=verdict["checker_pass"])
    with open(RESULTS, "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)
    print("STATUS:", result["status"], "checker:", verdict["checker_pass"])
    print("Wrote:", RESULTS)
    return 0


if __name__ == "__main__":
    sys.exit(main())
