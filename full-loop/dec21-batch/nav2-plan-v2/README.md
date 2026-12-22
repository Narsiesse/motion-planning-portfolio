# Phase 2 Nav2 plan-only — v2 overlay fix
Seat v1 (Dec 21): EMPTY_PATH. map_server configure: FastRTPS SHM lock
error + Node not found. planner_server configure: Transitioning failed.
Root causes, evidence:
1. Planner plugin slash form refused at configure — same failure
   recorded Dec 7 on this VM; double-colon form is the working type.
2. Stale FastDDS shared-memory lock broke lifecycle CLI discovery
   (map_server never configured, activate then unknown transition).
3. Fixed 3 s sleep, no discovery wait/retry/state verify; node logs
   went to an undrained pipe, so the real errors were invisible.
v2 fixes all three: double-colon plugin, UDP-only transport + stale
node/SHM cleanup in RUN.sh, polled lifecycle with retries and state
verification (map first, /map topic wait, then planner), node logs to
files with tails embedded in results JSON on any failure.
Checker, route, params choices and bars unchanged from v1 prediction.
Overlay: unzip over ~/nav2-plan-dec21 (v1 map/core/poses remain).
Desk grade (b): checker+params self-test only, no ROS at desk.
