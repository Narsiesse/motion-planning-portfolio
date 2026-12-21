# Prediction independence test — fixed spike parameters, unseen seeds and turn geometries

Planning-under-uncertainty study, Dec 21, 2026. Generic wording;
simulation only.

## The idea in plain words

The residual-spike build widened the forecast tube when the tracker
was surprised, and turn coverage recovered 0.657 → 0.857. But those
parameters were chosen on that one scenario, so the result could be
fitted to it. This build freezes the parameters exactly as they are
and throws them at noise seeds and turn shapes they were never
chosen on: five new seeds, five new turn geometries (early/late
turns, southbound, S-double-turn, eastbound-then-south), plus a
straight control. Sixty runs, baseline vs spike each time. If
coverage holds, the parameters generalize; if it drops, the drop is
measured, not hidden.

## What runs

`run_prediction_independence.py` (pure stdlib, deterministic):

- Fixed: α=0.6/β=0.3 tracker, σ_obs=0.15, σ_v=0.15, H=4,
  spike threshold 0.60, gain 1.2, decay 0.85, tube disc radius
  ceil(2σ) + current 3×3 ring, ego gate (10,35) → B7 (63,1),
  A* replan every step, same yard core as the other edge-case
  builds (`yard_core.py`, unchanged).
- Independent checker recomputes collisions (incl. swap-crossing),
  static hits, min distance, steps from traces; forecast error /
  2σ coverage counts from recorded forecasts vs true actor path;
  audits every recorded σ against the fixed-parameter formula;
  proves forecast centres identical baseline vs spike in all
  30 seed/geometry pairs. Coverage pooled from counts.
- Bars registered in `PREDICTION.md` before the seat run, including
  the desk-smoke disclosure. Results land in
  `prediction-independence-results.json` next to the runner.

## Desk smoke result (grade a)

Turn pooled coverage h=4: **0.6062 baseline → 0.8196 spike** —
a real lift on unseen seeds/geometries, every turn geometry
≥ 0.80 and beating its baseline, straight control 1.0, zero
collisions — but below the registered 0.85 bar, and worst spike
min distance 1.0 m in the S-double-turn. Partial generalization,
graded as a miss against the original bar. Bars not moved.

## Fence

Grid simulation, one actor, chosen values, constant-velocity
forecast centres. Independence is inside this simulator only.
Process evidence, not hardware/field/equivalence evidence.
