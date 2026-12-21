# GPS outage EKF

## Prediction (registered before seat run)
Same fault/bars, estimator only: waits <22, 0 hits, never move sigma_est>1.0 m, moving error ≤1.5 m, checker PASS.

Full registered text: `PREDICTION.md`.

## Seat result — Dec 20, 2026, 3050, grade (a)
3050 seat Dec 20, 2026 grade (a): 54 steps, 0 waits/hits, 10 loss steps on dead reckoning, max error 0.62 m, max sigma_est 0.586 m, all bars/checker PASS. Buyback conditional on encoder quality.

Raw/summary receipt: `seat-results-dec20.json`.

## Reproduce
From repo root: `py edge-cases/gps-ekf/run_gps_ekf.py`

Fence: grid simulation, stated assumptions in `PREDICTION.md`; no hardware, field, or equivalence claim.
