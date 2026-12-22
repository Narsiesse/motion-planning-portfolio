# Yard stages chained prediction (registered before seat run)

Builds on v7 seat PASS (gate->B7, endpoint 0.152 m, zero hits,
crosstrack 1.889 m, 58.3 s, seam ratio 1.0, checker true).
One variable: chaining. Same kinematic VelocityControl robot,
seam smoke, Smac plan per stage, pure-pursuit + holonomic
terminal, pocket waypoint (63.5,3.5) into and out of B7.

Chain (one Gazebo session, no respawn/teleport):
gate (10,35) -> stop (63,35) -> B7 (63,1) -> east (200,35)
-> return gate (10,35). East node is the graded gate_to_east_lane
query cell (200,35).

Bars (all must pass; miss stands):
- seam smoke pass (ratio >= 0.8, return <= 0.5 m)
- every stage reached (odom stop tol 0.25 m)
- every stage true endpoint <= 1.0 m
- zero blocked-cell hits, total across stages
- every stage max crosstrack <= 2.0 m vs its Smac path
- handoff checker: nominal goal_i == start_{i+1} exact for all
  3 handoffs AND true-pose continuity gap <= 1.0 m each
- closed loop: final true endpoint <= 1.0 m of gate
- total chain drive <= 600 s (desk controller sim ~340 s)
If a stage is not reached, chain aborts; later stages not faked.

Prediction: all bars pass, trace true_pose_checker_only.
Fence: kinematic drive, no traction/contact claim, ground-truth
odom offset, no AMCL/sensors, sim only, no hardware claim.
Yard stages only; road leg is a later build.
