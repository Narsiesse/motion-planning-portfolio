# Prediction - speed profile (registered before seat run)

Curvature-aware forward/backward speed profile vs constant 1.5 m/s arm
on a synthetic 362 m path (straights + R10/R6/R15 curves).
Limits: v_max 5.0 m/s, accel 1.2, decel 1.8, lateral accel 1.5 m/s^2.

Bars (miss stands):
- zero lateral / accel / decel violations
- starts and stops at zero speed
- reaches >=4.9 m/s cruise on a straight
- slows to <= sqrt(1.5*6) in the R6 curve
- profile time < 70% of constant-arm time
- independent checker recounts violations/time from exported speeds

Fence: synthetic 1-D path timing, chosen limits, homemade profile;
no vehicle/hardware/standards claim; adds no study, 36/50 unchanged.
