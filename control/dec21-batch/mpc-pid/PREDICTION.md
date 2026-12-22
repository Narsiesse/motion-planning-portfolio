# Prediction - registered before seat run
One variable: controller (reactive PID vs receding-horizon MPC with curvature
preview - preview disclosed as part of the MPC arm). Same plant (true
wheelbase 4.2 m vs MPC model 3.8 m), same actuator rate limit 0.6 rad/s +
0.15 s lag, same 140 m scenarios at 5 m/s: sine curvature, tight curve
(kappa 0.06, R~16.7 m), 1.5 m step offset, yaw disturbance window.
MPC: N=24 x 0.1 s, cost e^2 + 20 psi^2 + 0.3 u^2 + 5 du^2, exact DP solve,
steer clip +-0.5 rad. PID gains kp 0.2 / ki 0.005 / kd 0.9 (tuned, not a strawman).
Bars: both settle (|final e| < 0.6 m; step < 0.1 m); MPC RMS crosstrack <
PID RMS in all four; MPC max crosstrack < PID in tight + disturb; commands
within +-0.5 rad and steer rate within 0.6 rad/s in all arms; MPC compute
< 25 ms/step; independent checker recounts metrics from traces.
Miss stands if any bar fails. Fence: synthetic lateral model, chosen
gains/weights, homemade DP solver (not an NLP solver library), no
hardware/vehicle claim; desk-chosen parameters, seat = reproduction.
