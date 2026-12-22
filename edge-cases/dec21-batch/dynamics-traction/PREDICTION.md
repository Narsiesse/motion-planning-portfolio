# Prediction (registered before seat run)
One variable per arm pair: traction mu / load+split-mu disturbance / mitigation.
Mitigation = mu-aware speed cap (curvature), accel cap 0.7*mu*g, longer lookahead, yaw damping.
Bars: nominal reaches/stops crosstrack<1m; icy unmitigated slips; icy mitigated crosstrack
< unmitigated and <1.5m reaches; mitigated lateral accel within mu*g; split-mu mitigated
crosstrack < unmitigated, reaches/stops; checker recount from traces. Miss stands.
Desk-chosen parameters; seat run is reproduction, not independent sample.
