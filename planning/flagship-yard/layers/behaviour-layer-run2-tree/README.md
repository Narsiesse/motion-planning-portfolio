# Behaviour layer - Yard A - RUN 2
# THE DECISION TREE


Files: `behaviour-layer-run2-tree.py` (runs
standalone, loads the cooperative build),
`behaviour-layer-run2-tree.ipynb` (same code),
`behaviour-layer-run2-tree.png` (the picture).

![The decision tree build](behaviour-layer-run2-tree.png)

## His words, stated first

His words (Nov 13, 21:47): "This is a
decision tree moment. Entry driver sees a
exit driver already part way through exit -
[entry] waits for exit vehicles to go passed
gate. If exit driver sees entry driver
entering: exit driver honks with city horn,
and if entry driver does not stop, exit
driver uses highway horn and stops and gets
out to calmly communicate with entry driver.
It is in both drivers' best interest to
avoid a collision."

This build bakes that tree into the
behaviour layer and proves every branch:
at 25 encounter timings crossed with 3
entering-driver behaviours, every branch
terminates with no contact - either a
measured pass, or both rigs stopped.
75 of 75 sweep runs PASS.

## The tree

```
FOUNDATION: it is in both drivers' best
interest to avoid a collision. Every branch
below ends in a state with no contact.

ENTRY SIDE
  IF an exiting rig is already partway
  through its exit when the entering rig
  arrives
    -> the entering rig WAITS at the gate
       (the cooperative build's baked gate
       hold: entry step 0, tractor
       (92.5, 65.7), trailer (83.1, 67.7))
    -> UNTIL the exiting rig has PASSED
       THE GATE (release, defined below)
    -> then it enters.        [TERMINAL:
       measured pass - variant A]

EXIT SIDE - the entering rig comes in
anyway (the escalation ladder)
  1. SIGHT: our driver sees it entering.
  2. CITY HORN (the polite horn), fired
     the moment it starts in off the gate
     (its step 1) while our exit is in
     progress.
       -> it stops where it is; we proceed
          past its stopped pose.
          [TERMINAL: measured pass -
          variant B]
       -> it does NOT stop: fall through.
  3. HIGHWAY HORN + STOP, 2 steps after
     the city horn. The entering rig
     brakes to a stop 3 steps past the
     highway horn (its step 6). Our rig
     drives to its LAST SAFE POINT -
     searched, not assumed: the stop must
     be contact-free through the whole
     encounter AND clear of the enterer's
     full path (the worst case).
  4. WALK-OVER [TERMINAL]: both rigs
     stopped. Our driver gets out and
     calmly communicates - modelled as a
     30-time-unit stop for both rigs.
     Resolution, measured in this build:
     the entering rig backs out along its
     own entry line to the gate hold (an
     entering rig correcting itself - the
     exiting rig never reverses anywhere
     in this build), waits there, our exit
     completes on the wide line, then the
     enterer proceeds in.
                                [variant C]
```

## The release - his words, measured

The cooperative build released the waiting
enterer when our rig REACHED THE TARGET
(step 173). His words say "passed gate" -
a different, earlier release. This build
implements his:

- A rig has passed the gate when ALL of it
  has passed: every corner of our combo
  west of the gate foot's line along the
  road (gate foot at 72.66 m in the fence
  frame).
- Our combo's CENTRES are west of it from
  step 152; the whole combo - trailer tail
  included - is past from step **161**.
  The release is step 161, 12 steps before
  the target.
- Re-measured at offset 151: the enterer's
  wait falls 22 -> **10**; the price is the
  overlap window while we finish the
  endgame - the worst separation moves
  0.78 -> **0.67 m** (at t=163: our step
  163, westbound past the gate, against
  their step 2, turning in; the rigs
  diverge from there). A pass at every one
  of the 25 timings.

## Variant A - COURTEOUS

The enterer waits at the gate hold and is
released at the gate pass. Our rig never
waits. 25 of 25 PASS; worst separation
0.67 m.

| Offset | Verdict | Closest (m) @t | Their waits (coop) | Total |
|---|---|---|---|---|
| -90 | PASS | 1.21 @43 | 0 (0) | 173 |
| 0 | PASS | 0.67 @163 | 161 (173) | 252 |
| 41 | PASS | 0.67 @163 | 120 (132) | 252 |
| 51 | PASS | 0.67 @163 | 110 (122) | 252 |
| 61 | PASS | 0.67 @163 | 100 (112) | 252 |
| 71 | PASS | 0.67 @163 | 90 (102) | 252 |
| 81 | PASS | 0.67 @163 | 80 (92) | 252 |
| 91 | PASS | 0.67 @163 | 70 (82) | 252 |
| 101 | PASS | 0.67 @163 | 60 (72) | 252 |
| 111 | PASS | 0.67 @163 | 50 (62) | 252 |
| 121 | PASS | 0.67 @163 | 40 (52) | 252 |
| 131 | PASS | 0.67 @163 | 30 (42) | 252 |
| 141 | PASS | 0.67 @163 | 20 (32) | 252 |
| 151 | PASS | 0.67 @163 | 10 (22) | 252 |
| 161 | PASS | 0.67 @163 | 0 (12) | 252 |
| 171 | PASS | 0.67 @173 | 0 (2) | 262 |
| 181-261 | PASS | 0.67 @(offset+2) | 0 (0) | 272-352 |

Offset -90 is the mirror: the entering rig
is already inside, parked at STOP, before
we move; it never waits and neither rig
comes closer than 1.21 m. From offset 171
the enterer arrives after our combo is
parked at the target and passes it at
0.67 m on its way in. At 151 their entry,
port-checked on its own line: PASS - 91
drive steps, 10 waits, cost 897.

## Variant B - CITY HORN

The enterer comes in anyway. SIGHT +
CITY HORN the moment it starts in off the
gate (its step 1, tractor (93.6, 65.6),
trailer on the driveway at (84.2, 67.6))
while our exit is in progress. It stops
where it is; we proceed past - the pass
of its stopped pose measures **0.61 m**
(against our step 156) - and it resumes
at the gate-pass release. 25 of 25 PASS;
worst separation 0.61 m.

| Offset | Verdict | Closest (m) @t | Their waits | Total |
|---|---|---|---|---|
| -90 | PASS | 1.21 @43 | - | 173 |
| 0 | PASS | 0.61 @156 | 160 | 251 |
| 41 | PASS | 0.61 @156 | 119 | 251 |
| 51 | PASS | 0.61 @156 | 109 | 251 |
| 61 | PASS | 0.61 @156 | 99 | 251 |
| 71 | PASS | 0.61 @156 | 89 | 251 |
| 81 | PASS | 0.61 @156 | 79 | 251 |
| 91 | PASS | 0.61 @156 | 69 | 251 |
| 101 | PASS | 0.61 @156 | 59 | 251 |
| 111 | PASS | 0.61 @156 | 49 | 251 |
| 121 | PASS | 0.61 @156 | 39 | 251 |
| 131 | PASS | 0.61 @156 | 29 | 251 |
| 141 | PASS | 0.61 @156 | 19 | 251 |
| 151 | PASS | 0.61 @156 | 9 | 251 |
| 161 | PASS | 0.67 @163 | 0 | 252 |
| 171 | PASS | 0.67 @173 | 0 | 262 |
| 181-261 | PASS | 0.67 @(offset+2) | 0 | 272-352 |

At offsets 161 and 171 the horn fires so
late (t=162, t=172) that the enterer
resumes almost at once; the binding pass
is then our parked target, 0.67 m, as in
A. Its stopped pose at the horn clears
the post: tractor +1.19 m, trailer
+5.31 m. Their run at 151, port-checked:
PASS - 91 drive steps, 9 waits, cost 897.

## Variant C - HIGHWAY HORN + STOP +
## WALK-OVER

The enterer does not stop for the city
horn. HIGHWAY HORN 2 steps later; the
enterer brakes to a stop 3 steps past it,
at its step 6 (tractor (98.2, 64.7)). Our
rig drives to its last safe point. The
search - from the target downward,
accepting only a stop that is statically
clear of the enterer's FULL path and
contact-free through the whole modelled
ladder - finds the same answer at every
encounter timing: **the target itself
(step 173)**. The exit completes; our rig
is never inside the shared ground when
the enterer arrives there. Its stopped
pose is also clear of the enterer's full
path by 0.67 m - the worst-case test: had
the enterer not stopped at all, our
parked rig still touches nothing.

25 of 25 PASS; worst separation 0.61 m
(offset 151, the pre-horn pass at t=156,
before either horn has fired).

| Offset | Verdict | Our stop | Their stop | Closest (m) @t | Total |
|---|---|---|---|---|---|
| -90 | PASS | - | - | 1.21 @43 | 173 |
| 0-141 | PASS | 173 (target) | 6 | 0.67 @207 | 300 |
| 151 | PASS | 173 (target) | 6 | 0.61 @156 | 300 |
| 161 | PASS | 173 (target) | 6 | 0.67 @207 | 300 |
| 171 | PASS | - | - | 0.67 @173 | 262 |
| 181-261 | PASS | - | - | 0.67 @(offset+2) | 272-352 |

Offset 171 never reaches the highway
horn: the city horn fires at t=172 and we
clear out at t=173. Offsets 181+ are no
encounter - we are out before they
arrive.

The ladder in full, at offset 151 (the
sync that failed in the original port):

- t=152: CITY HORN. They roll on.
- t=154: HIGHWAY HORN. We drive to our
  last safe point; they keep coming.
- t=157: they brake to a stop at their
  step 6.
- t=173: we reach the target and stop.
  Both rigs are now stopped - the
  terminal state, which cannot collide.
- t=173-203: the WALK-OVER - 30 time
  units, both rigs stationary, the
  drivers talk.
- t=203-209: the entering rig backs out
  along its own line, 6 steps, to the
  gate hold. Every back-out step was
  checked against our stopped rig; the
  encounter's closest approach is the
  0.61 m at t=156, before the horns.
- Then: our exit is complete; the
  enterer proceeds in from the hold and
  is home at t=300. Their stopped steps
  total 46; ours 0.
- Their final entry, driven-judged
  clean and port-checked against our rig
  parked at the target: PASS - 91 drive
  steps, 0 waits, cost 897.

The back-out measured safe: at every
step the two rigs stay clear (the joint
checker runs over the whole encounter,
back-out included), and every back-out
pose clears the post (worst: tractor
+1.05 m at hold step 2, trailer +1.36 m
at hold step 6). The branch does NOT end
at both-stopped - but it passes THROUGH
both-stopped, which is the proof the
ending rests on.

The beside-PC stop (the stop fix's baked
stop, exit step 65) was available and was
NOT needed anywhere: the tree's own
stops - the gate hold, the horn stops,
the target - cover every timing. Stated
plainly, per the build's instructions.

## The headline sync, judged in full

Offset 151, all three variants, the full
driven checker set:

- Our exit (the same driven wide line in
  A, B and C): route, turn, fold all
  pass; peak articulation 24.4 degrees;
  post +0.19 m tractor / +0.04 m trailer
  by the post run's scanner (see the
  post finding below for the
  boundary-true re-measure); no corner
  past the true 7.0 m road-edge line;
  the named raster-seam contacts (grass
  3, curb 5) are the wide line's own
  record from the cooperative build,
  unchanged.
- Their entry in A and B, and their
  final entry in C: route, turn, fold
  all pass; peak 29.2 degrees; every
  judge clean; the jog scan -5.20 m
  tractor / -2.88 m trailer (well clear).

## The post, boundary-true - a finding

This is the first build to post-judge
the ENTRY, and the first to re-measure
the exit's post numbers with the port's
boundary-true helper (checked against
ray casting at the binding poses - they
agree):

- The ENTERING trailer's sweep covers
  the post point on the turn-in, steps
  19-21: at step 20 the point sits
  0.64 m inside the trailer rectangle
  (disc-cleared -0.94 m). Its tractor
  clears by +1.05 m.
- OUR exit's trailer clears the post
  POINT by 0.20 m; the 0.30 m disc
  overlaps the swept rectangle by
  0.10 m (tractor: the disc overlaps by
  0.02 m, steps 143/145 on the wide
  line).
- The post run's own scanner recorded
  +0.19 / +0.04 for the exit. It tests
  a diagonal kite, not the rectangle,
  and overstates clearance near an
  edge. The boundary-true numbers are
  the ones above.

Neither fact moves the tree - the
encounter is rig against rig, and the
tree's own stopped poses all clear the
post (gate hold +2.10 / +6.35; city-horn
stop +1.19 / +5.31; highway-horn stop
+1.19 / +1.36). The lines are inherited
from earlier builds; this build reports
the finding and does not retune them.
It sits comfortably with his ground
truth that the post carries clip scrapes
from trailers: in the model, both lines
thread the trailer close past it - the
entry's turn-in closest of all.

## Robustness - the rig that stops for
## NEITHER horn

Stated plainly: that rig is outside the
tree - the horns ARE the tree. What was
measured anyway:

- If both rigs simply drove on, they
  would meet at offsets 111, 121, 131,
  141, 151. At the other ten encounter
  timings, even driving on never meets:
  the rigs are never in the shared
  ground together.
- The meeting, at offset 151: separation
  1.07 m (t=161), 0.62 (t=162), 0.29
  (t=163), 0.00 (t=164-165), 0.69
  (t=166). The two trailers swing into
  the gate ground in the same few steps -
  a closing window, not a wall. The
  original port's recorded fail is this
  meeting with our rig stopped INSIDE
  it.
- At offsets 111 and 121 a stop exists
  even against the never-stopping rig:
  step 131, on the top leg before the
  descent into the shared ground
  (static margin 0.29 m - thin, and
  named as thin).
- At offsets 131, 141, 151, by the time
  the highway horn sounds we are already
  in the shared ground: poses 132-167 of
  our line each touch SOME pose of a
  full unstopped entry, no stopped pose
  ahead of us is clear of it, and the
  beside-PC stop is behind us. What the
  ladder relies on at those timings is
  rung 3's own model - the entering rig
  DOES stop for the highway horn - and
  against that rig the target is a safe
  stop at every timing, its stopped pose
  also clear of the full path (0.67 m).
  The guarantee of this build is the
  tree's, no wider. It is not hidden.

## Regression and fakes

Scenarios A, B, C re-run with the
original port's own runner, untouched:

- A: PASS, 0 waits (port: PASS, 0 waits).
- B: PASS, 5 waits at the gate (port:
  PASS, 5 waits).
- C: PASS, 5 waits, person never closer
  than 0.58 m (port: PASS, 5 waits,
  0.58 m).

Fakes - all FAIL, as designed:

- A doctored total for variant A at
  offset 151: FAIL - reported 1717,
  measured 1707.
- The port's recorded D timeline
  (wait-where-you-stand): FAIL at t=165,
  trailer contact. Kept data, still
  caught.
- A fresh NO-TREE D - no gate wait, no
  horns, the enterer just comes and our
  rig waits where it stands under the
  port's one-step tree: FAIL at t=165.
  Without the tree the meeting still
  happens; the tree is what prevents it.

## Limits

- The horn timings are stated constants,
  chosen small and named: the city horn
  fires at the enterer's step 1 (the
  first step that says "entering" - one
  step in off the gate, trailer still on
  the driveway); the highway horn 2 steps
  later; the enterer brakes to a stop 3
  steps past it; the walk-over talk is
  30 time units. They are modelling
  choices, not measurements of real
  drivers.
- One rig, one step per time unit, on
  the baked lines - the same discipline
  as the port, the stop fix and the
  cooperative build. No speeds, no
  braking curves.
- The enterer's poses join two trailer
  models at entry step 10 (before it,
  the trailer rides fence-parallel on the
  driveway behind the waiting pose;
  from it, the follow model of the entry
  line). Their centres differ by 0.45 m
  at the switch - a named modelling
  seam, inherited from the cooperative
  build.
- The never-stop boundary above: at
  offsets 131/141/151 the ladder's
  safety rests on the highway horn
  working. Not a branch; a boundary,
  measured and stated.
- Both lines are inherited and were not
  retuned: the wide line's named
  raster-seam contacts and the post
  findings stand as recorded.
- Articulation peaks are reported as
  measured against the 50-degree line,
  a line to judge against, not a wall:
  ours 24.4 degrees, theirs 29.2.

## The driver's note — this tree is driver practice, written down (Nov 14)

Nothing in the ladder came from a textbook. It is what drivers
actually do, in his words: the entry driver waits for an exit
vehicle to pass the gate; if he is caught entering, the city
horn; if that does not stop him, the highway horn; then both
stop and the exit driver gets out and calmly talks to him. The
foundation is a fact of the yard, not a rule of the code: no
driver wants a collision. Graded 75 of 75 across three variants
(courteous, city horn, full ladder). The tree's limit is stated
as plainly as its passes: a driver who stops for neither horn is
outside the tree — there, the ladder rests on its foundation.

## Defence Q&A

Worked answers, in bold italics.

**Q1: The cooperative build already solved
Scenario D. What does the tree add?**

The cooperative build assumed the other driver cooperates - it only tested the courteous branch. The tree is what the drivers actually described: courtesy first, then an escalation for the driver who does not cooperate. If the enterer waits, that is variant A. If he comes in anyway, there is a polite signal - the city horn - and a measured branch where he stops and we pass, variant B. If he ignores that too, there is the highway horn, our stop, and the walk-over, variant C. Each branch was run at 25 timings and each ends the same way: a measured pass, or both rigs stopped. The tree also replaces the cooperative build's release with the driver's own words - passed the gate, not reached the target - and re-measures the pass that change creates.


**Q2: Why release the waiting enterer at
the gate pass (step 161) instead of when
you reach the target (step 173)?**

Because that is the rule as the driver stated it: entry waits for the exit vehicle to go passed the gate. Passed means all of it - I defined it as every corner of our combo west of the gate line, which happens at step 161; the centres alone are past at 152, but a trailer tail still east of the gate is not passed in any sense a driver would accept. The change was then measured, not assumed: the enterer's wait at the headline timing falls from 22 to 10, and the price is an overlap window while we finish the endgame, where the worst separation moves from 0.78 to 0.67 metres. Still a clean pass at all 25 timings - his rule costs a tenth of a metre and buys the enterer twelve steps.


**Q3: Your "last safe point" turned out to
be the target - the end of the exit. Is
that a real stop, or just finishing?**

It is a real result of the search, and the search is the evidence: it tested stop points from the target downward and accepted only one that is clear of the entering rig's entire path and contact-free through the whole encounter. The target passed both tests at every timing - statically it sits 0.67 metres clear of every pose of the full entry, so even in the worst case, where the enterer never stops at all, our parked rig touches nothing. The stops a driver might expect - somewhere in the gate ground - are exactly the ones that fail: steps 132 to 167 of our line each touch some pose of the entry, which is the original failure all over again, waiting inside the swing. The safe move is to clear the shared ground, and the measurement says so.


**Q4: Variant C has a rig reversing. The
standing rule says no reversing - is this
a contradiction?**

No, and the build keeps the two apart carefully. The no-reverse rule is about the exit: the exiting rig never reverses anywhere in this build - its timeline is forward-only at every timing, and the checker enforces it. The back-out belongs to the entering rig, correcting its own mistake after both drivers have talked: six steps back along the exact line it drove in on, at walking pace, to the gate hold it should have waited at. It was measured like everything else - checked against our stopped rig at every step, and clear of the post at every pose. And the branch does not depend on it for safety: before the back-out starts, both rigs are already stopped, which is the terminal proof. The back-out is the resolution, not the safety case.


**Q5: Your own robustness section says a
driver who ignores both horns can still
hit you at three timings. So the tree
does not guarantee safety, does it?**

It guarantees exactly what it claims, and the claim is written down: every branch of the tree - courteous, city horn, highway horn - terminates with no contact, and that is proven at 25 timings each, 75 of 75. A driver who stops for neither horn is not a branch of the tree; he is outside the model of how the yard works, the same way a driver who aims at you is. What I did was measure that outside case instead of hiding it: if both rigs drove on blindly they would meet at five timings; at two of them a safe stop still exists; at three, once we are in the shared ground, none does - and the file says so in numbers. The honest boundary is part of the work. In the real yard the last rung is a person standing between the rigs talking, which is rather harder to ignore than a horn.


**Q6: Did the beside-PC stop from the
stop fix get used anywhere?**

No - and that is a result, not an omission. The stop fix solved the encounter by giving our rig a designed place to hide. The tree solves it earlier: the enterer waits at the gate, or stops at a horn, or both rigs stop and talk, and in the worst branch our safe point is the target, past the conflict entirely. The beside-PC stop stayed available the whole build as a fallback layer and the measurements never needed it. Two different mechanisms for the same regular problem now sit side by side in the project - wait it out beside the parked combo, or run the drivers' tree - and a reviewer can compare what each one costs.


## BT version (Nov 14)

This tree also exists as a Behaviour
Tree, built by backward chaining from
the goal condition "Gate passage with no
contact" (Ögren's method): one tree,
ticked once per time unit, with a
Fallback trying courtesy, city horn and
the highway ladder in that order. The
three variants above become three
dispositions of the simulated entry
driver. Graded by this build's own
`evaluate()`: 25/25 PASS in all three,
worst separations 0.67 / 0.61 / 0.61 m,
traces identical at 74 of 75 offsets
(the one difference, variant C at
offset 161, is named in its README).
Files: `bt-backward-chained.py`,
`bt-tree-diagram.png`,
`BT-backward-chained-README.md`.

## Exit-driver instalment (Nov 15)

The exit driver's side of the tree has begun — instalment 1
is the pre-move situational-awareness check at the bay door
(gate / fence trailer-tip / property entrance; wait, wait,
proceed, or begin). Recorded in
`exit-driver-instalment-nov15.md` in this folder. Recorded,
not coded — the tree is still being given.
