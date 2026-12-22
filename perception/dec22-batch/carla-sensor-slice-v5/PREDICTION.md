# Prediction - CARLA sensor slice v5, 3060 (Dec 22)

Ground truth first: CARLA 0.9.16 already installed on the 3060
E: drive, venv on E:. This pack installs nothing, downloads
nothing.

V3 seat result: BLOCKED_OBSTACLE_POSITION. Obstacle distance
13.44 m, forward 12.64 m, lateral 4.55 m vs the <2 m gate;
baseline annulus mean 1970.0 over 15 frames.
Diagnosis: v3 took the first spawn whose waypoint 12.5 m ahead
stayed same road/lane, never checking target geometry against
ego heading; on a curve that point sits metres to the side.
V4 preflight scans all spawns, computes forward/lateral in the
ego frame before spawning, picks smallest lateral under the
gate (lateral <1.0 m, forward 11.5-13.5 m); none =
BLOCKED_NO_CLEAR_SPAWN with diagnostics, nothing spawned.

V4 placement fix (v3 measurement kept), bars unchanged:
- Obstacle 12.5 m ahead (rear face ~10.2 m,
  inside the annulus; 10 m centre would put the rear face
  at ~7.7 m, below the 8 m inner radius) on the road waypoint, same road/lane
  (preflight over spawn points), position verified after
  settling (distance 11.5-13.5 m, forward >10 m, lateral
  <2 m); wrong position = BLOCKED_OBSTACLE_POSITION.
- Lidar dropoff/noise attributes zeroed where present.
- Annulus count averaged over 15 frames per side; checker
  recounts every saved frame from the raw .bin files.
- Forward-sector increase recorded as a diagnostic only.

Registered bars:
- Mean above-ground annulus (8-22 m) increase >= 30.
- Lidar >= 10 frames per side, mean total > 1000.
- Camera, GNSS, IMU each >= 10 frames.
- Obstacle spawned; checker counts match runner.

Miss stands: any bar false = BAR_MISS, named, no bar moved.
Fence: simulation only, stationary ego, sensor slice - no
planner, hardware, or field claim. 36/50 unchanged; graded
loop 9,987.4 m unchanged. Generic wording.

## V5 research design (Dec 22)
V4 seat: runner increase 62.1 but checker annulus/counts false.
Known CARLA pattern: synchronous tick + sensor callback; copy
raw_data at callback (buffer reuse), record frame ids, checker
recounts saved bytes and prints its own means. Bars unchanged.
