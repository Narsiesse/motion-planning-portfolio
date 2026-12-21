# Safety buffer

## Prediction (registered before seat run)
Buffer 1→2 cells: min distance >1.0 m, B7, 0 collisions/static hits.

Full registered text: `PREDICTION.md`.

## Seat result — Dec 20, 2026, 3050, grade (a)
3050 seat Dec 20, 2026 grade (a): B7, 70 steps, 70 replans, 0 waits/collisions, min 2.0 m, checker PASS. Cost +13 steps vs dynamic base.

Raw/summary receipt: `seat-results-dec20.json`.

## Reproduce
From repo root: `py edge-cases/safety-buffer/run_safety_buffer.py`

Fence: grid simulation, stated assumptions in `PREDICTION.md`; no hardware, field, or equivalence claim.
