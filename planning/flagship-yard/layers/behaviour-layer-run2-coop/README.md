# Behaviour layer - Yard A - RUN 2
# COOPERATIVE ENCOUNTER

## His principle, stated first

His words (Nov 13, 21:26): "Exit path can go
wider too. I see a slight jog on exit - this
a flaw too. The cheapest path is not safest,
so we add a penalty to hit an obstacle or a
hard not hit rule. I go with hard no and wait
rule. Experienced drivers would not allow
this to happen. They would communicate with
honks or speak to each other. The entry combo
would wait at gate and not enter, and the
exit drive would go wider knowing a truck was
at the gate. This is not an edge case but a
regular issue to show and solve 100%."

The rule, as built here:

- HARD NO-HIT. Obstacles are never priced.
  There is no cost at which touching
  something becomes acceptable - the post,
  the fence lines, the grass and curb, and
  the other rig are hard, full stop.
- WAIT RULE. Conflicts between rigs resolve
  by waiting, not by squeezing past.
- COMMUNICATION = both rigs know at
  decision time. In the model, the honks /
  a word between drivers is yard-level
  awareness at the start: each rig's
  decision is taken knowing the other is
  there. The entering rig waits at the gate;
  the exiting rig takes the wide line
  knowing a truck is at the gate.
- One in, one out at this yard is REGULAR
  OPERATIONS - not an edge case. The
  encounter is designed and solved the way
  experienced drivers actually run it.

This folder is a fresh build on top of two
stands that are NOT touched: the port
(behaviour-layer-run2 - its recorded
Scenario D fail stands exactly as written)
and the stop fix (behaviour-layer-run2-
stopfix - the baked beside-PC stop stands
as its answer to the same problem). Nothing
in either folder, and no Run 1 or Run 2
file, is modified. F7-6 remains the standard
exit line; the wide line below is the
ENCOUNTER line, used when a rig is at the
gate.

## Part 1 - the jog, named before it is fixed

He saw a slight jog in the exit line in the
picture. Measured on F7-6's smoothed line,
heading step by step - THE jog:

- Steps 114-121, on the north-west leg. The
  leg runs at 135 deg, except steps 114-121:
  135 -> 127.5 -> 112.5 -> 97.5 -> 90 ->
  97.5 -> 112.5 -> 127.5 -> 135. The line
  turns RIGHT 45.0 deg to due north (step
  117 at (120.50, 55.03)), then LEFT 45.0
  deg back to 135 (step 121 at
  (118.76, 58.24)).
- Sideways step against the direct NW
  chord: 1.05 m, worst at step 120,
  (119.5, 57.5).
- Cause: the spine vertices (120.5, 53.5)
  -> (120.5, 56.5) - the cell staircase
  stepped NW, then due NORTH for 3.0 m,
  then NW again, around the (120, 56)
  waypoint. The two corners turn opposite
  ways, so the staircase merge (which only
  merges same-sign pairs) leaves the S in,
  and the fillet rounds it. A dogleg that
  serves no turn.

Ranked lesser artefacts, same scan (F7-6
has 5 heading-reversal pairs in total):

- The pull-out (steps 10-19): heading
  90 -> 45 -> 90 deg - the real 3 m east
  shift at the staircase vertex (66.5,
  15.5) is taken as an S, not one diagonal.
- Inside the gate turn (steps 132-140):
  the turn overshoots to 169.6 deg at step
  133, then corrects -15.1 deg back to
  154.5 deg before settling - the pass
  spine points and the fillet fighting, in
  miniature.

This flaw is recorded here and in the
results document; the standard line keeps
it (F7-6 is not edited). The wide line is
built from continuous waypoints - no cells,
no staircase - and its heading trace is
scanned with the same detector as proof.

## Part 2 - the wide exit line

Same job as F7-6 (bay -> gate -> past the
post -> the target 100 ft out), same shape
family, taking the room the yard actually
offers. Construction: a continuous waypoint
spine - (63.5, 1.5) -> (63.5, 13.0) ->
(70.0, 27.0) -> (129.5, 27.0) -> (129.5,
45.0) -> (120.5, 56.5) - with ONE fillet
radius (R 12) throughout, and F7-6's own
endgame tail (swerve, early, pass, settle,
target) appended unchanged, as recorded.
The width comes from the bottom leg riding
at y = 27.0 and the single generous radius;
the east leg stays at F7-6's x = 129.5.

Trials: a 27-run grid (bottom-leg height
27.0 / 28.5 / 30.0 x east leg 129.5 / 131.0
/ 132.5 x radius 8 / 10 / 12). At 132.5
every line cuts into the car-park patch
(penetration 0.90-1.55 m); at 131.0 most
graze it and the few that clear it win
nothing - clearance binds at the bottom
leg and at the mirror case, not the east
leg. Six finalists measured in full: the
"rise" spines (bottom leg climbing as it
goes east) LOSE docked-trailer clearance -
the trailer dips across the rise - and each
carries a heading wiggle; the flat legs
gain clearance with height. Part 3's
mirror case then caps the height.

Side by side (standard F7-6 / wide):

| measure | F7-6 | wide |
|---|---|---|
| steps | 180 | 173 |
| length | 174.12 m | 170.75 m |
| cost | 1741 | 1707 |
| peak articulation | 44.9 deg | 24.4 deg |
| post, tractor | +0.14 m | +0.19 m |
| post, trailer | +0.04 m | +0.04 m |
| corners past the 7.0 m road edge | 0 | 0 |
| raster-seam contacts (named) | grass 4, curb 4 | grass 3, curb 5 |
| heading trace | the jog (Part 1) | 0 reversal pairs - jog gone |

Minimum clearances, both rig rectangles,
corner to obstacle (building measured over
steps >= 40; before that the rig is in the
bay):

- Parked combo: 13.44 m -> 13.31 m -
  unchanged in practice; it binds on the
  shared top geometry and was already
  metres of air.
- Island: 5.58 m -> 5.58 m - unchanged;
  binds on the shared endgame.
- Docked trailers: 2.23 m -> 3.46 m -
  widened by half again.
- Building: 11.20 m -> 14.24 m - widened.

Honest reading: the wide line's gains are
where the yard was tight (docked trailers,
building, the fold peak); where F7-6
already had metres of air, the wide line
has the same air. The 50 deg articulation
line is a line to judge, not a wall - both
peaks are reported as measured.

## Part 3 - the cooperative encounter

Scenario D, one in one out, rebuilt the way
experienced drivers run it. Both decisions
are taken at the start, with yard-level
awareness (the model's honks / a word
between drivers).

THE GATE HOLD (entering rig). It stops at
the gate and does not enter while an exit
is coming out. The hold position was chosen
by measurement over the entry line's first
four poses: for each, both rectangles'
corner offsets from the fence line (the
corridor runs 0 to 8.2 m; the median and
the post sit at 4.29 m; the entry lane is
the south half), its clearance from the
post, and its separation from a combo
passing on the standard line and on the
wide line.

| candidate | offsets, both rects | post | sep, standard | sep, wide |
|---|---|---|---|---|
| entry step 0 | -0.40..3.02 m | +2.10 m | 0.77 m | 0.78 m |
| entry step 1 | -0.23..3.19 m | +1.19 m | 0.60 m | 0.61 m |
| entry step 2 | +0.11..2.95 m | +1.05 m | 0.55 m | 0.56 m |
| entry step 3 | +0.26..2.80 m | +1.19 m | 0.55 m | 0.56 m |

BAKED: entry step 0 - tractor (92.5, 65.7),
heading -3.0 deg; trailer centre (83.1,
67.7), still out on the driveway,
fence-parallel, because a rig waiting at
the gate has its trailer on the driveway -
the gate straddle the post run named. Per
rectangle: the trailer's corners sit
0.04..2.58 m off the fence line, fully in
the entry lane; one tractor corner reads
-0.40 m at the gate mouth itself, where
the fence has ended - the same straddle
the settled entry carries at its own first
pose. The hold clears the post by +2.10 m
(far outside its swing concern), and the
exiting combo passes it at 0.78 m on the
wide line (0.77 m on the standard line) -
two lanes, two rigs, air between them at
every step. It waits until the exiting rig
has fully cleared out (reached the target),
then proceeds on the tuned entry line to
STOP - checked as its own timeline: PASS,
91 drive steps, 22 waits at the failing
sync, cost 897; closest to our rig standing
at the target: 0.87 m.

THE EXITING RIG takes the wide line, as
drawn - it does not stop. THE BESIDE-PC
STOP IS NOT USED in this version: under
the wait rule, the conflict windows are the
gate pass and the already-inside rig, and
position - the hold at the gate, the wide
line - settles both. Had any sync made
contact, the stop was the next layer to add
for that case; none did.

THE ORIGINAL FAILING SYNC (offset 151,
cooperative rules): PASS. Our rig: 0 waits,
173 drive steps, total time 173, cost 1707;
closest to the entering rig 0.78 m. Their
rig holds at the gate from t=151 to our
finish at t=173 (22 waits), then drives in.
Driven judges clean on both sides (ours:
peak 24.4 deg, post +0.19 / +0.04, 0
corners past the 7.0 m edge; theirs: peak
29.2 deg, all contacts 0).

THE RETEST - 25 syncs, solved 100%. The
stop fix's sweep: offsets -90, 0, and every
10 from 41 to 261, the encounter evaluated
at both rigs' starts.

| offset | verdict | closest |
|---|---|---|
| -90 | PASS | 1.21 m |
| 0 | PASS | 0.78 m |
| 41 | PASS | 0.78 m |
| 51 | PASS | 0.78 m |
| 61 | PASS | 0.78 m |
| 71 | PASS | 0.78 m |
| 81 | PASS | 0.78 m |
| 91 | PASS | 0.78 m |
| 101 | PASS | 0.78 m |
| 111 | PASS | 0.78 m |
| 121 | PASS | 0.78 m |
| 131 | PASS | 0.78 m |
| 141 | PASS | 0.78 m |
| 151 | PASS | 0.78 m |
| 161 | PASS | 0.87 m |
| 171 | PASS | 0.87 m |
| 181-261 (9 syncs) | PASS | no encounter - it arrives after we are out |

25 of 25 PASS. Worst sync: offset 0,
closest 0.78 m - the entering rig at the
gate from the very start, our combo passing
it on the driveway: the two-lane pass
itself, with air at every step. Our rig
waits 0 times in every sync.

THE MIRROR COURTESY (offset -90): the
entering rig is already inside, parked at
STOP, while ours exits - the reverse
courtesy. PASS, closest 1.21 m: our bottom
leg passes south of its parked trailer's
tail (its tail reaches to about (75.5,
30)). THE HEIGHT CHECK is what fixes the
wide line's height: the higher legs that
look better against the docked trailers
(flat 28.5: 4.66 m; flat 30.0: 5.11 m) both
FAIL this mirror sync - contact at t=29.
The baked leg at 27.0 passes the parked
tail at 1.21 m and still widens the docked
clearance by half again.

ABLATIONS - what actually solves it (same
sync, offset 151):

- Gate hold + STANDARD line: PASS, closest
  0.77 m. The wait alone solves the failing
  sync.
- Wide line + NO hold (the port's tree, one
  step at a time): FAIL - contact at t=165;
  the tree waits 5 times and it is not
  enough. Width alone does not solve it.
- Reading them: THE WAIT IS WHAT SOLVES THE
  ENCOUNTER; THE WIDTH IS THE MARGIN.
  Together - hold + wide - the sweep is 25
  for 25, with the widest air the yard
  offers.

## Regression and fakes

Regression, run through the port's own
runner, untouched - identical to the port,
line for line:

- A (all clear, entry): PASS, 0 waits,
  cost 897.
- B (PC on the road, entry): PASS, 5 waits
  at the gate, cost 897.
- C (person at the apron, entry): PASS,
  5 waits, person never closer than
  0.58 m, cost 897.

Fakes - all FAIL, as designed:

- Doctored total on the cooperative D:
  reported 1717, measured 1707 - FAIL.
- The port's recorded wait-where-you-stand
  D timeline, replayed: FAIL at t=165.
  The fail stays live data in this build
  too.
- A fresh NON-COOPERATIVE D - the entering
  rig does not hold, ours on the standard
  line under the port's tree: FAIL at
  t=165. Without the wait rule, the
  conflict is still there; the cooperative
  rules are what solve it.

## Limits

- Both decisions are taken at the start,
  with perfect yard-level awareness. That
  is the model's form of the honks / a word
  between drivers; a rig that arrives
  unannounced mid-exit is the stop fix's
  world, and its beside-PC stop remains
  the recorded answer there.
- The entering rig's trailer at the hold is
  placed a measured lag behind its tractor,
  along the driveway, because a waiting
  rig's trailer is out on the driveway; the
  entry line's own following model does not
  run backwards out of the gate.
- The hold's release is our rig reaching
  the target (fully out). A release at the
  gate itself would start their entry
  earlier; it was not needed for any sync
  and was not built.
- One in, one out only. Two rigs moving
  inside the yard at once is a bigger
  problem and is not claimed here.
- Separations are rectangle-to-rectangle
  distances in the model's metres, between
  the two combos; mirrors, swing past the
  rectangles, and driver judgement in the
  moment are the real world's margin on
  top of them.

## The driver's note — why obstacles carry no price in this layer (Nov 14)

The sprint Colabs priced the grass — a learning exercise in cost:
raise the price and the planner goes around. This layer removes
the price entirely, on his ruling. A price can always be PAID by
a route that is cheap enough elsewhere, so a priced obstacle is a
suggestion; at the gate, with a second rig in the shared ground,
a suggestion is not good enough. Obstacles here are prohibited,
and conflicts resolve by waiting. The ablations grade the choice:
gate hold + standard line passes at 0.77 m — the WAIT is what
solves it. The wide line with no hold still fails at t=165 —
width alone is only margin.

## Defence Q&A

Worked answers, in bold italics.

**Q1: The stop fix already solved Scenario
D. What does this version add?**

It solves the same encounter the way the drivers themselves solve it - by agreement, not by one rig hiding. In the stop fix, only our rig behaves: it stops beside PC and waits, and the entering rig drives in regardless. Here both rigs behave: the entering rig waits at the gate and does not enter, and ours takes the wide line knowing a truck is at the gate. The proof is also stronger in one way and weaker in another, and the file says both: the cooperative run's worst separation is 0.78 m against the stop fix's 2.12 m - the gate pass is closer than the beside-PC wait - but it passes all 25 syncs with our rig never stopping at all, because the conflict is removed at its source instead of waited out beside it. Two recorded solutions to one regular problem, with different mechanisms; a reviewer can compare them.


**Q2: Why is the entering rig's wait at
step 0 of its line - right at the gate -
and not further out?**

Because that is where a driver waits: at the gate, in his own lane, where he can see and be seen - not back down the road. The measurement backs the instinct: step 0 is the best of the four candidate poses on every count that matters - it clears the post by +2.10 m, and the passing combo keeps 0.78 m from it, more than any deeper pose (0.55-0.61 m), because deeper in, the entering trailer's lag swings it toward the gate arc where our trailer passes. Its own trailer sits fully in the entry lane at 0.04 to 2.58 m off the fence line; the one corner reading -0.40 m is the tractor at the gate mouth, where the fence has ended - the gate straddle the settled entry already carries.


**Q3: The higher wide lines clear the
docked trailers by more. Why is the baked
line the lowest of the three?**

Because of the mirror. Clearance against the docked trailers is measured against a parked row - but the same leg also has to pass the entering rig when it is already inside, parked at STOP, and its trailer's tail reaches down to about (75.5, 30). The 28.5 and 30.0 legs run into that tail - both fail the mirror sync at t=29. The 27.0 leg passes it at 1.21 m. The binding case for the height was never the docked row; it was the other driver, which is the point of the whole scenario: the line is sized by the encounter, not by the furniture.


**Q4: Your ablation says the hold alone
passes on the standard line. So why build
the wide line at all?**

Because passing is not the whole job. The hold solves the conflict; the wide line is what the driver actually does with the knowledge - he goes wider, knowing a truck is at the gate - and the numbers show what the width buys: the fold peak falls from 44.9 to 24.4 degrees, the docked-trailer clearance grows from 2.23 to 3.46 m, the post's tractor margin from +0.14 to +0.19 m, and the jog the driver spotted is gone. If the hold were ever late or the other rig rolled a metre, the margin is what is left. The build keeps the two contributions separate on purpose: the wait is the mechanism, the width is the margin, and the ablation table is the evidence for which is which.


**Q5: Both rigs "know" at the start. Isn't
that assuming away the hard part?**

It is modelling the communication, not assuming away the encounter. The ground truth from the yard is that experienced drivers do communicate - honks, a word - and the entering rig waiting at the gate is what that looks like as behaviour. What the model does not assume is the geometry: the hold position, the passing separation and the release are all measured, and the sweep tests 25 timings, including the rig already inside and the rig arriving before we start. The case with no communication is not hidden either - it is the non-cooperative fake, it still fails at t=165, and the stop fix stands as the recorded answer for a rig that comes in unannounced. The claim is narrow and it is the driver's own: with communication, this is a solved, regular manoeuvre.


**Q6: You call the jog a flaw in a line
you settled and reported as done. Which is
it?**

Both, and the record shows the order: the flaw was named and measured first, in this build, before any fix - steps 114-121, 45 degrees out and back, 1.05 m sideways, caused by the staircase's 3 m north tread at the (120, 56) waypoint. The settled line was never edited to hide it: F7-6 still carries the jog, and it still passes every hard judge - the jog costs smoothness, not clearance, which is why it survived the settling. The fix is a separate line built for the encounter, the way the yard's builds have always worked: the old line stands as the record, the new line is the answer, and the flaw is written in both READMEs.


