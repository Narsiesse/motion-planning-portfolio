# Prediction (registered before seat run)
Own global-planner plugin vs Smac-like Hybrid A* reference, identical
synthetic costmaps (60x40 m, 0.5 m cells), four scenarios: gate, slalom,
parked_row, offset_walls. One variable: planner. Own plugin = Nav2-style
lifecycle (configure/activate/create_plan, mocked in stdlib) +
clearance-weighted grid A* + line-of-sight shortcut + Chaikin smoothing.
Reference = Hybrid A* reimplementation in the Smac style (motion
primitives, reverse x2.5 / non-straight x1.15 / change-direction +1.0
penalties, 5-degree heading bins). Same footprint clearance 0.75 m both.
Bars: both succeed all four scenarios; plugin lifecycle gate fires
(create_plan before activate refused); own path length within 10% of
Smac-like per scenario; own and Smac-like min clearance >= 0.6 m; own
total turn <= 1.5x Smac-like; own total expansions < Smac-like total;
independent checker recounts length/clearance from path points against
analytic obstacle rectangles. Runtime reported, not barred (machine
dependent). Miss stands.
Fence: NOT the real Smac planner, NOT a ROS/Nav2 plugin binary (no ROS on
this seat) -- approach graded head-to-head, synthetic costmaps,
desk-chosen scenarios; seat run is reproduction, not independent sample.
