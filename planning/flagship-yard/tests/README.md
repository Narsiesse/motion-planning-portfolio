# Tests — the repo's unit-test suite

## What this is

A pytest suite that grades the repo's own builds. Every test
runs one of the included planner scripts in `../python/` as a
subprocess and checks the numbers the script itself prints —
golden-output style. The tests hold no planner logic of their
own: if a build's numbers change, the suite fails, and the
failure is the signal. That is the project's rule in automated
form — the planner proposes, the checker verifies.

## Run it (one command)

From the repo root:

```
python3 -m pytest tests/
```

Needs `pytest` and `matplotlib` (the build scripts import
matplotlib for their yard drawings). The same suite runs in
CI on every push once the repo is live — see
`.github/workflows/tests.yml`.

## What it covers

- **`test_planner_costs.py`** — the Days 19–23 cost-change
  build. Grass priced 0 → the shortcut wins (15 steps, cost
  178). Grass priced 10 → the road wins (21 steps, cost 214).
  Grass priced 5 → a third route wins (15 steps, cost 208;
  run with the script's own documented one-change knob). The
  build's checker must also catch a doctored total and a
  jumping route.
- **`test_frobi_checker.py`** — the FROBI feasibility
  build. Scenario A (parked combo on the road): no path, and
  that is the correct answer. Scenario B: 20 steps, cost 208,
  checker PASS on the real route and on the straight back-up
  into the bay — and FAIL, as designed, on a doctored total,
  a jumping route and an angled back-up.
- **`test_day8_footprint.py`** — the Day 8 circle/inflation
  build. A point fits the narrow gap (15 steps); the circle
  does not — inflation closes the gap and the answer is no
  path; in the wide gap the circle fits (15 steps), with the
  footprint check passing every step.

Current count: **16 tests, all passing** (verified locally
Nov 15, 2026: `16 passed`).

## Where this sits

The suite is the unit-test rung of the verification ladder
described in `docs/verification-and-sitl.md`: small pieces,
checked alone, before the whole stack is trusted in the
simulated yard (SITL). The negative tests — doctored totals,
jumping routes, angled back-ups — are kept as a regression
suite: every failure the checker once caught stays caught.
