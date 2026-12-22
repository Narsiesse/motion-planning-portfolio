#!/usr/bin/env python3
"""CARLA sensor slice v5 (Dec 22) - 3060 only.

CARLA 0.9.16 already installed on the 3060 E: drive; this pack
installs and downloads nothing.

V3 seat evidence: BLOCKED_OBSTACLE_POSITION, obstacle distance
13.44 m, forward 12.64 m, lateral 4.55 m vs the <2 m gate.
Diagnosis: v3 took the FIRST spawn whose waypoint 12.5 m ahead
stayed on the same road/lane, but never checked that target's
geometry against the ego heading - on a curving road the in-lane
point 12.5 m ahead sits metres to the side. V4 preflight scans
ALL spawn points, computes forward/lateral of the waypoint target
in the ego frame before spawning anything, and picks the
straightest candidate (smallest lateral, gate lateral <1.0 m,
forward 11.5-13.5 m). No candidate = BLOCKED_NO_CLEAR_SPAWN with
diagnostics, before any actor spawns. Bars unchanged.
  - lidar dropoff/noise attributes set to zero where present;
  - annulus count averaged over 15 frames per side, checker
    recounts every saved frame;
  - obstacle position verified after settling (diagnostic gate:
    wrong position = BLOCKED, not a graded miss).
"""
import json, math, os, struct, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
CARLA_EXE = r"E:\content\carla-0.9.16\CarlaUE4.exe"
VENV_PY = r"E:\content\venv\Scripts\python.exe"
RESULT = os.path.join(HERE, "carla-sensor-slice-results-dec22-v5.json")
OUT = os.path.join(HERE, "carla-sensor-slice-output-v5")
WARMUP_TICKS = 10
FRAMES_EACH = 15
ANNULUS = (8.0, 22.0)
Z_MIN = -1.8
MIN_INCREASE = 30.0
OBSTACLE_DIST_M = 12.5  # rear face ~10.2 m, inside 8-22 annulus
RPC_PROBE_TIMEOUT_S = 10.0
WORK_TIMEOUT_S = 180.0
SERVER_ARGS = ["-RenderOffScreen", "-nosound",
               "-world-port=2000", "-quality-level=Low"]


def lap(msg):
    print("[LAP] " + msg, flush=True)


def count_frame(raw):
    """Annulus + forward-sector above-ground counts for one frame."""
    n = len(raw) // 16
    ann = 0
    sector = 0
    for i in range(n):
        x, y, z, _it = struct.unpack_from("<ffff", raw, i * 16)
        r = math.hypot(x, y)
        if ANNULUS[0] <= r <= ANNULUS[1] and z > Z_MIN:
            ann += 1
            if x > 0 and abs(math.atan2(y, x)) < math.radians(15.0):
                sector += 1
    return ann, sector, n


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def ego_frame_geometry(ego_xy, ego_yaw_deg, target_xy):
    """Forward/lateral (m) of target in ego frame; yaw in degrees."""
    dx = target_xy[0] - ego_xy[0]
    dy = target_xy[1] - ego_xy[1]
    yaw = math.radians(ego_yaw_deg)
    fwd = dx * math.cos(yaw) + dy * math.sin(yaw)
    lat = abs(-dx * math.sin(yaw) + dy * math.cos(yaw))
    return fwd, lat


def save_frames(path, frames):
    lengths = []
    with open(path, "wb") as f:
        for raw in frames:
            f.write(raw)
            lengths.append(len(raw))
    return lengths


def checker(out_dir, meta):
    """Independent recount from saved frames + recorded lengths."""
    counts = {}
    for key in ("baseline", "after"):
        with open(os.path.join(out_dir, key + "_frames.bin"), "rb") as f:
            blob = f.read()
        anns, sectors, totals = [], [], []
        off = 0
        for ln in meta[key + "_frame_lengths"]:
            ann, sector, total = count_frame(blob[off:off + ln])
            anns.append(ann)
            sectors.append(sector)
            totals.append(total)
            off += ln
        counts[key + "_annulus_mean"] = mean(anns)
        counts[key + "_sector_mean"] = mean(sectors)
        counts[key + "_total_mean"] = mean(totals)
        counts[key + "_frames"] = len(anns)
    bars = {}
    bars["annulus_increase_ge_30"] = (
        counts["after_annulus_mean"] - counts["baseline_annulus_mean"]
        >= MIN_INCREASE)
    bars["lidar_frames_both"] = (
        counts["baseline_frames"] >= 10 and counts["after_frames"] >= 10
        and counts["baseline_total_mean"] > 1000
        and counts["after_total_mean"] > 1000)
    bars["camera_frames_ge_10"] = meta["camera_frames"] >= 10
    bars["gnss_frames_ge_10"] = meta["gnss_frames"] >= 10
    bars["imu_frames_ge_10"] = meta["imu_frames"] >= 10
    bars["obstacle_spawned"] = bool(meta["obstacle_spawned"])
    bars["counts_match_runner"] = (
        abs(counts["baseline_annulus_mean"]
            - meta["baseline_annulus_mean"]) < 1e-9
        and abs(counts["after_annulus_mean"]
                - meta["after_annulus_mean"]) < 1e-9)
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


def run_slice():
    os.makedirs(OUT, exist_ok=True)
    result = {"build": "carla-sensor-slice-dec22-v5", "machine": "3060",
              "status": None, "bars": {},
              "fence": "simulation only; stationary ego; sensor slice, "
                       "no planner/hardware claim; 36/50 unchanged; "
                       "graded loop 9987.4 m unchanged"}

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
        settings = world.get_settings()
        orig_sync = settings.synchronous_mode
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = 0.1
        world.apply_settings(settings)
        world.set_weather(carla.WeatherParameters.ClearNoon)
        bp = world.get_blueprint_library()
        spawns = world.get_map().get_spawn_points()
        if not spawns:
            return finish("BLOCKED_NO_SPAWN_POINTS", 2)

        # Preflight: scan ALL spawns; obstacle target = waypoint
        # 12.5 m ahead same road/lane, AND straight ahead in the
        # ego frame (lateral <1.0 m, forward 11.5-13.5 m). Pick
        # smallest lateral. (v3 first-match landed lateral 4.55 m
        # on a curve and blocked after spawning.)
        ego_tf = None
        obstacle_tf = None
        best = None  # (lateral, forward, cand, awp)
        examined = 0
        same_lane = 0
        for cand in spawns:
            examined += 1
            wp = world.get_map().get_waypoint(
                cand.location, project_to_road=True)
            if wp is None:
                continue
            ahead = wp.next(OBSTACLE_DIST_M)
            if not ahead:
                continue
            awp = ahead[0]
            if awp.road_id != wp.road_id or awp.lane_id != wp.lane_id:
                continue
            same_lane += 1
            fwd_m, lat_m = ego_frame_geometry(
                (cand.location.x, cand.location.y),
                cand.rotation.yaw,
                (awp.transform.location.x, awp.transform.location.y))
            if not (11.5 <= fwd_m <= 13.5 and lat_m < 1.0):
                continue
            if best is None or lat_m < best[0]:
                best = (lat_m, fwd_m, cand, awp)
        result["preflight_spawns_examined"] = examined
        result["preflight_same_lane"] = same_lane
        if best is None:
            lap("no straight spawn: examined=%d same_lane=%d"
                % (examined, same_lane))
            return finish("BLOCKED_NO_CLEAR_SPAWN", 2)
        lat_m, fwd_m, ego_tf, awp = best
        loc = awp.transform.location
        obstacle_tf = carla.Transform(
            carla.Location(x=loc.x, y=loc.y, z=loc.z + 0.5),
            awp.transform.rotation)
        result["preflight_forward_m"] = round(fwd_m, 3)
        result["preflight_lateral_m"] = round(lat_m, 3)
        lap("preflight straight spawn forward=%.2f lateral=%.2f "
            "(examined %d, same-lane %d)"
            % (fwd_m, lat_m, examined, same_lane))
        result["ego_spawn"] = [ego_tf.location.x, ego_tf.location.y,
                               ego_tf.location.z]
        result["obstacle_target"] = [obstacle_tf.location.x,
                                     obstacle_tf.location.y,
                                     obstacle_tf.location.z]

        ego = world.spawn_actor(bp.find("vehicle.tesla.model3"), ego_tf)
        actors.append(ego)
        ego.apply_control(carla.VehicleControl(brake=1.0,
                                               hand_brake=True))
        frames = {"lidar": [], "camera": 0, "gnss": 0, "imu": 0}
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
        lidar.listen(lambda m: frames["lidar"].append((m.frame, bytes(m.raw_data))))  # copy at callback: raw buffer may be reused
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

        t0 = time.time()
        for _ in range(WARMUP_TICKS):
            world.tick()
        frames["lidar"] = []
        for _ in range(FRAMES_EACH):
            world.tick()
        deadline = time.time() + 10
        while len(frames["lidar"]) < FRAMES_EACH and time.time() < deadline:
            time.sleep(0.1)
        baseline_ids=[f for f,_ in frames["lidar"][-FRAMES_EACH:]]; baseline_frames=[r for _,r in frames["lidar"][-FRAMES_EACH:]]; result["baseline_frame_ids"]=baseline_ids
        if len(baseline_frames) < 10:
            return finish("BAR_MISS_NO_LIDAR_BASELINE", 2)
        base_anns = [count_frame(r)[0] for r in baseline_frames]
        lap("baseline annulus mean=%.1f frames=%d"
            % (mean(base_anns), len(baseline_frames)))

        obstacle = world.try_spawn_actor(
            bp.find("vehicle.tesla.model3"), obstacle_tf)
        result["obstacle_spawned"] = obstacle is not None
        if obstacle is None:
            return finish("BLOCKED_OBSTACLE_SPAWN", 2)
        actors.append(obstacle)
        obstacle.apply_control(carla.VehicleControl(
            brake=1.0, hand_brake=True))
        for _ in range(WARMUP_TICKS):
            world.tick()
        # Diagnostic gate: obstacle must actually sit ~12.5 m ahead.
        ego_loc = ego.get_location()
        obs_loc = obstacle.get_location()
        dx, dy = obs_loc.x - ego_loc.x, obs_loc.y - ego_loc.y
        dist = math.hypot(dx, dy)
        fwd = ego.get_transform().get_forward_vector()
        forward_m = dx * fwd.x + dy * fwd.y
        lateral_m = abs(-dx * fwd.y + dy * fwd.x)
        result["obstacle_distance_m"] = round(dist, 3)
        result["obstacle_forward_m"] = round(forward_m, 3)
        result["obstacle_lateral_m"] = round(lateral_m, 3)
        result["obstacle_location"] = [obs_loc.x, obs_loc.y, obs_loc.z]
        lap("obstacle distance=%.2f forward=%.2f lateral=%.2f"
            % (dist, forward_m, lateral_m))
        if not (11.5 <= dist <= 13.5 and forward_m > 10.0
                and lateral_m < 2.0):
            return finish("BLOCKED_OBSTACLE_POSITION", 2)

        frames["lidar"] = []
        for _ in range(FRAMES_EACH):
            world.tick()
        deadline = time.time() + 10
        while len(frames["lidar"]) < FRAMES_EACH and time.time() < deadline:
            time.sleep(0.1)
        after_ids=[f for f,_ in frames["lidar"][-FRAMES_EACH:]]; after_frames=[r for _,r in frames["lidar"][-FRAMES_EACH:]]; result["after_frame_ids"]=after_ids
        if len(after_frames) < 10:
            return finish("BAR_MISS_NO_LIDAR_AFTER", 2)
        after_anns = [count_frame(r)[0] for r in after_frames]
        lap("after annulus mean=%.1f increase=%.1f"
            % (mean(after_anns), mean(after_anns) - mean(base_anns)))

        meta = {"camera_frames": frames["camera"],
                "gnss_frames": frames["gnss"],
                "imu_frames": frames["imu"],
                "obstacle_spawned": True,
                "baseline_annulus_mean": mean(base_anns),
                "after_annulus_mean": mean(after_anns),
                "baseline_frame_lengths": save_frames(
                    os.path.join(OUT, "baseline_frames.bin"),
                    baseline_frames),
                "after_frame_lengths": save_frames(
                    os.path.join(OUT, "after_frames.bin"),
                    after_frames)}
        bars, counts = checker(OUT, meta)
        result.update(meta)
        result["checker_counts"] = counts
        result["annulus_increase_mean"] = (
            counts["after_annulus_mean"] - counts["baseline_annulus_mean"])
        result["sector_increase_mean"] = (
            counts["after_sector_mean"] - counts["baseline_sector_mean"])
        result["tick_wall_s"] = round(time.time() - t0, 2)
        result["bars"] = bars
        result["prediction_pass"] = all(bars.values())
        result["checker_pass"] = all(bars.values())
        lap("checker baseline=%.1f after=%.1f increase=%.1f" % (counts["baseline_annulus_mean"], counts["after_annulus_mean"], counts["after_annulus_mean"]-counts["baseline_annulus_mean"])); lap("bars=%s" % bars)
        return finish("PASS" if all(bars.values()) else "BAR_MISS",
                      0 if all(bars.values()) else 2)
    except Exception as e:
        result["error"] = "%s: %s" % (type(e).__name__, e)
        lap("BLOCKED %s" % result["error"])
        return finish("BLOCKED", 2)
    finally:
        for a in reversed(actors):
            try:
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
    import tempfile

    def pack_pts(pts):
        return b"".join(struct.pack("<ffff", *p) for p in pts)

    ground = [(10.0, float(i), -2.4, 0.5) for i in range(-5, 6)]
    veh = [(10.0, i * 0.05, -0.5, 0.9) for i in range(-30, 30)]
    with tempfile.TemporaryDirectory() as d:
        base = [pack_pts(ground * 200) for _ in range(15)]
        after = [pack_pts(ground * 200 + veh) for _ in range(15)]
        meta = {"camera_frames": 20, "gnss_frames": 20,
                "imu_frames": 20, "obstacle_spawned": True,
                "baseline_annulus_mean": 0.0,
                "after_annulus_mean": 60.0,
                "baseline_frame_lengths": save_frames(
                    os.path.join(d, "baseline_frames.bin"), base),
                "after_frame_lengths": save_frames(
                    os.path.join(d, "after_frames.bin"), after)}
        bars, counts = checker(d, meta)
        assert all(bars.values()), bars
        assert counts["after_annulus_mean"] == 60.0
        assert counts["after_sector_mean"] > 0
        # Negative control: identical frames must fail the bar.
        meta["after_annulus_mean"] = 0.0
        meta["after_frame_lengths"] = save_frames(
            os.path.join(d, "after_frames.bin"), base)
        bars2, _ = checker(d, meta)
        assert not bars2["annulus_increase_ge_30"]
        # Noise control: +/-5 frame jitter averages out, still fails.
        jitter = [pack_pts(ground * 200 + veh[:5 + (i % 3)])
                  for i in range(15)]
        meta["after_frame_lengths"] = save_frames(
            os.path.join(d, "after_frames.bin"), jitter)
        meta["after_annulus_mean"] = mean(
            [count_frame(r)[0] for r in jitter])
        bars3, _ = checker(d, meta)
        assert not bars3["annulus_increase_ge_30"]
    # Geometry: straight ahead passes, v3 curve case fails gate.
    f, l = ego_frame_geometry((0, 0), 0.0, (12.5, 0.2))
    assert 11.5 <= f <= 13.5 and l < 1.0, (f, l)
    f, l = ego_frame_geometry((0, 0), 0.0, (12.64, 4.55))
    assert l >= 1.0, (f, l)  # v3 seat lateral, rejected pre-spawn
    f, l = ego_frame_geometry((0, 0), 90.0, (0.1, 12.5))
    assert 11.5 <= f <= 13.5 and l < 1.0, (f, l)
    assert OBSTACLE_DIST_M == 12.5 and FRAMES_EACH >= 10
    assert WORK_TIMEOUT_S >= 120
    buf=bytearray(pack_pts(ground*200)); snap=bytes(buf); buf[:]=pack_pts(ground*200+veh)[:len(buf)]; assert count_frame(snap)[0]==0
    print("self-test PASS: checker, negative + noise controls, buffer-copy")
    return 0


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        sys.exit(self_test())
    sys.exit(run_slice())
