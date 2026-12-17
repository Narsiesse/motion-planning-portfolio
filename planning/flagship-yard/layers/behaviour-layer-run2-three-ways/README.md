# Behaviour layer - Yard A - RUN 2
# THREE WAYS: DECISION TREE, STATE MACHINE, BEHAVIOUR TREE

Files: `fsm-gate.py` (the finite state
machine decider, the sweeps, the
diagram step - runs standalone, loads
the original tree build for its lines
and judges), `fsm-diagram.png` (the
machine drawn). The other two ways
live in `../behaviour-layer-run2-tree/`:
`behaviour-layer-run2-tree.py` (the
decision tree) and
`bt-backward-chained.py` (the
behaviour tree).

![The gate encounter as a finite state machine](fsm-diagram.png)

## What this is

One problem - the FROBI gate encounter,
his rules, his foundation (no driver
wants a collision) - written in the
three architectures of the standard
teaching trio, and graded by one
judge. Nothing about the yard, the
lines, the constants or the release
changes between the three. What
changes is the FORM each one gives
the same practice.

## The standard framing, in plain
## words

Ögren's KTH lecture line teaches the
three in a set order: decision trees
and finite state machines first, then
behaviour trees - and it presents the
behaviour tree as the general form
the other two are special cases of.
A decision tree is the behaviour tree
with the memory taken out: every
question is re-asked from the top,
and no action runs across time. A
finite state machine is the same
deciding flattened into named states
and transitions: the memory becomes
explicit - being in a state IS the
memory - and what is given up is the
tree's modularity, the subtree you
can lift out and reuse whole. This
folder is that lesson run on his
yard instead of on the lecture's
examples: same encounter, three
notations, one judge, no way to hide
behind a friendlier test.

## The three ways

**The decision tree (Nov 13, his).**
Three timeline builders, one per
entering-driver behaviour - courteous,
city horn, full ladder. Each builder
writes its case out flat and in full,
start to home. His words are the
specification: the gate hold, the
release at the gate pass (step 161),
the horn ladder, the walk-over.

**The behaviour tree (Nov 14).** One
reactive tree, backward-chained from
the goal "gate passage with no
contact", ticked once per time unit.
A Fallback tries the ways in his
order and moves on only when a way's
assumption about the other driver
breaks; the three variants become
three dispositions of the simulated
entry driver. Record in
`../behaviour-layer-run2-tree/BT-backward-chained-README.md`.

**The finite state machine (this
build).** One machine, nine states -
APPROACH, HOLD AT GATE, CITY HORN,
TO SAFE POINT, WALK-OVER, BACK-OUT,
EXIT COMPLETES, COMPLETING, and
CLEAR for the already-inside case -
and an explicit transition table:
(state + event) -> (next state, the
commands issued). The commands ride
on the transitions (a Mealy machine).
The horn time, the highway horn, the
safe-point search and the
both-stopped time are actions on the
transitions that own them. Instalment
1's pause at the gate to confirm is
the arrival transition itself: the
machine cannot enter HOLD AT GATE
except on the event that an exit is
in progress.

## Run results - one judge, three
## ways

Every run below was graded by the
ORIGINAL build's own `evaluate()` -
joint checker, trace discipline, and
the port's checker on our timeline.
No way brought its own judge. 25
offsets x 3 dispositions per way, the
same sweeps. DT and BT rows are
carried from their builds' records;
the FSM row is this build's fresh
run (exit 0).

| Variant | Decision tree (record) | Behaviour tree (record) | State machine (fresh) |
|---|---|---|---|
| A courteous | 25/25 PASS, worst 0.67 m | 25/25 PASS, worst 0.67 m | **25/25 PASS, worst 0.67 m** |
| B city horn | 25/25 PASS, worst 0.61 m | 25/25 PASS, worst 0.61 m | **25/25 PASS, worst 0.61 m** |
| C full ladder | 25/25 PASS, worst 0.61 m | 25/25 PASS, worst 0.61 m | **25/25 PASS, worst 0.61 m** |

Traces identical to the decision
tree's, per way: DT is the reference;
BT 25 / 25 / 24 of 25; FSM 25 / 25 /
24 of 25 - and the one differing
offset is the same one in both.

The headline sync, offset 151, through
the state machine: city horn t=152
(they roll on); highway horn t=154;
they brake to their step 6 at t=157;
our last safe point is the target
(step 173); both stopped from t=173;
the walk-over runs 30; their back-out
reaches the gate hold at t=209; home
at t=300. Graded PASS, closest 0.61 m
at t=156 - the original build's
record, reproduced line for line, as
the BT also reproduced it.

**The one fork in 225 runs - offset
161, variant C, reported as-is.** The
decision tree: PASS, closest 0.67 m
at t=207, total 300 - its variant-C
builder keys the ladder off horn
timing alone (the city horn would
fire at t=162, before our exit
finishes at t=173), so the full
ladder runs. The behaviour tree:
PASS, 0.67 m at t=163, total 252 - at
161 the enterer arrives in the very
step our combo completes the gate
pass, and the tree releases him under
the courteous way: by his own rule
there is nothing left to wait for.
The state machine lands on the same
reading by its own road: the arrival
event is ARRIVED_CLEAR, no horn ever
fires, both drive home - PASS,
0.67 m at t=163, total 252, matching
the BT's recorded numbers exactly.
Same verdict and same worst
separation in all three; the
difference is which mechanism notices
that the release is already due.
Recorded, not tuned away.

## One finding from building the
## machine

The first run of the FSM passed all
75 with every closest separation
matching - but variant C's traces ran
one tick long at every ladder timing
(home at offset 151: t=301 against
300; traces identical at only 11 of
25). The cause: the safe point the
search answers is the target itself
(step 173), so the machine entered
EXIT COMPLETES with the exit already
finished, and spent a tick discovering
it. The fix is the standard FSM
reading of an instantaneous
transition - a state entered with its
exit condition already true is passed
through in the same tick, and the
commands of the transition it lands
on are the tick's commands (the same
fall-through the BT's Sequence
performs when a child succeeds into
the next child). The table above is
from the fixed build; the finding
stays here because it is the form
showing its own grain: a state
machine's phase boundaries are
exactly as sharp as the states you
drew.

## Where each way stands - only what
## these builds showed

**Decision tree.** The most direct to
read for any single case: the whole
story of one behaviour is written out
in order, and a driver can follow it.
The cost is written three times over:
the release, the ladder timing and
the completion are re-derived in each
builder, and a case no builder keys
on - arrival in the very step of the
gate pass - falls out of the keying
(the horn timings) instead of out of
his rule. Flat is honest, and flat
does not compose.

**Finite state machine.** The memory
problem the BT had simply does not
exist here. Nothing is re-decided:
being in WALK-OVER *is* the fact that
the talk is running; being in
BACK-OUT *is* the fact that the
walk-over happened. No latches, no
blackboard discipline - the machine
is just somewhere. The cost is in
the table: one row per (state,
event) pair the encounter can
produce, and the ladder alone takes
five states. A new case does not add
a branch - it adds states, or new
transitions on every state it
touches, and each addition must be
checked against all the rows already
there.

**Behaviour tree.** The only form of
the three where the encounter is one
structure for all three dispositions:
the Fallback chooses the way when the
world breaks a way's assumption, and
pieces lift out whole - the
gate-pause chain came from
wait-driver instalment 1 and slotted
in as the courteous way's front. The
cost is the reactivity itself: every
branch is re-asked every tick, so
conditions about the past - a way has
failed, a way has succeeded, the talk
has happened - are not facts until
they are latched, and its README
records what the unlatched tree did
(0.07 m at the ladder's closest
moment; a hang after a release).

Three forms, one practice, one judge:
75 of 75 each, and the only daylight
between them in 225 runs is one
offset where two of the three read
his release rule the same way and
the third keys on its timings. That
is the comparison the trio exists to
make visible.

## Limits - what was and was not
## re-verified

- Re-verified here: all 75 sweep runs
  (25 offsets x 3 dispositions) driven
  by the state machine and graded by
  the original `evaluate()`; per-offset
  verdicts and closest separations
  compared against the original build's
  recorded results; full traces
  compared at every offset (74 of 75
  identical - the one difference is
  named above). The headline sync at
  offset 151 was read off the machine's
  own records and traces.
- The FSM's offset-161 trace was
  compared against the behaviour
  tree's RECORDED numbers (verdict,
  closest separation and its time,
  total) - all three match. The BT was
  not re-run for this build; its row
  in the table is its own record, as
  is the decision tree's.
- NOT re-run through the FSM: the
  original build's port-checks on the
  ENTERER's timeline at offset 151, the
  driven judges at 151, the regression
  scenarios and fakes, the neither-horn
  robustness analysis, and the post
  finding. Those stand on the original
  build's record; this build neither
  confirms nor changes them - the same
  boundary the BT build kept.
- The last safe point is found by the
  original build's own search, called
  on the CITY_HORN -> TO_SAFE
  transition - the machine reuses that
  machinery rather than re-deriving it.
- The wait-driver's instalment 2 (the
  enterer already inside: wait for the
  straighten, creep, advance, veer,
  resume) exists in the decision-tree
  lineage (`../behaviour-layer-run2-waitdriver/`)
  and is NOT re-implemented here. It
  begins past the gate, where this
  encounter is already resolved; its
  fallback is the ladder, as its own
  README states.
- The entry driver is a simulated
  world with three dispositions, as in
  the original build - the world code
  is carried over from the BT build
  unchanged, so all three deciders
  faced the identical world. A driver
  who stops for neither horn is
  outside all three forms exactly as
  he was outside the original.
- One tick = one line step; no speeds,
  no braking curves - the discipline
  of every build in this folder.

## The driver's note

Same tree, third notation. The
decision tree is the practice written
the way a driver tells it - one story
per case. The behaviour tree is the
practice written the way Ögren writes
it - a goal at the top and every "it
depends" replaced by the subtree that
handles it. The state machine is the
practice written the way a controls
engineer writes it - where you are is
a named place, and you leave it only
when an event says so. If the three
ever disagreed on a number that
mattered, that would be a finding; at
75 of 75 apiece, with one shared fork
on a timing question, they are the
same encounter in three handwritings.

