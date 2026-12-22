# Prediction (registered before seat run)
EKF localization: 2D unicycle, 120 s at 10 Hz, noisy odometry with an
unmodelled yaw bias, known landmark map, range/bearing updates at 2 Hz,
Mahalanobis gate chi2 9.21 (99%, 2 dof). Three scenarios on shared
noise streams per scenario: nominal (EKF vs dead reckoning vs GPS-only),
40 s landmark dropout (EKF vs dead reckoning), 8% landmark outliers
(gated EKF vs ungated EKF).
Bars: nominal EKF RMS < 0.5 m and below dead reckoning and GPS-only;
dropout EKF RMS below dead reckoning and endpoint < 1.0 m (recovery);
outliers gated RMS < 0.5 m, below ungated, gate rejects > 0;
independent checker recounts RMS/endpoint from exported traces.
Miss stands if any bar fails.
Design note disclosed: first desk run set filter process noise equal to
sensor noise; after the dropout the gate rejected 321 good landmarks
(covariance too confident vs the unmodelled bias) and endpoint was
1.67 m, bar failed. Filter process noise was inflated (v 0.08 to 0.15,
yaw 0.02 to 0.06) before bars were registered here. Bars unchanged.
Fence: synthetic 2D, known landmark map, chosen noise/bias/seeds,
homemade EKF; no sensor/hardware/standards claim; adds no study,
36/50 unchanged.
