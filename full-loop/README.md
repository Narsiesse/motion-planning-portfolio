# Full-loop stage export — degraded-conditions programme, loop chain

Stage export for the whole loop model, with a handoff checker and
first-query latency separated from steady-state latency.

- Model: **9,987.4 m = 787.4 m yard stages + 2 x 4,600 m road-leg
  estimate.** The road leg is labelled an estimate: measured gate-stop
  legs of 5,000–5,100 m show it is low. Arithmetic re-chain
  (10,887.4–10,987.4 m before overlap subtraction) is **not** a new
  claim — overlap between yard stages and measured gate legs is
  unknown, boundaries are not pinned, and 0.1 km trip displays cannot
  support a 0.1 m total. Claim gate blocked by design.
- `stages.json` — the export: chain stages, nodes, lengths, sources,
  claim gate, yard queries.
- `run_full_loop_export.py` — independent checker: length sum, closed
  handoff chain, claim-gate state, per-query path check, first-query
  (cold) vs steady-state latency.
- Yard sub-stage partition is not exported here; the 787.4 m is the
  model aggregate. Yard queries are planner samples inside the yard,
  not a partition of the 787.4 m.

Seat: 3050, double-click `RUN.cmd`, send `full-loop-export-results.json`.
