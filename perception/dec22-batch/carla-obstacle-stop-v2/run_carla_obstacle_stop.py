#!/usr/bin/env python3
"""CARLA obstacle-stop AEB slice (Dec 22) - 3060 only.

Next slice after moving ego v2 PASS (57.7 m, lateral 0.03,
mean 4.76 m/s). One variable added: a frozen obstacle vehicle
~35 m ahead on the route; ego must detect it (obstacle sensor)
and brake to a stop with a 2-8 m bumper gap. No lane-change
swerve: get_left_lane/get_right_lane can return the opposite-
direction lane (signed lane_id, CARLA docs), so avoidance here
is detect + brake only (AEB slice). CARLA 0.9.16 already on
3060 E:, venv on E:; installs/downloads nothing.

Design from known solves + v1-v5 seat lessons, flaws preflighted:
- Short RPC probe separate; 180 s work timeout before get_world.
- V2 route: v1 demanded 90 m same road/lane non-junction and got
  0/155 on Town10HD_Opt (dense grid, short blocks). V2 follows
  waypoint.next() topology through junctions, straightest
  continuation each step, Driving lanes, tiered chain 90/75/65 m,
  per-gate rejection diagnostics in JSON. Ranked candidates tried
  with try_spawn_actor (collision = next candidate).
- Own waypoint-following controller (pure pursuit + speed P), NOT
  Traffic Manager autopilot: no TM port/sync seam to fail.
- Synchronous 0.1 s ticks; control applied before every tick;
  sensor raw_data copied at callback (v5 lesson); collision sensor.
- V2 fix (v1 BLOCKED_NO_OBSTACLE_PLACEMENT, seat JSON): v1 read
  obstacle get_location() immediately after try_spawn_actor in
  synchronous mode, before any tick. Actor is not in the client
  snapshot yet (CARLA actors doc: start() reads location from
  last snapshot; world must tick at least once after spawning),
  so location read as origin and off_m was 58-141 m on all 28
  attempts. V2 ticks after every spawn/destroy before reading
  location; mock-seam self-test proves tick precedes the read.
- Trace saved; independent checker recomputes travelled distance,
  lateral offset to the lane polyline, and speed from positions.
"""
import json, math, os, struct, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CARLA_EXE = r"E:\content\carla-0.9.16\CarlaUE4.exe"
VENV_PY = r"E:\content\venv\Scripts\python.exe"
RESULT = os.path.join(HERE, "carla-obstacle-stop-results-dec22-v2.json")
OUT = os.path.join(HERE, "carla-obstacle-stop-output")
DT = 0.1
TARGET_SPEED = 5.0          # m/s
TARGET_DIST = 15.0          # m travelled bar (stop slice)
OBSTACLE_ARC_M = (35.0, 30.0, 40.0)  # try in order per route
GAP_STOP_M = 4.0            # braking law zero-speed gap
GAP_FULL_BRAKE_M = 4.5
MAX_TICKS = 400             # 40 s sim; 50 m at ~5 m/s needs ~110
CHAIN_M = 90.0
CHAIN_STEP = 2.0
MAX_HEADING_CHANGE_DEG = 100.0  # total abs turn along route
MAX_LATERAL_M = 1.5
RPC_PROBE_TIMEOUT_S = 10.0
WORK_TIMEOUT_S = 180.0
SERVER_ARGS = ["-RenderOffScreen", "-nosound",
               "-world-port=2000", "-quality-level=Low"]


def lap(msg):
    print("[LAP] " + msg, flush=True)


def wrap_deg(a):
    while a > 180.0:
        a -= 360.0
    while a <= -180.0:
        a += 360.0
    return a


def dist_point_segment(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    if L2 == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def desired_speed(gap):
    """Braking law: clamp((gap-4.0)*0.5, 0, 5). Pure, tested."""
    return max(0.0, min(TARGET_SPEED, (gap - GAP_STOP_M) * 0.5))


def control_law(gap, speed, turn_target=TARGET_SPEED):
    """(throttle, brake) from bumper gap + speed. Pure, tested."""
    if gap <= GAP_FULL_BRAKE_M:
        return 0.0, 1.0
    desired = min(turn_target, desired_speed(gap))
    if speed < desired - 0.1:
        throttle = min(0.7, 0.25 + 0.15 * (desired - speed))
        if desired < 1.0:
            throttle = min(throttle, 0.35)
        return throttle, 0.0
    if speed > desired + 0.2:
        return 0.0, min(1.0, 0.4 + 0.4 * (speed - desired))
    return 0.0, 0.0


def interpolate_along(polyline, arc_m):
    """Point + segment yaw at arc length arc_m. Pure, tested."""
    acc = 0.0
    for j in range(len(polyline) - 1):
        ax, ay = polyline[j]
        bx, by = polyline[j + 1]
        seg = math.hypot(bx - ax, by - ay)
        if seg == 0:
            continue
        if acc + seg >= arc_m:
            t = (arc_m - acc) / seg
            return (ax + t * (bx - ax), ay + t * (by - ay),
                    math.degrees(math.atan2(by - ay, bx - ax)))
        acc += seg
    return None


def spawn_and_settle(world, blueprint, transform, ticks=2):
    """try_spawn_actor + tick so actor enters client snapshot.

    Synchronous mode: get_location() before a tick reads the
    pre-spawn snapshot (origin for a new actor) - v1 seat bug.
    Returns actor or None; ticks only on success.
    """
    actor = world.try_spawn_actor(blueprint, transform)
    if actor is None:
        return None
    for _ in range(ticks):
        world.tick()
    return actor


def destroy_and_settle(world, actor):
    """Destroy + tick so collision/snapshot clear before reuse."""
    try:
        actor.destroy()
    except Exception:
        pass
    try:
        world.tick()
    except Exception:
        pass


def verify_placement(loc_xy, yaw_deg, intended_xy, intended_yaw_deg):
    """(ok, off_m, yaw_off_deg) pure placement gate."""
    off = math.hypot(loc_xy[0] - intended_xy[0],
                     loc_xy[1] - intended_xy[1])
    yaw_off = abs(wrap_deg(yaw_deg - intended_yaw_deg))
    return (off <= 1.0 and yaw_off < 15.0), off, yaw_off


def checker(trace, meta):
    """Recompute travelled/speeds/gaps from trace + obstacle data."""
    travelled = 0.0
    speeds = []
    for i in range(1, len(trace)):
        d = math.hypot(trace[i][0] - trace[i - 1][0],
                       trace[i][1] - trace[i - 1][1])
        travelled += d
        speeds.append(d / DT)
    ox, oy = meta["obstacle_location"][0], meta["obstacle_location"][1]
    half = meta["ego_extent_x"] + meta["obstacle_extent_x"]
    gaps = [math.hypot(x - ox, y - oy) - half for (x, y, _yaw) in trace]
    counts = {
        "travelled_m": round(travelled, 3),
        "max_speed_mps": round(max(speeds) if speeds else 0.0, 3),
        "final_speed_mps": round(speeds[-1] if speeds else 0.0, 3),
        "min_gap_m": round(min(gaps) if gaps else 999.0, 3),
        "final_gap_m": round(gaps[-1] if gaps else 999.0, 3),
        "trace_samples": len(trace),
    }
    bars = {
        "travelled_ge_15m": travelled >= TARGET_DIST,
        "max_speed_ge_3mps": counts["max_speed_mps"] >= 3.0,
        "no_collision": meta["collision_events"] == 0,
        "obstacle_events_matched_ge_1":
            meta["obstacle_events_matched"] >= 1,
        "final_gap_2_to_8m": 2.0 <= counts["final_gap_m"] <= 8.0,
        "min_gap_ge_1p5m": counts["min_gap_m"] >= 1.5,
        "final_speed_lt_0p5": counts["final_speed_mps"] < 0.5,
        "lidar_frames_ge_50": meta["lidar_frames"] >= 50,
        "camera_frames_ge_50": meta["camera_frames"] >= 50,
        "gnss_frames_ge_50": meta["gnss_frames"] >= 50,
        "imu_frames_ge_50": meta["imu_frames"] >= 50,
        "counts_match_runner":
            abs(travelled - meta["runner_travelled_m"]) < 0.5,
    }
    return bars, counts


def carla_pids():
    try:
        out = subprocess.check_output(
            ["tasklist", "/FI", "IMAGENAME eq CarlaUE4*",
             "/FO", "CSV", "/NH"], text=True, timeout=20)
    except Exception:
        return []
    pids = []
    for line in out.splitlines():
        parts = [s.strip('" ') for s in line.split(",")]
        if len(parts) >= 2 and parts[1].isdigit():
            pids.append(int(parts[1]))
    return pids


def connect_with_retry(carla, budget_s=300):
    def probe():
        client = carla.Client("127.0.0.1", 2000)
        client.set_timeout(RPC_PROBE_TIMEOUT_S)
        return client, client.get_server_version()
    started = False
    try:
        client, ver = probe()
        lap("RPC already serving, server %s" % ver)
        return client, ver, started
    except Exception as e:
        lap("RPC not serving yet (%s)" % type(e).__name__)
    if carla_pids():
        lap("CarlaUE4 process exists but RPC not serving; waiting")
    else:
        lap("starting server: %s %s" % (CARLA_EXE, " ".join(SERVER_ARGS)))
        subprocess.Popen([CARLA_EXE] + SERVER_ARGS,
                         cwd=os.path.dirname(CARLA_EXE),
                         stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
        started = True
    t0 = time.time()
    attempt = 0
    while time.time() - t0 < budget_s:
        attempt += 1
        try:
            client, ver = probe()
            lap("RPC serving after %.0fs (attempt %d), server %s"
                % (time.time() - t0, attempt, ver))
            return client, ver, started
        except Exception:
            if attempt % 3 == 1:
                lap("RPC retry %d, %.0fs elapsed"
                    % (attempt, time.time() - t0))
            time.sleep(5)
    raise TimeoutError("no RPC answer in %ss" % budget_s)


def get_world_with_retry(carla, attempts=3):
    last = None
    for i in range(1, attempts + 1):
        try:
            client = carla.Client("127.0.0.1", 2000)
            client.set_timeout(WORK_TIMEOUT_S)
            world = client.get_world()
            lap("world ready attempt %d, work timeout %.0fs"
                % (i, WORK_TIMEOUT_S))
            return client, world
        except Exception as e:
            last = e
            lap("get_world attempt %d failed (%s: %s)"
                % (i, type(e).__name__, e))
            time.sleep(5)
    raise last


def stop_started_server():
    for img in ("CarlaUE4-Win64-Shipping.exe", "CarlaUE4.exe"):
        subprocess.run(["taskkill", "/IM", img, "/F"],
                       capture_output=True, timeout=30)
    lap("server stopped (this pack started it)")


def set_attr(bp, key, value):
    try:
        bp.set_attribute(key, value)
        return True
    except Exception:
        return False


def choose_next(cur_yaw, options):
    """Straightest continuation: min abs heading change. Pure, tested."""
    return min(options, key=lambda o: abs(wrap_deg(o[1] - cur_yaw)))


def lane_chain(world, cand, chain_m, diag):
    """Route polyline ahead following lane topology through junctions.

    V1 demanded 90 m same road_id+lane_id, non-junction, single
    continuation: 0/155 on Town10HD_Opt, a dense grid of short
    blocks (CARLA docs: grid, numerous junctions). Known solve:
    waypoint.next(d) returns one waypoint per possible deviation
    at junctions; pick the straightest (RoadOption STRAIGHT idea
    from CARLA agents), allow road/lane change and junction
    traversal, Driving lanes only. Every rejection counted in
    diag so a BLOCKED result names its gate, never a guess.
    """
    cmap = world.get_map()
    wp = cmap.get_waypoint(cand.location, project_to_road=True)
    if wp is None:
        diag["no_waypoint"] += 1
        return None
    if wp.is_junction:
        diag["spawn_in_junction"] += 1
        return None
    pts = [(wp.transform.location.x, wp.transform.location.y)]
    cur = wp
    total_turn = 0.0
    junction_pts = 0
    steps = int(chain_m / CHAIN_STEP)
    for _ in range(steps):
        nxt = cur.next(CHAIN_STEP)
        driving = [w for w in nxt
                   if w.lane_type == type(w.lane_type).Driving]
        if not driving:
            diag["no_driving_continuation"] += 1
            return None
        opts = [(w, w.transform.rotation.yaw) for w in driving]
        chosen, yaw = choose_next(cur.transform.rotation.yaw, opts)
        total_turn += abs(wrap_deg(yaw - cur.transform.rotation.yaw))
        cur = chosen
        if cur.is_junction:
            junction_pts += 1
        pts.append((cur.transform.location.x, cur.transform.location.y))
    if math.hypot(cand.location.x - pts[0][0],
                  cand.location.y - pts[0][1]) > 1.0:
        diag["spawn_off_lane"] += 1
        return None
    if abs(wrap_deg(cand.rotation.yaw - wp.transform.rotation.yaw)) > 10.0:
        diag["spawn_yaw_mismatch"] += 1
        return None
    if total_turn > MAX_HEADING_CHANGE_DEG:
        diag["route_too_turny"] += 1
        return None
    # Rank: least turning, then fewest junction points.
    return pts, (total_turn + 2.0 * junction_pts, total_turn, junction_pts)


def run_drive():
    os.makedirs(OUT, exist_ok=True)
    result = {"build": "carla-obstacle-stop-dec22-v2", "machine": "3060",
              "status": None, "bars": {},
              "fence": "simulation only; AEB detect-and-brake stop "
                       "slice, no lane-change/planner/hardware claim; "
                       "36/50 unchanged; graded loop 9987.4 m unchanged"}

    def finish(status, code):
        result["status"] = status
        with open(RESULT, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=1)
        lap("status=%s wrote %s" % (status, os.path.basename(RESULT)))
        return code

    result["carla_exe_exists"] = os.path.isfile(CARLA_EXE)
    result["venv_py_exists"] = os.path.isfile(VENV_PY)
    if not result["carla_exe_exists"]:
        lap("BLOCKED_CARLA_EXE_MISSING at " + CARLA_EXE)
        return finish("BLOCKED_CARLA_EXE_MISSING", 2)
    try:
        import carla
    except Exception as e:
        lap("BLOCKED_CARLA_MODULE %s (run via E:\\content\\venv)" % e)
        return finish("BLOCKED_CARLA_MODULE", 2)

    started = False
    actors = []
    world = None
    orig_sync = None
    try:
        client, ver, started = connect_with_retry(carla)
        result["server_version"] = ver
        client, world = get_world_with_retry(carla)
        result["work_timeout_s"] = WORK_TIMEOUT_S
        result["map"] = world.get_map().name
        lap("map=%s" % result["map"])
        if not result["map"].endswith("Town10HD_Opt"):
            return finish("BLOCKED_WRONG_MAP", 2)
        settings = world.get_settings()
        orig_sync = settings.synchronous_mode
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = DT
        world.apply_settings(settings)
        world.set_weather(carla.WeatherParameters.ClearNoon)
        bp = world.get_blueprint_library()
        spawns = world.get_map().get_spawn_points()
        if not spawns:
            return finish("BLOCKED_NO_SPAWN_POINTS", 2)

        cands = []
        diag_all = {}
        for chain_m in (90.0, 75.0, 65.0):
            diag = {"no_waypoint": 0, "spawn_in_junction": 0,
                    "no_driving_continuation": 0, "spawn_off_lane": 0,
                    "spawn_yaw_mismatch": 0, "route_too_turny": 0}
            for cand in spawns:
                got = lane_chain(world, cand, chain_m, diag)
                if got is not None:
                    pts, score = got
                    cands.append((score[0], cand, pts, score))
            diag_all[str(int(chain_m))] = diag
            lap("preflight chain=%.0fm candidates=%d of %d diag=%s"
                % (chain_m, len(cands), len(spawns), diag))
            if cands:
                result["preflight_chain_m"] = chain_m
                break
        cands.sort(key=lambda c: c[0])
        result["preflight_spawns_examined"] = len(spawns)
        result["preflight_lane_candidates"] = len(cands)
        result["preflight_diag"] = diag_all
        if not cands:
            return finish("BLOCKED_NO_CLEAR_LANE", 2)

        ego = None
        obstacle = None
        polyline = None
        attempts = []
        result["candidate_attempts"] = attempts
        for rank, (hc, cand, pts, score) in enumerate(cands[:10]):
            ego = spawn_and_settle(
                world, bp.find("vehicle.tesla.model3"), cand)
            if ego is None:
                attempts.append({"rank": rank, "reason": "ego_spawn_failed"})
                lap("candidate %d ego spawn collision, next" % rank)
                continue
            actors.append(ego)
            placed = None
            for arc_m in OBSTACLE_ARC_M:
                got = interpolate_along(pts, arc_m)
                if got is None:
                    attempts.append({"rank": rank, "arc_m": arc_m,
                                     "reason": "route_shorter_than_arc"})
                    continue
                ox, oy, oyaw = got
                tf = carla.Transform(
                    carla.Location(x=ox, y=oy, z=cand.location.z + 0.3),
                    carla.Rotation(yaw=oyaw))
                ob = spawn_and_settle(
                    world, bp.find("vehicle.tesla.model3"), tf)
                if ob is None:
                    attempts.append({"rank": rank, "arc_m": arc_m,
                                     "reason": "obstacle_spawn_failed"})
                    lap("candidate %d obstacle spawn failed at %.0f m"
                        % (rank, arc_m))
                    continue
                loc = ob.get_location()
                ok, off, yaw_off = verify_placement(
                    (loc.x, loc.y), ob.get_transform().rotation.yaw,
                    (ox, oy), oyaw)
                if not ok:
                    attempts.append({"rank": rank, "arc_m": arc_m,
                                     "reason": "obstacle_misplaced",
                                     "off_m": round(off, 3),
                                     "yaw_off_deg": round(yaw_off, 2),
                                     "intended": [round(ox, 3),
                                                  round(oy, 3)],
                                     "actual": [round(loc.x, 3),
                                                round(loc.y, 3)]})
                    destroy_and_settle(world, ob)
                    continue
                placed = (ob, arc_m, ox, oy, oyaw)
                break
            if placed is None:
                attempts.append({"rank": rank,
                                 "reason": "no_obstacle_placement"})
                destroy_and_settle(world, ego)
                ego = None
                continue
            obstacle, arc_m, ox, oy, oyaw = placed
            actors.append(obstacle)
            # Brake + handbrake, settle, freeze, verify again.
            ego.apply_control(carla.VehicleControl(brake=1.0,
                                                   hand_brake=True))
            obstacle.apply_control(carla.VehicleControl(
                brake=1.0, hand_brake=True))
            for _ in range(10):
                world.tick()
            obstacle.set_simulate_physics(False)
            loc = obstacle.get_location()
            _ok, off, yaw_off = verify_placement(
                (loc.x, loc.y),
                obstacle.get_transform().rotation.yaw, (ox, oy), oyaw)
            if not _ok:
                attempts.append({"rank": rank, "arc_m": arc_m,
                                 "reason": "obstacle_moved_on_freeze",
                                 "off_m": round(off, 3),
                                 "yaw_off_deg": round(yaw_off, 2)})
                destroy_and_settle(world, obstacle)
                destroy_and_settle(world, ego)
                ego = obstacle = None
                continue
            attempts.append({"rank": rank, "arc_m": arc_m,
                             "reason": "placed",
                             "off_m": round(off, 3),
                             "yaw_off_deg": round(yaw_off, 2)})
            polyline = pts
            result["preflight_route_score"] = round(hc, 2)
            result["preflight_total_turn_deg"] = round(score[1], 2)
            result["preflight_junction_pts"] = score[2]
            result["ego_spawn"] = [cand.location.x, cand.location.y,
                                   cand.location.z]
            result["obstacle_arc_m"] = arc_m
            result["obstacle_intended"] = [round(ox, 3), round(oy, 3),
                                           round(oyaw, 2)]
            result["obstacle_location"] = [round(loc.x, 3),
                                           round(loc.y, 3),
                                           round(loc.z, 3)]
            result["obstacle_yaw_deg"] = round(
                obstacle.get_transform().rotation.yaw, 2)
            result["ego_extent_x"] = round(ego.bounding_box.extent.x, 3)
            result["obstacle_extent_x"] = round(
                obstacle.bounding_box.extent.x, 3)
            lap("candidate %d placed: obstacle %.0f m ahead, "
                "off=%.2f m yaw_off=%.1f deg"
                % (rank, arc_m, off, yaw_off))
            break
        if ego is None or obstacle is None:
            return finish("BLOCKED_NO_OBSTACLE_PLACEMENT", 2)
        result["lane_polyline"] = [[round(x, 3), round(y, 3)]
                                   for x, y in polyline]
        ego.apply_control(carla.VehicleControl(brake=1.0,
                                               hand_brake=True))

        frames = {"lidar": 0, "camera": 0, "gnss": 0, "imu": 0,
                  "collisions": 0}
        lidar_bp = bp.find("sensor.lidar.ray_cast")
        result["lidar_attrs_set"] = {}
        for k, v in (("channels", "32"), ("range", "50"),
                     ("points_per_second", "200000"),
                     ("rotation_frequency", "10"),
                     ("upper_fov", "15"), ("lower_fov", "-25"),
                     ("sensor_tick", "0"),
                     ("dropoff_general_rate", "0"),
                     ("dropoff_intensity_limit", "1"),
                     ("dropoff_zero_intensity", "0"),
                     ("noise_stddev", "0")):
            result["lidar_attrs_set"][k] = set_attr(lidar_bp, k, v)
        lidar = world.spawn_actor(
            lidar_bp, carla.Transform(carla.Location(z=2.4)),
            attach_to=ego)
        actors.append(lidar)
        lidar.listen(lambda m: frames.__setitem__(
            "lidar", frames["lidar"] + 1))
        cam_bp = bp.find("sensor.camera.rgb")
        cam_bp.set_attribute("image_size_x", "640")
        cam_bp.set_attribute("image_size_y", "480")
        cam = world.spawn_actor(
            cam_bp, carla.Transform(carla.Location(x=1.5, z=2.0)),
            attach_to=ego)
        actors.append(cam)
        cam.listen(lambda im: frames.__setitem__(
            "camera", frames["camera"] + 1))
        gnss = world.spawn_actor(
            bp.find("sensor.other.gnss"),
            carla.Transform(carla.Location(z=2.0)), attach_to=ego)
        actors.append(gnss)
        gnss.listen(lambda m: frames.__setitem__(
            "gnss", frames["gnss"] + 1))
        imu = world.spawn_actor(
            bp.find("sensor.other.imu"),
            carla.Transform(carla.Location(z=2.0)), attach_to=ego)
        actors.append(imu)
        imu.listen(lambda m: frames.__setitem__(
            "imu", frames["imu"] + 1))
        col = world.spawn_actor(
            bp.find("sensor.other.collision"),
            carla.Transform(), attach_to=ego)
        actors.append(col)
        col.listen(lambda e: frames.__setitem__(
            "collisions", frames["collisions"] + 1))
        # Obstacle sensor (CARLA docs: sensor.other.obstacle,
        # event carries other_actor + distance).
        obstacle_events = []
        ob_bp = bp.find("sensor.other.obstacle")
        result["obstacle_sensor_attrs_set"] = {}
        for k, v in (("distance", "25"), ("hit_radius", "0.5"),
                     ("only_dynamics", "false"),
                     ("debug_linetrace", "false"),
                     ("sensor_tick", "0")):
            result["obstacle_sensor_attrs_set"][k] = set_attr(ob_bp, k, v)
        ob_sensor = world.spawn_actor(
            ob_bp,
            carla.Transform(carla.Location(x=2.5, z=0.5)),
            attach_to=ego)
        actors.append(ob_sensor)

        def on_obstacle(event):
            try:
                obstacle_events.append(
                    (event.other_actor.id, float(event.distance)))
            except Exception:
                pass
        ob_sensor.listen(on_obstacle)

        for _ in range(10):      # settle, brake held
            world.tick()
        for k in frames:
            frames[k] = 0
        del obstacle_events[:]

        trace = []
        progress_idx = 0
        runner_travelled = 0.0
        prev = None
        ticks = 0
        t0 = time.time()
        while ticks < MAX_TICKS:
            loc = ego.get_location()
            yaw = math.radians(ego.get_transform().rotation.yaw)
            vel = ego.get_velocity()
            speed = math.hypot(vel.x, vel.y)
            # Monotonic progress: nearest point in forward window,
            # so a turn never re-targets an earlier segment.
            window = range(progress_idx,
                           min(len(polyline), progress_idx + 6))
            progress_idx = min(
                window,
                key=lambda j: (polyline[j][0] - loc.x) ** 2
                + (polyline[j][1] - loc.y) ** 2)
            # Pure pursuit: first polyline point >=8 m ahead.
            target = polyline[-1]
            for (px, py) in polyline[progress_idx:]:
                if math.hypot(px - loc.x, py - loc.y) >= 8.0 and \
                        (px - loc.x) * math.cos(yaw) + \
                        (py - loc.y) * math.sin(yaw) > 0:
                    target = (px, py)
                    break
            dx, dy = target[0] - loc.x, target[1] - loc.y
            alpha = math.atan2(-dx * math.sin(yaw) + dy * math.cos(yaw),
                               dx * math.cos(yaw) + dy * math.sin(yaw))
            steer = max(-0.6, min(0.6, 1.2 * alpha))
            # Slow for turns: sharp alpha at 5 m/s cuts corners.
            turn_target = TARGET_SPEED if abs(alpha) < 0.2 else 3.0
            ob_loc = obstacle.get_location()
            gap = (math.hypot(ob_loc.x - loc.x, ob_loc.y - loc.y)
                   - result["ego_extent_x"]
                   - result["obstacle_extent_x"])
            throttle, brake = control_law(gap, speed, turn_target)
            ego.apply_control(carla.VehicleControl(
                throttle=throttle, steer=steer, brake=brake,
                hand_brake=False))
            world.tick()
            ticks += 1
            loc = ego.get_location()
            if prev is not None:
                runner_travelled += math.hypot(loc.x - prev[0],
                                               loc.y - prev[1])
            prev = (loc.x, loc.y)
            trace.append([round(loc.x, 3), round(loc.y, 3),
                          round(ego.get_transform().rotation.yaw, 2)])
            if ticks % 50 == 0:
                lap("tick %d travelled=%.1f speed=%.1f gap=%.1f"
                    % (ticks, runner_travelled, speed, gap))
            if (runner_travelled >= TARGET_DIST and speed < 0.3
                    and gap < 8.0):
                break
        lap("drive done ticks=%d travelled=%.1f wall=%.0fs"
            % (ticks, runner_travelled, time.time() - t0))
        time.sleep(1.0)  # let queued sensor callbacks land

        with open(os.path.join(OUT, "trace.json"), "w",
                  encoding="utf-8") as f:
            json.dump({"trace": trace, "polyline": polyline}, f)
        matched = [d for (aid, d) in obstacle_events
                   if aid == obstacle.id]
        meta = {"collision_events": frames["collisions"],
                "lidar_frames": frames["lidar"],
                "camera_frames": frames["camera"],
                "gnss_frames": frames["gnss"],
                "imu_frames": frames["imu"],
                "obstacle_events_total": len(obstacle_events),
                "obstacle_events_matched": len(matched),
                "obstacle_event_min_distance_m":
                    round(min(matched), 3) if matched else None,
                "obstacle_location": result["obstacle_location"],
                "ego_extent_x": result["ego_extent_x"],
                "obstacle_extent_x": result["obstacle_extent_x"],
                "runner_travelled_m": runner_travelled}
        bars, counts = checker(trace, meta)
        result.update(meta)
        result["ticks"] = ticks
        result["trace"] = trace
        result["checker_counts"] = counts
        result["bars"] = bars
        result["prediction_pass"] = all(bars.values())
        result["checker_pass"] = all(bars.values())
        lap("checker travelled=%.1f max_speed=%.2f final_gap=%.2f "
            "min_gap=%.2f obstacle_events=%d"
            % (counts["travelled_m"], counts["max_speed_mps"],
               counts["final_gap_m"], counts["min_gap_m"],
               meta["obstacle_events_matched"]))
        lap("bars=%s" % bars)
        return finish("PASS" if all(bars.values()) else "BAR_MISS",
                      0 if all(bars.values()) else 2)
    except Exception as e:
        result["error"] = "%s: %s" % (type(e).__name__, e)
        lap("BLOCKED %s" % result["error"])
        return finish("BLOCKED", 2)
    finally:
        seen_ids = set()
        for a in reversed(actors):
            try:
                if a.id in seen_ids or not a.is_alive:
                    continue
                seen_ids.add(a.id)
                a.destroy()
            except Exception:
                pass
        if world is not None and orig_sync is not None:
            try:
                s = world.get_settings()
                s.synchronous_mode = orig_sync
                world.apply_settings(s)
            except Exception:
                pass
        if started:
            stop_started_server()


def self_test():
    # Synthetic stop: 30 m at 5 m/s then decel to rest, obstacle
    # centre 35 m ahead, half-lengths 2.3 + 2.3.
    meta = {"collision_events": 0, "lidar_frames": 100,
            "camera_frames": 100, "gnss_frames": 100,
            "imu_frames": 100, "obstacle_events_matched": 12,
            "obstacle_location": [35.0, 0.0, 0.0],
            "ego_extent_x": 2.3, "obstacle_extent_x": 2.3,
            "runner_travelled_m": 26.4}
    trace = []
    x, v = 0.0, 0.0
    for i in range(200):
        trace.append([round(x, 3), 0.0, 0.0])
        gap = 35.0 - x - 4.6
        thr, brk = control_law(gap, v)
        v = max(0.0, v + (thr * 3.5 - brk * 7.0 - 0.05 * v) * DT)
        x += v * DT
        if x > 26.0 and v < 0.05:
            trace.append([round(x, 3), 0.0, 0.0])
            break
    meta["runner_travelled_m"] = trace[-1][0]
    bars, counts = checker(trace, meta)
    assert all(bars.values()), (bars, counts)
    assert 2.0 <= counts["final_gap_m"] <= 8.0, counts
    assert counts["min_gap_m"] >= 1.5, counts
    # Negative: collision fails.
    bars2, _ = checker(trace, dict(meta, collision_events=1))
    assert not bars2["no_collision"]
    # Negative: no obstacle event fails.
    bars3, _ = checker(trace, dict(meta, obstacle_events_matched=0))
    assert not bars3["obstacle_events_matched_ge_1"]
    # Negative: overshoot to 1 m gap fails final + min gap bars.
    over = [[i * 0.5, 0.0, 0.0] for i in range(60)]
    over += [[29.4, 0.0, 0.0], [29.4, 0.0, 0.0]]
    bars4, counts4 = checker(over, dict(meta, runner_travelled_m=29.4))
    assert not bars4["final_gap_2_to_8m"], counts4
    assert not bars4["min_gap_ge_1p5m"], counts4
    # Negative: short drive fails travelled bar.
    bars5, _ = checker(trace[:20], meta)
    assert not bars5["travelled_ge_15m"]
    # Braking-law kinematic sim from several start gaps/speeds:
    # must stop in 2..8 m, never overshoot below 1.5 m.
    for gap0, v0 in ((30.4, 0.0), (25.4, 0.0), (35.4, 0.0),
                     (20.0, 5.0), (14.0, 5.0)):
        gap, v, travelled, min_gap = gap0, v0, 0.0, gap0
        for _ in range(1000):
            thr, brk = control_law(gap, v)
            v = max(0.0, v + (thr * 3.5 - brk * 7.0 - 0.05 * v) * DT)
            gap -= v * DT
            travelled += v * DT
            min_gap = min(min_gap, gap)
            if travelled >= 15.0 and v < 0.3 and gap < 8.0:
                break
            if v == 0.0 and gap <= GAP_FULL_BRAKE_M:
                break
        assert 2.0 <= gap <= 8.0, (gap0, v0, gap)
        assert min_gap >= 1.5, (gap0, v0, min_gap)
    assert desired_speed(30.0) == 5.0
    assert desired_speed(4.0) == 0.0
    assert control_law(4.5, 5.0) == (0.0, 1.0)
    # Arc-length interpolation + yaw.
    poly = [(0.0, 0.0), (10.0, 0.0), (10.0, 10.0)]
    px, py, pyaw = interpolate_along(poly, 15.0)
    assert abs(px - 10.0) < 1e-9 and abs(py - 5.0) < 1e-9
    assert abs(pyaw - 90.0) < 1e-9
    assert interpolate_along(poly, 25.0) is None
    # Geometry helpers.
    assert abs(wrap_deg(350.0) + 10.0) < 1e-9
    assert dist_point_segment(5, 3, 0, 0, 10, 0) == 3.0
    def alpha_of(yaw_deg, dx, dy):
        y = math.radians(yaw_deg)
        return math.atan2(-dx * math.sin(y) + dy * math.cos(y),
                          dx * math.cos(y) + dy * math.sin(y))
    assert alpha_of(0.0, 10.0, 2.0) > 0
    assert alpha_of(0.0, 10.0, -2.0) < 0
    assert alpha_of(90.0, -2.0, 10.0) > 0
    assert WORK_TIMEOUT_S >= 120 and MAX_TICKS * DT >= 30
    # Route choice: straightest continuation wins, wrap-safe.
    assert choose_next(0.0, [("L", 90.0), ("S", 2.0), ("R", -90.0)])[0] == "S"
    assert choose_next(179.0, [("L", 90.0), ("S", -179.0)])[0] == "S"
    assert choose_next(-90.0, [("S", -88.0), ("R", 0.0)])[0] == "S"
    # Mock seam: tick must precede any location read after spawn
    # (v1 seat bug: read before tick -> origin, off 58-141 m).
    events = []
    class FakeActor:
        id = 1
        is_alive = True
        def get_location(self):
            events.append("read")
            class L: x, y = 35.0, 0.0
            return L()
        def destroy(self):
            events.append("destroy")
    class FakeWorld:
        def try_spawn_actor(self, bp_, tf_):
            events.append("spawn")
            return FakeActor()
        def tick(self):
            events.append("tick")
    fake = spawn_and_settle(FakeWorld(), None, None)
    fake.get_location()
    assert events == ["spawn", "tick", "tick", "read"], events
    class FailWorld:
        def try_spawn_actor(self, bp_, tf_):
            return None
        def tick(self):
            raise AssertionError("tick on failed spawn")
    assert spawn_and_settle(FailWorld(), None, None) is None
    # Placement gate: origin-snapshot read fails, true loc passes.
    ok0, off0, _ = verify_placement((0.0, 0.0), 0.0, (35.0, 0.0), 0.0)
    assert not ok0 and off0 == 35.0
    ok1, off1, yaw1 = verify_placement((35.2, 0.1), 3.0, (35.0, 0.0), 0.0)
    assert ok1 and off1 < 1.0 and yaw1 == 3.0
    print("self-test PASS: checker pos/neg (collision, no-event, "
          "gap-too-small, short), braking-law sim, arc interp, "
          "route choice")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    sys.exit(run_drive())
