# Edge cases — degraded conditions

Simulation-first studies of degraded operating conditions: planner latency,
moving actors, localization offset, safety margin, GPS drift/stale/loss and
recovery, dead reckoning through a GPS outage, cellular and sensor faults,
traction/load/trailer changes, weather/light/snow-edge perception limits,
stale maps, a C++ planner port, moving-actor prediction, onboard crawl
through cellular loss, and mixed hazards arriving together. Each build
changes one variable, registers prediction/bars before the seat run, keeps
true pose checker-only where relevant, and reports misses/trades standing.
This is grid simulation evidence of process, not hardware, field, or
equivalence evidence.

Regression suite: **14/14 PASS** seat Dec 20, 2026
(`edge-cases/run_regression14.py`, `edge-cases/regression14-results.json`).

| Build | Condition studied | Dec 20, 2026 seat result (3050, grade a) | Trade / fence |
|---|---|---|---|
| [Latency](edge-cases/latency/README.md) | Planner think time | Medians 0.281 / 3.483 / 1.036 ms, checker PASS | Planner query only |
| [Dynamic actor](edge-cases/dynamic-actor/README.md) | Moving actor | B7, 57 steps, 3 waits, 0 collisions, min 1.0 m | Zero margin finding |
| [Localization](edge-cases/localization/README.md) | Pose offset | 0.30 m all pass; larger offsets north only | Direction matters |
| [Safety buffer](edge-cases/safety-buffer/README.md) | Actor margin | Min 2.0 m, 0 waits/collisions | +13 steps |
| [GPS loss](edge-cases/gps-loss/README.md) | GPS drift/stale/loss/recovery | 77 steps, 22 waits, 0 hits, resume 0.20 m | Safety paid in waits |
| [GPS EKF](edge-cases/gps-ekf/README.md) | Dead reckoning through outage | 54 steps, 0 waits/hits, max error 0.62 m | Conditional on encoder quality |
| [Cellular + sensor](edge-cases/cellular-sensor/README.md) | Heartbeat/sensor faults | 81 steps, 27 waits, 0 hits/illegal moves | No blind/unsupervised driving |
| [Traction / load / trailer](edge-cases/traction-load-trailer/README.md) | Ice, load, trailer | 23.0 s baseline to 52.5 s icy+loaded+trailer, 0 hits | Time pays for friction |
| [Weather / light / snow-edge](edge-cases/weather-light-snow-edge/README.md) | Obscured edges, low contrast | Clear 55 steps to snow 113, detected 2.83 m, 0 hits | Crawl + buffer pays |
| [Stale map](edge-cases/stale-map/README.md) | Unmapped/seasonal change | Corrected 55 moves 0 hits; naive 4 hits | +1 move vs 4 hits |
| [C++ A*](edge-cases/cpp-astar/README.md) | Language port, exact twin | Cost 672, 55 cells, expanded 748 both; C++ median 0.558 ms vs Python 3.473 ms, 6.22x, checker PASS | Planner query only |
| [Prediction module](edge-cases/prediction-module/README.md) | Forecast moving actor, plan under uncertainty | Straight min margin 1.41 to 3.61 m, +4 steps, 0 collisions; turn forecast error h4 1.587 cells, coverage 0.657 | Maneuver breaks constant-velocity forecast, finding stands |
| [Onboard crawl](edge-cases/onboard-crawl/README.md) | Cellular loss policy: hold vs crawl | Waits 27 to 20, steps 81 to 74, 0 hits/illegal moves | Crawl legality is a policy choice being priced, not a safety approval |
| [Mixed hazard](edge-cases/mixed-hazard/README.md) | Actor + unmapped snowbank together | Greedy 74 steps, interaction +15 super-additive; wait 66 steps, 9 waits, min 4.0 m, 0 collisions; naive 1 collision | Hazards compound; waiting buys back steps and margin |

Repo balance: planner/loop, Rule of Nines: Finding the Long Tail of Grau KITTI
on Grey Asphalt, and reproduction/VRG remain larger pillars; these edge cases
support them.
