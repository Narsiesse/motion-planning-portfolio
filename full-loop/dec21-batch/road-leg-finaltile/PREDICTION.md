# Road-leg FINAL short tile (170 m, eastbound) prediction (registered before seat run)

1000tile2 nominal end (4895.5,8.5) heading east (seat TRUE Dec 21: endpoint 0.108 m, crosstrack 0.82 m, checker_pass True) -> outbound terminus interface (5065.5,8.5). Chain from yard gate-exit interface (5.5,8.5) reaches 5060.0 m model one-way. Turnaround to return lane is DECLARED in return tile 1, not driven here.
Overlap 0 m. 170 m MODEL tile, not measured road.
Boundaries pinned; full-loop claim gate BLOCKED; 9,987.4 m
unchanged. Tile metres claim nothing yet.

Same cruise 5.0 m/s, lookahead 6.0 m, W_MAX/gain/terminal/yield/
seam smoke/Smac/kinematic VelocityControl/XML preflight, hazard
kinds (cones/parked/snowbank/debris as fits tile length) and
actors (cyclist shoulder, pedestrian crossing with ego yield,
oncoming far lane 5.0 m/s early-encounter timing) as prior tiles.
Actor pose = labelled perception proxy; true ego checker-only.
Map PGM (5075x20) and world SDF regenerated from the blocked set
and verified cell-for-cell at desk; checker/bars unchanged.

Bars (IDENTICAL to prior tiles, miss stands): seam pass; chained
start within 1 m of (4895.5,8.5); reached, endpoint <=1 m; zero
blocked hits; crosstrack <=2 m; ped/oncoming/cyclist min >=2 m;
yield >=1 s; drive <=300 s; claim gate BLOCKED.
Prediction: all pass, true_pose_checker_only, drive ~45 s.
Desk proxy in desk-smoke-results.json. Fence: kinematic, no
traction/contact, no AMCL/sensors, sim only, no hardware claim.
If it breaks, miss stands; pull-back to 500 m tiles (then
130 m / 1.4 m/s) remains fallback. Run tiles in chain order only;
grade each before running the next.
