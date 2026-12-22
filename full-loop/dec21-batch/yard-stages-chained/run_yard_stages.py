#!/usr/bin/env python3
"""Yard stages chained in one Gazebo session (VM, Jazzy/Harmonic).

Chain: gate (10,35) -> stop (63,35) -> B7 (63,1) -> east (200,35)
-> return gate (10,35). No respawn, no teleport between stages:
each stage end is the next stage start, graded by a handoff checker
(nominal node equality + true-pose continuity gap).

Reuses the v7 seat-PASS kinematic drive exactly: VelocityControl +
OdometryPublisher, seam smoke first, Nav2 Smac plan per stage, own
pure-pursuit (lookahead 2.5 m, v_max 1.4 m/s) on odometry feedback,
holonomic terminal servo within 4 m, two-stage waypoint (63.5,3.5)
into the B7 pocket, same waypoint as egress leaving B7. True pose
is checker-only, never fed to control. Bars in PREDICTION.md,
registered before seat run. Installs nothing."""
import json, math, os, subprocess, sys, threading, time
os.environ.setdefault("FASTDDS_BUILTIN_TRANSPORTS", "UDPv4")
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, HERE)
try:
    from yard_core import BLOCKED
except Exception:
    BLOCKED = set()
RESULTS = "yard-stages-chained-results-dec21.json"  # unique name, no overwrite trap
NODES = [("gate", (10.5, 35.5)), ("stop", (63.5, 35.5)),
         ("B7", (63.5, 1.5)), ("east", (200.5, 35.5)),
         ("gate", (10.5, 35.5))]
STAGES = [(NODES[i][0] + "->" + NODES[i+1][0], NODES[i][1], NODES[i+1][1])
          for i in range(len(NODES) - 1)]
LOOKAHEAD = 2.5; V_MAX = 1.4; W_MAX = 1.2; STAGE_TIMEOUT_S = 300
POCKET_WP = (63.5, 3.5)  # free cell above B7 pocket (v7 terminal/egress)
LOG = []

def check_trace(trace, path, goal):
    cells = [(int(math.floor(x)), int(math.floor(y))) for x, y in trace]
    hits = sorted({c for c in cells if c in BLOCKED})
    def xtrack(p):
        return min(math.hypot(p[0]-q[0], p[1]-q[1]) for q in path) if path else None
    return {"samples": len(trace),
            "start_xy": list(trace[0]) if trace else None,
            "end_xy": list(trace[-1]) if trace else None,
            "endpoint_err_m": round(math.hypot(trace[-1][0]-goal[0],
                                               trace[-1][1]-goal[1]), 3) if trace else None,
            "blocked_hit_cells": [list(c) for c in hits[:20]],
            "blocked_hits": len(hits),
            "max_crosstrack_m": round(max(xtrack(p) for p in trace), 3) if trace and path else None,
            "travelled_m": round(sum(math.hypot(b[0]-a[0], b[1]-a[1])
                                     for a, b in zip(trace, trace[1:])), 2)}

def handoff_check(stage_results):
    """Independent handoff checker: nominal goal_i == start_{i+1}
    exactly, true-pose continuity gap <= 1.0 m, closed loop."""
    hs = []
    for i in range(len(stage_results) - 1):
        a, b = stage_results[i], stage_results[i+1]
        nominal = STAGES[i][2] == STAGES[i+1][1]
        gap = None
        if a["checker"]["end_xy"] and b["checker"]["start_xy"]:
            gap = round(math.hypot(a["checker"]["end_xy"][0]-b["checker"]["start_xy"][0],
                                   a["checker"]["end_xy"][1]-b["checker"]["start_xy"][1]), 3)
        hs.append({"from_stage": a["stage"], "to_stage": b["stage"],
                   "node": NODES[i+1][0], "nominal_exact": nominal,
                   "true_gap_m": gap,
                   "pass": bool(nominal and gap is not None and gap <= 1.0)})
    return hs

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
    with open(RESULTS, "w") as f:
        json.dump(d, f, indent=2, sort_keys=True)
    print(json.dumps({k: v for k, v in d.items() if k != "node_log_tails"},
                     indent=2, sort_keys=True))
    print("status:", d["status"], " checker_pass:", d.get("checker_pass"))
    print("Send", RESULTS, "back.")

def self_test():
    # Desk grade (b): checker/handoff logic + static checks. No
    # ROS/Gazebo at desk; seat run is the claim. A* stage paths are
    # the desk proxy for Smac plans.
    import yard_core
    stage_results, astar_ok = [], True
    for (name, s, g), (cs, cg) in zip(STAGES,
            [((10,35),(63,35)), ((63,35),(63,1)), ((63,1),(200,35)), ((200,35),(10,35))]):
        p, c, e = yard_core.astar(BLOCKED, cs, cg)
        ok, reasons, cost = yard_core.check_path(BLOCKED, p, cs, cg)
        astar_ok = astar_ok and ok
        path = [(x+0.5, y+0.5) for x, y in p]
        stage_results.append({"stage": name, "checker": check_trace(path, path, g)})
    hs = handoff_check(stage_results)
    hit = check_trace([(10.5, 35.5), (0.5, 0.5), (63.5, 35.5)],
                      [(10.5, 35.5), (63.5, 35.5)], (63.5, 35.5))
    world = open(os.path.join(HERE, "yard_world.sdf")).read()
    src = open(os.path.abspath(__file__)).read()
    bridge = open(os.path.join(HERE, "bridge.yaml")).read()
    checks = {
        "astar_all_stages_clean": astar_ok,
        "astar_zero_hits": all(r["checker"]["blocked_hits"] == 0 for r in stage_results),
        "handoff_nominal_exact": all(h["nominal_exact"] for h in hs) and len(hs) == 3,
        "handoff_gap_zero_on_proxy": all(h["true_gap_m"] == 0 for h in hs),
        "closed_loop_gate": NODES[0] == NODES[-1],
        "hit_detected": hit["blocked_hits"] >= 1,
        "robot_kinematic": "yard_robot" in world and "VelocityControl" in world
            and "OdometryPublisher" in world and "DiffDrive" not in world,
        "bridge_cmd_odom_pose": all(s in bridge for s in ("cmd_vel", "odometry", "pose/info")),
        "pocket_waypoint": "POCKET_WP = (63.5, 3.5)" in src and "egress" in src,
        "seam_smoke_present": "BLOCKED_SEAM_SMOKE" in src,
        "unique_results_name": RESULTS == "yard-stages-chained-results-dec21.json",
        "spawn_gate": "10.5 35.5 0.36" in world,
    }
    ok = all(checks.values())
    write({"build": "yard-stages-chained dec21", "status": "DESK_SELF_TEST_ONLY",
           "checker_pass": ok, "checks": checks,
           "stage_proxy": [{"stage": r["stage"], "checker": r["checker"]}
                           for r in stage_results],
           "handoffs_proxy": hs,
           "note": "No ROS/Gazebo at desk; checker+handoff logic only, "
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
        write({"build": "yard-stages-chained dec21", "status": "BLOCKED_NO_YARD_CORE",
               "checker_pass": False}); return 1
    try:
        import rclpy
        from rclpy.action import ActionClient
        from nav2_msgs.action import ComputePathToPose
        from geometry_msgs.msg import PoseStamped, Twist
        from nav_msgs.msg import Odometry
        from tf2_msgs.msg import TFMessage
    except Exception as e:
        write({"build": "yard-stages-chained dec21", "status": "BLOCKED_NO_ROS",
               "checker_pass": False, "error": repr(e)}); return 1
    procs = []
    def spawn(name, cmd):
        log = open(os.path.join(HERE, name + ".log"), "w")
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, text=True)
        procs.append(p); return p
    try:
        spawn("gazebo", ["gz", "sim", "-s", "-r",
                         os.path.join(HERE, "yard_world.sdf")])
        spawn("bridge", ["ros2", "run", "ros_gz_bridge", "parameter_bridge",
                         "--ros-args", "-p",
                         "config_file:=" + os.path.join(HERE, "bridge.yaml")])
        if not wait_topic("/model/yard_robot/odometry", 90):
            write({"build": "yard-stages-chained dec21",
                   "status": "BLOCKED_NO_ODOMETRY", "checker_pass": False,
                   "note": "Gazebo/bridge seam failed; see log tails."})
            return 1
        spawn("map_server", ["ros2", "run", "nav2_map_server", "map_server",
               "--ros-args", "-p",
               "yaml_filename:=" + os.path.join(HERE, "yard_map.yaml")])
        spawn("static_tf", ["ros2", "run", "tf2_ros", "static_transform_publisher",
               "--x", str(NODES[0][1][0]), "--y", str(NODES[0][1][1]), "--z", "0",
               "--roll", "0", "--pitch", "0", "--yaw", "0",
               "--frame-id", "map", "--child-frame-id", "base_link"])
        if not bring_up("map_server"):
            write({"build": "yard-stages-chained dec21",
                   "status": "MAP_LIFECYCLE_FAILED", "checker_pass": False})
            return 1
        wait_topic("/map")
        spawn("planner_server", ["ros2", "run", "nav2_planner", "planner_server",
               "--ros-args", "--params-file",
               os.path.join(HERE, "nav2_params.yaml")])
        if not bring_up("planner_server"):
            write({"build": "yard-stages-chained dec21",
                   "status": "PLANNER_LIFECYCLE_FAILED", "checker_pass": False})
            return 1
        rclpy.init()
        node = rclpy.create_node("yard_stages_chained")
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
        threading.Thread(target=rclpy.spin, args=(node,), daemon=True).start()

        # Seam smoke (v7, unchanged) before chain: cheap fail.
        t_wait = time.time() + 30
        while (odom["xy"] is None or len(true_trace) < 5) and time.time() < t_wait:
            time.sleep(0.1)
        if odom["xy"] is None or len(true_trace) < 5:
            write({"build": "yard-stages-chained dec21", "status": "BLOCKED_SEAM_NO_POSE",
                   "checker_pass": False, "odom_seen": odom["xy"] is not None,
                   "true_samples": len(true_trace)}); return 1
        o0, t0p = odom["xy"], true_trace[-1]
        tw = Twist(); tw.linear.x = 0.6; t_end = time.time() + 20
        while time.time() < t_end:
            if math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1]) >= 2.5: break
            cmd_pub.publish(tw); time.sleep(0.1)
        cmd_pub.publish(Twist()); time.sleep(0.5)
        seam_odom = math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1])
        seam_true = math.hypot(true_trace[-1][0]-t0p[0], true_trace[-1][1]-t0p[1])
        tw = Twist(); tw.linear.x = -0.6; t_end = time.time() + 20
        while time.time() < t_end:
            if math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1]) <= 0.2: break
            cmd_pub.publish(tw); time.sleep(0.1)
        cmd_pub.publish(Twist()); time.sleep(0.5)
        seam_return = math.hypot(odom["xy"][0]-o0[0], odom["xy"][1]-o0[1])
        seam = {"odom_disp_m": round(seam_odom, 3), "true_disp_m": round(seam_true, 3),
                "ratio": round(seam_true/seam_odom, 3) if seam_odom else None,
                "return_err_m": round(seam_return, 3)}
        print("seam smoke:", seam)
        if not (seam_odom >= 2.0 and seam_true >= 0.8 * seam_odom and seam_return <= 0.5):
            write({"build": "yard-stages-chained dec21", "status": "BLOCKED_SEAM_SMOKE",
                   "checker_pass": False, "prediction_pass": False, "seam_smoke": seam,
                   "fence": "Seam failed before chain; bars unchanged, no claim."})
            return 1
        true_trace.clear()
        off = (NODES[0][1][0] - odom["xy"][0], NODES[0][1][1] - odom["xy"][1])

        client = ActionClient(node, ComputePathToPose, "compute_path_to_pose")
        if not client.wait_for_server(timeout_sec=30):
            write({"build": "yard-stages-chained dec21",
                   "status": "BLOCKED_NO_ACTION_SERVER", "checker_pass": False})
            return 1
        def pose(xy):
            p = PoseStamped(); p.header.frame_id = "map"
            p.pose.position.x, p.pose.position.y = xy
            p.pose.orientation.w = 1.0; return p
        def plan(start, goal):
            g = ComputePathToPose.Goal()
            g.goal, g.start = pose(goal), pose(start)
            g.use_start, g.planner_id = True, "GridBased"
            t0 = time.perf_counter()
            fut = client.send_goal_async(g)
            while not fut.done() and time.perf_counter() - t0 < 30:
                time.sleep(0.05)
            gh = fut.result()
            if gh is None or not gh.accepted:
                return None, (time.perf_counter()-t0)*1000.0
            rf = gh.get_result_async()
            while not rf.done() and time.perf_counter() - t0 < 60:
                time.sleep(0.05)
            path = [(p.pose.position.x, p.pose.position.y)
                    for p in rf.result().result.path.poses]
            return path, (time.perf_counter()-t0)*1000.0

        stage_results = []
        chain_t0 = time.time()
        for name, start, goal in STAGES:
            path, plan_ms = plan(start, goal)
            print(f"{name}: plan {len(path) if path else 0} poses {plan_ms:.1f} ms")
            if not path:
                write({"build": "yard-stages-chained dec21", "status": "EMPTY_PATH",
                       "checker_pass": False, "prediction_pass": False,
                       "failed_stage": name, "stages": stage_results,
                       "seam_smoke": seam}); return 1
            marker = len(true_trace)
            odom_trace = []
            idx = 0; t_drive = time.time(); reached = False
            terminal_stage = 0
            egress = (start == (63.5, 1.5))  # leaving B7 pocket via waypoint
            while time.time() - t_drive < STAGE_TIMEOUT_S:
                xy = (odom["xy"][0] + off[0], odom["xy"][1] + off[1])
                odom_trace.append((round(xy[0], 3), round(xy[1], 3)))
                seg = true_trace[marker:]
                if len(seg) >= 10 and len(odom_trace) > 50:
                    od = math.hypot(xy[0]-start[0], xy[1]-start[1])
                    td = math.hypot(seg[-1][0]-seg[0][0], seg[-1][1]-seg[0][1])
                    if od > 5.0 and td < 0.25 * od:
                        cmd_pub.publish(Twist())
                        write({"build": "yard-stages-chained dec21",
                               "status": "BLOCKED_POSE_INCONSISTENT",
                               "checker_pass": False, "prediction_pass": False,
                               "failed_stage": name, "stages": stage_results,
                               "odom_displacement_m": round(od, 3),
                               "true_displacement_m": round(td, 3),
                               "seam_smoke": seam}); return 1
                dist_goal = math.hypot(xy[0]-goal[0], xy[1]-goal[1])
                if dist_goal <= 0.25:
                    reached = True; break
                look = LOOKAHEAD if dist_goal > 6.0 else max(0.6, 0.5 * dist_goal)
                while idx < len(path) - 1 and math.hypot(
                        path[idx][0]-xy[0], path[idx][1]-xy[1]) < look:
                    idx += 1
                tx, ty = (goal if dist_goal <= 4.0 else path[idx])
                if egress:
                    tx, ty = POCKET_WP
                    if math.hypot(xy[0]-tx, xy[1]-ty) <= 0.3:
                        egress = False
                ang = math.atan2(ty-xy[1], tx-xy[0])
                err = math.atan2(math.sin(ang-odom["yaw"]), math.cos(ang-odom["yaw"]))
                tw = Twist()
                if dist_goal <= 4.0 or egress:
                    # Holonomic terminal servo (v7). B7 arrival is
                    # two-stage via pocket waypoint; B7 egress same.
                    if goal == (63.5, 1.5):
                        if terminal_stage == 0 and math.hypot(
                                xy[0]-POCKET_WP[0], xy[1]-POCKET_WP[1]) <= 0.3:
                            terminal_stage = 1
                        tgt = POCKET_WP if terminal_stage == 0 else goal
                    else:
                        tgt = POCKET_WP if egress else goal
                    dist_tgt = max(0.05, math.hypot(tgt[0]-xy[0], tgt[1]-xy[1]))
                    ex, ey = tgt[0]-xy[0], tgt[1]-xy[1]
                    c, sn = math.cos(-odom["yaw"]), math.sin(-odom["yaw"])
                    bx, by = c*ex - sn*ey, sn*ex + c*ey
                    sp = 0.5 if egress else min(0.5, max(0.15, 0.4 * dist_tgt))
                    tw.linear.x = sp * bx / dist_tgt
                    tw.linear.y = sp * by / dist_tgt
                    tw.angular.z = max(-1.0, min(1.0, 2.5 * err))
                else:
                    tw.linear.x = V_MAX * max(0.35, math.cos(err))
                    tw.angular.z = max(-W_MAX, min(W_MAX, 1.5 * err))
                cmd_pub.publish(tw)
                time.sleep(0.1)
            cmd_pub.publish(Twist()); time.sleep(1.0)
            drive_s = round(time.time() - t_drive, 1)
            seg = true_trace[marker:]
            trace = seg if len(seg) >= 10 else odom_trace
            trace_source = "true_pose_checker_only" if len(seg) >= 10 \
                else "odometry_fallback_labelled"
            chk = check_trace(trace, path, goal)
            bars = {"reached_goal_odom": reached,
                    "endpoint_within_1m": (chk["endpoint_err_m"] is not None
                                           and chk["endpoint_err_m"] <= 1.0),
                    "zero_blocked_hits": chk["blocked_hits"] == 0,
                    "crosstrack_within_2m": (chk["max_crosstrack_m"] is not None
                                             and chk["max_crosstrack_m"] <= 2.0)}
            stage_results.append(
                {"stage": name, "start_xy": list(start), "goal_xy": list(goal),
                 "plan_poses": len(path), "plan_ms": round(plan_ms, 1),
                 "drive_s": drive_s, "trace_source": trace_source,
                 "bars": bars, "checker": chk,
                 "true_trace_sample": trace[::max(1, len(trace)//30)][:30]})
            print(name, "reached", reached, "endpoint", chk["endpoint_err_m"],
                  "hits", chk["blocked_hits"], "xtrack", chk["max_crosstrack_m"],
                  "drive_s", drive_s)
            if not reached:
                hs = handoff_check(stage_results)
                write({"build": "yard-stages-chained dec21", "status": "BAR_MISS",
                       "checker_pass": False, "prediction_pass": False,
                       "failed_stage": name, "stages": stage_results,
                       "handoffs": hs, "seam_smoke": seam,
                       "fence": "Stage not reached; chain aborted, later "
                                "stages not faked. Miss stands."})
                return 1
        total_s = round(time.time() - chain_t0, 1)
        hs = handoff_check(stage_results)
        bars = {
            "all_stages_reached": all(r["bars"]["reached_goal_odom"] for r in stage_results),
            "all_endpoints_within_1m": all(r["bars"]["endpoint_within_1m"] for r in stage_results),
            "zero_blocked_hits_total": sum(r["checker"]["blocked_hits"] for r in stage_results) == 0,
            "all_crosstrack_within_2m": all(r["bars"]["crosstrack_within_2m"] for r in stage_results),
            "all_handoffs_pass": len(hs) == 3 and all(h["pass"] for h in hs),
            "closed_loop_gate": stage_results[-1]["checker"]["endpoint_err_m"] <= 1.0,
            "total_within_600s": total_s <= 600,
        }
        ok = all(bars.values())
        write({"build": "yard-stages-chained dec21",
               "status": "OK" if ok else "BAR_MISS",
               "checker_pass": ok, "prediction_pass": ok, "bars": bars,
               "route": "gate->stop->B7->east->gate",
               "controller": "pure_pursuit_kinematic_velocitycontrol_v7_terminal_waypoint_chained",
               "lookahead_m": LOOKAHEAD, "v_max_mps": V_MAX,
               "total_drive_s": total_s,
               "total_travelled_m": round(sum(r["checker"]["travelled_m"]
                                              for r in stage_results), 2),
               "stages": stage_results, "handoffs": hs, "seam_smoke": seam,
               "fence": "Kinematic VelocityControl yard in Gazebo, no traction/contact "
                        "claim, ground-truth odom offset, no AMCL/sensors; sim only, "
                        "no hardware claim. Yard stages only; road leg not in this build."})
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
