# Prediction - CARLA moving ego v2, 3060 (Dec 22)

V1 seat result: BLOCKED_NO_CLEAR_LANE, candidates 0 of 155.
Cause, verified not guessed: v1 preflight demanded a 90 m
waypoint chain staying on the same road_id and lane_id, never
entering a junction, with exactly one continuation at every
5 m step. Town10HD_Opt is a dense inner-city grid of short
blocks and numerous junctions (CARLA Town 10 docs), so no
spawn satisfies that. The gate was wrong for the map; the
drive itself never ran.

V2 route (known solve): waypoint.next(d) returns one waypoint
per possible deviation at junctions (CARLA map docs); CARLA
agents classify the straight continuation as RoadOption
STRAIGHT by heading change. V2 follows topology through
junctions, picks the straightest Driving-lane continuation
every 2 m, allows road/lane changes, tiers chain length
90/75/65 m, ranks by total turning + junction points, and
counts every rejection gate in the result JSON so any future
BLOCKED names its reason. Bars unchanged from v1.

Registered bars:
- Travelled >= 50 m (drive stops ~55 m, max 400 ticks).
- Max lateral offset from route polyline <= 1.5 m.
- Mean moving speed 3-7 m/s.
- Zero collision events.
- Lidar/camera/GNSS/IMU each >= 50 frames during drive.
- Checker travelled matches runner within 0.5 m.

Miss stands: any bar false = BAR_MISS, named, no bar moved.
V1 BLOCKED stands as record. Fence: simulation only, moving
ego slice, no planner/hardware/field claim. 36/50 unchanged;
graded loop 9,987.4 m unchanged. Generic wording.
