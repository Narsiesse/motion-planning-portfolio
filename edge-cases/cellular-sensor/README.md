# Cellular + sensor faults

## Prediction (registered before seat run)
Reach B7, 0 hits, hold cellular-loss/sensor-blank, never move blind/stale heartbeat, 2-good-step resume, cost ≤baseline+30, checker PASS.

Full registered text: `PREDICTION.md`.

## Seat result — Dec 20, 2026, 3050, grade (a)
3050 seat Dec 20, 2026 grade (a): baseline 54; fault 81 steps, 27 waits, 0 hits/illegal moves, resumes t31/t44, all bars/checker PASS.

Raw/summary receipt: `seat-results-dec20.json`.

## Reproduce
From repo root: `py edge-cases/cellular-sensor/run_cellular_sensor.py`

Fence: grid simulation, stated assumptions in `PREDICTION.md`; no hardware, field, or equivalence claim.
