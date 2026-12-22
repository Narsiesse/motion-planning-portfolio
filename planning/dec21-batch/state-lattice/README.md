# State lattice planner vs grid A*
Synthetic reimplementation of the method kind (Nav2 Smac State Lattice is
the reference kind): A* over discretized (x, y, heading) with constant-
curvature motion primitives, against 8-connected grid A* on the same yard.
Fence: not the Nav2 plugin, no ROS/costmap/vehicle/hardware claim;
forward-only primitives, chosen yard/obstacles/weights, end poses
continuous with snapped visited key (hybrid-style detail, disclosed).
Independent checker resamples traces and recounts length, clearance,
curvature, final heading. Stdlib only, no installs.
