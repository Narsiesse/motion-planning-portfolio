#!/usr/bin/env python3
"""Nav2 plans AND controls the Gazebo yard drive gate->B7 (Dec 22 pack).

One variable vs the Dec 21 seat PASS drive: the controller. Dec 21 used
our own follower on the Nav2 Smac plan; here Nav2 itself drives via
bt_navigator NavigateToPose + controller_server DWB (FollowPath).
MPPI is a later one-variable swap, NOT in this pack.

Proven patterns reused, not guessed:
- yard_world.sdf byte-identical to the Dec 21 v7 seat PASS world
  (kinematic VelocityControl + OdometryPublisher + PosePublisher on
  the robot model, spawn gate (10.5,35.5) yaw -0.785, no robot
  collision geometry, checker grades true trace vs blocked set).
- bridge.yaml = v7 bridge entries + /cmd_vel (Nav2 -> robot) and
  /odom (robot odometry -> Nav2). True-pose TF topics stay
  checker-only, never fed to Nav2.
- planner_server/global_costmap params = Phase 2 seat PASS params
  (SmacPlanner2D double-colon plugin, inflation 0.55, radius 0.35).
- UDP-only FastDDS, lifecycle poll/retry/verify, node logs to files,
  tails in JSON on failure (Phase 2 v2 / v7 lessons).
- Readiness = service answers: lifecycle state == active verified per
  node, ComputePathToPose + NavigateToPose action servers polled with
  per-attempt logging. Never port-only checks.

Localization fence: no AMCL, no sensors. map->odom is a one-time
static alignment from the KNOWN spawn pose + first odometry reading
(initial-pose equivalent); odom->base_link is relayed from bridged
odometry. Continuous true pose is checker-only.

v2 (Dec 22): v1 seat run failed controller_server configure
(planner/map active) - FollowPath plugin name was the package
name nav2_dwb_controller::DWBLocalPlanner; Jazzy class namespace
is dwb_core::DWBLocalPlanner. Fixed in nav2_params.yaml + this
self-test; all other plugin names audited vs Jazzy, unchanged.
Bars/prediction unchanged. Lifecycle failure now also prints the
failed node log tail (controller included) to the terminal.
v3 (Dec 22): v2 seat run planner/controller active, smoother_server
configure FAILED. Plugin name nav2_smoother::SimpleSmoother is correct
for Jazzy (docs), so v3 does not guess another name: explicit
costmap/footprint/robot_base_frame params added, smoother brought up
last and NON-FATAL (state recorded, log tail kept), and bt_navigator
uses a pack BT (ComputePathToPose -> FollowPath, no SmoothPath node)
so the DWB drive grades with or without the smoother. Bars unchanged.
v4 (Dec 22): v3 seat run all lifecycle active, plan PASS, robot
travelled 0.0 m, progress checker aborted at 15.4 s. Bridge log:
"Error advertising topic [/model/yard_robot/cmd_vel]" - bridge.yaml
had TWO ROS_TO_GZ entries for the same gz topic (v7 direct entry +
Nav2 /cmd_vel entry); second advertise failed, DWB commands never
reached VelocityControl. Fix: exactly one entry per gz topic
(/cmd_vel -> /model/yard_robot/cmd_vel, /odom single). Preflight
added so basic flaws fail in seconds, not after lifecycle: bridge
log checked for advertise errors right after bridge start; /cmd_vel
subscribed and counted during drive (nonzero stats in JSON); 10 s
watchdog cancels with BLOCKED_CMD_VEL_BRIDGE if commands are nonzero
but true pose has not moved, BLOCKED_DWB_NO_CMD if no nonzero command.
Bars unchanged; v3 produced no drive grade (robot never moved).
v5 (Dec 22): v4 plan PASS and robot moved 0.6 m, then 1 Hz
replanning hit the 20 ms BT acknowledgement timeout and
PipelineSequence halted FollowPath. Static yard design: plain
Sequence, ComputePathToPose once then FollowPath, 5000 ms BT
ports, exact YAML timeouts, remaining ack timeout classified
BLOCKED_BT_ACK_TIMEOUT. Bars unchanged.
v7 (Dec 22): PLAN GATE. v6 seat: RPP drove 63.19 m, stopped at
(61.37,2.54), endpoint err 2.371 m, controller log "detected
collision ahead" x2 then patience exceeded. Why, from the v6 JSON
(not guessed): the Smac plan poses are all integer cell-corner
coordinates (start err 0.707, goal err 0.707 = half-cell diagonal),
and the final segment (62,2)->(63,1) passes through blocked cell
(62,1) - midpoint (62.5,1.5). v6 check_path_cells only tested pose
cells, never segments, so the plan "passed" while its last segment
crossed a blocked cell into the 1-cell B7 pocket. RPP collision
detection (footprint projected to carrot, Nav2 docs) correctly
refused. v7 gates the PLAN before any drive: segment sampling
0.05 m vs blocked set, min clearance to blocked cell squares
>= robot radius 0.35 m, start/goal err <= 0.25 m. Raw plan verdict
recorded in JSON. Declared correction, then re-gate: if every plan
pose is integer-valued (cell-corner evidence), shift +0.5/+0.5 to
cell centres; if the final segment enters the goal diagonally,
insert the straight approach point (63.5,2.5) so entry is due
south through the only open side. Desk check on the v6 plan:
raw segment hits in (62,1), clearance 0; corrected+approach zero
hits, min clearance 0.5 m everywhere. If the corrected plan still
fails the gate: BLOCKED_PLAN_GATE, no drive. The gated path is
sent to controller_server FollowPath directly - bt_navigator
would replan the raw diagonal internally and bypass the gate.
Bars unchanged; v6 BAR_MISS stands.
v6 (Dec 22): v5 DWB spun in place the full 300 s (endpoint err
62.62 m, distance_remaining stuck 67.08, angular cmd saturated).
Two basic flaws found by reading v5 config against Nav2 docs:
local costmap had NO rolling_window/width/height (defaults 5x5 m
fixed at origin, robot at (10.5,35.5) outside it), and the checker
trace interleaved every yard_robot* transform (wheels included)
from two topics. v6: explicit rolling 12x12 local costmap,
Regulated Pure Pursuit controller (Jazzy docs params, scaled),
exact true-pose id checker, and preflight gates that fail in
seconds: open-loop sign probe (angular/linear, odom+true),
local-costmap robot-cell check, 30 s no-progress/spin watchdog
(BLOCKED_NO_PROGRESS, not a 300 s BAR_MISS). Bars unchanged;
v5 BAR_MISS stands.
Bars registered in PREDICTION.md before the seat run; miss stands.
Installs nothing. Results JSON always written, even on crash/BLOCKED.
"""
import json, math, os, shutil, subprocess, sys, threading, time, traceback
os.environ.setdefault("FASTDDS_BUILTIN_TRANSPORTS", "UDPv4")
os.environ.setdefault("PYTHONUTF8", "1")
HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0, HERE)
try:
    from yard_core import BLOCKED
except Exception:
    BLOCKED = set()
START = (10.5, 35.5)          # gate cell (10,35) centre, metres
GOAL = (63.5, 1.5)            # B7 cell (63,1) centre, metres
SPAWN_YAW = -0.785            # robot pose yaw in yard_world.sdf
DRIVE_TIMEOUT_S = 300         # registered bar: drive <= 300 s
# v5 (Dec 22): v4 plan PASS, robot moved 0.6 m, then 1 Hz
# replanning hit the 20 ms BT ack timeout; PipelineSequence
# halted FollowPath. Static yard: plain Sequence, plan once,
# server_timeout 5000 ms on both BT action nodes.
RESULTS = "ros-nav2-drive-results-dec22-v7.json"
BUILD = ("ros-nav2-drive dec22 v7 (plan gate: segment/clearance/"
         "endpoint gate on Smac plan, centre-shift + straight "
         "approach correction, gated path via FollowPath)")
FENCE = ("Simulation only. Kinematic diff-drive-shaped robot in Gazebo "
         "(VelocityControl, no traction/contact claim), ground-truth "
         "spawn alignment + odometry relay, no AMCL/sensors, no "
         "hardware claim. Research count 36/50 unchanged; graded loop "
         "9,987.4 m unchanged.")
LOG = []
LAP_TOTAL = 7


def lap(n, msg):
    line = "[lap %d/%d] %s" % (n, LAP_TOTAL, msg)
    print(line, flush=True)
    LOG.append(line)


def check_trace(trace, path):
    """Independent checker: true-pose trace vs original blocked set,
    cell-for-cell. Pure stdlib; desk self-test exercises this."""
    cells = [(int(math.floor(x)), int(math.floor(y))) for x, y in trace]
    hits = sorted({c for c in cells if c in BLOCKED})

    def xtrack(p):
        return min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in path) if path else None

    return {"samples": len(trace),
            "endpoint_err_m": round(math.hypot(trace[-1][0] - GOAL[0],
                                               trace[-1][1] - GOAL[1]), 3) if trace else None,
            "blocked_hit_cells": [list(c) for c in hits[:20]],
            "blocked_hits": len(hits),
            "max_crosstrack_m": round(max(xtrack(p) for p in trace), 3) if trace and path else None,
            "travelled_m": round(sum(math.hypot(b[0] - a[0], b[1] - a[1])
                                     for a, b in zip(trace, trace[1:])), 2)}


def check_path_cells(pts):
    cells = [(int(math.floor(x)), int(math.floor(y))) for x, y in pts]
    hits = sorted({c for c in cells if c in BLOCKED})
    return {"poses": len(pts),
            "length_m": round(sum(math.hypot(b[0] - a[0], b[1] - a[1])
                                  for a, b in zip(pts, pts[1:])), 3),
            "start_err_m": round(math.hypot(pts[0][0] - START[0],
                                            pts[0][1] - START[1]), 3) if pts else None,
            "goal_err_m": round(math.hypot(pts[-1][0] - GOAL[0],
                                           pts[-1][1] - GOAL[1]), 3) if pts else None,
            "blocked_hits": len(hits),
            "hit_cells_sample": [list(c) for c in hits[:10]]}


ROBOT_RADIUS_M = 0.35
APPROACH = (GOAL[0], GOAL[1] + 1.0)   # (63.5, 2.5), open side of B7


def _clearance(pt, near):
    """Distance from pt to nearest blocked cell square (0 inside)."""
    best = 9e9
    for cx, cy in near:
        dx = max(cx - pt[0], 0.0, pt[0] - (cx + 1.0))
        dy = max(cy - pt[1], 0.0, pt[1] - (cy + 1.0))
        d = math.hypot(dx, dy)
        if d < best:
            best = d
    return best


def plan_gate(pts, start, goal):
    """v7 plan gate. Pure stdlib; desk self-test exercises this.

    Samples every segment at 0.05 m (v6 only tested pose cells and
    missed the final segment crossing blocked cell (62,1)).
    Pass: zero segment blocked-cell hits, min clearance to blocked
    squares >= robot radius, start/goal err <= 0.25 m.
    """
    reasons = []
    if len(pts) < 2:
        return {"pass": False, "reasons": ["plan has <2 poses"],
                "segment_blocked_hits": None, "min_clearance_m": None,
                "start_err_m": None, "goal_err_m": None}
    xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
    near = [c for c in BLOCKED
            if min(xs) - 2 <= c[0] <= max(xs) + 1
            and min(ys) - 2 <= c[1] <= max(ys) + 1]
    hits = set()
    min_clr = 9e9
    for a, b in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        n = max(1, int(seg / 0.05))
        for i in range(n + 1):
            x = a[0] + (b[0] - a[0]) * i / n
            y = a[1] + (b[1] - a[1]) * i / n
            cell = (int(math.floor(x)), int(math.floor(y)))
            if cell in BLOCKED:
                hits.add(cell)
            clr = _clearance((x, y), near)
            if clr < min_clr:
                min_clr = clr
    start_err = math.hypot(pts[0][0] - start[0], pts[0][1] - start[1])
    goal_err = math.hypot(pts[-1][0] - goal[0], pts[-1][1] - goal[1])
    if hits:
        reasons.append("segment crosses blocked cells %s"
                       % sorted(hits)[:5])
    if min_clr < ROBOT_RADIUS_M:
        reasons.append("min clearance %.3f m < robot radius %.2f m"
                       % (min_clr, ROBOT_RADIUS_M))
    if start_err > 0.25:
        reasons.append("start err %.3f m > 0.25 m" % start_err)
    if goal_err > 0.25:
        reasons.append("goal err %.3f m > 0.25 m" % goal_err)
    return {"pass": not reasons, "reasons": reasons,
            "segment_blocked_hits": len(hits),
            "segment_hit_cells": [list(c) for c in sorted(hits)[:10]],
            "min_clearance_m": round(min_clr, 3),
            "start_err_m": round(start_err, 3),
            "goal_err_m": round(goal_err, 3)}


def correct_plan(pts):
    """Declared v7 correction; returns (points, notes).

    Shift +0.5/+0.5 ONLY if every pose is integer-valued (the v6
    seat evidence: cell-corner coordinates, 0.707 m err both ends).
    Then, if the final segment enters the goal diagonally, insert
    the straight approach point north of the goal. The result must
    still pass plan_gate or the drive does not start.
    """
    notes = []
    out = [(float(x), float(y)) for x, y in pts]
    if out and all(abs(x - round(x)) < 1e-9 and abs(y - round(y)) < 1e-9
                   for x, y in out):
        out = [(x + 0.5, y + 0.5) for x, y in out]
        notes.append("all poses integer cell-corner coords; "
                     "shifted +0.5/+0.5 to cell centres")
    if len(out) >= 2:
        a, b = out[-2], out[-1]
        diagonal = abs(b[0] - a[0]) > 1e-9 and abs(b[1] - a[1]) > 1e-9
        approach_cell = (int(math.floor(APPROACH[0])),
                         int(math.floor(APPROACH[1])))
        if diagonal and approach_cell not in BLOCKED \
                and APPROACH not in out:
            out = out[:-1] + [APPROACH, out[-1]]
            notes.append("final segment diagonal into goal; inserted "
                         "straight approach (63.5, 2.5)")
    return out, notes


def log_tails():
    out = {}
    for name in ("gazebo", "bridge", "map_server", "planner_server",
                 "controller_server", "smoother_server", "behavior_server",
                 "bt_navigator", "static_tf"):
        p = os.path.join(HERE, name + ".log")
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="replace") as f:
                out[name] = f.read().splitlines()[-40:]
    return out


def write(d, filename=RESULTS):
    d.setdefault("build", BUILD)
    d.setdefault("fence", FENCE)
    d.setdefault("lifecycle_log", LOG)
    if d.get("status") not in ("OK", "DESK_SELF_TEST_ONLY"):
        d.setdefault("node_log_tails", log_tails())
    with open(os.path.join(HERE, filename), "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, sort_keys=True)
    print(json.dumps({k: v for k, v in d.items() if k != "node_log_tails"},
                     indent=2, sort_keys=True), flush=True)
    print("status:", d["status"], " checker_pass:", d.get("checker_pass"), flush=True)
    print("Send %s back." % filename, flush=True)


def _timeout_ms(params_text, key):
    """Parse 'key: N' int from params text; -1 if absent (v5)."""
    import re as _re
    m = _re.search(r"^\s*" + key + r":\s*(\d+)\s*$", params_text, _re.M)
    return int(m.group(1)) if m else -1


def is_bt_ack_timeout(text):
    """True only for a single-line Nav2 BT goal-ack timeout.

    Cancel-ack timeouts and coincidental cross-line substrings
    must not mask watchdog or BAR_MISS classification.
    """
    for line in (text or "").lower().splitlines():
        if ("timed out" in line
                and "acknowledge goal request" in line
                and "cancel" not in line
                and ("compute_path_to_pose" in line
                     or "follow_path" in line)):
            return True
    return False


def wrap_angle(a):
    return math.atan2(math.sin(a), math.cos(a))


def probe_verdict(d):
    """Pure gate for the open-loop sign probe (v6 preflight).
    d keys: dyaw_odom, dyaw_true (rad, +angular cmd), lin_disp_odom,
    lin_disp_true (m), lin_dot_heading (-1..1), return_err_m."""
    reasons = []
    if not (d["dyaw_odom"] > 0.3):
        reasons.append("odom yaw did not increase on +angular cmd")
    if not (d["dyaw_true"] > 0.3):
        reasons.append("true yaw did not increase on +angular cmd")
    if not (d["lin_disp_odom"] > 0.4 and d["lin_disp_true"] > 0.4):
        reasons.append("linear cmd displacement too small")
    if not (d["lin_dot_heading"] > 0.5):
        reasons.append("linear displacement not along heading")
    if not (d["return_err_m"] <= 1.5):
        reasons.append("probe did not return near start")
    return (not reasons), reasons


def progress_blocked(elapsed, disp_m, dist_rem, init_dist, cum_yaw):
    """Pure 30 s no-progress / spin gate (v6). True = cancel now
    with BLOCKED_NO_PROGRESS instead of burning 300 s."""
    if elapsed < 30:
        return False
    if cum_yaw > 4 * math.pi and disp_m < 1.5:
        return True
    if disp_m < 1.0 and (dist_rem is None or init_dist is None
                         or dist_rem > init_dist - 2.0):
        return True
    return False

def self_test():
    """Desk self-test, no ROS needed. Grade (a) for this checker logic
    only; the live Nav2/Gazebo seam is untested at desk (grade b seam),
    the seat JSON is the claim."""
    import yard_core
    path_cells, cost, _ = yard_core.astar(yard_core.BLOCKED,
                                          yard_core.START, yard_core.B7)
    path = [(x + 0.5, y + 0.5) for x, y in path_cells]
    # 1) pass case: trace along A* cell centres gate -> B7
    clean = check_trace(path, path)
    # 2) blocked-hit case: detour through blocked cell (0,0)
    hit = check_trace([(10.5, 35.5), (0.5, 0.5), (63.5, 1.5)], path)
    # 3) endpoint-miss case: stops 4.0 m short of B7, zero hits
    miss = check_trace([(10.5, 35.5), (63.5, 5.5)], path)
    params = open(os.path.join(HERE, "nav2_params.yaml"), encoding="utf-8").read()
    bridge = open(os.path.join(HERE, "bridge.yaml"), encoding="utf-8").read()
    world = open(os.path.join(HERE, "yard_world.sdf"), encoding="utf-8").read()
    pred = open(os.path.join(HERE, "PREDICTION.md"), encoding="utf-8").read()
    src = open(os.path.abspath(__file__), encoding="utf-8").read()
    bt_text = open(os.path.join(HERE, "navigate_no_smooth.xml"),
                   encoding="utf-8").read()
    bt_root = __import__("xml.etree.ElementTree",
                         fromlist=["ElementTree"]).fromstring(bt_text)
    bt_seq = bt_root.find(".//Sequence")
    bt_children = list(bt_seq) if bt_seq is not None else []
    checks = {
        "astar_reference_672_55": cost == 672 and len(path_cells) == 55,
        "blocked_count_9987": len(BLOCKED) == 9987,
        "pass_case_zero_hits": clean["blocked_hits"] == 0,
        "pass_case_endpoint_zero": clean["endpoint_err_m"] == 0,
        "blocked_hit_case_detected": hit["blocked_hits"] >= 1,
        "endpoint_miss_case_detected": miss["endpoint_err_m"] == 4.0
                                       and miss["blocked_hits"] == 0,
        "rpp_plugin_jazzy": ("nav2_regulated_pure_pursuit_controller::"
                             "RegulatedPurePursuitController" in params
                             and 'plugin: "dwb_core::' not in params),
        "local_costmap_explicit_rolling": all(x in params for x in (
            "rolling_window: true", "width: 12", "height: 12")),
        "preflight_probe_gate": (
            probe_verdict({"dyaw_odom": 0.9, "dyaw_true": 0.9,
                           "lin_disp_odom": 1.0, "lin_disp_true": 1.0,
                           "lin_dot_heading": 0.99,
                           "return_err_m": 0.1})[0]
            and not probe_verdict({"dyaw_odom": -0.9, "dyaw_true": 0.9,
                                   "lin_disp_odom": 1.0,
                                   "lin_disp_true": 1.0,
                                   "lin_dot_heading": 0.99,
                                   "return_err_m": 0.1})[0]
            and "BLOCKED_PREFLIGHT_SIGN" in src),
        "progress_watchdog_gate": (
            progress_blocked(31, 0.2, 67.0, 67.08, 13.0)
            and progress_blocked(31, 0.2, 67.0, 67.08, 0.0)
            and not progress_blocked(31, 5.0, 60.0, 67.08, 0.5)
            and not progress_blocked(10, 0.0, 67.08, 67.08, 99.0)
            and "BLOCKED_NO_PROGRESS" in src),
        "true_pose_exact_id": ("true_pose_key" in src
                               and "pose_candidates" in src),
        "signed_cmd_stats": all(x in src for x in (
            "sum_vx", "sum_wz", "sat_wz")),
        "plugin_names_jazzy_audit": all(s in params for s in (
            "nav2_smac_planner::SmacPlanner2D",
            "nav2_costmap_2d::StaticLayer",
            "nav2_costmap_2d::InflationLayer",
            "nav2_controller::SimpleProgressChecker",
            "nav2_controller::SimpleGoalChecker",
            "nav2_smoother::SimpleSmoother",
            "nav2_behaviors::Spin", "nav2_behaviors::BackUp",
            "nav2_behaviors::DriveOnHeading",
            "nav2_behaviors::Wait",
            "nav2_behaviors::AssistedTeleop",
            "nav2_bt_navigator::NavigateToPoseNavigator")),
        "smac_double_colon": "nav2_smac_planner::SmacPlanner2D" in params,
        "no_mppi_in_params": "mppi" not in params.lower(),
        "bridge_cmd_vel_and_odom": '"/cmd_vel"' in bridge and '"/odom"' in bridge
                                   and "/model/yard_robot/cmd_vel" in bridge,
        "bridge_single_entry_per_gz_topic": (
            bridge.count('gz_topic_name: "/model/yard_robot/cmd_vel"') == 1
            and bridge.count('gz_topic_name: "/model/yard_robot/odometry"') == 1
            and 'ros_topic_name: "/model/yard_robot/cmd_vel"' not in bridge
            and 'ros_topic_name: "/model/yard_robot/odometry"' not in bridge),
        "preflight_bridge_advertise_check": "BLOCKED_BRIDGE_ADVERTISE" in src,
        "preflight_cmd_watchdog": all(x in src for x in (
            "BLOCKED_CMD_VEL_BRIDGE", "BLOCKED_DWB_NO_CMD", "cmd_vel_stats")),
        "bridge_true_pose_checker_only": "/model/yard_robot/pose" in bridge
                                         and "checker-only" in src,
        "robot_spawn_gate": "10.5 35.5 0.36 0 0 -0.785" in world
                            and "VelocityControl" in world
                            and "OdometryPublisher" in world,
        "census_gate_present": "BLOCKED_MISSING_STACK" in src,
        "bars_registered": all(s in pred for s in
                               ("1.0 m", "zero blocked", "300 s", "path cells free")),
        "results_json_name": RESULTS == "ros-nav2-drive-results-dec22-v7.json",
        "smoother_explicit_topics": all(x in params for x in (
            "costmap_topic: global_costmap/costmap_raw",
            "footprint_topic: global_costmap/published_footprint",
            "robot_base_frame: base_link")),
        "smoother_nonfatal": "SMOOTHER_NONFATAL" in src,
        "bt_no_smoothpath": "SmoothPath" not in open(os.path.join(HERE,"navigate_no_smooth.xml"),encoding="utf-8").read()
                            and "ComputePathToPose" in open(os.path.join(HERE,"navigate_no_smooth.xml"),encoding="utf-8").read(),
        # v5 preflight, exact researched design: XML parses,
        # plain Sequence only, no replanning nodes, both BT ports
        # and YAML timeouts exact, ack classifier discriminates.
        "bt_plain_sequence_no_replanning": (
            bt_seq is not None
            and [c.tag for c in bt_children] == ["ComputePathToPose", "FollowPath"]
            and "PipelineSequence" not in bt_text
            and "RateController" not in bt_text),
        "bt_ack_timeouts_exact": (
            _timeout_ms(params, "default_server_timeout") == 5000
            and _timeout_ms(params, "default_cancel_timeout") == 1000
            and _timeout_ms(params, "wait_for_service_timeout") == 10000
            and _timeout_ms(params, "bt_loop_duration") == 50
            and [c.get("server_timeout") for c in bt_children] == ["5000", "5000"]),
        "plan_gate_catches_v6_segment": (
            not plan_gate([(60.0, 3.0), (61.0, 3.0), (62.0, 2.0),
                           (63.0, 1.0)], (60.0, 3.0), GOAL)["pass"]
            and plan_gate([(60.0, 3.0), (61.0, 3.0), (62.0, 2.0),
                           (63.0, 1.0)], (60.0, 3.0),
                          GOAL)["segment_blocked_hits"] >= 1),
        "plan_gate_corrected_passes": (
            plan_gate(correct_plan([(60.0, 3.0), (61.0, 3.0),
                                    (62.0, 2.0), (63.0, 1.0)])[0],
                      (60.5, 3.5), GOAL)["pass"]
            and plan_gate(correct_plan([(60.0, 3.0), (61.0, 3.0),
                                        (62.0, 2.0), (63.0, 1.0)])[0],
                          (60.5, 3.5), GOAL)["min_clearance_m"] >= 0.35),
        "plan_gate_no_shift_noninteger": (
            correct_plan([(60.5, 3.5), (63.5, 1.5)])[0][0] == (60.5, 3.5)
            and "BLOCKED_PLAN_GATE" in src
            and "follow_path" in src),
        "bt_ack_timeout_classifier": (
            is_bt_ack_timeout("Timed out while waiting for action server to acknowledge goal request for compute_path_to_pose")
            and is_bt_ack_timeout("Timed out while waiting for action server to acknowledge goal request for follow_path")
            and not is_bt_ack_timeout("Timed out while waiting for action server to acknowledge cancel request for follow_path")
            and not is_bt_ack_timeout("timed out\nacknowledge goal request\ncompute_path_to_pose")
            and not is_bt_ack_timeout("progress checker failed")
            and "BLOCKED_BT_ACK_TIMEOUT" in src),
    }
    ok = all(checks.values())
    write({"status": "DESK_SELF_TEST_ONLY", "checker_pass": ok,
           "checks": checks,
           "synthetic_pass_case": clean,
           "synthetic_blocked_hit_case": hit,
           "synthetic_endpoint_miss_case": miss,
           "note": "Desk grade (a) checker self-test ran; (b) live "
                   "Nav2/Gazebo seam untested at desk. Seat JSON is "
                   "the claim."},
          filename="desk-smoke-results.json")
    return 0 if ok else 1


def ros2_cli(args, timeout=30):
    try:
        r = subprocess.run(["ros2"] + args, capture_output=True,
                           text=True, timeout=timeout)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as e:
        return -1, repr(e)


def census():
    """Census gate first. Installs nothing; missing stack -> BLOCKED."""
    found = {}
    found["ros2_cli"] = shutil.which("ros2")
    found["gz_cli"] = shutil.which("gz")
    found["jazzy_setup"] = os.path.exists("/opt/ros/jazzy/setup.bash")
    found["ros2_ws_setup"] = os.path.exists(
        os.path.expanduser("~/ros2_ws/install/setup.bash"))
    for pkg in ("nav2_bringup", "nav2_map_server", "nav2_planner",
                "nav2_controller", "nav2_regulated_pure_pursuit_controller",
                "nav2_bt_navigator", "nav2_behaviors", "nav2_smoother",
                "ros_gz_bridge"):
        if found["ros2_cli"]:
            rc, out = ros2_cli(["pkg", "prefix", pkg], timeout=20)
            found[pkg] = out.splitlines()[0] if rc == 0 and out else None
        else:
            found[pkg] = None
    if found["ros2_cli"]:
        rc, out = ros2_cli(["pkg", "executables", "nav2_controller"],
                           timeout=20)
        found["controller_server_executable"] = (
            "controller_server" in out) if rc == 0 else False
    else:
        found["controller_server_executable"] = False
    if found["gz_cli"]:
        try:
            r = subprocess.run(["gz", "sim", "--version"],
                               capture_output=True, text=True, timeout=20)
            found["gz_version"] = (r.stdout + r.stderr).strip().splitlines()[:2]
        except Exception as e:
            found["gz_version"] = repr(e)
    required = ["ros2_cli", "gz_cli", "jazzy_setup", "nav2_bringup",
                "nav2_map_server", "nav2_planner", "nav2_controller",
                "nav2_regulated_pure_pursuit_controller", "nav2_bt_navigator",
                "nav2_behaviors", "nav2_smoother", "ros_gz_bridge",
                "controller_server_executable"]
    missing = [k for k in required if not found.get(k)]
    return found, missing


def print_node_log_tail(node, n=40):
    """Print failed node log tail to terminal (v2: controller
    configure failure was only in JSON tails in v1)."""
    p = os.path.join(HERE, node + ".log")
    print('--- %s.log tail (last %d lines) ---' % (node, n), flush=True)
    try:
        lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
        print('\n'.join(lines[-n:]) if lines else '(log empty)', flush=True)
    except Exception as e:
        print('(no log readable: %r)' % (e,), flush=True)
    print('--- end %s.log tail ---' % node, flush=True)


def lifecycle_state(node):
    rc, out = ros2_cli(["lifecycle", "get", node], timeout=20)
    return out.split()[0] if rc == 0 and out else None


def bring_up(node, deadline_s=120):
    """configure+activate with discovery wait, retries, state verify.
    Readiness = the lifecycle service answers 'active'."""
    t_end = time.time() + deadline_s
    state = None
    attempt = 0
    while time.time() < t_end:
        attempt += 1
        state = lifecycle_state(node)
        if state:
            break
        LOG.append("%s: discovery attempt %d, not found yet, retrying"
                   % (node, attempt))
        print("  %s: discovery attempt %d..." % (node, attempt), flush=True)
        time.sleep(2)
    if not state:
        LOG.append("%s: NEVER DISCOVERED" % node)
        print_node_log_tail(node)
        return False
    for trans, want in (("configure", "inactive"), ("activate", "active")):
        ok = False
        while time.time() < t_end:
            state = lifecycle_state(node)
            if state == want or (trans == "configure" and state == "active"):
                ok = True
                break
            rc, out = ros2_cli(["lifecycle", "set", node, trans], timeout=30)
            LOG.append("%s %s rc=%d: %s" % (node, trans, rc, out[:300]))
            time.sleep(2)
            if lifecycle_state(node) == want:
                ok = True
                break
        if not ok:
            LOG.append("%s: %s FAILED state=%s"
                       % (node, trans, lifecycle_state(node)))
            print_node_log_tail(node)
            return False
        LOG.append("%s: %s verified" % (node, want))
        print("  %s: %s verified" % (node, want), flush=True)
    return True


def wait_topic(topic, deadline_s=90):
    t_end = time.time() + deadline_s
    attempt = 0
    while time.time() < t_end:
        attempt += 1
        rc, out = ros2_cli(["topic", "list"], timeout=20)
        if topic in out.splitlines():
            LOG.append("topic %s present (attempt %d)" % (topic, attempt))
            return True
        print("  waiting topic %s attempt %d..." % (topic, attempt),
              flush=True)
        time.sleep(2)
    LOG.append("topic %s NEVER APPEARED" % topic)
    return False


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y),
                      1 - 2 * (q.y * q.y + q.z * q.z))


def main():
    if "--self-test" in sys.argv:
        return self_test()
    procs = []
    result = {"status": "CRASH", "checker_pass": False}
    rc = 1
    try:
        lap(1, "census gate (installs nothing)")
        found, missing = census()
        result["census"] = found
        if missing:
            result.update({"status": "BLOCKED_MISSING_STACK",
                           "missing": missing,
                           "note": "Census gate: required stack missing; "
                                   "nothing installed, exit clean."})
            return 0
        if not BLOCKED:
            result.update({"status": "BLOCKED_NO_YARD_CORE",
                           "note": "yard_core.py missing from pack folder."})
            return 1
        try:
            import rclpy
            from rclpy.action import ActionClient
            from nav2_msgs.action import (ComputePathToPose, FollowPath,
                                     NavigateToPose)
            from geometry_msgs.msg import PoseStamped, TransformStamped, Twist
            from nav_msgs.msg import Odometry, OccupancyGrid, Path
            from rclpy.qos import QoSProfile, DurabilityPolicy, ReliabilityPolicy
            from tf2_msgs.msg import TFMessage
            from tf2_ros import TransformBroadcaster
        except Exception as e:
            result.update({"status": "BLOCKED_NO_ROS", "error": repr(e),
                           "note": "Source /opt/ros/jazzy/setup.bash "
                                   "first (RUN.sh does)."})
            return 1

        def spawn(name, cmd):
            log = open(os.path.join(HERE, name + ".log"), "w",
                       encoding="utf-8")
            p = subprocess.Popen(cmd, stdout=log,
                                 stderr=subprocess.STDOUT, text=True)
            procs.append(p)
            return p

        params = os.path.join(HERE, "nav2_params.yaml")
        lap(2, "Gazebo headless + bridge; wait odometry + true pose")
        spawn("gazebo", ["gz", "sim", "-s", "-r",
                         os.path.join(HERE, "yard_world.sdf")])
        spawn("bridge", ["ros2", "run", "ros_gz_bridge", "parameter_bridge",
                         "--ros-args", "-p",
                         "config_file:=" + os.path.join(HERE, "bridge.yaml")])
        if not wait_topic("/odom", 90):
            result.update({"status": "BLOCKED_NO_ODOMETRY",
                           "note": "Gazebo/bridge seam failed; see log tails."})
            return 1
        # Preflight (v4): bridge advertise errors mean cmd_vel will
        # never reach the robot; fail now, not after lifecycle.
        time.sleep(2)
        try:
            blog = open(os.path.join(HERE, "bridge.log"),
                        encoding="utf-8", errors="replace").read()
        except Exception:
            blog = ""
        result["bridge_advertise_error"] = "Error advertising topic" in blog
        if result["bridge_advertise_error"]:
            result.update({"status": "BLOCKED_BRIDGE_ADVERTISE",
                           "note": "ros_gz_bridge failed to advertise a gz "
                                   "topic (duplicate entry?); cmd_vel "
                                   "seam dead, drive not attempted."})
            return 1
        LOG.append("preflight: bridge log clean, no advertise error")
        print("  preflight: bridge log clean", flush=True)
        rclpy.init()
        node = rclpy.create_node("nav2_drive_client")
        odom = {"xy": None, "yaw": 0.0, "msg": None}
        true_trace = []
        true_yaw = {"latest": None}
        pose_candidates = {}
        true_pose_key = {"key": None}
        costmap_msg = {"msg": None}
        tf_broadcaster = TransformBroadcaster(node)

        def on_odom(m):
            odom["xy"] = (m.pose.pose.position.x, m.pose.pose.position.y)
            odom["yaw"] = yaw_of(m.pose.pose.orientation)
            odom["msg"] = m
            # odom -> base_link relay (Nav2 TF chain; odometry only)
            t = TransformStamped()
            t.header.stamp = node.get_clock().now().to_msg()
            t.header.frame_id = "odom"
            t.child_frame_id = "base_link"
            t.transform.translation.x = m.pose.pose.position.x
            t.transform.translation.y = m.pose.pose.position.y
            t.transform.translation.z = 0.0
            t.transform.rotation = m.pose.pose.orientation
            tf_broadcaster.sendTransform(t)

        def on_pose(m, topic):  # checker-only, never fed to Nav2
            for tr in m.transforms:
                if "yard_robot" in tr.child_frame_id:
                    p = tr.transform.translation
                    key = (topic, tr.child_frame_id)
                    pose_candidates.setdefault(key, []).append(
                        (round(p.x, 3), round(p.y, 3),
                         yaw_of(tr.transform.rotation)))
                    if true_pose_key["key"] == key:
                        true_trace.append((round(p.x, 3), round(p.y, 3)))
                        true_yaw["latest"] = yaw_of(tr.transform.rotation)

        node.create_subscription(Odometry, "/odom", on_odom, 10)
        node.create_subscription(
            TFMessage, "/world/yard/pose/info",
            lambda m: on_pose(m, "/world/yard/pose/info"), 10)
        node.create_subscription(
            TFMessage, "/model/yard_robot/pose",
            lambda m: on_pose(m, "/model/yard_robot/pose"), 10)
        def on_costmap(m):
            costmap_msg["msg"] = m
        for dur in (DurabilityPolicy.TRANSIENT_LOCAL,
                    DurabilityPolicy.VOLATILE):
            node.create_subscription(
                OccupancyGrid, "/local_costmap/costmap", on_costmap,
                QoSProfile(depth=1, durability=dur,
                           reliability=ReliabilityPolicy.RELIABLE))
        cmd_pub = node.create_publisher(Twist, "/cmd_vel", 10)
        cmd_stats = {"n": 0, "nonzero": 0, "max_abs_linear_x": 0.0,
                     "max_abs_angular_z": 0.0, "sum_vx": 0.0,
                     "sum_wz": 0.0, "sat_wz": 0,
                     "min_vx": 0.0, "max_vx": 0.0,
                     "min_wz": 0.0, "max_wz": 0.0}
        def on_cmd(m):
            cmd_stats["n"] += 1
            if abs(m.linear.x) > 1e-6 or abs(m.angular.z) > 1e-6:
                cmd_stats["nonzero"] += 1
            cmd_stats["max_abs_linear_x"] = max(
                cmd_stats["max_abs_linear_x"], abs(m.linear.x))
            cmd_stats["max_abs_angular_z"] = max(
                cmd_stats["max_abs_angular_z"], abs(m.angular.z))
            cmd_stats["sum_vx"] += m.linear.x
            cmd_stats["sum_wz"] += m.angular.z
            if abs(m.angular.z) >= 0.99:
                cmd_stats["sat_wz"] += 1
            cmd_stats["min_vx"] = min(cmd_stats["min_vx"], m.linear.x)
            cmd_stats["max_vx"] = max(cmd_stats["max_vx"], m.linear.x)
            cmd_stats["min_wz"] = min(cmd_stats["min_wz"], m.angular.z)
            cmd_stats["max_wz"] = max(cmd_stats["max_wz"], m.angular.z)
        node.create_subscription(Twist, "/cmd_vel", on_cmd, 10)
        spin_thread = threading.Thread(target=rclpy.spin, args=(node,),
                                       daemon=True)
        spin_thread.start()
        t_wait = time.time() + 60
        while (odom["xy"] is None or not pose_candidates) \
                and time.time() < t_wait:
            time.sleep(0.1)
        if odom["xy"] is None or not pose_candidates:
            result.update({"status": "BLOCKED_SEAM_NO_POSE",
                           "odom_seen": odom["xy"] is not None,
                           "true_samples": 0})
            return 1
        # v6: exact true-pose id only (v5 interleaved wheel links
        # from two topics into the checker trace).
        pref = [("/model/yard_robot/pose", "yard_robot"),
                ("/model/yard_robot/pose", "yard_robot::base_link"),
                ("/world/yard/pose/info", "yard_robot::base_link"),
                ("/world/yard/pose/info", "yard_robot")]
        chosen = next((k for k in pref if k in pose_candidates), None)
        if chosen is None:
            chosen = sorted(pose_candidates,
                            key=lambda k: (len(k[1]), k))[0]
        true_pose_key["key"] = chosen
        for (px, py, pyaw) in pose_candidates[chosen]:
            true_trace.append((px, py))
        true_yaw["latest"] = pose_candidates[chosen][-1][2]
        result["true_pose_key"] = list(chosen)
        result["pose_ids_seen"] = sorted(
            "%s|%s" % k for k in pose_candidates)
        print("  true pose key: %s ids=%s"
              % (chosen, result["pose_ids_seen"]), flush=True)
        # One-time map->odom alignment from KNOWN spawn pose + first
        # odometry reading (initial-pose equivalent, labelled).
        ox, oy, oyaw = odom["xy"][0], odom["xy"][1], odom["yaw"]
        dyaw = SPAWN_YAW - oyaw
        # map_T_odom = spawn_T_base * inverse(odom_T_base)
        mx = START[0] - (math.cos(dyaw) * ox - math.sin(dyaw) * oy)
        my = START[1] - (math.sin(dyaw) * ox + math.cos(dyaw) * oy)
        result["map_odom_alignment"] = {
            "x": round(mx, 4), "y": round(my, 4),
            "yaw": round(dyaw, 4),
            "from": "known spawn pose + first odometry reading"}
        print("  map->odom alignment x=%.3f y=%.3f yaw=%.3f"
              % (mx, my, dyaw), flush=True)
        spawn("static_tf", ["ros2", "run", "tf2_ros",
                            "static_transform_publisher",
                            "--x", str(mx), "--y", str(my), "--z", "0",
                            "--roll", "0", "--pitch", "0",
                            "--yaw", str(dyaw),
                            "--frame-id", "map",
                            "--child-frame-id", "odom"])

        lap(3, "Nav2 lifecycle bring-up (map, planner, controller DWB, "
               "smoother, behaviors, bt_navigator)")
        spawn("map_server", ["ros2", "run", "nav2_map_server", "map_server",
                             "--ros-args", "--params-file", params, "-p",
                             "yaml_filename:=" + os.path.join(HERE, "yard_map.yaml")])
        if not bring_up("map_server"):
            result.update({"status": "MAP_LIFECYCLE_FAILED"})
            return 1
        wait_topic("/map", 60)
        spawn("planner_server", ["ros2", "run", "nav2_planner",
                                 "planner_server", "--ros-args",
                                 "--params-file", params])
        spawn("controller_server", ["ros2", "run", "nav2_controller",
                                    "controller_server", "--ros-args",
                                    "--params-file", params])
        spawn("smoother_server", ["ros2", "run", "nav2_smoother",
                                  "smoother_server", "--ros-args",
                                  "--params-file", params])
        spawn("behavior_server", ["ros2", "run", "nav2_behaviors",
                                  "behavior_server", "--ros-args",
                                  "--params-file", params])
        for name in ("planner_server", "controller_server",
                     "behavior_server"):
            if not bring_up(name):
                result.update({"status": "LIFECYCLE_FAILED",
                               "failed_node": name})
                return 1
        # Smoother last, non-fatal: v2 configure FAILED with the
        # correct Jazzy plugin name. Record state either way; the
        # pack BT has no SmoothPath node, so the drive still grades.
        smoother_ok = bring_up("smoother_server")
        result["smoother_state"] = lifecycle_state("smoother_server")
        result["smoother_ok"] = smoother_ok
        if not smoother_ok:
            LOG.append("SMOOTHER_NONFATAL configure/activate failed; "
                       "continuing with no-smooth BT, bars unchanged")
            print("  SMOOTHER_NONFATAL: continuing, no-smooth BT",
                  flush=True)
        spawn("bt_navigator", ["ros2", "run", "nav2_bt_navigator",
                               "bt_navigator", "--ros-args",
                               "--params-file", params, "-p",
                               "default_nav_to_pose_bt_xml:=" +
                               os.path.join(HERE,
                                            "navigate_no_smooth.xml")])
        if not bring_up("bt_navigator"):
            result.update({"status": "LIFECYCLE_FAILED",
                           "failed_node": "bt_navigator"})
            return 1

        lap(4, "readiness: action servers answer (retry + log each)")
        plan_client = ActionClient(node, ComputePathToPose,
                                   "compute_path_to_pose")
        nav_client = ActionClient(node, NavigateToPose, "navigate_to_pose")
        follow_client = ActionClient(node, FollowPath, "follow_path")
        for label, client in (("compute_path_to_pose", plan_client),
                              ("navigate_to_pose", nav_client),
                              ("follow_path", follow_client)):
            ready = False
            for attempt in range(1, 25):  # ~120 s generous bound
                if client.wait_for_server(timeout_sec=5):
                    LOG.append("%s action server ready (attempt %d)"
                               % (label, attempt))
                    print("  %s ready (attempt %d)" % (label, attempt),
                          flush=True)
                    ready = True
                    break
                LOG.append("%s not ready, attempt %d" % (label, attempt))
                print("  %s not ready, attempt %d..." % (label, attempt),
                      flush=True)
            if not ready:
                result.update({"status": "BLOCKED_NO_ACTION_SERVER",
                               "action": label})
                return 1
        # map_server active re-verified at readiness (service answers)
        result["map_server_state"] = lifecycle_state("map_server")

        def pose(xy):
            p = PoseStamped()
            p.header.frame_id = "map"
            p.header.stamp = node.get_clock().now().to_msg()
            p.pose.position.x, p.pose.position.y = xy
            p.pose.orientation.w = 1.0
            return p

        lap(5, "plan pre-check ComputePathToPose gate->B7 (path bar)")
        g = ComputePathToPose.Goal()
        g.goal, g.start = pose(GOAL), pose(START)
        g.use_start, g.planner_id = True, "GridBased"
        t0 = time.perf_counter()
        fut = plan_client.send_goal_async(g)
        while not fut.done() and time.perf_counter() - t0 < 30:
            time.sleep(0.05)
        gh = fut.result() if fut.done() else None
        if gh is None or not gh.accepted:
            result.update({"status": "PLAN_GOAL_REJECTED"})
            return 1
        rf = gh.get_result_async()
        while not rf.done() and time.perf_counter() - t0 < 60:
            time.sleep(0.05)
        plan_ms = (time.perf_counter() - t0) * 1000.0
        path = [(p.pose.position.x, p.pose.position.y)
                for p in rf.result().result.path.poses] if rf.done() else []
        path_check = check_path_cells(path)
        print("  plan: %d poses %.1f ms hits=%d length=%.1f m"
              % (len(path), plan_ms, path_check["blocked_hits"],
                 path_check["length_m"]), flush=True)
        if not path:
            result.update({"status": "EMPTY_PATH",
                           "plan_ms": round(plan_ms, 1)})
            return 1
        # v7 PLAN GATE: segment/clearance/endpoint gate on the raw
        # Smac plan (v6 pose-cell check missed the final segment
        # crossing blocked (62,1)), declared correction, re-gate.
        # No drive unless the corrected plan passes.
        raw_gate = plan_gate(path, START, GOAL)
        corrected, corr_notes = correct_plan(path)
        corr_gate = plan_gate(corrected, START, GOAL)
        result["plan_gate"] = {"raw": raw_gate,
                               "correction_notes": corr_notes,
                               "corrected": corr_gate}
        result["raw_plan_points"] = [[round(x, 3), round(y, 3)]
                                     for x, y in path]
        print("  plan gate raw pass=%s %s" % (raw_gate["pass"],
              raw_gate["reasons"]), flush=True)
        print("  plan gate corrected pass=%s clearance=%s %s"
              % (corr_gate["pass"], corr_gate["min_clearance_m"],
                 corr_gate["reasons"]), flush=True)
        if not corr_gate["pass"]:
            result.update({"status": "BLOCKED_PLAN_GATE",
                           "plan": path_check,
                           "plan_ms": round(plan_ms, 1),
                           "note": "Corrected plan failed segment/"
                                   "clearance/endpoint gate; drive "
                                   "not attempted, bars untested."})
            return 1
        path = corrected
        path_check = check_path_cells(path)

        lap(6, "preflight: sign probe + local costmap robot cell "
               "(fail in seconds, not 300 s)")
        # local costmap gate
        t_cm = time.time() + 30
        while costmap_msg["msg"] is None and time.time() < t_cm:
            time.sleep(0.2)
        cm = costmap_msg["msg"]
        if cm is None:
            result.update({"status": "BLOCKED_LOCAL_COSTMAP_NO_MSG",
                           "plan": path_check,
                           "note": "No /local_costmap/costmap in 30 s; "
                                   "controller costmap seam dead."})
            return 1
        info = cm.info
        rx, ry = odom["xy"]
        ci = int((rx - info.origin.position.x) / info.resolution)
        cj = int((ry - info.origin.position.y) / info.resolution)
        inside = 0 <= ci < info.width and 0 <= cj < info.height
        cell_cost = (int(cm.data[cj * info.width + ci])
                     if inside else None)
        result["local_costmap"] = {
            "width": info.width, "height": info.height,
            "resolution": info.resolution,
            "origin": [round(info.origin.position.x, 3),
                       round(info.origin.position.y, 3)],
            "frame": cm.header.frame_id,
            "robot_cell": [ci, cj], "robot_inside": inside,
            "robot_cell_cost": cell_cost}
        print("  local costmap %dx%d res=%.2f origin=(%.1f,%.1f) "
              "robot cell %s cost=%s"
              % (info.width, info.height, info.resolution,
                 info.origin.position.x, info.origin.position.y,
                 [ci, cj], cell_cost), flush=True)
        if not inside or cell_cost is None or cell_cost >= 99 or cell_cost < 0:
            result.update({"status": "BLOCKED_LOCAL_COSTMAP_ROBOT_CELL",
                           "plan": path_check,
                           "note": "Robot outside local costmap or on "
                                   "lethal cell; DWB/RPP cannot drive."})
            return 1
        # open-loop sign probe: +angular, back, +linear, back
        def probe_cmd(vx, wz, secs):
            tw = Twist(); tw.linear.x = vx; tw.angular.z = wz
            t_end = time.time() + secs
            while time.time() < t_end:
                cmd_pub.publish(tw); time.sleep(0.1)
            cmd_pub.publish(Twist()); time.sleep(0.5)
        o_yaw0, t_yaw0 = odom["yaw"], true_yaw["latest"]
        o_xy0 = odom["xy"]; t_xy0 = true_trace[-1]
        probe_cmd(0.0, 0.6, 1.5)
        dyaw_o = wrap_angle(odom["yaw"] - o_yaw0)
        dyaw_t = wrap_angle(true_yaw["latest"] - t_yaw0)
        probe_cmd(0.0, -0.6, 1.5)
        head = odom["yaw"]
        o_xy1, t_xy1 = odom["xy"], true_trace[-1]
        probe_cmd(0.5, 0.0, 2.0)
        d_o = (odom["xy"][0] - o_xy1[0], odom["xy"][1] - o_xy1[1])
        d_t = (true_trace[-1][0] - t_xy1[0],
               true_trace[-1][1] - t_xy1[1])
        lin_o = math.hypot(*d_o); lin_t = math.hypot(*d_t)
        dot = ((d_o[0] * math.cos(head) + d_o[1] * math.sin(head))
               / lin_o) if lin_o > 1e-6 else 0.0
        probe_cmd(-0.5, 0.0, 2.0)
        ret_err = math.hypot(odom["xy"][0] - o_xy0[0],
                             odom["xy"][1] - o_xy0[1])
        probe = {"dyaw_odom": round(dyaw_o, 3),
                 "dyaw_true": round(dyaw_t, 3),
                 "lin_disp_odom": round(lin_o, 3),
                 "lin_disp_true": round(lin_t, 3),
                 "lin_dot_heading": round(dot, 3),
                 "return_err_m": round(ret_err, 3)}
        ok_probe, probe_reasons = probe_verdict(probe)
        result["preflight_probe"] = probe
        print("  probe %s ok=%s %s" % (probe, ok_probe, probe_reasons),
              flush=True)
        if not ok_probe:
            result.update({"status": "BLOCKED_PREFLIGHT_SIGN",
                           "plan": path_check,
                           "note": "; ".join(probe_reasons)})
            return 1
        lap(7, "FollowPath gated plan to B7: Nav2 RPP drives; checker watches "
               "true pose (timeout %d s)" % DRIVE_TIMEOUT_S)
        drive_start_xy = true_trace[-1] if true_trace else START
        true_trace.clear()
        for k in list(cmd_stats):
            cmd_stats[k] = 0.0 if isinstance(cmd_stats[k], float) else 0
        feedback = {"distance_remaining": None, "n": 0, "init": None}

        def on_feedback(msg):
            dist = getattr(msg.feedback, "distance_to_goal", None)
            if dist is None:
                dist = msg.feedback.distance_remaining
            feedback["distance_remaining"] = round(dist, 2)
            if feedback["init"] is None:
                feedback["init"] = feedback["distance_remaining"]
            feedback["n"] += 1

        # v7: gated path straight to controller_server. NavigateToPose
        # would replan the raw diagonal in the BT and bypass the gate.
        gated = Path()
        gated.header.frame_id = "map"
        gated.header.stamp = node.get_clock().now().to_msg()
        for i, (px, py) in enumerate(path):
            if i + 1 < len(path):
                yaw = math.atan2(path[i + 1][1] - py, path[i + 1][0] - px)
            else:
                yaw = -math.pi / 2.0
            ps = PoseStamped()
            ps.header.frame_id = "map"
            ps.header.stamp = gated.header.stamp
            ps.pose.position.x, ps.pose.position.y = px, py
            ps.pose.orientation.z = math.sin(yaw / 2.0)
            ps.pose.orientation.w = math.cos(yaw / 2.0)
            gated.poses.append(ps)
        ng = FollowPath.Goal()
        ng.path = gated
        fields_set = []
        for field, value in (("controller_id", "FollowPath"),
                             ("goal_checker_id", "general_goal_checker"),
                             ("progress_checker_id", "progress_checker")):
            if hasattr(ng, field):
                setattr(ng, field, value)
                fields_set.append(field)
        result["follow_path_goal_fields"] = fields_set
        t_drive = time.time()
        nfut = follow_client.send_goal_async(ng, feedback_callback=on_feedback)
        while not nfut.done() and time.time() - t_drive < 30:
            time.sleep(0.05)
        ngh = nfut.result() if nfut.done() else None
        if ngh is None or not ngh.accepted:
            result.update({"status": "NAV_GOAL_REJECTED",
                           "plan": path_check,
                           "plan_ms": round(plan_ms, 1)})
            return 1
        nrf = ngh.get_result_async()
        last_print = 0.0
        timed_out = False
        watchdog_status = None
        progress_status = None
        cum_yaw = 0.0
        disp = 0.0
        last_yaw = true_yaw["latest"]
        while not nrf.done():
            elapsed = time.time() - t_drive
            # Preflight watchdog (v4): at 10 s, commands vs motion
            # must agree, else cancel with a named seam BLOCKED
            # instead of burning the progress-checker abort.
            if elapsed >= 10 and watchdog_status is None:
                moved = 0.0
                if len(true_trace) >= 2:
                    moved = math.hypot(
                        true_trace[-1][0] - drive_start_xy[0],
                        true_trace[-1][1] - drive_start_xy[1])
                if cmd_stats["nonzero"] == 0:
                    watchdog_status = "BLOCKED_DWB_NO_CMD"
                elif moved < 0.02:
                    watchdog_status = "BLOCKED_CMD_VEL_BRIDGE"
                else:
                    watchdog_status = "OK_MOVING"
                LOG.append("watchdog 10s: %s cmd_nonzero=%d moved=%.3f m"
                           % (watchdog_status, cmd_stats["nonzero"], moved))
                print("  watchdog: %s cmd_nonzero=%d moved=%.3f m"
                      % (watchdog_status, cmd_stats["nonzero"], moved),
                      flush=True)
                if watchdog_status != "OK_MOVING":
                    ngh.cancel_goal_async()
                    t_cancel = time.time() + 15
                    while not nrf.done() and time.time() < t_cancel:
                        time.sleep(0.1)
                    break
            if true_yaw["latest"] is not None and last_yaw is not None:
                cum_yaw += abs(wrap_angle(true_yaw["latest"] - last_yaw))
                last_yaw = true_yaw["latest"]
            disp = (math.hypot(true_trace[-1][0] - drive_start_xy[0],
                               true_trace[-1][1] - drive_start_xy[1])
                    if true_trace else 0.0)
            if progress_blocked(elapsed, disp,
                                feedback["distance_remaining"],
                                feedback["init"], cum_yaw):
                progress_status = "BLOCKED_NO_PROGRESS"
                LOG.append("progress watchdog %.0f s: disp=%.2f m "
                           "dist_rem=%s cum_yaw=%.1f rad; cancelling"
                           % (elapsed, disp,
                              feedback["distance_remaining"], cum_yaw))
                print("  BLOCKED_NO_PROGRESS disp=%.2f dist_rem=%s "
                      "cum_yaw=%.1f" % (disp,
                      feedback["distance_remaining"], cum_yaw),
                      flush=True)
                ngh.cancel_goal_async()
                t_cancel = time.time() + 15
                while not nrf.done() and time.time() < t_cancel:
                    time.sleep(0.1)
                break
            if elapsed > DRIVE_TIMEOUT_S:
                timed_out = True
                LOG.append("drive timeout %d s; cancelling goal"
                           % DRIVE_TIMEOUT_S)
                ngh.cancel_goal_async()
                t_cancel = time.time() + 15
                while not nrf.done() and time.time() < t_cancel:
                    time.sleep(0.1)
                break
            if elapsed - last_print >= 10:
                last_print = elapsed
                print("  driving t=%.0f s distance_remaining=%s "
                      "true_samples=%d"
                      % (elapsed, feedback["distance_remaining"],
                         len(true_trace)), flush=True)
            time.sleep(0.1)
        drive_s = round(time.time() - t_drive, 1)
        cmd_pub.publish(Twist())  # belt-and-braces stop after Nav2 done
        time.sleep(1.0)
        nav_status = None
        nav_error_code = None
        if nrf.done() and nrf.result() is not None:
            nav_status = int(nrf.result().status)
            try:
                nav_error_code = int(nrf.result().result.error_code)
            except Exception:
                nav_error_code = None
        result["cmd_vel_stats"] = {
            k: (round(v, 4) if isinstance(v, float) else v)
            for k, v in cmd_stats.items()}
        if cmd_stats["n"]:
            result["cmd_vel_stats"]["mean_vx"] = round(
                cmd_stats["sum_vx"] / cmd_stats["n"], 4)
            result["cmd_vel_stats"]["mean_wz"] = round(
                cmd_stats["sum_wz"] / cmd_stats["n"], 4)
        result["cum_yaw_rad"] = round(cum_yaw, 2)
        result["drive_displacement_m"] = round(disp, 3)
        result["watchdog"] = watchdog_status
        bt_log_path = os.path.join(HERE, "bt_navigator.log")
        bt_log_text = ""
        if os.path.exists(bt_log_path):
            with open(bt_log_path, encoding="utf-8", errors="replace") as f:
                bt_log_text = f.read()
        if is_bt_ack_timeout(bt_log_text):
            result.update({"status": "BLOCKED_BT_ACK_TIMEOUT",
                           "checker_pass": False,
                           "prediction_pass": False,
                           "plan": path_check,
                           "plan_ms": round(plan_ms, 1),
                           "drive_s": drive_s,
                           "navigate_status_code": nav_status,
                           "navigate_error_code": nav_error_code,
                           "note": "BT action acknowledgement timed "
                                   "out; seam failure, no drive grade."})
            return 1
        if progress_status == "BLOCKED_NO_PROGRESS":
            result.update({"status": "BLOCKED_NO_PROGRESS",
                           "plan": path_check,
                           "plan_ms": round(plan_ms, 1),
                           "drive_s": drive_s,
                           "final_distance_remaining_m":
                               feedback["distance_remaining"],
                           "note": "30 s no-progress/spin watchdog; "
                                   "seam failure, no 300 s burn."})
            return 1
        if watchdog_status in ("BLOCKED_CMD_VEL_BRIDGE",
                               "BLOCKED_DWB_NO_CMD"):
            result.update({"status": watchdog_status,
                           "plan": path_check,
                           "plan_ms": round(plan_ms, 1),
                           "drive_s": drive_s,
                           "note": "Preflight watchdog: cmd_vel/motion "
                                   "seam failed; no drive grade."})
            return 1
        # Checker: true pose only. No odometry fallback claim here:
        # if true pose never bridged, that is a BLOCKED seam, labelled.
        if len(true_trace) < 10:
            result.update({"status": "BLOCKED_NO_TRUE_POSE",
                           "true_samples": len(true_trace),
                           "drive_s": drive_s, "plan": path_check,
                           "note": "Checker trace missing; no drive "
                                   "claim graded."})
            return 1
        chk = check_trace(true_trace, path)
        bars = {
            "endpoint_within_1m": chk["endpoint_err_m"] is not None
                                  and chk["endpoint_err_m"] <= 1.0,
            "zero_blocked_hits": chk["blocked_hits"] == 0,
            "drive_within_300s": drive_s <= DRIVE_TIMEOUT_S
                                 and not timed_out,
            "path_cells_free": result["plan_gate"]["corrected"]["pass"]
                               and len(path) > 1,
        }
        ok = all(bars.values())
        result.update({
            "status": "OK" if ok else "BAR_MISS",
            "checker_pass": ok, "prediction_pass": ok, "bars": bars,
            "route": "gate->B7",
            "controller": "nav2_regulated_pure_pursuit_controller::"
                          "RegulatedPurePursuitController "
                          "(controller_server FollowPath, gated plan)",
            "planner": "nav2_smac_planner::SmacPlanner2D",
            "footprint_robot_radius_m": 0.35,
            "inflation_radius_m": 0.55,
            "plan": path_check, "plan_ms": round(plan_ms, 1),
            "plan_points": [[round(x, 3), round(y, 3)] for x, y in path],
            "drive_s": drive_s, "drive_timed_out": timed_out,
            "navigate_status_code": nav_status,
            "navigate_error_code": nav_error_code,
            "feedback_samples": feedback["n"],
            "final_distance_remaining_m": feedback["distance_remaining"],
            "trace_source": "true_pose_checker_only",
            "checker": chk,
            "true_trace_sample": true_trace[::max(1, len(true_trace) // 50)][:50],
        })
        rc = 0 if ok else 1
        return rc
    except Exception:
        result.update({"status": "CRASH",
                       "traceback": traceback.format_exc()})
        return 1
    finally:
        for p in procs:
            try:
                p.terminate()
                p.wait(timeout=10)
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass
        # Results JSON always written, even on crash/BLOCKED.
        try:
            write(result)
        except Exception:
            traceback.print_exc()


if __name__ == "__main__":
    sys.exit(main())
