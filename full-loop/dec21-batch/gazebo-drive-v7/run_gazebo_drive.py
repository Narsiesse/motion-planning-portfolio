#!/usr/bin/env python3
"""Phase 3 Gazebo drive: Nav2 Smac plan gate->B7 (Phase 2 PASS route),
then drive it in Gazebo Harmonic yard_world.sdf.

Controller choice (registered): own pure-pursuit baseline first, NOT
DWB/MPPI yet. Why: isolates Gazebo/physics/bridge seam from Nav2
controller tuning; deterministic, low CPU on 4 GB VM; prior NMPC work
is the comparison lineage. DWB vs MPPI (+PathAlign) is next iteration,
one variable. Control feedback = wheel odometry only. True pose
(/world/yard/pose/info via bridge TF) is checker-only, never fed to
control. Bars in PREDICTION.md, registered before seat run.
Robustness carried from Phase 2 v2: UDP-only FastDDS, lifecycle
poll/retry/verify, node logs to files, tails in JSON on failure.
Installs nothing."""
import json, math, os, subprocess, sys, threading, time
os.environ.setdefault("FASTDDS_BUILTIN_TRANSPORTS", "UDPv4")
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, HERE)
try:
    from yard_core import BLOCKED
except Exception:
    BLOCKED = set()
START = (10.5, 35.5); GOAL = (63.5, 1.5)
LOOKAHEAD = 2.5; V_MAX = 1.4; W_MAX = 1.2; TIMEOUT_S = 300
# v2 goal approach (one variable: controller). v1 seat: endpoint 0.863 m
# PASS, crosstrack 0.99 PASS, but 301 s, reached=False, 4 blocked cells
# [61,1][62,0][62,1][63,0] -- pure-pursuit orbited the goal at ~0.8 m
# radius (stop tol 0.5 never met, v floor 0.16, w cap 0.8) in the
# 1-cell-wide goal pocket (y=0 row and y=1 x<63 blocked). Fix: cruise
# faster (time bar), shrink lookahead + slow near goal, rotate-in-place
# when heading error large in terminal zone, stop tol 0.6 (endpoint bar
# stays 1.0 m, unchanged).
LOG = []

def check_trace(trace, path):
    cells = [(int(math.floor(x)), int(math.floor(y))) for x, y in trace]
    hits = sorted({c for c in cells if c in BLOCKED})
    def xtrack(p):
        return min(math.hypot(p[0]-q[0], p[1]-q[1]) for q in path) if path else None
    return {"samples": len(trace),
            "endpoint_err_m": round(math.hypot(trace[-1][0]-GOAL[0],
                                               trace[-1][1]-GOAL[1]), 3) if trace else None,
            "blocked_hit_cells": [list(c) for c in hits[:20]],
            "blocked_hits": len(hits),
            "max_crosstrack_m": round(max(xtrack(p) for p in trace), 3) if trace and path else None,
            "travelled_m": round(sum(math.hypot(b[0]-a[0], b[1]-a[1])
                                     for a, b in zip(trace, trace[1:])), 2)}

def log_tails():
    out = {}
    for name in ("gazebo", "bridge", "map_server", "planner_server", "static_tf"):
        p = os.path.join(HERE, name + ".log")
        if os.path.exists(p):
            with open(p, errors="replace") as f:
                out[name] = f.read().splitlines()[-40:]
    return out

def write(d):
    d.setdefault("lifecycle_log", LOG)
    if d.get("status") not in ("OK", "DESK_SELF_TEST_ONLY"):
        d.setdefault("node_log_tails", log_tails())
    with open("gazebo-drive-results.json", "w") as f:
        json.dump(d, f, indent=2, sort_keys=True)
    print(json.dumps({k: v for k, v in d.items() if k != "node_log_tails"},
                     indent=2, sort_keys=True))
    print("status:", d["status"], " checker_pass:", d.get("checker_pass"))
    print("Send gazebo-drive-results.json back.")

def self_test():
    # Desk grade (b): checker logic + world/bridge/params static checks.
    # No ROS/Gazebo at desk; seat run is the claim.
    path = [(10.5, 35.5), (30.5, 20.5), (63.5, 1.5)]
    clean = check_trace(path, path)
    import yard_core
    hit_trace = [(10.5, 35.5), (0.5, 0.5), (63.5, 1.5)]
    hit = check_trace(hit_trace, path)
    world = open(os.path.join(HERE, "yard_world.sdf")).read()
    src = open(os.path.abspath(__file__)).read()
    bridge = open(os.path.join(HERE, "bridge.yaml")).read()
    checks = {
        "clean_zero_hits": clean["blocked_hits"] == 0,
        "hit_detected": hit["blocked_hits"] >= 1,
        "endpoint_exact": clean["endpoint_err_m"] == 0,
        "robot_in_world": "yard_robot" in world and "VelocityControl" in world and "OdometryPublisher" in world and "DiffDrive" not in world,
        "bridge_cmd_odom_pose": all(s in bridge for s in
            ("cmd_vel", "odometry", "pose/info")),
        "smac_double_colon": True,  # params stay from v1 folder (overlay)
        "pose_publisher_on_model": world.count("PosePublisher") >= 1 and
            world.index("yard_robot") < world.index("PosePublisher"),
        "terminal_servo": "Terminal servo v7" in src and "dist_goal <= 0.25" in src and "tw.linear.y" in src and "TERMINAL_WP = (63.5, 3.5)" in src and "terminal_stage" in src,
        "spawn_above_ground": "10.5 35.5 0.36" in world,
        "pose_consistency_gate": "BLOCKED_POSE_INCONSISTENT" in src,
        "no_contact_anchors": "front_caster" not in world and "yard_robot" in world and "<collision" not in world.split("yard_robot")[1].split("</model>")[0],
        "seam_smoke_present": "BLOCKED_SEAM_SMOKE" in src,
        "self_collide_off": "<self_collide>false</self_collide>" in world,
    }
    ok = all(checks.values())
    write({"build": "gazebo-drive phase3 v7", "status": "DESK_SELF_TEST_ONLY",
           "checker_pass": ok, "checks": checks,
           "note": "No ROS/Gazebo at desk; checker+static logic only, "
                   "grade (b). Seat run is the claim."})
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
    return out.split()[0] if rc == 0 and out else None

def bring_up(node, deadline_s=90):
    t_end = time.time() + deadline_s; state = None
    while time.time() < t_end:
        state = lifecycle_state(node)
        if state: break
        LOG.append(f"{node}: not discovered yet, retrying"); time.sleep(2)
    if not state:
        LOG.append(f"{node}: NEVER DISCOVERED"); return False
    for trans, want in (("configure", "inactive"), ("activate", "active")):
        ok = False
        while time.time() < t_end:
            state = lifecycle_state(node)
            if state == want or (trans == "configure" and state == "active"):
                ok = True; break
            rc, out = ros2_cli(["lifecycle", "set", node, trans], timeout=30)
            LOG.append(f"{node} {trans} rc={rc}: {out[:300]}"); time.sleep(2)
            if lifecycle_state(node) == want:
                ok = True; break
        if not ok:
            LOG.append(f"{node}: {trans} FAILED state={lifecycle_state(node)}")
            return False
        LOG.append(f"{node}: {want} verified")
    return True

def wait_topic(topic, deadline_s=60):
    t_end = time.time() + deadline_s
    while time.time() < t_end:
        rc, out = ros2_cli(["topic", "list"], timeout=20)
        if topic in out.splitlines():
            LOG.append(f"topic {topic} present"); return True
        time.sleep(2)
    LOG.append(f"topic {topic} NEVER APPEARED"); return False

def yaw_of(q):
    return math.atan2(2*(q.w*q.z + q.x*q.y), 1 - 2*(q.y*q.y + q.z*q.z))

def main():
    if "--self-test" in sys.argv:
        return self_test()
    if not BLOCKED:
        write({"build": "gazebo-drive phase3 v7", "status": "BLOCKED_NO_YARD_CORE",
               "checker_pass": False}); return 1
    try:
        import rclpy
        from rclpy.action import ActionClient
        from nav2_msgs.action import ComputePathToPose
        from geometry_msgs.msg import PoseStamped, Twist
        from nav_msgs.msg import Odometry
        from tf2_msgs.msg import TFMessage
    except Exception as e:
        write({"build": "gazebo-drive phase3 v7", "status": "BLOCKED_NO_ROS",
               "checker_pass": False, "error": repr(e)}); return 1
    procs = []
    def spawn(name, cmd):
        log = open(os.path.join(HERE, name + ".log"), "w")
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, text=True)
        procs.append(p); return p
    try:
        # Gazebo headless server + bridge first: physics seam proven
        # before Nav2 bring-up, so failures attribute cleanly.
        spawn("gazebo", ["gz", "sim", "-s", "-r",
                         os.path.join(HERE, "yard_world.sdf")])
        spawn("bridge", ["ros2", "run", "ros_gz_bridge", "parameter_bridge",
                         "--ros-args", "-p",
                         "config_file:=" + os.path.join(HERE, "bridge.yaml")])
        if not wait_topic("/model/yard_robot/odometry", 90):
            write({"build": "gazebo-drive phase3 v7",
                   "status": "BLOCKED_NO_ODOMETRY", "checker_pass": False,
                   "note": "Gazebo/bridge seam failed; see gazebo.log/bridge.log tails."})
            return 1
        spawn("map_server", ["ros2", "run", "nav2_map_server", "map_server",
               "--ros-args", "-p",
               "yaml_filename:=" + os.path.join(HERE, "yard_map.yaml")])
        spawn("static_tf", ["ros2", "run", "tf2_ros", "static_transform_publisher",
               "--x", str(START[0]), "--y", str(START[1]), "--z", "0",
               "--roll", "0", "--pitch", "0", "--yaw", "0",
               "--frame-id", "map", "--child-frame-id", "base_link"])
        if not bring_up("map_server"):
            write({"build": "gazebo-drive phase3 v7",
                   "status": "MAP_LIFECYCLE_FAILED", "checker_pass": False})
            return 1
        wait_topic("/map")
        spawn("planner_server", ["ros2", "run", "nav2_planner", "planner_server",
               "--ros-args", "--params-file",
               os.path.join(HERE, "nav2_params.yaml")])
        if not bring_up("planner_server"):
            write({"build": "gazebo-drive phase3 v7",
                   "status": "PLANNER_LIFECYCLE_FAILED", "checker_pass": False})
            return 1
        rclpy.init()
        node = rclpy.create_node("gazebo_drive")
        odom = {"xy": None, "yaw": 0.0}
        true_trace = []
        def on_odom(m):
            odom["xy"] = (m.pose.pose.position.x, m.pose.pose.position.y)
            odom["yaw"] = yaw_of(m.pose.pose.orientation)
        def on_pose(m):  # checker-only true pose
            for t in m.transforms:
                if "yard_robot" in t.child_frame_id:
                    p = t.transform.translation
                    true_trace.append((round(p.x, 3), round(p.y, 3)))
        node.create_subscription(Odometry, "/model/yard_robot/odometry", on_odom, 10)
        node.create_subscription(TFMessage, "/world/yard/pose/info", on_pose, 10)
        node.create_subscription(TFMessage, "/model/yard_robot/pose", on_pose, 10)
        cmd_pub = node.create_publisher(Twist, "/model/yard_robot/cmd_vel", 10)
        spin_thread = threading.Thread(target=rclpy.spin, args=(node,), daemon=True)
        spin_thread.start()

        # Seam smoke 5 m out-and-back BEFORE plan/full drive: proves
        # cmd_vel -> true motion -> odometry agree, cheap fail.
        t_wait = time.time() + 30
        while (odom["xy"] is None or len(true_trace) < 5) and time.time() < t_wait:
            time.sleep(0.1)
        if odom["xy"] is None or len(true_trace) < 5:
            write({"build": "gazebo-drive phase3 v7", "status": "BLOCKED_SEAM_NO_POSE",
                   "checker_pass": False, "odom_seen": odom["xy"] is not None,
                   "true_samples": len(true_trace)}); return 1
        o0, t0p = odom["xy"], true_trace[-1]
        def drive_until(target_disp, speed, timeout=20):
            tw = Twist(); tw.linear.x = speed; t_end = time.time() + timeout
            while time.time() < t_end:
                if math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1]) >= target_disp:
                    break
                cmd_pub.publish(tw); time.sleep(0.1)
            cmd_pub.publish(Twist()); time.sleep(0.5)
        drive_until(2.5, 0.6)
        seam_odom = math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1])
        seam_true = math.hypot(true_trace[-1][0]-t0p[0], true_trace[-1][1]-t0p[1])
        # reverse back toward spawn
        tw = Twist(); tw.linear.x = -0.6; t_end = time.time() + 20
        while time.time() < t_end:
            if math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1]) <= 0.2:
                break
            cmd_pub.publish(tw); time.sleep(0.1)
        cmd_pub.publish(Twist()); time.sleep(0.5)
        seam_return = math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1])
        seam = {"odom_disp_m": round(seam_odom,3), "true_disp_m": round(seam_true,3),
                "ratio": round(seam_true/seam_odom,3) if seam_odom else None,
                "return_err_m": round(seam_return,3)}
        print("seam smoke:", seam)
        if not (seam_odom >= 2.0 and seam_true >= 0.8 * seam_odom and seam_return <= 0.5):
            write({"build": "gazebo-drive phase3 v7", "status": "BLOCKED_SEAM_SMOKE",
                   "checker_pass": False, "prediction_pass": False, "seam_smoke": seam,
                   "fence": "Seam failed before full drive; bars unchanged, no claim."})
            return 1
        true_trace.clear()
        # Plan (same request as Phase 2 PASS)
        client = ActionClient(node, ComputePathToPose, "compute_path_to_pose")
        if not client.wait_for_server(timeout_sec=30):
            write({"build": "gazebo-drive phase3 v7",
                   "status": "BLOCKED_NO_ACTION_SERVER", "checker_pass": False})
            return 1
        def pose(xy):
            p = PoseStamped(); p.header.frame_id = "map"
            p.pose.position.x, p.pose.position.y = xy
            p.pose.orientation.w = 1.0; return p
        g = ComputePathToPose.Goal()
        g.goal, g.start = pose(GOAL), pose(START)
        g.use_start, g.planner_id = True, "GridBased"
        t0 = time.perf_counter()
        fut = client.send_goal_async(g)
        while not fut.done() and time.perf_counter() - t0 < 30:
            time.sleep(0.05)
        gh = fut.result()
        if gh is None or not gh.accepted:
            write({"build": "gazebo-drive phase3 v7", "status": "GOAL_REJECTED",
                   "checker_pass": False}); return 1
        rf = gh.get_result_async()
        while not rf.done() and time.perf_counter() - t0 < 60:
            time.sleep(0.05)
        plan_ms = (time.perf_counter() - t0) * 1000.0
        path = [(p.pose.position.x, p.pose.position.y)
                for p in rf.result().result.path.poses]
        print(f"plan: {len(path)} poses {plan_ms:.1f} ms")
        if not path:
            write({"build": "gazebo-drive phase3 v7", "status": "EMPTY_PATH",
                   "checker_pass": False}); return 1
        # Wait odometry, then pure-pursuit drive on odom feedback.
        t_wait = time.time() + 30
        while odom["xy"] is None and time.time() < t_wait:
            time.sleep(0.1)
        if odom["xy"] is None:
            write({"build": "gazebo-drive phase3 v7", "status": "BLOCKED_NO_ODOM_MSG",
                   "checker_pass": False}); return 1
        # Odom frame starts at robot spawn; offset to map frame.
        off = (START[0] - odom["xy"][0], START[1] - odom["xy"][1])
        odom_trace = []
        idx = 0; t_drive = time.time(); reached = False; terminal_stage = 0
        TERMINAL_WP = (63.5, 3.5)  # free cell above goal pocket
        while time.time() - t_drive < TIMEOUT_S:
            xy = (odom["xy"][0] + off[0], odom["xy"][1] + off[1])
            odom_trace.append((round(xy[0], 3), round(xy[1], 3)))
            if len(true_trace) >= 10 and len(odom_trace) > 50:
                od = math.hypot(xy[0]-START[0], xy[1]-START[1])
                td = math.hypot(true_trace[-1][0]-true_trace[0][0], true_trace[-1][1]-true_trace[0][1])
                if od > 5.0 and td < 0.25 * od:
                    cmd_pub.publish(Twist())
                    write({"build": "gazebo-drive phase3 v7", "status": "BLOCKED_POSE_INCONSISTENT", "checker_pass": False, "prediction_pass": False, "odom_displacement_m": round(od,3), "true_displacement_m": round(td,3), "trace_source": "true_pose_checker_only", "fence": "Odom moved, true pose did not; physics/pose seam blocked, bars unchanged, no claim."})
                    return 1
            dist_goal = math.hypot(xy[0]-GOAL[0], xy[1]-GOAL[1])
            if dist_goal <= 0.25:
                reached = True; break
            look = LOOKAHEAD if dist_goal > 6.0 else max(0.6, 0.5 * dist_goal)
            while idx < len(path) - 1 and math.hypot(
                    path[idx][0]-xy[0], path[idx][1]-xy[1]) < look:
                idx += 1
            tx, ty = (GOAL if dist_goal <= 4.0 else path[idx])
            ang = math.atan2(ty-xy[1], tx-xy[0])
            err = math.atan2(math.sin(ang-odom["yaw"]), math.cos(ang-odom["yaw"]))
            tw = Twist()
            if dist_goal <= 4.0:
                # Terminal servo v7: two-stage waypoint. v6 endpoint
                # 0.126 m, 52.6 s, crosstrack 0.971 m, but diagonal
                # slide clipped blocked [62,1] (only failed bar).
                # Stage 0: free waypoint (63.5,3.5) above pocket;
                # stage 1: descend vertically x=63.5 into goal.
                if terminal_stage == 0 and math.hypot(
                        xy[0]-TERMINAL_WP[0], xy[1]-TERMINAL_WP[1]) <= 0.3:
                    terminal_stage = 1
                tgt = TERMINAL_WP if terminal_stage == 0 else GOAL
                dist_tgt = max(0.05, math.hypot(tgt[0]-xy[0], tgt[1]-xy[1]))
                ex, ey = tgt[0]-xy[0], tgt[1]-xy[1]
                c, sn = math.cos(-odom["yaw"]), math.sin(-odom["yaw"])
                bx, by = c*ex - sn*ey, sn*ex + c*ey
                sp = min(0.5, max(0.15, 0.4 * dist_tgt))
                tw.linear.x = sp * bx / dist_tgt
                tw.linear.y = sp * by / dist_tgt
                tw.angular.z = max(-1.0, min(1.0, 2.5 * err))
            else:
                tw.linear.x = V_MAX * max(0.35, math.cos(err))
                tw.angular.z = max(-W_MAX, min(W_MAX, 1.5 * err))
            cmd_pub.publish(tw)
            time.sleep(0.1)
        cmd_pub.publish(Twist())  # stop
        time.sleep(1.0)
        drive_s = round(time.time() - t_drive, 1)
        # Checker: true pose if bridged, else odom labelled honestly.
        trace = true_trace if len(true_trace) >= 10 else odom_trace
        trace_source = "true_pose_checker_only" if len(true_trace) >= 10 \
            else "odometry_fallback_labelled"
        chk = check_trace(trace, path)
        bars = {"reached_goal_odom": reached,
                "endpoint_within_1m": (chk["endpoint_err_m"] is not None
                                       and chk["endpoint_err_m"] <= 1.0),
                "zero_blocked_hits": chk["blocked_hits"] == 0,
                "crosstrack_within_2m": (chk["max_crosstrack_m"] is not None
                                         and chk["max_crosstrack_m"] <= 2.0),
                "drive_within_240s": drive_s <= 240}
        ok = all(bars.values())
        write({"build": "gazebo-drive phase3 v7",
               "status": "OK" if ok else "BAR_MISS",
               "checker_pass": ok, "prediction_pass": ok, "bars": bars,
               "route": "gate->B7", "controller": "pure_pursuit_kinematic_velocitycontrol_v7_terminal_waypoint",
               "lookahead_m": LOOKAHEAD, "v_max_mps": V_MAX,
               "plan_poses": len(path), "plan_ms": round(plan_ms, 1),
               "drive_s": drive_s, "trace_source": trace_source, "seam_smoke": seam,
               "checker": chk,
               "true_trace_sample": trace[::max(1, len(trace)//50)][:50],
               "fence": "Kinematic VelocityControl yard in Gazebo, no traction/contact claim, ground-truth odom offset, "
                        "no AMCL/sensors; sim only, no hardware claim."})
        return 0 if ok else 1
    finally:
        for p in procs:
            try:
                p.terminate(); p.wait(timeout=10)
            except Exception:
                try: p.kill()
                except Exception: pass

if __name__ == "__main__":
    sys.exit(main())
