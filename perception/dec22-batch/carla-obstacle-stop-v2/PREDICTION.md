# Prediction - CARLA obstacle-stop AEB slice, 3060 (Dec 22)

After moving ego v2 PASS (57.7 m, lateral 0.03, mean 4.76 m/s),
one variable added: a frozen obstacle vehicle ~35 m ahead on
the same ranked route (arc-length interpolation, yaw from the
segment; 35/30/40 m tried per route, up to 10 routes, every
rejection logged). Ego detects it with sensor.other.obstacle
(distance 25, hit_radius 0.5, only_dynamics false; event
carries other_actor + distance, CARLA docs) and brakes to a
stop. No lane-change swerve: get_left_lane/get_right_lane can
return the opposite-direction lane (signed lane_id), so this
slice is detect + brake only.

Braking law (bumper gap = centre distance minus both
bounding-box half-lengths): desired speed =
clamp((gap - 4.0) * 0.5, 0, 5); full brake at gap <= 4.5 m.

Registered bars:
- Travelled >= 15 m; max speed >= 3 m/s.
- Zero collision events.
- Obstacle-sensor events matched to the obstacle >= 1.
- Final gap 2-8 m; min gap >= 1.5 m; final speed < 0.5 m/s.
- Lidar/camera/GNSS/IMU each >= 50 frames during drive.
- Checker travelled matches runner within 0.5 m; checker
  recomputes travelled, speeds, min/final gap from the trace
  plus obstacle location/extents in the JSON.

Miss stands: any bar false = BAR_MISS, named, no bar moved.
Fence: simulation only, AEB stop slice, no lane-change/
planner/hardware claim. 36/50 unchanged; graded loop
9,987.4 m unchanged. Generic wording.

V2 note: v1 BLOCKED_NO_OBSTACLE_PLACEMENT - placement read
before any tick in synchronous mode (actor not in client
snapshot, location read as origin, off 58-141 m all attempts).
V2 ticks after spawn/destroy before reading location.
Bars unchanged.
