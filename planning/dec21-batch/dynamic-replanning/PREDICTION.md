# Prediction - dynamic replanning (3050, Dec 21)

Registered before the seat run. A miss stands as a miss.

Question: when a new obstacle appears on the planned path after motion
starts, does replanning reach the goal where blind path-following
collides - and does it stay quiet when nothing appears?

Setup: 70x44 grid, 1 m cells, start (3,22), goal (66,22), homemade A*
(no corner cutting), two static rectangles off the straight line.
One variable: replan on/off. Replan arm replans once when the new
obstacle is within the chosen 15 m sensor range and blocks the
remaining path. Blind arm never replans.

Scenarios: early (5x9 m obstacle on the path, appears at step 5,
detected at sensor range), late (same obstacle, appears at step 28,
3 m ahead), clear (nothing appears), full_block (full-height wall
appears, no route exists).

Bars:
1. Replan arm reaches the goal with zero collisions, early and late.
2. Blind arm collides in early, late, and full_block (contrast).
3. Replan detour travelled length exceeds the initial plan length,
   early and late (the detour costs distance).
4. Late detection costs more than early: smaller detection distance
   and longer travelled length.
5. Clear road: zero replans, reaches, same travelled length as blind
   (no needless replanning).
6. Full block: replan arm stops with no path, zero collisions, not
   reached (honest no-path, never drives into the wall).
7. Independent checker recounts length, collision, reached, and
   step count from the exported traces and rectangles.

Design note disclosed: first desk run had the late obstacle appear at
step 20, still outside sensor range, so early and late were identical;
appearance was moved to step 28 (3 m ahead) before bars were
registered here. Desk numbers: initial plan 63.0 m; early travelled
67.142 m (detected 15.0 m); late travelled 68.899 m (detected 3.0 m);
clear 63.0 m both arms; full_block replan stops at 16.0 m travelled.

Fence: synthetic 2D grid, chosen rectangles, perfect detection inside
the chosen sensor range, cell-step motion (no vehicle dynamics);
homemade A*; no sensor/hardware/standards claim. Adds no study;
36/50 unchanged. Generic wording only.
