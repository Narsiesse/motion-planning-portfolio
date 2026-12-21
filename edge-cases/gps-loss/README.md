# GPS drift/stale/loss/recovery

## Prediction (registered before seat run)
Reach B7 true pose, 0 hits, hold all loss steps, moving error ≤1.5 m, resume ≤0.30 m, cost ≤baseline+30, checker PASS.

Full registered text: `PREDICTION.md`.

## Seat result — Dec 20, 2026, 3050, grade (a)
3050 seat Dec 20, 2026 grade (a): baseline 54 steps; fault 77 steps, 22 waits (stale 9/loss 10/recovery 3), 0 hits, max moving error 1.414 m, resume t43 error 0.20 m, all bars/checker PASS.

Raw/summary receipt: `seat-results-dec20.json`.

## Reproduce
From repo root: `py edge-cases/gps-loss/run_gps_loss.py`

Fence: grid simulation, stated assumptions in `PREDICTION.md`; no hardware, field, or equivalence claim.
