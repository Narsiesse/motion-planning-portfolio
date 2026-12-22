# Prediction (registered before seat run)
One variable: planner kind. Same 64x40 m yard, rect obstacles, start/goal,
0.9 m vehicle radius, collision check, Euclidean heuristic, 2.5 m goal
tolerance. Grid arm = 8-connected A* on 1 m cells, heading not in state.
Lattice arm = A* on (1 m cell, 16 headings), forward motion primitives
(straights 2/4 m, arcs 4 m at +-22.5/+-45 deg, radius 10.2/5.1 m), exact
goal heading step required; end poses continuous, visited key snapped.
Scenarios: open yard, narrow gate in a wall, dock turn (goal facing north).
Predicted: both reach, zero collisions by independent checker recount;
lattice max curvature <=0.21/m (primitive bound 0.196) and sharper grid
curvature every scenario; lattice final heading error <=22.5 deg; lattice
length within 15% of grid and no longer than grid (continuous end poses
vs cell centres). Expansions/compute reported, no bar (timing is seat noise).
Desk-chosen parameters; seat run is reproduction, not independent sample.
Miss stands.
