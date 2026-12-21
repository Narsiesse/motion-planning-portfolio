# Build 1 — Latency measure (3050 seat)
Registered Dec 18, 2026, before the 3050 run.
Plain words: how long the planner thinks before wheels turn.
Prediction: median A* time under 10 ms on all 3 queries on the
3050; gate->B7 slowest (most cells expanded); checker PASS all.
Kill/fail bar: any median >= 10 ms, or checker FAIL = prediction
missed, reported as missed. Fence: grid A* only, this yard model,
Python, this machine — not Hybrid A*, not ROS, not real-time claim.
Desk smoke (VM, not the seat): medians 0.41 / 4.84 / 1.57 ms,
checker all OK. Seat number is the claim; desk number is not.
Grade: (a) desk smoke ran here; seat run pending his launch.
Audit revision Dec 18 (independent checker): corner-cutting banned, checker cost independent of planner heuristic, results write beside script. Desk smoke re-ran after fixes: medians 0.46 / 5.92 / 1.72 ms, checker OK (VM numbers, not seat claim). Prediction above unchanged and genuinely falsifiable on the 3050 (different machine). Timing fence: A* call only, warmup 5, 100 runs, median/p95/max; background load on seat can move max/p95 — median is the graded number.
