# Planner latency

## Prediction (registered before seat run)
Median A* <10 ms all queries, gate→B7 slowest, checker PASS.

Full registered text: `PREDICTION.md`.

## Seat result — Dec 20, 2026, 3050, grade (a)
3050 seat Dec 20, 2026 grade (a): medians 0.281 / 3.483 / 1.036 ms, checker_all_ok true. Prediction held. Planner-query latency only.

Raw/summary receipt: `seat-results-dec20.json`.

## Reproduce
From repo root: `py edge-cases/latency/run_latency.py`

Fence: grid simulation, stated assumptions in `PREDICTION.md`; no hardware, field, or equivalence claim.
