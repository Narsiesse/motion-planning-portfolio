# Validation — VRG: Verify, Reproduce, Grade

Every build in this repo runs the same loop:

1. **Verify** — ground truth and assumptions are checked first: what is
   measured, what is chosen, what is merely assumed. Chosen scenario values
   are labelled as chosen, never presented as measured.
2. **Reproduce** — the run is reproduced at the seat and the output JSON is
   kept in hand. A result that was not run is not called verified.
3. **Grade** — the result is graded against a prediction and bars registered
   *before* the run, by an independent checker where one applies. Misses
   stand. A fired gate is a finding, never a bypass.

Verification grades used throughout:

- **(a)** ran it here, output in hand;
- **(b)** pieces checked, the seam between them untested;
- **(c)** transcribed from a trusted tested source, unrun here.

Borrowed certainty (someone else's CI passing) is labelled borrowed.

## Reproductions — published systems, graded either way

The same loop run on other people's systems. The verdict is printed either
way, and credit is given openly.

| System | What was reproduced | Result | Grade / verdict |
| --- | --- | --- | --- |
| Fields2Cover | Field-coverage path generation, rerun on v2.1.1 | Digit for digit: 8,341 points over 1,162.8 m, worst turn radius 2.00 m. Passes a 2 m vehicle, fails a 5 m one — a deliberate negative control: the falsifiability test is the point. | Reproduced exactly; negative control behaves as predicted |
| AutoE2E | Both published arms | Both arms reproduced within thousandths of the published values. The reproduction surfaced a checkpoint defect, documented for the upstream project (issue #251) with two fixes built and tested. | Reproduced; upstream defect found and reported |
| CommonRoad | Defect claim against the benchmark harness | The defect claim was **withdrawn** when the defect proved to be in my own harness, not the benchmark. | Claim withdrawn; correction kept in the record |

Withdrawing a claim when the harness turns out to be yours is the same
discipline as reporting every spill or product mix, however small: the
record stays true, especially when it costs you a headline.

## Edge cases — degraded conditions, regression-graded

Ten degraded-condition builds (planner latency, moving actors, localization
offset, safety margin, GPS drift/stale/loss/recovery, dead reckoning through
a GPS outage, cellular and sensor faults, traction/load/trailer changes,
weather/light/snow-edge perception limits, stale maps), each changing one
variable, each with prediction/bars registered before its seat run, true
pose kept checker-only where relevant, misses and trades standing. Detail:
[`EDGE-CASES.md`](EDGE-CASES.md) and [`edge-cases/`](edge-cases/).

- **Regression: 10/10 PASS** — one command (`edge-cases/run_regression.py`)
  re-runs the set and grades it; seat-run Dec 20, 2026, checker PASS,
  results JSON kept with the builds.
- **Hazard table, stage cards, ops cost** (`edge-cases/HAZARD-TABLE.md`,
  `edge-cases/STAGE-CARDS.md`, `edge-cases/OPS-COST.md`) price each hazard
  in waits, steps, time, or margin — safety is paid for, and the price is
  printed.
- Failing arms are kept as evidence: naive stale-map driving takes 4
  snowbank hits where the sensor-corrected arm takes 0 for +1 move; the
  dynamic actor's zero-margin result (min 1.0 m) became the safety-buffer
  build (min 2.0 m, +13 steps) instead of being hidden.
- Blocked work is named, not faked: a missing compiler, missing input rows,
  or an unpinned measurement boundary stops the claim and states the exact
  missing piece.

## What this proves, and what it does not

Proves: a repeatable build discipline — one variable, prediction first,
independent checker, seat reproduction, grade stated, misses standing —
applied to my own planner, to degraded operating conditions, and to
published systems reproduced and graded honestly.

Does not prove: hardware, field, or equivalence performance. Grid-simulation
evidence and labelled chosen scenario values only, where that is what was
run. Driving experience is operational ground truth, never claimed as
autonomous-vehicle engineering.
