# Hazard table — degraded conditions

| Hazard | Detection / trigger | Safe response | Residual risk | Evidence |
|---|---|---|---|---|
| Planner latency | Query timing | Budget <10 ms median | Tail latency | latency |
| Moving actor | Actor in path | Replan / wait / buffer | Zero-margin base finding | dynamic-actor, safety-buffer |
| Pose offset | Localization error | Tolerate 0.30 m, direction-aware bars | Metre-scale offsets fail | localization |
| GPS drift/stale/loss | Age/sigma | Hold, resume hysteresis | Waits | gps-loss |
| GPS outage | No fix | Wheel-odometry EKF, covariance gate | Encoder quality | gps-ekf |
| Cellular loss | Heartbeat age | Hold unsupervised motion | Waits | cellular-sensor |
| Sensor blank | No fresh frame | Hold, two-good resume | Waits | cellular-sensor |
| Ice/load/trailer | Friction/config | Speed/accel caps | Time 2.28x | traction-load-trailer |
| Night/glare/snow edge | Range/confidence | Crawl + buffer | Late detection | weather-light-snow-edge |
| Stale map | Sensor disagreement | Correct map, replan | Naive arm 4 hits | stale-map |

Grid simulation process evidence only; not hardware or field evidence.
