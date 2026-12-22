# December 22 code folders

Code and records for the December 22 seat-graded Nav2 and CARLA builds,
filed under the existing repo areas.

## full-loop/dec22-batch/

- `nav2-yard-drive-v7/` - Nav2 (Smac + Regulated Pure Pursuit) yard
  gate-to-B7 drive in Gazebo, seat PASS Dec 22: travelled 64.45 m,
  endpoint error 0.936 m, zero blocked-cell hits, checker PASS.
  Declared plan-gate correction before driving; v6 miss stands.
  Ground-truth odometry relay, no AMCL/sensors.

## perception/dec22-batch/

- `carla-sensor-slice-v5/` - stationary lidar/camera/GNSS/IMU slice,
  seat PASS: annulus increase +62.5 points, checker recount agrees.
- `carla-moving-ego-v2/` - moving ego, seat PASS: 57.7 m travelled,
  max lateral 0.03 m, zero collisions.
- `carla-obstacle-stop-v2/` - obstacle-stop slice, seat PASS: stopped
  with a 7.18 m gap, zero collisions.

Simulation only; no hardware claim. Research count 36/50 unchanged;
graded loop 9,987.4 m unchanged.
