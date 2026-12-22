# Phase 3 v3 prediction (registered before seat run; bars UNCHANGED from v1)

v1 seat result (miss stands): endpoint 0.863 m PASS, crosstrack 0.99 m
PASS, drive 301 s FAIL (>240), reached=False, 4 blocked cells
[61,1] [62,0] [62,1] [63,0], trace odometry_fallback_labelled
(PosePublisher was on the world; Gazebo: "should be attached to a
model entity" -- true pose never bridged).

Diagnosis: pure-pursuit orbited the goal at ~0.8 m radius. Stop
tolerance 0.5 m never met, speed floor kept it circling, and the goal
pocket is 1 cell wide (y=0 row blocked; y=1 blocked for x<63), so the
orbit clipped blocked cells. Cruise speed also too low for 240 s wall
on the VM.

One variable: controller goal approach.
- Cruise v_max 0.8 -> 1.4 m/s, lookahead 2.0 -> 2.5 m (time bar).
- Within 6 m of goal: lookahead shrinks to max(0.6, 0.5*dist).
- Within 3 m: terminal servo direct to goal, speed
  min(0.35, max(0.12, 0.3*dist)), rotate in place if heading
  error > 1.0 rad, angular gain 2.5 cap 1.0.
- Stop tolerance 0.5 -> 0.6 m (controller parameter; endpoint bar
  stays 1.0 m).
- True-pose fix (labelled, checker-only): PosePublisher moved onto
  yard_robot model, bridged /model/yard_robot/pose; world pose/info
  kept as backup. Physics step 0.001 -> 0.005 (VM real-time factor).

Bars (identical to v1): reached_goal_odom, endpoint <= 1.0 m, zero
blocked hits, crosstrack <= 2.0 m, drive <= 240 s. Miss stands.
Prediction: all five pass; trace_source true_pose_checker_only.


V3 fix: base_link raised 0.12 m, base cylinder length 0.2 m so it no longer rests on ground plane anchoring robot while wheel odometry integrates. Consistency gate: odom displacement >5 m with true displacement <25% aborts BLOCKED_POSE_INCONSISTENT. Bars unchanged.

V4 (registered before seat run; bars UNCHANGED): v3 gate fired
BLOCKED_POSE_INCONSISTENT, odom displacement 42.963 m, true 10.69 m,
ratio 0.249. Diagnosis: two-wheel robot, no caster/support -- base
tips fore/aft until its edge drags on ground; no friction specified
anywhere (defaults); base 20 kg; base/wheel volumes overlap with
self-collision unspecified; DiffDrive accel 0.5/1.0 demanded slip.
Fix (physics only): front+rear low-friction sphere casters (r 0.08,
x +/-0.28, touch ground) support base level; wheel mu/mu2 2.5,
ground 2.0, caster/base mu 0.02; self_collide false; base mass
20 -> 8 kg; joint damping 0.05; DiffDrive accel 0.25/0.6; ODE
solver 100 iters. Prediction: true displacement tracks odom
(ratio > 0.8 at gate check), all five v1 bars pass. Miss stands.

V6 (registered before seat run; bars UNCHANGED): v4 gate fired
BLOCKED_POSE_INCONSISTENT, odom 5.092 m, true 0.111 m -- worse than
v3. Root cause: fixed sphere casters (mu 0.02, not ~0.001) anchored
the body; base/wheel overlap; spawn contact. Known-solve research
applied as kinematic alternative: VelocityControl +
OdometryPublisher, visual wheels only (separation 0.6 tire middles),
spawn above ground, gravity off, no contact anchors. Fence:
kinematic drive, NO traction/physics claim; checker still grades
true trace vs blocked set. Seam smoke first: 2.5 m out + reverse
back, odom/true ratio >= 0.8, return <= 0.5 m, else
BLOCKED_SEAM_SMOKE before full drive. Prediction: seam passes, all
five v1 bars pass, trace true_pose_checker_only. Miss stands.

V6 (registered before seat run; bars UNCHANGED): v5 seam PASS ratio 1.0,
travelled 63.66 m, crosstrack 0.97 m, zero blocked hits, but drive
301 s timeout, endpoint 1.412 m, stuck (62.372,2.35). Diagnosis: base
cylinder r0.35 touched blocked wall face y=2.0; forward-only terminal
servo could not slide east/south into 1-cell goal pocket. Fix (terminal
only): holonomic VelocityControl vector servo within 3 m (world error
rotated to body frame, speed cap 0.5 m/s), stop tolerance 0.25 m
(endpoint bar stays 1.0 m), robot collision geometry removed
(kinematic fence already declared; independent checker still grades
true trace vs blocked set, zero-hits bar unchanged). Prediction: seam
passes, all five v1 bars pass. Miss stands.

V7 (registered before seat run; bars UNCHANGED): v6 reached goal,
endpoint 0.126 m, drive 52.6 s, crosstrack 0.971 m, seam ratio 1.0,
but zero_blocked_hits failed: 1 cell [62,1] clipped by diagonal
holonomic terminal slide into the 1-cell goal pocket (y=1 blocked
x<63, y=0 blocked). Fix (terminal only): two-stage servo within 4 m
of goal -- stage 0 to free waypoint (63.5,3.5) above pocket (within
0.3 m), stage 1 vertical descent x=63.5 to goal (63.5,1.5). Neither
segment crosses blocked row. All other controller/seam/checker code
unchanged. Prediction: seam passes, all five v1 bars pass
(reached, endpoint <=1.0 m, zero blocked hits, crosstrack <=2.0 m,
drive <=240 s), trace true_pose_checker_only. Miss stands.
