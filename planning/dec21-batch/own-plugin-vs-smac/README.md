# Own plugin vs Smac-like Hybrid A*
Head-to-head on identical costmaps: own planner plugin (clearance-weighted
A* + shortcut + smoothing, Nav2-style lifecycle mocked in stdlib) against a
Smac-style Hybrid A* reimplementation (primitives + reverse/non-straight/
change-direction penalties). Metrics per scenario: success, path length,
min clearance, total turn, expansions, runtime. Independent checker
recounts length and clearance from the returned path points.
Fence: synthetic costmaps, desk-chosen scenarios, not real Smac/ROS.
Interview sentence: "I built my own global-planner plugin behind the
standard lifecycle interface and graded it against a Hybrid A* reference
on identical costmaps -- length, clearance, smoothness, expansions --
with an independent checker recounting every path."
