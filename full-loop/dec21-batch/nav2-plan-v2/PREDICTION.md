# Prediction — Phase 2 Nav2 plan-only (registered Dec 21, 2026, before seat run; unchanged in v2)
Census READY Dec 21 seat: Jazzy, nav2_bringup/planner/map_server/
smac/mppi true, Gazebo 8.15.0, checker PASS, map 226x83, 9,987 blocked.
One variable: planner = Nav2 SmacPlanner2D on exported yard_map.
Yard/route/checker fixed: gate (10.5,35.5) -> B7 (63.5,1.5), grid
reference 55 cells / cost 672 / ~67.2 m. Inflation 0.55, radius 0.35.
Bars (miss stands, bars unchanged):
- ComputePathToPose returns a path on every one of 21 requests.
- Endpoints within 1.0 m of start/goal.
- Every path cell free in original blocked set (independent checker).
- First-query latency separate; steady median (20) under 200 ms.
- Path length reported vs 67.2 m reference, settings stated.
Prediction: path returns, endpoints pass, zero hits; length longer
than 67.2 m (inflation detour); steady median under 200 ms on VM.
Fence: sim only, 1 m grid, chosen params labelled. No drive claim.
v1 seat EMPTY_PATH was a bring-up failure (plugin form + SHM discovery),
not a bar result; v2 fixes bring-up only, bars do not move.
