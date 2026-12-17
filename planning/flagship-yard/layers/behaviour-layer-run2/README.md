# Behaviour layer - Yard A - RUN 2 (corrected map)


## The story

Run 1's behaviour layer ran on the rough
20 x 12 grid - the yard whose grass was never
placed and whose "to scale" claim the Nov 13
resurvey found wrong. This is the SAME layer
ported onto the corrected yard (Run 2): the
same decider, the same three questions, the
same four scenarios, the same wait rules -
driven over Run 2's settled lines and judged
against Run 2's true geometry.

Two things changed under the tree, and both
are the map's doing, not the tree's:

- The truck was one cell. Now it is the full
  combo: a 6 x 2.6 m tractor and a 16.15 m
  trailer that follows it. The questions are
  asked about rectangles now, not cells.
- Run 1's entry and exit shared one road.
  On the corrected yard the lines are
  separate everywhere except the gate and
  the corridor - and the gate is where two
  16.15 m trailers can swing into each
  other. Scenario D finds that. See the
  findings.

The back-up into B7 is NOT in this layer -
it belongs to the entry build, and it is the
only reverse at this yard. Nothing here
reverses: a wait is a STOP, then the rig
resumes the same line.

## The lines

- ENTRY - the tuned preset (trial 217): gate,
  slight turn to fence-parallel, one wide
  R20 arc, south leg past PC, west leg, north
  arc into STOP. 91 steps, cost 897, peak
  articulation 29.2 deg, NO ISSUES.
- EXIT - the standing exit (F7-6): out of
  the bay, up the east side, around the top,
  west past the gate post to the target
  100 ft out on the driveway. 180 steps,
  174.12 m, cost 1741, peak 44.9 deg. The
  post is a hard disc at (97.75, 67.63),
  radius 0.30 m; the line misses it by
  +0.14 m (tractor) and +0.04 m (trailer).

## The tree, in plain words

A behaviour tree is a set of yes/no questions
that decides what to do next, asked in order,
every step. The root here is a FALLBACK: try
each branch in order until one works. The
three questions, ported unchanged:

1. way_clear - is PC off the road by now?
2. person_clear - is no person in the space
   I am about to drive into, now or next?
3. oncoming_clear - is no oncoming rig in
   that space, now or next?

Any no means WAIT. All yes means GO. One
exception, ported too: if the oncoming rig
blocks the next step AND the rig is at the
hold point beside PC, it steps aside into
HOLD, waits there, and RETURNs when the line
is clear - waiting on the road would block
the oncoming rig's way.

The wait rules are his words (Nov 12): PC on
the road means wait until PC parks; one in,
one out means the exiting truck goes parallel
to PC, stops beside PC, and waits for the
entering truck; about to enter B7, a person
walks by or a truck drives by - wait, then go.

Hold points on the corrected yard, beside PC
(the rule is his; the exact point is the
model's, as Run 1's HOLD cell was):

- Entry: line step 28 at (112.6, 49.4) on the
  south leg; the hold pose is 4.0 m aside
  toward PC, at (108.6, 49.3).
- Exit: line step 52 at (95.4, 25.5) on the
  bottom leg, under PC's span; the hold pose
  is 4.0 m aside toward PC, at (95.3, 29.5).

## The four scenarios

- A - all clear (entry). PC parked, no
  person, no oncoming rig. GO all the way.
- B - PC on the road at first (entry). PC
  sits on the bend - on the south leg at
  (112.6, 49.4), heading -77 deg, the line
  the entry drives - for the first 5 time
  units, then parks in its space at (95, 49).
  The rig waits at the gate.
- C - a person crosses at the STOP apron
  (entry; his Scenario 2 - about to enter
  B7, a person walks by). The crossing point
  is (84.5, 35.0) on the west leg, between
  line steps 67 and 68. The person stands
  3 m north of it, is on it at times 65, 66
  and 67 - the three times ending as the
  rig's body reaches it, Run 1's keying -
  then walks on south toward the bays.
- D - one in, one out (exit; his Scenario 1).
  Our rig exits on the standing exit line.
  An entering rig comes in on the entry line
  at the same time, timed to reach the gate
  as ours comes through it - the only place
  the two lines share. Its step 1 lands on
  our step 152 (offset 151).

## Results - Run 1 beside Run 2

| Scenario | Run 1 (rough grid) | Run 2 (corrected yard) |
|---|---|---|
| A - all clear | PASS, 0 waits, cost 208 | PASS, 0 waits, cost 897 |
| B - PC on the road | PASS, 5 waits, cost 208 | PASS, 5 waits, cost 897 |
| C - person crosses | PASS, 2 waits, cost 208 | PASS, 5 waits, cost 897 |
| D - oncoming | PASS, HOLD + 2 waits, cost 228 | FAIL, 9 waits, cost 1741 |
| Fakes (3) | all FAIL, as designed | all FAIL, as designed |

Run by the builder, exit 0. Notebook outputs
match the .py outputs exactly. Every number
below is in the run output.

### Scenario A - PASS

- 91 drive steps, 0 waits, total time 91,
  driven cost 897 - the entry line, untouched
  by the tree, as it should be.
- Driven judge: route, turn, fold PASS; peak
  29.2 deg; grass 0, hard 0, outside 0, curb
  0; worst corner to the jog fence line:
  tractor -5.20 m, trailer -2.88 m (the tuned
  entry's own 2.88 m); fence-raster contacts
  0; artefact contacts 0.

### Scenario B - PASS (verdict and count
### unchanged from Run 1)

- 5 waits, all at the gate START (92.5, 65.7),
  times 0-4 - PC parks at time 5 in both
  runs, and the tree never starts a route it
  knows is blocked. Then GO to STOP: 91 drive
  steps, total time 96, cost 897.
- The checker confirms the rig never advanced
  while PC was on the road, and never touched
  PC in either position. Driven judge: same
  clean line as A.

### Scenario C - PASS, waits 2 -> 5 (count
### changed - Finding 2)

- 5 waits at (88.0, 35.0), times 64-68, about
  3.5 m east of the crossing point. Then GO:
  91 drive steps, total time 96, cost 897.
- The person never came closer than 0.58 m
  to the rig. Driven judge: same clean line
  as A.

### Scenario D - FAIL (verdict changed -
### Finding 1, the headline of this port)

- The tree drove the exit to step 164, saw
  the entering rig ahead, and WAITED on the
  driveway at (82.2, 71.5), times 164-172
  (9 waits). It then resumed and reached the
  target: 180 drive steps, total time 189,
  driven cost 1741.
- The behaviour checker FAILS the run at
  time 165: the ENTERING rig's trailer
  touches OUR trailer. Ours: centre
  (91.63, 70.08), heading 171.9 deg. Theirs:
  centre (96.68, 65.03), heading -22.1 deg,
  its tractor at its step 14, (105.33,
  61.12), already turned -37 deg down the
  big arc while its trailer still points
  back up the corridor - the tail swing.
- The closing was measured before contact:
  0.63 m apart at t=162, 0.37 at t=163,
  0.14 at t=164, contact at t=165. Driving
  straight through is no better - on the
  no-wait timelines the trailers overlap
  from t=165 to t=169 anyway. At this sync,
  the two lines cannot both be driven
  through the gate; one rig has to not be
  there.
- The driven result itself is clean: route,
  turn, fold PASS; peak 44.9 deg; the post
  passage is unchanged by the waits -
  tractor +0.14 m, trailer +0.04 m; no corner
  past the 7.0 m road edge; jog worst -0.72 /
  -0.65 m. The grass 4 and curb 4 are F7-6's
  own named raster-seam contacts, all inside
  the true line (the seam scan: 0 past), plus
  6 fence-raster contacts and the 21 named
  docked-start artefact contacts - counted
  and named, not violations.
- HOLD did not fire: the block appeared at
  step 164; the hold point is at step 52.
  The ported branch steps aside only when
  the block appears AT the hold point - see
  Finding 3.

### The fakes - all FAIL, as designed

- Doctored total: reported 907, measured
  897 - FAIL on the total itself.
- No wait, straight through (Scenario C's
  bare line): FAIL at time 65 - the person
  is inside the rig at the crossing.
- Jumping route: FAIL - step 0 to step 2 is
  not one step.

### Branch check (synthetic) - the HOLD
### branch, proven on this geometry

Not a yard scenario: an oncoming rig stopped
on the entry line two steps past the hold
point, trailer straight, appearing exactly
as our rig reaches the hold point, gone
4 time units later. The tree stepped aside
(HOLD at t=28 to (108.6, 49.3)), waited at
the hold (t=29-32, 4 waits), RETURNed at
t=33, and finished: 93 drive steps, cost 977
(the entry's 897 + 80 for the 8 m out-and-
back). Closest the two rigs came: 1.21 m.
Behaviour check PASS. The branch works -
Scenario D's geometry just never puts a
block in front of it. See Finding 3.

## Findings

**Finding 1 - Scenario D's verdict changed:
PASS (Run 1) -> FAIL (Run 2).** The reason is
geometry Run 1 could not represent. Run 1's
truck was a cell and its oncoming combo was a
cell; cells cannot swing. On the corrected
yard both rigs carry 16.15 m trailers, and at
the gate the entering trailer's tail swings
north across the driveway's east end while
its tractor is already turned down the arc.
Our exiting trailer is passing exactly there.
The tree did its job - it saw the block and
waited - but it waited IN the swing zone, and
the swing arrived anyway. Waiting in place is
not the same as being clear. Run 1's README
named this gap in advance ("if the oncoming
combo blocked an earlier cell, the tree would
wait on the road - and that is a gap, not a
feature"); on the corrected geometry the gap
bites. His rule - the exiting truck pulls up
beside PC and waits there - is the fix a
driver uses; see Finding 3 for why the tree
as ported cannot.

**Finding 2 - Scenario C's waits changed:
2 -> 5, verdict unchanged.** Same questions,
same rule. What changed is the truck: Run 1's
was a point, and a point only has to clear a
point. The real rig stops with its nose clear
of the crossing (the person never closer than
0.58 m) and then has to wait until the person
clears its whole 6 x 2.6 m body space as they
walk on south - the person is inside that
space, 1-2 m south of the centreline, for
three more time units. The wait also starts
one step earlier and one step further east
(88.0, 35.0) - the rig's length, measured,
not extra caution.

**Finding 3 - the beside-PC hold is ported
and proven, but Scenario D cannot use it.**
The branch fires when the block appears while
the rig is AT the hold point (proven by the
synthetic branch check). In Scenario D the
hold point is exit step 52 and the block
appears at step 164 - by then the rig is long
past it. Using the hold the way his rule does
- pull up beside PC when you see a truck
coming in the gate - means deciding at step
52 about a rig that reaches the gate around
step 150. The tree only sees the next step.
That is a real limit of this layer, stated
plainly: the rule is his, the tree's sight
is one step, and on this yard the two do not
meet in Scenario D.

**Finding 4 - a porting catch, in a helper
this layer did NOT reuse.** The post run's
point-to-rectangle helper measures a point's
inside-ness against a diagonal kite drawn
across the rectangle, not the rectangle
itself. In this port's first run it scored a
person standing at a rig's centre as 1.3 m
clear, and the straight-through fake PASSED
when it should have failed. The helper was
replaced here with this file's own point-to-
rectangle distance, measured against the true
boundary; all three fakes then failed as
designed. The post scan itself is unaffected
- its test point (the post) is always outside
the rectangles, where the helper is exact -
and Scenario D's post numbers (+0.14 /
+0.04 m) come from that scan, unchanged.

## Limits - say them plainly

- Enter + turn and the exit drive only. No
  back-up: it is the entry build's segment,
  and the only reverse at this yard.
- The tree sees the next step only - now and
  next. It does not replan, and it cannot see
  the gate from the hold point (Finding 3).
  The route is the line's; the tree only
  decides GO or WAIT on it.
- A wait is a stop in place. The tree does
  not check whether the oncoming rig can
  reach the place it is waiting in - Scenario
  D is exactly that case, and the checker,
  not the tree, is what catches it.
- The hold step-aside is modelled as a
  one-step lateral move of the whole rig
  pose, as Run 1's HOLD was a one-cell step;
  the trailer is shifted with the tractor,
  keeping the line's articulation. A real
  pull-aside is a small drive, not a slide.
- The entering rig in Scenario D is tracked
  from the gate (its step 0). Before that it
  is out on the road and not in the model -
  its trailer's gate straddle west of the
  gate is not represented, the same limit
  the post run named at the start pose.
- The person and the entering rig are placed
  from his words, not photographed; their
  exact times and points are assumed, as
  Run 1's were. The placements follow his
  scenarios: PC on the bend the entry drives,
  the person at the apron about to enter B7,
  the oncoming at the gate - the one place
  the lines meet.
- Scenario D's timing (offset 151) is the
  gate sync: both rigs in the corridor at
  once, which is the encounter his Scenario 1
  describes. Timed apart, there is no
  encounter to decide about - the lines are
  separate everywhere else.

## The driver's note — the fail was not retimed away (Nov 14)

Scenario D failed on this corrected yard: one in, one out, trailer
contact at t=165 while our rig waited at (82.2, 71.5). The obvious
cosmetic fix — retime the encounter until it passes — was not done.
The fail stands on this record as live data, in the state it was
measured. The solve was built separately (the stop-fix build),
against this unchanged record. His pattern, applied here: record
the fail first, exactly as it happened; then solve it; never edit
the evidence to make the solve look easier.

## Defence Q&A - per scenario, in this
## README

Worked answers, one per question.

**Q1 (Scenario B): PC parks at time 5 - why
does the rig wait at the gate instead of
driving up to PC and waiting there?**

Because the first question is a gate on the whole route, not a local one: way_clear asks whether PC is off the road, and while the answer is no the tree does not move at all - the checker enforces the same rule, refusing any advance while PC is on the road. That is his Layer 1 rule working as written: PC on the road means no path, so there is nothing to drive up to. Driving partway in would put a 20.65 m combo on a bend it cannot yet use, for no gain - the wait costs the same 5 time units wherever the rig sits, and the gate is the one place it blocks nothing.


**Q2 (Scenario C): The waits went from 2 in
Run 1 to 5 here. Is the tree more cautious
on the corrected yard?**

No - the tree asks the same three questions in the same order. What changed is the truck. Run 1's truck was a single cell, a point: it had to keep one point clear of one point. The real rig is 6 m long and 2.6 m wide. It stops one step earlier, with its nose clear of the crossing - the person never came closer than 0.58 m - and it cannot move again until the person has walked clear of its whole body space, which takes three more time units as the person walks south through where the body would be. The count is the rig's length measured in time, not added caution.


**Q3 (Scenario D): The tree waited, like it
was supposed to. Why does the checker still
fail the run?**

Because waiting in place is not the same as being clear. The tree checks the next step: at step 164 the next step was blocked, so it waited - correctly. But the entering rig kept moving, and its trailer's tail swung into the space our rig was already sitting in. The contact is trailer to trailer at time 165, after the separation had closed 0.63, 0.37, 0.14 m on the three steps before. The tree has no question that asks "can the oncoming rig reach ME while I wait?" - the checker is the second pair of eyes that catches what the tree cannot see, which is why the layer has both.


**Q4 (Scenario D): His rule says the exiting
truck waits beside PC. Why didn't yours?**

Because the ported branch can only fire when the block appears while the rig is at the hold point - exit step 52, on the bottom leg under PC. The gate block appeared at step 164, long past it. A driver following his rule sees the entering truck at the gate and pulls up beside PC early, a hundred steps before the meeting. The tree sees one step. It cannot make that early call, and I did not stretch it to - the branch is ported and proven on a synthetic block at the hold point, and Scenario D reports the miss as a finding instead of quietly retiming the encounter to make the branch fire.


**Q5 (the port): What did you change to port
the layer, and what did you refuse to
change?**

Changed, because the map forced it: cells became rectangles - the three questions are now asked about the rig's body, tractor and trailer, with distances instead of cell equality; the events were re-placed on the corrected geometry (PC on the south leg, the person at the apron, the oncoming at the gate); and one borrowed helper was replaced after it measured a person at a rig's centre as 1.3 m clear. Refused: the three questions and their order, the fallback structure, the wait rules themselves, and every verdict - Scenario D's FAIL is reported as measured, with its geometry, not tuned or retimed away. The layer is his rules on the true yard; where the true yard disagrees with the old grid, the yard wins and the disagreement is the finding.


## Files

- behaviour-layer-run2.ipynb - the notebook.
  It loads the Run 2 modules from the parent
  folder (frobi-map-run2.py and the tuned /
  post builds), so those files must sit
  beside it - in Colab, upload them with it.
- behaviour-layer-run2.py - the twin.
  Notebook == .py apart from the `# --- CELL
  ---` separators.
- behaviour-layer-run2.png - the corrected
  yard with both lines, the events, and the
  wait markers; a truck rectangle at each
  line's start, arrowed for its direction.
- README.md - this file.
