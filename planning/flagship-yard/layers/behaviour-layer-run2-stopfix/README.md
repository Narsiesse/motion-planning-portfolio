# Behaviour layer - Yard A - RUN 2 STOP FIX


## The recorded fail - kept, not erased

Scenario D of the port (behaviour-layer-run2)
FAILED on the corrected yard, and that record
stands exactly as written there. In short:
one in, one out, at the gate sync (the
entering rig reaching the gate as ours came
through it, offset 151). The ported tree
drove our exiting rig to step 164, saw the
entering rig ahead, and waited on the
driveway at (82.2, 71.5), times 164-172 -
inside the swing zone. At t=165 the entering
rig's trailer tail made trailer-to-trailer
contact with ours. The closing was measured:
0.63 m apart at t=162, 0.37 at t=163, 0.14 at
t=164, contact at 165. Driving through was
no better - on the no-wait timelines the
trailers overlap from t=165 to t=169 anyway.
Run 1 passed this scenario only because its
truck was a cell, and cells cannot swing.
Waiting in place is not the same as being
clear.

His order on the fail (Nov 13, 21:17): "Bake
into code the stop location so this is
avoided but keep the data as it can happen.
So we find a solve not let it go. We deal
with it and retest until fixed." And: "We
record this scenario fail but fix it." This
folder is the fix. The port's folder is not
touched, and this build's own checker still
fails the old timeline (see the fakes).

## His rule - the design source

From his encounter scenarios (Nov 12): when
our main truck is exiting and another truck
is coming in, the exiting truck goes
parallel to PC, stops beside PC, and waits
for the entering truck. PC is the parked
combo on the bend. Waiting beside PC is the
hold point - one truck passes, the other
waits.

The ported tree could not use that rule: its
hold branch fires only when a block appears
while the rig is AT the hold point (exit
step 52), and the gate block appeared at
step 164. A driver following the rule
decides early - he sees the inbound truck
and pulls up beside PC long before the
meeting. So the fix moves the decision, not
the lines: the encounter is evaluated when
our rig starts, and the waiting place is a
designed stop location, baked into the code.

## The fix - baked into the code

Three things, all in
behaviour-layer-run2-stopfix.py:

- STOP_I = 65, STOP_POSE - the baked stop
  location: exit line step 65, at (108.4,
  25.5), heading east (0 deg), on the bottom
  leg beside PC. The stopped rig lies
  parallel to PC: its trailer (centre (98.8,
  25.5)) under PC's span, its tractor just
  past PC's east end. Named constants in the
  code, chosen by the measurement below.
- The encounter branch: if an entering rig
  is inbound - decided at exit start, yard-
  level awareness, the way a driver sees one
  coming - our rig drives to the baked stop
  and waits there. The port's three
  questions still guard every step on the
  way in and out.
- entering_clear: the wait ends only when
  the entering rig is CLEAR - it has reached
  STOP, its last entry pose (step 91), its
  tractor at the STOP point (67.0, 45.0) and
  its whole trailer strung out south of the
  corridor along its own line. That is the
  safe condition: nothing of the entering
  rig remains in the corridor or the gate
  swing, and from that moment it is parked
  at the apron while our rig drives the rest
  of the exit - the sweep below measures how
  far the two rigs ever come in that phase
  too (worst 2.12 m).

## How the stop point was chosen -
## measurement, not a guess

Every candidate on the exit line's bottom
leg (the straight run at y = 25.5, heading
east, parallel to and below PC) was
measured: the closest the STOPPED combo -
both rectangles - ever comes to the
entering combo across its entire run, all
92 poses, gate to STOP. 47 candidates:

- The west stretch sits at 2.50 m, bound by
  the entering rig's last steps into STOP
  (entry steps 88-89, its trailer swinging
  in above the leg).
- The number climbs eastward along the leg.
- The beside-PC stretch - the candidates
  whose trailer centre lies under PC's span,
  21 of the 47 - peaks at 6.48 m, held by
  line steps 65-73. The binding moment is
  entry step 46: the entering tractor, just
  turned onto the west leg at (105.9, 35.4),
  passing north of our stopped trailer's
  east end.
- The leg's far end (step 78) measures
  6.50 m - 2 cm better, but that point is
  past PC, at the turn onto the east side.
  It is not beside PC, so it is outside his
  rule, and 2 cm does not buy breaking the
  rule. Recorded here so the choice is on
  the record, not hidden.
- The chosen point, step 65, is also
  20.94 m from PC itself (PC drawn as the
  full combo): the stop never crowds PC.
- The port's old hold point (step 52) is in
  the same table at 2.55 m - it was placed
  by a nearest-point rule, never measured
  against the entering run. The measurement
  is why the baked stop sits further east.

## The trial record - retest until fixed

Trial 0 is the recorded fail itself (the
port): wait-where-you-stand at (82.2, 71.5),
contact at t=165. FAIL.

| Trial | Stop point | Clear condition | Original sync (offset 151) | Sweep (25 syncs) | Verdict |
|---|---|---|---|---|---|
| 1 | step 65, (108.4, 25.5) | entering rig at STOP | PASS - 177 waits at the stop, t=65-241; closest 6.48 m; total time 357; cost 1741 | ALL PASS - worst sync offset -90, closest 2.12 m | FIXED |

One trial of driving was needed, because
the measurement did the choosing first: the
scan over 47 candidates picked the point,
and the first point tried passed the
original sync and every sweep sync. If it
had failed, the next-ranked beside-PC point
would have been tried next, and the failure
logged in this table - that loop is in the
code (it tries the ranked candidates in
order and stops at the first full pass).

The fixed run, on the record: GO t=0-64 to
the stop, WAIT t=65-241 at (108.4, 25.5),
GO t=242-356 to the target - 180 drive
steps, 177 waits, total time 357, driven
cost 1741 (the same line, the same cost;
the waits are time, not distance). The
entering rig reaches STOP at t=242
(offset 151 + its 91 steps), and our rig
resumes on that step. Behaviour check PASS.
Driven judge: route, turn, fold PASS; peak
44.9 deg; grass 4 and curb 4 are F7-6's own
named raster-seam contacts, all inside the
true line (0 corners past the 7.0 m road
edge); jog worst -0.72 / -0.65 m; fence-
raster 6 and docked-start artefact 21,
counted and named. The stopped pose itself
adds no contacts - hard 0, outside 0 across
the whole driven result. The fix costs
time, stated plainly: the failed run
finished in 189 time units by driving into
a swing; the fixed run takes 357. Waiting
properly is slower. That is the trade, on
the record.

Post passage on the fixed run, measured,
not assumed: tractor +0.14 m, trailer
+0.04 m - identical to the port's record,
as expected: the waits happen 60 steps
before the gate, and the line through the
post passage is unchanged.

## The sync sweep - not just the sync that
## failed

Offsets: -90 (the entering rig already in,
at STOP, before our rig moves), 0, then
every 10 from 41 to 261 - 25 syncs, well
before to well after the failing 151. Every
sync passes the behaviour checker: no
contact at any step, in any sync.

The worst sync is offset -90, closest
2.12 m, at t=29: the entering rig is
already parked at STOP, its trailer strung
south of it, while our rig drives the
bottom leg out of the bay - (72.3, 25.2)
passing below that trailer. That closeness
is a property of the two lines, not of the
wait: it appears whenever the entering rig
is fully in before we start, and it is
2.12 m of air, measured. On the original
sync the closest approach of the whole run
is the stopped separation itself, 6.48 m.

## Regression - A, B, C unchanged

The decider change lives only in the
encounter branch. The entry scenarios are
re-run in this build with the port's own
runner, untouched:

| Scenario | Port (Run 2) | This build |
|---|---|---|
| A - all clear | PASS, 0 waits, cost 897 | PASS, 0 waits, cost 897 |
| B - PC on the road | PASS, 5 waits at the gate, cost 897 | PASS, 5 waits at the gate, cost 897 |
| C - person crosses | PASS, 5 waits, person closest 0.58 m, cost 897 | PASS, 5 waits, person closest 0.58 m, cost 897 |

Verdicts and counts identical, line for
line.

## The fakes - all FAIL, as designed

- Doctored total: reported 907, measured
  897 - FAIL.
- No wait, straight through (Scenario C's
  bare line): FAIL at time 65 - the person
  is inside the rig.
- Jumping route: FAIL - step 0 to step 2
  is not one step.
- The recorded D failure itself, replayed:
  the port's wait-where-you-stand timeline
  run through this build's checker FAILS at
  time 165 - the rig touches the oncoming
  rig. The fail stays live data: recorded,
  still caught, not erased by its own fix.

## Limits - say them plainly

- The encounter decision is made at exit
  start from the scenario's knowledge that
  an entering rig is inbound. A real rig
  would need to see or be told about the
  inbound truck that early; the model takes
  the schedule as given, as the port took
  its timings.
- Clear means the entering rig is all the
  way in at STOP. If an entering rig stopped
  mid-corridor and stayed there, our rig
  would wait beside PC indefinitely - safe,
  but stuck. A timeout or a second rule for
  a stalled entry is not modelled.
- The sweep covers one entering rig on the
  entry line, starting from already-in to
  110 steps after the failing sync. Two
  inbound rigs, or an entry that begins
  after our rig has passed the stop, are
  outside the tested set - past the stop,
  the port's one-step questions are what
  guard the gate, with the swing risk the
  recorded fail documents.
- The stop is a point on the settled F7-6
  line; the rig waits in the line's own
  pose there. No pull-aside is modelled -
  the leg is the open lot's driving line,
  and the stopped rig on it is measured
  clear of everything in the scenario.
- Enter + exit drives only. No back-up: it
  is the entry build's segment, and the
  only reverse at this yard.

## The driver's note — why the stop is baked beside PC (Nov 14)

The baked stop sits beside the parked combo, rig parallel to it —
his rule, from driver practice: that is where an exiting driver
actually holds, visible to the entering driver and out of the
through-path. The spot was not picked by eye: a 47-candidate scan
against the entering rig's entire run put the beside-PC stretch's
worst separation at 6.48 m, while the port's old hold point
measured only 2.55 m. His orders for this build: bake the stop
location into the code; record the scenario fail but fix it; find
a solve, do not let it go. Retest: 25 of 25 timings pass, worst
separation 2.12 m.

## Defence Q&A - in this README

Worked answers below.

**Q1: The port's tree waited, like it was
supposed to, and still failed. What did you
actually change - the tree, the line, or
the wait?**

The wait - where it happens and when it is decided. The line is the settled F7-6 exit, unchanged; the three questions are the port's, unchanged, and they still guard every step. What failed was waiting in place: the tree waited at step 164, in the swing zone, because that is where it happened to be when the block appeared. The fix bakes a designed stop location into the code - exit step 65, beside PC, parallel to it - and decides the encounter at exit start: if an entering rig is inbound, our rig drives to the baked stop and waits there until the entering rig is all the way in at STOP. The wait moved from an accident of position to a designed place, and the decision moved from the gate to the start.


**Q2: Why beside PC? There was a point 2 cm
better further along the leg.**

Because beside PC is his rule - the exiting truck goes parallel to PC, stops beside PC, and waits. The measurement was run inside that rule: among the stops where the rig actually lies alongside PC, trailer under its span, the best measured 6.48 m clear of the entering rig's whole run. The step-78 point's 6.50 m is past PC, at the turn - outside the rule. Two centimetres does not buy breaking the driver's rule, and the choice, with the 2 cm on the record, is the kind of trade a reviewer can check: the rule is the operator's, the measurement is mine, and both are written down.


**Q3: Why is "clear" defined as the
entering rig reaching STOP? Why not pull
out as soon as it is past the gate?**

Because the recorded fail is what "past the gate" looks like: the entering rig's tractor can be well down the arc while its trailer is still swinging across the driveway. Clear has to mean the whole combo is out of the shared space - tractor at STOP and trailer strung out south of the corridor along its own line, nothing left in the corridor or the swing. That condition is checkable in one pose, it is the moment the entering rig becomes a parked rig at the apron, and the sweep shows the rest of our exit then keeps at least 2.12 m from it at every timing tested. A weaker condition would re-open exactly the gap the fail measured.


**Q4: You fixed it on the first trial. Did
you actually retest until fixed, or did you
get lucky?**

The trial loop is in the code and it is honest about its order: measure first, then drive. Forty-seven candidate stops were measured against the entering rig's entire run before any driving trial - that scan is the search, and it is printed in full. The first-ranked beside-PC point then had to pass the original failing sync and a 25-sync sweep, every sync checked by the port's own checker, before the build would call it fixed - the code asserts the winner is the baked constant and would have gone to the next-ranked point, logging the failure in the trial table, if any sync had failed. One driving trial was needed because the measurement did the work. Getting it right by measuring first is the method, not luck - and the proof standard was the full sweep, not the one sync that failed.


**Q5: The fix makes the exit slower - 357
time units against the failed run's 189.
Is that acceptable?**

The 189 was not a real time - it was the time of a run that ended in a trailer-to-trailer contact; it never actually completed the exit safely. The honest comparison is with the port's D timeline, which also "finished" - by being hit. Against any run that avoids the contact, waiting beside PC until the entering rig is in is simply what the manoeuvre costs at this sync: the entering rig needs 91 steps to get in, and our rig spends 177 of its 357 waiting for exactly that. At other syncs the cost shrinks or vanishes - at offset -90 there are no waits at all. Safety bought with time, priced on the record, is the driver's own rule working as written.


## Files

- behaviour-layer-run2-stopfix.ipynb - the
  notebook. It loads the port
  (behaviour-layer-run2) and, through it,
  the Run 2 modules from the parent folder,
  so it must run in this folder, inside
  frobi-layers, with the port's folder
  beside it - in Colab, upload the whole
  frobi-layers folder.
- behaviour-layer-run2-stopfix.py - the
  twin. Notebook == .py apart from the
  `# --- CELL ---` separators.
- behaviour-layer-run2-stopfix.png - the
  corrected yard with both lines, PC
  parked, and the rig stopped at the baked
  stop beside PC; a truck rectangle at the
  exit's start, arrowed for its direction.
- README.md - this file.
- The recorded fail lives in
  ../behaviour-layer-run2/ - unchanged.
