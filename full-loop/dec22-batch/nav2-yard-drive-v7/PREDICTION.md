# Prediction - Nav2 plans AND controls the Gazebo drive gate->B7
(registered Dec 22, 2026, before seat run; bars below are the claim)

## Where this sits
- Census READY Dec 21 seat: ROS 2 Jazzy, nav2_bringup installed,
  Gazebo 8.15. Nav2 plan-only Phase 2 seat PASS (SmacPlanner2D).
  Gazebo drive gate->B7 Phase 3 seat PASS v7 (endpoint 0.152 m,
  zero blocked hits, 58.3 s) using OUR follower on the Nav2 plan.
- One variable in this pack: the controller. Nav2 itself now drives:
  bt_navigator NavigateToPose -> planner_server (Smac, unchanged) ->
  controller_server DWB FollowPath -> /cmd_vel -> bridge -> robot.
  MPPI is a later one-variable swap, not in this pack.
- Yard/route/checker fixed: 226x83 grid, 1 m cells, 9,987 blocked,
  gate (10,35) centre (10.5,35.5) -> B7 (63,1) centre (63.5,1.5).
  Grid reference A* cost 672 / 55 cells / ~67.2 m.

## Registered parameters (stated, not hidden defaults)
- Footprint: robot_radius 0.35 m both costmaps (Phase 2 value).
- Inflation: inflation_radius 0.55 m, cost_scaling_factor 3.0, both
  costmaps (Phase 2 value). Global costmap 1.0 m resolution static +
  inflation (Phase 2 seat PASS, unchanged). Local costmap 0.5 m
  resolution, static + inflation only (no sensors in this sim),
  frame odom.
- DWB: max_vel_x 1.0 m/s, min_vel_x -0.3, vel_y 0 (diff-drive),
  max_vel_theta 1.0 rad/s, min_speed_xy 0.05, acc_lim_x 0.8,
  vx/vy/vtheta samples 15/1/30, sim_time 1.7 s, critics
  RotateToGoal/Oscillation/BaseObstacle/GoalAlign/PathAlign/
  PathDist/GoalDist at standard scales (nav2_params.yaml).
- Goal checker: xy tolerance 0.5 m, yaw ignored. Progress checker:
  0.5 m movement per 15 s. Controller frequency 5 Hz.
- Robot/world: yard_world.sdf identical to v7 seat PASS world,
  kinematic VelocityControl, spawn gate yaw -0.785. Bridge = v7
  entries + /cmd_vel + /odom. Localization: one-time map->odom
  alignment from known spawn pose + first odometry (initial-pose
  equivalent), odom->base_link relayed from odometry. No AMCL.
- Checker: true pose trace (Gazebo pose topic, checker-only, never
  fed to Nav2) vs original blocked set, cell-for-cell.

## Bars (miss stands; no bar moves after the run)
- endpoint within 1.0 m of B7 centre (true pose, final sample)
- zero blocked-cell hits in the true-pose trace
- drive time <= 300 s (NavigateToPose send to result/cancel)
- path cells free: ComputePathToPose pre-check path has zero
  blocked cells in the original set

## Prediction (honest expectation)
Plan pre-check passes (Phase 2 already proved this exact request).
Drive: DWB first time on this yard. The goal pocket is 1 cell wide
(y=0 blocked; y=1 blocked except B7), and our own follower needed
seven iterations to enter it cleanly - that terminal approach is the
likeliest miss: DWB may stop at the pocket mouth (endpoint ~1-2 m),
clip a blocked cell entering, or trip the progress checker and spin/
backup in recovery. Cruise portion should track well; at 1.0 m/s
max the 67 m route is ~90-180 s if no recovery loops.
Prediction: path cells free PASS, drive time PASS, endpoint within
1.0 m plausible but not certain, zero blocked hits is the coin-flip
bar at the pocket. A BAR_MISS with clean attribution (which bar,
where) is a useful result; bars do not move.

## Fence
Simulation only. Kinematic diff-drive-shaped robot in Gazebo, no
traction/contact claim, no AMCL/sensors, no hardware claim.
Research count 36/50 unchanged; graded loop 9,987.4 m unchanged.
Generic wording only. Census gate first: missing stack ->
BLOCKED_MISSING_STACK JSON, installs nothing, exit clean.

## v3 fix note (Dec 22, after v1 seat run)
v1 seat run: controller_server configure Transitioning failed
repeatedly; planner/map active. Root cause: FollowPath plugin
nav2_dwb_controller::DWBLocalPlanner is the package name, not the
Jazzy class namespace dwb_core::DWBLocalPlanner. v3 fixes that
one string (params + runner self-test + result label) and prints
the failed node log tail on lifecycle failure. All other plugin
names audited against Jazzy (Smac, costmap layers, progress/goal
checkers, smoother, behaviors, bt navigator) - already correct,
unchanged. Bars and prediction above are UNCHANGED; v1 produced
no drive grade, so no bar was tested or moved.


v3 Dec 22: smoother configure FAILED on v2 seat run with correct Jazzy plugin name. Explicit smoother costmap/footprint params, smoother brought up last non-fatal (state in JSON), pack BT ComputePathToPose->FollowPath with no SmoothPath node. Bars unchanged: endpoint <=1.0 m, zero blocked hits, drive <=300 s, path cells free.

## v4 fix note (Dec 22, after v3 seat run)
v3: all lifecycle active, plan PASS (54 poses, 67.083 m, zero hits),
robot travelled 0.0 m, progress checker aborted 15.4 s. Bridge log
"Error advertising topic [/model/yard_robot/cmd_vel]": bridge.yaml
had two ROS_TO_GZ entries for the same Gazebo topic. v4 keeps exactly
one entry per Gazebo topic and adds preflight: bridge-log advertise
check before lifecycle, /cmd_vel stats in JSON, 10 s watchdog
(BLOCKED_CMD_VEL_BRIDGE / BLOCKED_DWB_NO_CMD). Bars unchanged;
endpoint 1.0 m, zero blocked hits, 300 s, path cells free.

## v5 fix note (Dec 22, after v4 seat run)
v4: plan PASS, cmd_vel flowing, travelled 0.6 m, then bt_navigator
aborted at 2.2 s: "Timed out while waiting for action server to
acknowledge goal request for compute_path_to_pose". Root cause:
default_server_timeout 20 ms during 1 Hz replanning; PipelineSequence
then halted FollowPath. The yard is static and path pre-checked, so
v5 uses a plain Sequence (ComputePathToPose once, then FollowPath),
server_timeout="5000" on both BT nodes, default_server_timeout 5000,
default_cancel_timeout 1000, wait_for_service_timeout 10000,
bt_loop_duration 50. Any remaining ack timeout is
BLOCKED_BT_ACK_TIMEOUT, not BAR_MISS. Self-test parses XML/YAML and
gates exact values. Bars unchanged; v4 result stands as graded.

## v6 fix note (Dec 22, after v5 seat run, registered before v6 seat)
v5: DWB spun in place the full 300 s. Endpoint err 62.62 m,
distance_remaining stuck 67.08 m, angular cmd saturated at
1.0 rad/s, linear capped 0.3 m/s. BAR_MISS stands.
Basic flaws found reading v5 config against Nav2 docs, not guessed:
1. Local costmap had no rolling_window/width/height. Nav2 defaults
   are width 5, height 5, rolling_window false: a 5x5 m costmap
   fixed at the origin, robot at (10.5,35.5) outside it.
2. Checker trace interleaved every yard_robot* transform (wheel
   links included) from two pose topics, corrupting travelled_m.
v6 changes, bars unchanged (endpoint 1.0 m, zero blocked, 300 s,
path cells free):
- Local costmap explicit: rolling_window true, width 12, height 12,
  resolution 0.5, static + inflation, frame odom.
- Controller: Regulated Pure Pursuit
  (nav2_regulated_pure_pursuit_controller::
  RegulatedPurePursuitController), Jazzy docs example parameters
  scaled to this yard: desired_linear_vel 1.0, lookahead 1.5 m
  velocity-scaled 0.9-2.5, rotate_to_heading on at 1.0 rad/s,
  collision detection on, regulated scaling on, reversing off.
  DWB misses v3-v5 stand; this is a new controller, same bars.
- Exact true-pose id checker (ids seen recorded in JSON).
- Preflight gates, fail in seconds: local-costmap robot-cell
  check (inside + not lethal), open-loop sign probe (+angular /
  back / +linear / back, odom and true yaw/displacement must
  agree in sign), 30 s no-progress/spin watchdog during drive
  (BLOCKED_NO_PROGRESS instead of a 300 s burn). Signed cmd_vel
  stats (mean/min/max/saturation) in JSON.
Prediction: plan PASS as before. RPP tracks the diagonal cruise
at up to 1.0 m/s; B7 1-cell pocket remains the likeliest miss
(collision detection may stop at the pocket mouth, or carrot may
clip a blocked cell). Drive 90-200 s if no stop. If a seam is
still wrong, preflight/watchdog names it within ~40 s of drive
start with signed evidence, not another silent 300 s spin.

## v7 fix note (Dec 22, after v6 seat run, registered before v7 seat)
v6: RPP drove 63.19 m in 65.1 s, stopped (61.37,2.54), endpoint
err 2.371 m, zero blocked hits. Controller log: "RegulatedPurePursuit
detected collision ahead" x2, then "Controller patience exceeded".
BAR_MISS stands.
Why, from the v6 JSON: Smac plan poses are integer cell-corner
coordinates (start/goal err 0.707 m each) and the final segment
(62,2)->(63,1) crosses blocked cell (62,1) at its midpoint
(62.5,1.5). The v6 path check tested pose cells only, never
segments. RPP collision detection projects the footprint toward
the carrot (Nav2 docs) and refused the pocket entry - correctly.
v7 = plan gate, bars unchanged (endpoint 1.0 m, zero blocked,
300 s, path cells free):
- Gate before drive: segment sampling 0.05 m vs blocked set,
  min clearance to blocked squares >= 0.35 m robot radius,
  start/goal err <= 0.25 m. Raw verdict recorded in JSON.
- Declared correction, then re-gate: all-integer poses shift
  +0.5/+0.5 to cell centres; diagonal final segment gets the
  straight approach point (63.5,2.5) inserted (entry due south,
  the pocket's only open side). Desk check on the v6 plan: raw
  segment hits in (62,1), clearance 0; corrected zero hits,
  min clearance 0.5 m.
- Corrected plan failing the gate = BLOCKED_PLAN_GATE, no drive.
- Gated path sent to controller_server FollowPath directly;
  NavigateToPose/BT would replan the raw diagonal and bypass
  the gate. Controller, costmaps, params unchanged from v6.
Prediction: raw gate FAILS as in v6 evidence, corrected gate
passes, RPP tracks to approach and enters B7 due south;
endpoint within 1.0 m, zero hits. Residual risk: RPP carrot
cutting the approach corner, or FollowPath goal-field seam -
both named in JSON if they fire.
