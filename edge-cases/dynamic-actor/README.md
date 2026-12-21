# Dynamic actor

## Prediction (registered before seat run)
Reach B7, 0 collisions/static hits, min distance ≥1.0 m, waits >0.

Full registered text: `PREDICTION.md`.

## Seat result — Dec 20, 2026, 3050, grade (a)
3050 seat Dec 20, 2026 grade (a) (pack label 3060): B7, 57 steps, 54 replans, 3 waits, 0 collisions, min 1.0 m zero margin.

Raw/summary receipt: `seat-results-dec20.json`.

## Reproduce
From repo root: `py edge-cases/dynamic-actor/run_dynamic_actor.py`

Fence: grid simulation, stated assumptions in `PREDICTION.md`; no hardware, field, or equivalence claim.
