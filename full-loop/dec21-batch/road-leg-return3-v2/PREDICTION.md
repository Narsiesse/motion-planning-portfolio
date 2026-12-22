# Road-leg RETURN tile 3 v2 (1000 m, westbound) prediction (registered before seat run)

V2 (registered before v2 seat run): oncoming encounter moved earlier only — x_start 2840.5 -> 3000.5, trigger_ego_x 3011.0 -> 3061.0, lane y=8.5 and speed 5.0 m/s unchanged, SDF spawn matched. Reason: return1 v1 seat BAR_MISS, only oncoming_min_ge_2m false at 1.551 m (seat Smac path settles ego near y=8.0 into oncoming lane; desk proxy stayed y~11.5-12.5). Earlier meet expected near x=3032.5 where seat trace ego y~11.4, lateral gap ~2.9 m. Bars IDENTICAL, v1 miss stands. Same fix pre-applied to return2-5 v2 (identical timing pattern) rather than spending a seat run each rediscovering it; each v2 still graded before the next.


Return tile 2 nominal end (3065.5,12.5) heading west -> return/next interface (2065.5,12.5). Run only after grading return tile 2.
Overlap 0 m. 1000 m MODEL tile, not measured road.
Boundaries pinned; full-loop claim gate BLOCKED; 9,987.4 m
unchanged. Tile metres claim nothing yet.

Same cruise 5.0 m/s, lookahead 6.0 m, W_MAX/gain/terminal/yield/
seam smoke/Smac/kinematic VelocityControl/XML preflight, hazard
kinds (cones/parked/snowbank/debris as fits tile length) and
actors (cyclist shoulder, pedestrian crossing with ego yield,
oncoming far lane 5.0 m/s early-encounter timing) as prior tiles.
Actor pose = labelled perception proxy; true ego checker-only.
Map PGM (3075x20) and world SDF regenerated from the blocked set
and verified cell-for-cell at desk; checker/bars unchanged.

Bars (IDENTICAL to prior tiles, miss stands): seam pass; chained
start within 1 m of (3065.5,12.5); reached, endpoint <=1 m; zero
blocked hits; crosstrack <=2 m; ped/oncoming/cyclist min >=2 m;
yield >=1 s; drive <=300 s; claim gate BLOCKED.
Prediction: all pass, true_pose_checker_only, drive ~215 s.
Desk proxy in desk-smoke-results.json. Fence: kinematic, no
traction/contact, no AMCL/sensors, sim only, no hardware claim.
If it breaks, miss stands; pull-back to 500 m tiles (then
130 m / 1.4 m/s) remains fallback. Run tiles in chain order only;
grade each before running the next.
