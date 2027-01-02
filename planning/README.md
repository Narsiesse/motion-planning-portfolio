# Planning — stage contract

**What goes in.** The measured yard: gate width by tape, the island paced
off, posts and bays at their surveyed positions — and the driver's preset, a
hand-set record of a manoeuvre watched from the driver's seat, as the
benchmark every planner is judged against.

**What comes out.** Routes from A*, Hybrid A*, and the RRT family, each
graded by the independent checker (footprint, articulation, grass, curb) —
never by the planner's own cost. The flagship's full map of builds is
`planning/flagship-yard/MAP.md`.

**The graded result.** The cheapest route is not the drivable one: the
cost-minimal plan failed verification at 71.2° articulation; the driver's
preset, selected over 308 graded trials, passes at 15.1° worst articulation.
The full preset passes the strict trailer check — bend peak 34.9°, bottom
arc 29.7°, north turn 29.2°, 0 grass corners, 0 curb contacts. RRT is kept
honest in the same record: on five fixed seeds it fails the combination
check on articulation on all five (see the seed registry,
[`../docs/seed-registry.md`](../docs/seed-registry.md)) — the wandering
tractor makes a cutting trailer. Misses stand beside the passes, in the
same tables.

**Where the notebook lives.** `planning/flagship-yard/` — its README, MAP,
and per-build records; the dated working record is under
[`../docs/lab-notes/`](../docs/lab-notes/).
