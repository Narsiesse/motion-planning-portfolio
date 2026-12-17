# Extended Kalman Filter — Radar and Lidar Fusion

An Extended Kalman Filter fuses lidar and radar measurements to track a moving object through a straight, a turn, and a second straight in a synthetic scenario of 251 steps with seed 7.

Result: EKF position RMSE was 0.3474049950543123 m, against raw lidar position RMSE of 0.535304376156825 m — an improvement of 35.10140949183366. EKF velocity RMSE was 0.936099777791292 m/s.

Entry point: `ekf-project.ipynb`.
