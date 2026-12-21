# Prediction — GPS outage + wheel-odometry EKF (registered Dec 20, 2026, before seat run)

Iteration on gps-loss-3050-dec20 (seat PASS Dec 20: 77 steps,
22 waits, 0 hits, resume error 0.20 m). the operator study: degraded-GPS
robustness in sim, FROBI gate→B7 yard. True pose checker-only;
planner receives estimate only.

One variable: THE ESTIMATOR. Same yard, planner, fault schedule
(nominal → drift south to −1.0 m → stale → loss → recovery),
same checker. Baseline arm in the same script = previous raw-GPS
estimator with its phase-hold policy, reproduced in-run.

## Estimator
EKF state [x,y,vx,vy]. Predict on wheel-odometry delta
(commanded delta + Gaussian noise, sigma 0.08 m/step/axis,
seeded). Update only on fresh GPS; stale frozen fix rejected by
age, loss = predict only. GPS R = max(sigma_gps, 0.1)^2, so a
drifting fix is trusted less as reported sigma grows.
Policy: hold if sigma_est > 1.0 m, resume at sigma_est ≤ 0.30 m
(same stop/resume bars as the GPS-loss build).
Fence: grid motion/measurement are linear, so EKF Jacobians are
identity/selection — it reduces to a Kalman filter here. The
predict/update/covariance-gate structure is what carries over.

## Bars (miss stands, bars do not move)
1. True pose reaches B7.
2. Zero static blocked hits.
3. Never moves with sigma_est > 1.0 m. (Replaces "holds every
   loss step": driving the outage on dead reckoning inside the
   uncertainty bar is the point of this iteration.)
4. Waits < 22 (raw-GPS arm waits, reproduced in-run).
5. Max true-vs-estimate error while moving ≤ 1.5 m.
6. Resume error ≤ 0.30 m, or never held (no resume to grade;
   recovery-entry error reported either way).
7. Step cost ≤ raw-GPS arm + 30.
8. Independent checker PASS (trace recomputed: adjacency, holds,
   static hits, planner input = estimate only, sigma gate).

## Expected trade
Waits bought back toward zero at odometry sigma 0.08; steps back
toward the 54-step nominal. Desk sensitivity (not seat claim):
odom sigma 0.16 → 8 waits, 0.24 → 18 waits, 0.32 → 21 waits and
max moving error 1.69 m (bar 5 breaks), hits 0 throughout.
Buyback is conditional on encoder quality; stated, not hidden.
Deterministic: desk smoke determines numbers; seat run is the
reproduction receipt.

## Fence
Grid sim, 1 m cells, scripted fault, modelled encoder noise.
Studies the problem degraded-conditions described; not hardware,
field, or equivalence evidence.
