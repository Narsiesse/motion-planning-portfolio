# Control — stage contract

**What goes in.** A checked route from the planning stage, and a simulated
kinematic vehicle. Nothing reaches the follower that the checker has not
already passed.

**What comes out.** A driven trajectory and its tracking record: error
against the planned route over the whole run, not at the flattering points.

**The graded result.** The follower's standing record on the flagship exit
loop: **biggest tracking error 3.77 m, final error 0.21 m** — the worst
point printed beside the final one, on purpose. The yard run under
`control/closed-loop-yard/` is a simulation exercise (a PID tracking a
planned route on a simulated vehicle) and fences itself in its own README:
it is not counted among this portfolio's earned closed-loop claims, which
are the CARLA bench verification cycle and the ROS plan-check loop. The
bench cycle's own evidence is the CARLA pedestrian arc, seat-run on the
3060 (Dec 23, 2026): pedestrian stop **14/14**, resume **17/17**, second
cycle **24/24**, opposite-side approach **24/24** — all PASS, simulation
only, with the arc's earlier misses and blocks standing in their packs.

**Where the notebook lives.** `control/` — the follower and PID builds and
their run records; the dated working record is under
[`../docs/lab-notes/`](../docs/lab-notes/).
