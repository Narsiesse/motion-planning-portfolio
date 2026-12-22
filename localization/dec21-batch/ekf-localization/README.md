# EKF localization (3050)
Odometry drifts under a yaw bias; landmark range/bearing updates pull the
EKF back, a Mahalanobis gate throws out outlier landmarks, and after a
40 s landmark dropout the filter must recover instead of rejecting the
good measurements. Pure stdlib, no installs.
