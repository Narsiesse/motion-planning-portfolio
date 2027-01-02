# Behavior — stage contract

**What goes in.** A route through a yard with a one-in-one-out gate, the state
of the gate and the shared ground, and the other rig's behaviour class. The
rules themselves come from driver practice: hold back, sound off, stop, walk
over and talk — the ladder a driver actually climbs when two rigs want the
same gate.

**What comes out.** A decision at every step — proceed, wait, or stop — and a
graded encounter record: timings run, contacts (none, by design), worst
clearance, and the waits the layer chose to buy its margin with.

**The graded result.** The gate encounter in three forms — the driver's
decision tree, a backward-chained behaviour tree, and a finite state
machine — one judge for all three. Each form: **75 of 75 PASS** (25 timings ×
3 behaviours), worst clearances 0.67 / 0.61 / 0.61 m. The C++ port of the
decider reproduces the record byte for byte. The standing boundary is part of
the result: an other-driver who responds to nothing is outside the model —
measured (both rigs blind: meetings at five timings, no safe stop at three)
and written down in the build, not hidden. Conflicts resolve by waiting,
never by pricing a closer pass.

**The probabilistic exhibit.** The same encounter, priced instead of ruled:
a Monte Carlo decision study built from the driver's own eight cues —
trailer top straight ahead, a truck at the fence, a truck at the gate,
hearing another truck in the yard, seeing one, a person on the pedestrian
path, a driver getting to a truck, a driver coming out of a side bay —
20,000 draws, deciding PROCEED / SLOW / WAIT from predicted conflict
probability. Desk grade (a): **Brier score 0.137764, 90% coverage 0.9003,
false-proceed rate 0.061065 against a registered 0.08 bar**; seat run
**PASS 5/5**. The trade stands in the open: the probabilistic arm proceeds
54.45% of the time against the deterministic arm's 10.25%, and the
deterministic arm's false-proceed rate is lower (0.0176) — the study
prices that exchange instead of hiding it.

**Where the notebook lives.** The builds, their Q&A, and the run records are
in `planning/flagship-yard/layers/` (the behaviour-layer builds and the
three-ways comparison); the dated working record is under
[`../docs/lab-notes/`](../docs/lab-notes/).
