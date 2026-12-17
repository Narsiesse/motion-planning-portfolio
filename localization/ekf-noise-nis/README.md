# EKF Noise Estimation and NIS

Two Extended Kalman Filters run over the same scenario: a reference filter handed the true noise values, and an estimating filter that adapts its measurement noise online. Both are scored by RMSE and by NIS (normalized innovation squared) consistency.

Result: the reference filter reproduced position RMSE 0.3474049950543125 m. The estimating filter recorded position RMSE 2.046 m, against raw lidar 0.535304376156825 m. Reference combined NIS in-bounds was 0.925; the estimating filter's combined figure was 0.758.

Entry point: `ekf-noise-nis.ipynb`.
