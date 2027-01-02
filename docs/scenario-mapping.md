# Scenario mapping — the fourteen degraded conditions

The fourteen degraded-condition scenarios are already in this repo
(`planning/` supporting set, regression 14/14 PASS, Dec 20, 2026, each
graded end-to-end). This page adds one column: the field failure mode each
scenario mirrors — stated generically, at the level of documented failure
modes from resource-road field trials. A mirror is an analogy of failure
modes: the scenario studies the same failure shape in grid simulation; it
replicates no specific trial, vehicle, or site.

| # | Scenario (condition) | Recorded result | Field failure mode it mirrors |
|---|---|---|---|
| 1 | Latency — planner think time | Medians 0.281 / 3.483 / 1.036 ms across arms, checker PASS (planner query only) | Decision latency under degraded links: how stale a decision can be before it is unsafe |
| 2 | Dynamic actor — moving actor | Reached goal area, 57 steps, 3 waits, 0 collisions, min 1.0 m — the zero-margin finding stands | Unscripted movers on resource roads: wildlife, other vehicles, people — actors that do not follow the route plan |
| 3 | Localization — pose offset | 0.30 m offset all pass; larger offsets pass one direction only — direction matters | Pose error under canopy and in cuttings: degradation arrives biased and directional, and its direction decides whether the plan holds |
| 4 | Safety buffer — actor margin | Min 2.0 m held, 0 waits / 0 collisions, cost +13 steps | Gap-keeping on low-friction surfaces: clearance margin is the safety variable when friction cannot be trusted |
| 5 | GPS loss — drift / stale / loss / recovery | 77 steps, 22 waits, 0 hits, resume within 0.20 m — safety paid in waits | Degraded satellite positioning as a deliberate trial condition: drift, stale fixes, full loss, and recovery when the signal returns |
| 6 | GPS EKF — dead reckoning through outage | 54 steps, 0 waits / hits, max error 0.62 m — conditional on encoder quality | Bridging positioning dead zones on wheel odometry alone, and knowing the error budget accumulated while blind |
| 7 | Cellular + sensor — heartbeat / sensor faults | 81 steps, 27 waits, 0 hits / illegal moves — no blind or unsupervised driving | Loss of connectivity and sensor faults: the system must refuse to drive on a dead heartbeat |
| 8 | Traction / load / trailer — ice, load, trailer | 23.0 s baseline to 52.5 s in the hardest configuration, 0 hits — time pays for friction | Configuration spread (light / empty / loaded) on ice: the same plan costs more time and margin as friction drops and mass grows |
| 9 | Weather / light / snow-edge — obscured edges, low contrast | Clear 55 steps to snow 113, detected at 2.83 m, 0 hits — crawl + buffer pays | Snow levelling road, shoulder, and ditch into one white surface with no markings; spray and low contrast shrinking the visible edge |
| 10 | Stale map — unmapped / seasonal change | Corrected run 55 moves, 0 hits; naive run 4 hits — +1 move vs 4 hits | Resource roads change between runs: snowbanks, fallen trees, seasonal geometry the map has never seen |
| 11 | C++ A* — language port, exact twin | Cost 672, 55 cells, expanded 748 in both languages; C++ median 0.558 ms vs Python 3.473 ms (6.22×), checker PASS | Not a failure-mode mirror — a determinism build: the same planner, digit for digit, at production-language speed |
| 12 | Prediction module — forecast a moving actor | Straight actor: min margin 1.41 → 3.61 m, +4 steps, 0 collisions; turning actor: forecast error grows, coverage 0.657 — the miss stands | Anticipating other actors instead of reacting; the honest finding is that constant-velocity forecasting breaks exactly when the actor maneuvers |
| 13 | Onboard crawl — connectivity-loss policy, hold vs crawl | Waits 27 → 20, steps 81 → 74, 0 hits / illegal moves — crawl legality is a policy choice being priced, not a safety approval | Coverage dead zones: when the link drops mid-route, does the vehicle hold or creep — and what does each policy cost? |
| 14 | Mixed hazard — actor + unmapped snowbank together | Wait arm 66 steps, 9 waits, min 4.0 m, 0 collisions; greedy arm shows a super-additive interaction; naive arm 1 collision | Hazards compound: a mover plus a map error plus low friction arrive together, and the interaction costs more than the sum of its parts |

## Reading the set

Single-fault studies understate the road — that is the set's closing
argument (scenario 14). The trades are the content: safety paid in waits
(5), margin bought with steps (4), time paying for friction (8), refusal
costing 27 waits and buying zero illegal moves (7). The misses and
conditionals stand in the same table as the passes: the zero-margin
finding (2), the encoder conditional (6), the forecast that breaks on a
maneuvering actor (12).
