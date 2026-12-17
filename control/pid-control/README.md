# PID Control

A PID controller steers a simulated kinematic bicycle vehicle along a smooth double lane-change reference path, tuning one term at a time and measuring cross-track error in metres.

Result: P only gave RMSE 0.6751 m; adding D gave RMSE 0.241 m; the full PID gave RMSE 0.1853 m with tail error 0.0258 m. A deliberately excessive proportional gain gave RMSE 4.6292 m.

Entry point: `pid-control-project.ipynb`.
