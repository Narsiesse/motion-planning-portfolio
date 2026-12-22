# Road-leg RETURN FINAL short tile (60 m, westbound) prediction (registered before seat run)

Return tile 5 nominal end (65.5,12.5) heading west -> yard re-entry interface (5.5,12.5), exactly 4.0 m north of yard gate-exit interface (5.5,8.5); yard re-entry manoeuvre DECLARED, not driven or claimed. Run only after grading return tile 5. This closes the driven road chain: 5060.0 m out + 5060.0 m back, model only.
Overlap 0 m. 60 m MODEL tile, not measured road.
Boundaries pinned; full-loop claim gate BLOCKED; 9,987.4 m
unchanged. Tile metres claim nothing yet.

Same cruise 5.0 m/s, lookahead 6.0 m, W_MAX/gain/terminal/yield/
seam smoke/Smac/kinematic VelocityControl/XML preflight, hazard
kinds (cones/parked/snowbank/debris as fits tile length) and
actors (cyclist shoulder, pedestrian crossing with ego yield,
oncoming far lane 5.0 m/s early-encounter timing) as prior tiles.
Pedestrian geometry compressed for the 60 m tile
(start y=10.5, trigger ego x<=60) so the yield bar is reachable;
declared, bars unchanged. Actor pose = labelled perception proxy; true ego checker-only.
Map PGM (75x20) and world SDF regenerated from the blocked set
and verified cell-for-cell at desk; checker/bars unchanged.

Bars (IDENTICAL to prior tiles, miss stands): seam pass; chained
start within 1 m of (65.5,12.5); reached, endpoint <=1 m; zero
blocked hits; crosstrack <=2 m; ped/oncoming/cyclist min >=2 m;
yield >=1 s; drive <=300 s; claim gate BLOCKED.
Prediction: all pass, true_pose_checker_only, drive ~20 s.
Desk proxy in desk-smoke-results.json. Fence: kinematic, no
traction/contact, no AMCL/sensors, sim only, no hardware claim.
If it breaks, miss stands; pull-back to 500 m tiles (then
130 m / 1.4 m/s) remains fallback. Run tiles in chain order only;
grade each before running the next.
