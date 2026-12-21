# Mixed actor + hazard interaction

Degraded-condition build: a westbound moving actor and an unmapped
snowbank wall (one gap, sensor-discovered) arrive together on the
gate -> B7 route. Each hazard alone is cheap; together they
compound, because the actor's safety ring closes the snowbank gap
at the crossing moment and a greedy replan-every-step policy
reroutes around the wall end instead of waiting. A wait-at-gap
policy buys most of the compound back. The naive arm (no sensor
correction, no actor ring) is kept failing to price the layers.

Prediction/bars registered before the seat run: `PREDICTION.md`.
Independent checker recomputes collisions (incl. swap-crossing),
static/snowbank hits, min distance, waits, interaction arithmetic,
and the sensor-discovery audit from traces.

Run: double-click `RUN.cmd` (3050), send back
`mixed-hazard-results.json`.

Fence: grid simulation, chosen scenario values, reactive ring only.
Process evidence, not hardware/field/equivalence evidence.
