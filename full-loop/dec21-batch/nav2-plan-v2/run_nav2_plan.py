#!/usr/bin/env python3
"""Phase 2 Nav2 plan-only v2: map_server + planner_server (SmacPlanner2D),
ComputePathToPose gate->B7, independent checker vs yard blocked set.
v2 fixes (seat v1 EMPTY_PATH): Smac plugin type uses :: not / (slash form
refused at configure, Dec 7 lesson); UDP-only FastDDS transport (stale
SHM lock broke lifecycle CLI discovery); lifecycle transitions polled
with retries and state verification instead of fixed sleep; node logs
to files (undrained PIPE could block nodes) and tails in results JSON.
Checker and bars unchanged from v1. Installs nothing."""
import json, math, os, signal, statistics, subprocess, sys, time
os.environ.setdefault("FASTDDS_BUILTIN_TRANSPORTS", "UDPv4")
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, HERE)
try:
    from yard_core import BLOCKED
except Exception:
    BLOCKED = set()  # desk overlay self-test only; seat folder has yard_core
START = (10.5, 35.5); GOAL = (63.5, 1.5); N_STEADY = 20
LIFECYCLE_LOG = []

def check_path(pts, blocked=None):
    blocked = BLOCKED if blocked is None else blocked
    cells = [(int(math.floor(x)), int(math.floor(y))) for x, y in pts]
    hits = [c for c in cells if c in blocked]
    length = sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(pts, pts[1:]))
    return {"poses": len(pts), "length_m": round(length, 3),
            "start_err_m": round(math.hypot(pts[0][0]-START[0], pts[0][1]-START[1]), 3) if pts else None,
            "goal_err_m": round(math.hypot(pts[-1][0]-GOAL[0], pts[-1][1]-GOAL[1]), 3) if pts else None,
            "blocked_hits": len(hits), "hit_cells_sample": hits[:10]}

def log_tails():
    out = {}
    for name in ("map_server", "planner_server", "static_tf"):
        p = os.path.join(HERE, name + ".log")
        if os.path.exists(p):
            with open(p, errors="replace") as f:
                out[name] = f.read().splitlines()[-40:]
    return out

def write(d):
    d.setdefault("lifecycle_log", LIFECYCLE_LOG)
    if d.get("status") not in ("OK", "DESK_SELF_TEST_ONLY"):
        d.setdefault("node_log_tails", log_tails())
    with open("nav2-plan-results.json", "w") as f:
        json.dump(d, f, indent=2, sort_keys=True)
    print(json.dumps(d, indent=2, sort_keys=True))
    print("status:", d["status"], " checker_pass:", d.get("checker_pass"))
    print("Send nav2-plan-results.json back.")

def self_test():
    # Desk seam test grade (b): checker logic on synthetic route/blocked,
    # plus params plugin-form check. No ROS at desk; seat run is claim.
    pts = [(10.5, 35.5), (30.5, 20.5), (63.5, 1.5)]
    c = check_path(pts, blocked={(30, 20)})
    c2 = check_path(pts, blocked=set())
    params = open(os.path.join(HERE, "nav2_params.yaml")).read()
    plugin_ok = "nav2_smac_planner::SmacPlanner2D" in params and \
        "nav2_smac_planner/SmacPlanner2D" not in params
    ok = c["blocked_hits"] == 1 and c2["blocked_hits"] == 0 and \
        c2["start_err_m"] == 0 and c2["goal_err_m"] == 0 and plugin_ok
    write({"build": "nav2-plan phase2 v2", "status": "DESK_SELF_TEST_ONLY",
           "checker_pass": ok, "plugin_double_colon": plugin_ok,
           "synthetic_hit_check": c, "synthetic_clean_check": c2,
           "note": "No ROS at desk; checker+params logic only, grade (b). "
                   "Seat run is the claim."})
    return 0 if ok else 1

def ros2_cli(args, timeout=30):
    try:
        r = subprocess.run(["ros2"] + args, capture_output=True,
                           text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as e:
        return -1, repr(e)

def lifecycle_state(node):
    rc, out = ros2_cli(["lifecycle", "get", node], timeout=20)
    # e.g. "unconfigured [1]" / "inactive [2]" / "active [3]"
    return out.split()[0] if rc == 0 and out else None

def bring_up(node, deadline_s=90):
    """configure+activate with discovery wait, retries, state verify."""
    t_end = time.time() + deadline_s
    state = None
    while time.time() < t_end:
        state = lifecycle_state(node)
        if state:
            break
        LIFECYCLE_LOG.append(f"{node}: not discovered yet, retrying")
        time.sleep(2)
    if not state:
        LIFECYCLE_LOG.append(f"{node}: NEVER DISCOVERED")
        return False
    for trans, want in (("configure", "inactive"), ("activate", "active")):
        ok = False
        while time.time() < t_end:
            state = lifecycle_state(node)
            if state == want or (trans == "configure" and state == "active"):
                ok = True; break
            rc, out = ros2_cli(["lifecycle", "set", node, trans], timeout=30)
            LIFECYCLE_LOG.append(f"{node} {trans} rc={rc}: {out[:300]}")
            time.sleep(2)
            if lifecycle_state(node) == want:
                ok = True; break
        if not ok:
            LIFECYCLE_LOG.append(f"{node}: {trans} FAILED, state={lifecycle_state(node)}")
            return False
        LIFECYCLE_LOG.append(f"{node}: {want} verified")
    return True

def wait_topic(topic, deadline_s=60):
    t_end = time.time() + deadline_s
    while time.time() < t_end:
        rc, out = ros2_cli(["topic", "list"], timeout=20)
        if topic in out.splitlines():
            LIFECYCLE_LOG.append(f"topic {topic} present")
            return True
        time.sleep(2)
    LIFECYCLE_LOG.append(f"topic {topic} NEVER APPEARED")
    return False

def main():
    if "--self-test" in sys.argv:
        return self_test()
    if not BLOCKED:
        write({"build": "nav2-plan phase2 v2", "status": "BLOCKED_NO_YARD_CORE",
               "checker_pass": False,
               "note": "yard_core.py missing: unzip v2 OVER the v1 "
                       "~/nav2-plan-dec21 folder (SEAT-STEPS.md)."})
        return 1
    try:
        import rclpy
        from rclpy.action import ActionClient
        from nav2_msgs.action import ComputePathToPose
        from geometry_msgs.msg import PoseStamped
    except Exception as e:
        write({"build": "nav2-plan phase2 v2", "status": "BLOCKED_NO_ROS",
               "checker_pass": False, "error": repr(e),
               "note": "Source /opt/ros/jazzy/setup.bash first (RUN.sh does)."})
        return 1
    procs = []
    def spawn(name, cmd):
        log = open(os.path.join(HERE, name + ".log"), "w")
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, text=True)
        procs.append(p); return p
    try:
        spawn("map_server", ["ros2", "run", "nav2_map_server", "map_server",
               "--ros-args", "-p",
               "yaml_filename:=" + os.path.join(HERE, "yard_map.yaml")])
        spawn("static_tf", ["ros2", "run", "tf2_ros", "static_transform_publisher",
               "--x", str(START[0]), "--y", str(START[1]), "--z", "0",
               "--roll", "0", "--pitch", "0", "--yaw", "0",
               "--frame-id", "map", "--child-frame-id", "base_link"])
        if not bring_up("map_server"):
            write({"build": "nav2-plan phase2 v2", "status": "MAP_LIFECYCLE_FAILED",
                   "checker_pass": False}); return 1
        wait_topic("/map")
        spawn("planner_server", ["ros2", "run", "nav2_planner", "planner_server",
               "--ros-args", "--params-file",
               os.path.join(HERE, "nav2_params.yaml")])
        if not bring_up("planner_server"):
            write({"build": "nav2-plan phase2 v2",
                   "status": "PLANNER_LIFECYCLE_FAILED",
                   "checker_pass": False}); return 1
        rclpy.init()
        node = rclpy.create_node("nav2_plan_client")
        client = ActionClient(node, ComputePathToPose, "compute_path_to_pose")
        if not client.wait_for_server(timeout_sec=30):
            write({"build": "nav2-plan phase2 v2",
                   "status": "BLOCKED_NO_ACTION_SERVER",
                   "checker_pass": False}); return 1
        def pose(xy):
            p = PoseStamped(); p.header.frame_id = "map"
            p.header.stamp = node.get_clock().now().to_msg()
            p.pose.position.x, p.pose.position.y = xy
            p.pose.orientation.w = 1.0
            return p
        lat, last = [], None
        for i in range(1 + N_STEADY):
            g = ComputePathToPose.Goal()
            g.goal, g.start = pose(GOAL), pose(START)
            g.use_start, g.planner_id = True, "GridBased"
            t0 = time.perf_counter()
            fut = client.send_goal_async(g)
            rclpy.spin_until_future_complete(node, fut, timeout_sec=30)
            gh = fut.result()
            if gh is None or not gh.accepted:
                write({"build": "nav2-plan phase2 v2", "status": "GOAL_REJECTED",
                       "checker_pass": False, "request": i}); return 1
            rf = gh.get_result_async()
            rclpy.spin_until_future_complete(node, rf, timeout_sec=60)
            lat.append((time.perf_counter() - t0) * 1000.0)
            last = rf.result().result
            pts = [(p.pose.position.x, p.pose.position.y)
                   for p in last.path.poses]
            print(f"request {i}: {lat[-1]:.1f} ms poses={len(pts)}")
            if not pts:
                write({"build": "nav2-plan phase2 v2", "status": "EMPTY_PATH",
                       "checker_pass": False, "request": i,
                       "latency_ms": lat}); return 1
        pts = [(p.pose.position.x, p.pose.position.y) for p in last.path.poses]
        c = check_path(pts); steady = lat[1:]
        bars = {"path_returned": len(pts) > 1,
                "start_within_1m": c["start_err_m"] <= 1.0,
                "goal_within_1m": c["goal_err_m"] <= 1.0,
                "zero_blocked_hits": c["blocked_hits"] == 0,
                "steady_median_under_200ms": statistics.median(steady) < 200}
        write({"build": "nav2-plan phase2 v2",
               "status": "OK" if all(bars.values()) else "MISS",
               "route": "gate->B7",
               "planner": "nav2_smac_planner::SmacPlanner2D",
               "inflation_radius_m": 0.55, "robot_radius_m": 0.35,
               "path": c,
               "path_points": [[round(x, 3), round(y, 3)] for x, y in pts],
               "grid_reference_length_m_approx": 67.2,
               "latency_ms": {"first": round(lat[0], 2),
                              "steady_median": round(statistics.median(steady), 2),
                              "steady_max": round(max(steady), 2),
                              "n_steady": len(steady),
                              "all": [round(v, 2) for v in lat]},
               "bars": bars, "prediction_pass": all(bars.values()),
               "checker_pass": all(bars.values())})
        node.destroy_node(); rclpy.shutdown()
        return 0 if all(bars.values()) else 1
    finally:
        for p in procs:
            if p.poll() is None:
                p.send_signal(signal.SIGINT)
        for p in procs:
            try:
                p.wait(timeout=10)
            except Exception:
                p.kill()

if __name__ == "__main__":
    sys.exit(main())
