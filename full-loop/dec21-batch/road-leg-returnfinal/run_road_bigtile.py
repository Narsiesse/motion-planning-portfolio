#!/usr/bin/env python3
"""Road-leg RETURN FINAL short tile (60 m, westbound) in Gazebo (VM, Jazzy/Harmonic).

Return tile 5 nominal end (65.5,12.5) heading west -> yard re-entry interface (5.5,12.5), exactly 4.0 m north of yard gate-exit interface (5.5,8.5); yard re-entry manoeuvre DECLARED, not driven or claimed. Run only after grading return tile 5. This closes the driven road chain: 5060.0 m out + 5060.0 m back, model only.
NOT measured road. Cruise 5.0 m/s, lookahead 6.0 m,
W_MAX/gain/terminal/yield/seam/Smac/kinematic VelocityControl/
XML preflight unchanged, SAME checker and bars as prior tiles
(drive <=300 s). Actor pose = labelled perception proxy; true
ego checker-only. Boundaries in road_core; claim gate BLOCKED,
9,987.4 m unchanged. Bars in PREDICTION.md. Installs nothing."""
import json, math, os, subprocess, sys, threading, time
os.environ.setdefault("FASTDDS_BUILTIN_TRANSPORTS", "UDPv4")
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE)
sys.path.insert(0, HERE)
try:
    from road_core import BLOCKED, START_XY, GOAL_XY, PED, ONCOMING, CYCLIST, BOUNDARIES
except Exception:
    BLOCKED = set(); START_XY = (65.5, 12.5); GOAL_XY = (5.5, 12.5)
    PED = {}; ONCOMING = {}; CYCLIST = {}; BOUNDARIES = {}
RESULTS = "road-leg-returnfinal-results-dec21.json"  # unique, no overwrite trap
LOOKAHEAD = 6.0; V_MAX = 5.0; W_MAX = 1.2; TIMEOUT_S = 300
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

def actor_min(samples):
    """samples: (ego_xy, ped_xy, oncoming_xy) time-aligned."""
    def mn(i):
        ds = [math.hypot(s[0][0]-s[i][0], s[0][1]-s[i][1])
              for s in samples if s[i] is not None]
        return round(min(ds), 3) if ds else None
    return {"ped_min_m": mn(1), "oncoming_min_m": mn(2), "cyclist_min_m": mn(3),
            "aligned_samples": len(samples)}

def yield_needed(ego, ped):
    return bool(ped and 9.5 <= ped[1] <= 16.0
                and 0.0 < ego[0] - PED["x"] < 9.0)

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
    d.setdefault("boundaries", BOUNDARIES)
    if d.get("status") not in ("OK", "DESK_SELF_TEST_ONLY"):
        d.setdefault("node_log_tails", log_tails())
    with open(RESULTS, "w") as f:
        json.dump(d, f, indent=2, sort_keys=True)
    print(json.dumps({k: v for k, v in d.items() if k != "node_log_tails"},
                     indent=2, sort_keys=True))
    print("status:", d["status"], " checker_pass:", d.get("checker_pass"))
    print("Send", RESULTS, "back.")

def proxy_sim(path):
    """Desk proxy: same controller law as seat drive (pure-pursuit
    lookahead 6.0 at 5 m/s cruise, W_MAX/gain unchanged, holonomic
    terminal, same actor/yield rules) on the A* path. Validates
    corner-cutting/crosstrack/yield timing at cruise before seat."""
    dt = 0.1; ego = list(START_XY); yaw = math.pi; idx = 0
    ped = [PED["x"], PED["y_start"]]; onc = [ONCOMING["x_start"], ONCOMING["y"]]
    ped_on = onc_on = cyc_on = False; yield_s = 0.0; samples = []; trace = []
    cyc = [CYCLIST["x_start"], CYCLIST["y"]]
    for _ in range(4000):
        if ego[0] <= PED["trigger_ego_x"]: ped_on = True
        if ego[0] <= ONCOMING["trigger_ego_x"]: onc_on = True
        if ego[0] <= CYCLIST["trigger_ego_x"]: cyc_on = True
        if ped_on and ped[1] < PED["y_end"]:
            ped[1] = min(PED["y_end"], ped[1] + PED["speed_mps"]*dt)
        if onc_on and onc[0] < 73.0:
            onc[0] += ONCOMING["speed_mps"]*dt
        if cyc_on: cyc[0] -= CYCLIST["speed_mps"]*dt
        samples.append((tuple(ego), tuple(ped), tuple(onc), tuple(cyc)))
        trace.append(tuple(ego))
        dist_goal = math.hypot(ego[0]-GOAL_XY[0], ego[1]-GOAL_XY[1])
        if dist_goal <= 0.25:
            break
        if yield_needed(ego, ped):
            yield_s += dt; continue
        look = LOOKAHEAD if dist_goal > 6.0 else max(0.6, 0.5 * dist_goal)
        while idx < len(path)-1 and math.hypot(path[idx][0]-ego[0],
                                               path[idx][1]-ego[1]) < look:
            idx += 1
        tx, ty = (GOAL_XY if dist_goal <= 4.0 else path[idx])
        ang = math.atan2(ty-ego[1], tx-ego[0])
        err = math.atan2(math.sin(ang-yaw), math.cos(ang-yaw))
        if dist_goal <= 4.0:
            sp = min(0.5, max(0.15, 0.4 * dist_goal))
            ego[0] += sp*dt*(GOAL_XY[0]-ego[0])/dist_goal
            ego[1] += sp*dt*(GOAL_XY[1]-ego[1])/dist_goal
            yaw += max(-1.0, min(1.0, 2.5 * err)) * dt
        else:
            v = V_MAX * max(0.35, math.cos(err))
            w = max(-W_MAX, min(W_MAX, 1.5 * err))
            yaw += w * dt
            ego[0] += v * math.cos(yaw) * dt
            ego[1] += v * math.sin(yaw) * dt
    return trace, samples, round(yield_s, 1)

def sdf_xml_ok():
    """v2 preflight: v1 world SDF had a missing </cylinder> tag;
    gz sim failed to load, bridge still created ROS topics, seam
    saw odom_seen=false / true_samples=0. Parse before spawning."""
    import xml.etree.ElementTree as ET
    try:
        ET.parse(os.path.join(HERE, "road_world.sdf")); return True, None
    except Exception as e:
        return False, repr(e)

def self_test():
    import road_core
    p, c, e = road_core.astar(BLOCKED, road_core.START, road_core.GOAL)
    ok_path, reasons, cost = road_core.check_path(
        BLOCKED, p, road_core.START, road_core.GOAL)
    path = [(x+0.5, y+0.5) for x, y in p]
    trace, samples, yield_s = proxy_sim(path)
    chk = check_trace(trace, path, GOAL_XY)
    amin = actor_min(samples)
    hit = check_trace([(65.5, 12.5), (48.5, 13.5), (5.5, 12.5)], path, GOAL_XY)
    world = open(os.path.join(HERE, "road_world.sdf")).read()
    bridge = open(os.path.join(HERE, "bridge.yaml")).read()
    checks = {
        "astar_clean": ok_path,
        "proxy_zero_hits": chk["blocked_hits"] == 0,
        "proxy_endpoint_le_1m": chk["endpoint_err_m"] <= 1.0,
        "proxy_ped_min_ge_2m": amin["ped_min_m"] >= 2.0,
        "proxy_oncoming_min_ge_2m": amin["oncoming_min_m"] >= 2.0,
        "proxy_cyclist_min_ge_2m": amin["cyclist_min_m"] >= 2.0,
        "proxy_yield_occurred": yield_s >= 1.0,
        "hit_detected": hit["blocked_hits"] >= 1,
        "boundaries_pinned": BOUNDARIES.get("full_loop_claim_gate") == "BLOCKED"
            and BOUNDARIES.get("overlap_with_prev_tile_m") == 0.0
            and BOUNDARIES.get("prev_tile_nominal_end_xy") == [65.5, 12.5]
            and BOUNDARIES.get("graded_full_loop_model_m_unchanged") == 9987.4,
        "actors_in_world": all(s in world for s in
            ("ped_actor", "oncoming_actor", "cyclist_actor", "yard_robot", "VelocityControl",
             "OdometryPublisher")) and "DiffDrive" not in world,
        "bridge_actors": all(s in bridge for s in
            ("ped_actor/cmd_vel", "oncoming_actor/cmd_vel", "cyclist_actor/cmd_vel", "odometry",
             "pose/info")),
        "unique_results_name": RESULTS == "road-leg-returnfinal-results-dec21.json",
        "spawn_tile_start": "65.5 12.5 0.36" in world,
        "cruise_5mps_lookahead_6m": V_MAX == 5.0 and LOOKAHEAD == 6.0,
        "tile_length_60m": BOUNDARIES.get("tile_length_m_model_only") == 60.0,
        "sdf_xml_well_formed": sdf_xml_ok()[0],
    }
    ok = all(checks.values())
    write({"build": "road-leg-returnfinal dec21", "status": "DESK_SELF_TEST_ONLY",
           "checker_pass": ok, "checks": checks,
           "proxy": {"checker": chk, "actors": amin, "yield_s": yield_s,
                     "astar_cells": len(p), "astar_cost": cost},
           "note": "No ROS/Gazebo at desk; checker/actor/yield logic "
                   "proxy only, grade (b). Seat run is the claim."})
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
        write({"build": "road-leg-returnfinal dec21", "status": "BLOCKED_NO_ROAD_CORE",
               "checker_pass": False}); return 1
    xml_ok, xml_err = sdf_xml_ok()
    if not xml_ok:
        write({"build": "road-leg-returnfinal dec21",
               "status": "BLOCKED_SDF_XML", "checker_pass": False,
               "error": xml_err,
               "note": "World SDF not well-formed XML; gz sim would "
                       "not load it. Fix SDF, bars unchanged."})
        return 1
    try:
        import rclpy
        from rclpy.action import ActionClient
        from nav2_msgs.action import ComputePathToPose
        from geometry_msgs.msg import PoseStamped, Twist
        from nav_msgs.msg import Odometry
        from tf2_msgs.msg import TFMessage
    except Exception as e:
        write({"build": "road-leg-returnfinal dec21", "status": "BLOCKED_NO_ROS",
               "checker_pass": False, "error": repr(e)}); return 1
    procs = []
    def spawn(name, cmd):
        log = open(os.path.join(HERE, name + ".log"), "w")
        p = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, text=True)
        procs.append(p); return p
    try:
        spawn("gazebo", ["gz", "sim", "-s", "-r",
                         os.path.join(HERE, "road_world.sdf")])
        spawn("bridge", ["ros2", "run", "ros_gz_bridge", "parameter_bridge",
                         "--ros-args", "-p",
                         "config_file:=" + os.path.join(HERE, "bridge.yaml")])
        if not wait_topic("/model/yard_robot/odometry", 90):
            write({"build": "road-leg-returnfinal dec21",
                   "status": "BLOCKED_NO_ODOMETRY", "checker_pass": False,
                   "note": "Gazebo/bridge seam failed; see log tails."})
            return 1
        spawn("map_server", ["ros2", "run", "nav2_map_server", "map_server",
               "--ros-args", "-p",
               "yaml_filename:=" + os.path.join(HERE, "road_map.yaml")])
        spawn("static_tf", ["ros2", "run", "tf2_ros", "static_transform_publisher",
               "--x", str(START_XY[0]), "--y", str(START_XY[1]), "--z", "0",
               "--roll", "0", "--pitch", "0", "--yaw", "3.14159",
               "--frame-id", "map", "--child-frame-id", "base_link"])
        if not bring_up("map_server"):
            write({"build": "road-leg-returnfinal dec21",
                   "status": "MAP_LIFECYCLE_FAILED", "checker_pass": False})
            return 1
        wait_topic("/map")
        spawn("planner_server", ["ros2", "run", "nav2_planner", "planner_server",
               "--ros-args", "--params-file",
               os.path.join(HERE, "nav2_params.yaml")])
        if not bring_up("planner_server"):
            write({"build": "road-leg-returnfinal dec21",
                   "status": "PLANNER_LIFECYCLE_FAILED", "checker_pass": False})
            return 1
        rclpy.init()
        node = rclpy.create_node("road_leg_bigtile")
        odom = {"xy": None, "yaw": 0.0}
        true_trace = []; actor_xy = {"ped_actor": None, "oncoming_actor": None, "cyclist_actor": None}
        def on_odom(m):
            odom["xy"] = (m.pose.pose.position.x, m.pose.pose.position.y)
            odom["yaw"] = yaw_of(m.pose.pose.orientation)
        def on_pose(m):  # checker-only true poses + actor proxy
            for t in m.transforms:
                p = t.transform.translation
                if "yard_robot" in t.child_frame_id:
                    true_trace.append((round(p.x, 3), round(p.y, 3)))
                for name in actor_xy:
                    if name in t.child_frame_id:
                        actor_xy[name] = (round(p.x, 3), round(p.y, 3))
        node.create_subscription(Odometry, "/model/yard_robot/odometry", on_odom, 10)
        node.create_subscription(TFMessage, "/world/road_bigtile/pose/info", on_pose, 10)
        node.create_subscription(TFMessage, "/model/yard_robot/pose", on_pose, 10)
        node.create_subscription(TFMessage, "/model/ped_actor/pose", on_pose, 10)
        node.create_subscription(TFMessage, "/model/oncoming_actor/pose", on_pose, 10)
        node.create_subscription(TFMessage, "/model/cyclist_actor/pose", on_pose, 10)
        cmd_pub = node.create_publisher(Twist, "/model/yard_robot/cmd_vel", 10)
        ped_pub = node.create_publisher(Twist, "/model/ped_actor/cmd_vel", 10)
        onc_pub = node.create_publisher(Twist, "/model/oncoming_actor/cmd_vel", 10)
        cyc_pub = node.create_publisher(Twist, "/model/cyclist_actor/cmd_vel", 10)
        threading.Thread(target=rclpy.spin, args=(node,), daemon=True).start()

        # Seam smoke (yard v7, unchanged) before drive: cheap fail.
        t_wait = time.time() + 30
        while (odom["xy"] is None or len(true_trace) < 5) and time.time() < t_wait:
            time.sleep(0.1)
        if odom["xy"] is None or len(true_trace) < 5:
            write({"build": "road-leg-returnfinal dec21", "status": "BLOCKED_SEAM_NO_POSE",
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
            write({"build": "road-leg-returnfinal dec21", "status": "BLOCKED_SEAM_SMOKE",
                   "checker_pass": False, "prediction_pass": False, "seam_smoke": seam,
                   "fence": "Seam failed before drive; bars unchanged, no claim."})
            return 1
        true_trace.clear()
        off = (START_XY[0] - odom["xy"][0], START_XY[1] - odom["xy"][1])

        client = ActionClient(node, ComputePathToPose, "compute_path_to_pose")
        if not client.wait_for_server(timeout_sec=30):
            write({"build": "road-leg-returnfinal dec21",
                   "status": "BLOCKED_NO_ACTION_SERVER", "checker_pass": False})
            return 1
        def pose(xy):
            p = PoseStamped(); p.header.frame_id = "map"
            p.pose.position.x, p.pose.position.y = xy
            p.pose.orientation.z = 1.0; p.pose.orientation.w = 0.0; return p  # west
        g = ComputePathToPose.Goal()
        g.goal, g.start = pose(GOAL_XY), pose(START_XY)
        g.use_start, g.planner_id = True, "GridBased"
        t0 = time.perf_counter()
        fut = client.send_goal_async(g)
        while not fut.done() and time.perf_counter() - t0 < 30:
            time.sleep(0.05)
        gh = fut.result()
        if gh is None or not gh.accepted:
            write({"build": "road-leg-returnfinal dec21", "status": "EMPTY_PATH",
                   "checker_pass": False, "prediction_pass": False,
                   "seam_smoke": seam}); return 1
        rf = gh.get_result_async()
        while not rf.done() and time.perf_counter() - t0 < 60:
            time.sleep(0.05)
        path = [(p.pose.position.x, p.pose.position.y)
                for p in rf.result().result.path.poses]
        plan_ms = (time.perf_counter()-t0)*1000.0
        print(f"returntile: plan {len(path)} poses {plan_ms:.1f} ms")
        if not path:
            write({"build": "road-leg-returnfinal dec21", "status": "EMPTY_PATH",
                   "checker_pass": False, "prediction_pass": False,
                   "seam_smoke": seam}); return 1

        idx = 0; t_drive = time.time(); reached = False
        odom_trace = []; aligned = []; yield_s = 0.0
        ped_on = onc_on = cyc_on = False
        while time.time() - t_drive < TIMEOUT_S:
            xy = (odom["xy"][0] + off[0], odom["xy"][1] + off[1])
            odom_trace.append((round(xy[0], 3), round(xy[1], 3)))
            ego_true = true_trace[-1] if true_trace else xy
            aligned.append((ego_true, actor_xy["ped_actor"],
                            actor_xy["oncoming_actor"], actor_xy["cyclist_actor"]))
            # Actors: deterministic triggers on ego odometry x.
            if xy[0] <= PED["trigger_ego_x"]: ped_on = True
            if xy[0] <= ONCOMING["trigger_ego_x"]: onc_on = True
            if xy[0] <= CYCLIST["trigger_ego_x"]: cyc_on = True
            ped_tw = Twist()
            if ped_on and actor_xy["ped_actor"] and actor_xy["ped_actor"][1] < PED["y_end"]:
                ped_tw.linear.y = PED["speed_mps"]  # ped yaw 0: body=world, north
            ped_pub.publish(ped_tw)
            onc_tw = Twist()
            if onc_on and actor_xy["oncoming_actor"] and actor_xy["oncoming_actor"][0] < 73.0:
                onc_tw.linear.x = ONCOMING["speed_mps"]  # yaw 0: forward=east
            onc_pub.publish(onc_tw)
            cyc_tw = Twist()
            if cyc_on: cyc_tw.linear.x = CYCLIST["speed_mps"]  # yaw pi: forward=west
            cyc_pub.publish(cyc_tw)
            seg = true_trace
            if len(seg) >= 10 and len(odom_trace) > 50:
                od = math.hypot(xy[0]-START_XY[0], xy[1]-START_XY[1])
                td = math.hypot(seg[-1][0]-seg[0][0], seg[-1][1]-seg[0][1])
                if od > 5.0 and td < 0.25 * od:
                    cmd_pub.publish(Twist())
                    write({"build": "road-leg-returnfinal dec21",
                           "status": "BLOCKED_POSE_INCONSISTENT",
                           "checker_pass": False, "prediction_pass": False,
                           "odom_displacement_m": round(od, 3),
                           "true_displacement_m": round(td, 3),
                           "seam_smoke": seam}); return 1
            dist_goal = math.hypot(xy[0]-GOAL_XY[0], xy[1]-GOAL_XY[1])
            if dist_goal <= 0.25:
                reached = True; break
            if yield_needed(xy, actor_xy["ped_actor"]):
                yield_s += 0.1
                cmd_pub.publish(Twist()); time.sleep(0.1); continue
            look = LOOKAHEAD if dist_goal > 6.0 else max(0.6, 0.5 * dist_goal)
            while idx < len(path) - 1 and math.hypot(
                    path[idx][0]-xy[0], path[idx][1]-xy[1]) < look:
                idx += 1
            tx, ty = (GOAL_XY if dist_goal <= 4.0 else path[idx])
            ang = math.atan2(ty-xy[1], tx-xy[0])
            err = math.atan2(math.sin(ang-odom["yaw"]), math.cos(ang-odom["yaw"]))
            tw = Twist()
            if dist_goal <= 4.0:
                dist_tgt = max(0.05, dist_goal)
                ex, ey = GOAL_XY[0]-xy[0], GOAL_XY[1]-xy[1]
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
        cmd_pub.publish(Twist()); ped_pub.publish(Twist()); onc_pub.publish(Twist()); cyc_pub.publish(Twist())
        time.sleep(1.0)
        drive_s = round(time.time() - t_drive, 1)
        trace = true_trace if len(true_trace) >= 10 else odom_trace
        trace_source = "true_pose_checker_only" if len(true_trace) >= 10 \
            else "odometry_fallback_labelled"
        chk = check_trace(trace, path, GOAL_XY)
        amin = actor_min(aligned)
        bars = {
            "reached_goal_odom": reached,
            "endpoint_within_1m": (chk["endpoint_err_m"] is not None
                                   and chk["endpoint_err_m"] <= 1.0),
            "zero_blocked_hits": chk["blocked_hits"] == 0,
            "crosstrack_within_2m": (chk["max_crosstrack_m"] is not None
                                     and chk["max_crosstrack_m"] <= 2.0),
            "ped_min_ge_2m": amin["ped_min_m"] is not None and amin["ped_min_m"] >= 2.0,
            "oncoming_min_ge_2m": amin["oncoming_min_m"] is not None
                                  and amin["oncoming_min_m"] >= 2.0,
            "yield_occurred": yield_s >= 1.0,
            "cyclist_min_ge_2m": amin["cyclist_min_m"] is not None and amin["cyclist_min_m"] >= 2.0,
            "chained_interface_start": chk["start_xy"] is not None and math.hypot(chk["start_xy"][0]-65.5, chk["start_xy"][1]-12.5) <= 1.0,
            "drive_within_300s": drive_s <= 300,
            "claim_gate_blocked": BOUNDARIES.get("full_loop_claim_gate") == "BLOCKED",
        }
        ok = all(bars.values())
        write({"build": "road-leg-returnfinal dec21",
               "status": "OK" if ok else "BAR_MISS",
               "checker_pass": ok, "prediction_pass": ok, "bars": bars,
               "route": "returnfinal westbound 65.5->5.5",
               "controller": "pure_pursuit_kinematic_velocitycontrol_yield_bigtile_cruise5",
               "lookahead_m": LOOKAHEAD, "v_max_mps": V_MAX,
               "plan_poses": len(path), "plan_ms": round(plan_ms, 1),
               "drive_s": drive_s, "yield_s": round(yield_s, 1),
               "trace_source": trace_source, "checker": chk, "actors": amin,
               "true_trace_sample": trace[::max(1, len(trace)//30)][:30],
               "seam_smoke": seam,
               "fence": "Kinematic VelocityControl model tile in Gazebo, "
                        "no traction/contact claim, actor pose = labelled "
                        "perception proxy, no AMCL/sensors; sim only, no "
                        "hardware claim. Tile length is model only; "
                        "full-loop claim gate BLOCKED, 9,987.4 m unchanged."})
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
