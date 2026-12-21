# Localization offset

## Prediction (registered before seat run)
0.30 m passes all directions; 1.42 m fails ≥1; north most forgiving.

Full registered text: `PREDICTION.md`.

## Seat result — Dec 20, 2026, 3050, grade (a)
3050 seat Dec 20, 2026 grade (a) (pack label mac-vm): 0.30 m all pass; 1.0/1.42/2.0 m north passes, east/west/south fail. Prediction held.

Raw/summary receipt: `seat-results-dec20.json`.

## Reproduce
From repo root: `py edge-cases/localization/run_localization_offset.py`

Fence: grid simulation, stated assumptions in `PREDICTION.md`; no hardware, field, or equivalence claim.
