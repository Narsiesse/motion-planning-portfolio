# Behaviour layer - Yard A - RUN 2
# THE DECISION TREE AS A BEHAVIOUR TREE,
# BACKWARD-CHAINED - README

Files: `bt-backward-chained.py` (the BT
engine, the chained tree, the sweeps -
runs standalone, loads the original
tree build for its lines and judges),
`bt-tree-diagram.png` (the tree, drawn
in the video's visual language).

![The backward-chained tree](bt-tree-diagram.png)

## What this is

The same decision tree as
`behaviour-layer-run2-tree.py` - his
words, his ladder, his release - rebuilt
in the Behaviour Tree form taught by
Petter Ögren (KTH) in "How to create
Behavior Trees using Backward Chaining".
Nothing about the yard, the lines, the
constants or the foundation changes.
What changes is the FORM: instead of
three separate timeline builders (one
per entering-driver behaviour), there is
ONE tree, ticked once per time unit, and
a Fallback (?) that tries the ways in
his order - courtesy, city horn, highway
ladder - moving to the next way only
when the current way's assumption about
the other driver breaks. The three
variants become three dispositions of
the simulated entry driver: courteous
(obeys the gate hold), city (comes in
anyway, stops at the city horn), highway
(rolls on until the highway horn). Those
are exactly the assumptions the original
build's three builders made, one each.

## The backward chain, step by step

Ögren's method: start from the goal
condition and replace each condition
with the subtree that achieves it -
a Fallback whose first child is the
condition itself (already true? done)
and whose other children are Sequences
of preconditions ending in the action
that makes the condition true.

**Step 0 - the root goal.**
Condition: **"Gate passage with no
contact."** The action that achieves it
is "Complete both passages". Its
precondition becomes the next subgoal.

**Step 1 - chain the goal condition.**
Subgoal: **"No contact in the shared
gate window."** Replaced by a Fallback
with one way per reading of the other
driver, least force first: already clear
(no encounter); the courteous way; the
city-horn way; the highway ladder.

**Step 2 - chain the courteous way.**
From wait-driver instalment 1: the entry
driver **pauses at the gate to confirm**
whether an exit is in progress. If none,
he proceeds (the already-clear way). If
one is, the achieving action is **"Hold
at the gate"**, and its release
condition is the chained condition
**"Exit passed the gate"** - every corner
of our combo west of the gate line,
step 161, his words as in the original
build. In this model the pause adds no
ticks of its own: the rig is at the gate
(step 0) while the check is made - the
pause is the hold's first beat. What it
adds is the check, and the check is what
routes the tree.

**Step 3 - chain "Entry rig stopped".**
The city-horn way needs the enterer
stopped where the horn catches him.
That condition is itself a chain:
Fallback(the condition, Sequence(sound
city horn, the condition), Sequence
(sound highway horn, brake to a stop)).
In the executable tree this is the
escalation between branches: the city
way FAILS if he is still rolling 2 steps
(the original's HW_GAP) after the city
horn, and the ladder way - whose first
action is the highway horn at exactly
that moment - takes over in the same
tick.

**Step 4 - chain the ladder's end.**
The ladder's terminal condition is
**"Both rigs stopped"** - the state that
cannot collide. It is achieved by a
Sequence: sound highway horn; exit to
the last safe point (searched by the
original build's own search - statically
clear of the enterer's full path,
contact-free through the whole ladder;
the search answers the target, step 173,
at every encounter timing, as before)
while he brakes to his stop at his
step 6; then the walk-over (30 time
units, both stationary); he backs out
along his own line to the gate hold; the
exit completes. Then the root's second
child drives both rigs home.

## Run results - target vs actual

Every BT run was graded by the ORIGINAL
build's own `evaluate()` - joint checker,
trace discipline, and the port's checker
on our timeline. This build brings no
judge of its own. 25 offsets x 3
dispositions, as in the original.

| Variant | Target (original) | Actual (BT decider) | Traces identical |
|---|---|---|---|
| A courteous | 25/25 PASS, worst 0.67 m | **25/25 PASS, worst 0.67 m** | 25 of 25 |
| B city horn | 25/25 PASS, worst 0.61 m | **25/25 PASS, worst 0.61 m** | 25 of 25 |
| C full ladder | 25/25 PASS, worst 0.61 m | **25/25 PASS, worst 0.61 m** | 24 of 25 |

The headline sync, offset 151, through
the BT: city horn t=152 (they roll on);
highway horn t=154; they brake to their
step 6 at t=157; our last safe point is
the target (step 173); both stopped from
t=173; the walk-over runs 30; their
back-out reaches the gate hold at t=209;
home at t=300. Graded PASS, closest
0.61 m at t=156 - the original build's
record, reproduced line for line.

**The one differing trace - offset 161,
variant C, reported as-is.** The BT:
PASS, closest 0.67 m at t=163, total 252.
The original: PASS, closest 0.67 m at
t=207, total 300. Same verdict, same
worst separation; a different story. At
offset 161 the enterer arrives at the
gate in the very step our combo
completes the gate pass. The BT releases
him under the courteous way - by his own
rule (entry waits for the exit vehicle
to go passed the gate) there is nothing
left to wait for, and no horn ever
fires. The original variant-C builder
keys the ladder off horn timing alone
(the city horn would fire at t=162,
before our exit finishes at t=173), so
it runs the full ladder anyway. Neither
reading touches the other rig; the
difference is recorded, not tuned away.

## Two findings from building it

A reactive tree re-ticks every branch
every tick, and two of this tree's
conditions are about the PAST - caught
by the comparison runs, fixed by
latching (a branch that failed stays
failed; a branch that succeeded is done;
the ladder's phase actions record their
completion on the blackboard):

- Without the failure latch, the
  courteous way's release (our gate pass
  at step 161) comes true mid-ladder and
  steals the encounter back: the enterer,
  stopped at his step 6, is ordered to
  drive on into our finishing exit -
  closest approach 0.07 m at t=167,
  still no contact, but the ladder's
  whole point gone. First run: variant C
  worst separation 0.07 m instead of
  0.61 m, at every ladder timing.
- Without the success latch, the city
  way, re-ticked after its release,
  misreads the released rig's resumed
  drive as disobedience and fails
  backwards into the ladder, whose brake
  command then holds the rig mid-entry
  forever - a hang, caught in the second
  run.

Both fixes are in the code, commented
where they live. The results table above
is from the fixed build.

## Limits - what was and was not
## re-verified

- Re-verified here: all 75 sweep runs
  (25 offsets x 3 dispositions) driven by
  the BT decider and graded by the
  original `evaluate()`; per-offset
  verdicts and closest separations
  compared against the original build's
  recorded results; full traces compared
  at every offset (74 of 75 identical -
  the one difference is named above).
- NOT re-run through the BT: the
  original build's port-checks on the
  ENTERER's timeline at offset 151, the
  driven judges at 151, the regression
  scenarios and fakes, the neither-horn
  robustness analysis, and the post
  finding. Those stand on the original
  build's record; the BT build neither
  confirms nor changes them.
- The last safe point is found by the
  original build's own search, called
  from inside the ladder's action - the
  BT reuses that machinery rather than
  re-deriving it.
- The entry driver is a simulated world
  with three dispositions, as in the
  original build. The tree decides; the
  disposition decides whether he obeys.
  A driver who stops for neither horn is
  outside this tree exactly as he was
  outside the original - the boundary is
  unchanged and is stated in the original
  build's README.
- One tick = one line step; no speeds,
  no braking curves - the discipline of
  every build in this folder.
- The wait-driver's instalment 2 (the
  enterer already inside: wait for the
  straighten, creep, advance, veer,
  resume) is not a branch of this tree -
  it begins past the gate, where this
  tree's encounter is already resolved.
  Its fallback is this tree's ladder,
  as its own README states.

## The driver's note

Same tree, second notation. The decision
tree in the original build is the
drivers' practice written as three
builders; this is the same practice
written the way Ögren writes it - a goal
at the top, and every "it depends"
replaced by the subtree that handles it.
If the two ever disagreed on a number,
that would be a finding; at 74 of 75
traces they are the same encounter,
tick for tick.
