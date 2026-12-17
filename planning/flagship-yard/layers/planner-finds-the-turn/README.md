# Planner finds the turn - Yard A

The question: can the
planner find the driver's turn from a goal that
says the cell AND the facing AND the job - not
just the cell?

## The answer, first

Yes - and the answer is not the preset. Hybrid A*
with the goal cell AND facing north finds a
54-step route, cost 556, that passes every check
(0 grass, 0 curb, worst articulation 47.5 degrees
- over the old 45, under the working 50). The job
as a waypoint sequence is 88 steps, cost 896.

But it arrives at STOP with the trailer folded
47.5 degrees. The preset (168 steps, cost 1668)
arrives with the trailer straight (0.0 degrees).
That is what the preset's extra 114 steps and
1112 cost buy: a trailer straight enough to
reverse with. Cost does not know the trailer's
state at the goal - the goal says cell and tractor
facing, and the trailer's angle at STOP is not in
it.

## Ground truth

- Yard A, a food distribution yard known to the
  driver. Whole yard 226 x 83 m, 1-m cells.
- START at the gate road (10, 35). STOP (63, 35),
  FACING NORTH (the truck reverses south from
  there). Line-up (63, 18). B7 at (63, 1).
- Lane (gate road) y 34-37. Grass is a HARD
  no-drive, curb too. Parking-lot patch (MODEL
  GUESS, his to confirm): paved cells x 60-67,
  y 38-39.
- The preset (the driver's manoeuvre): 168 steps,
  166.82 m, cost 1668, worst articulation 34.9
  degrees at step 101 (the bend's square), bottom
  arc 29.7 degrees at step 104, north turn 29.2
  degrees at step 154, grass 0, curb 0.
- Line-up: STOP straight south to (63, 18), 17
  steps, cost 170. Back-up: straight south into
  B7, 17 steps, cost 170.
- Articulation working limit 50 degrees (old 45
  shown as the fail at 47.5 degrees - show both,
  never hide the old fail).

## The three stages

| Stage | Steps | Cost | Ends | Worst artic |
|---|---|---|---|---|
| 1. Bare goal cell | 53 | 530 | E | 0.0 deg |
| 2. Facing north | 54 | 556 | N | 47.5 deg |
| 3. The job | 88 | 896 | N, then B7 | 47.5 deg |
| Preset (benchmark) | 168 | 1668 | N | 34.9 deg |
| Preset job | 202 | 2008 | N, then B7 | 34.9 deg |

### Stage 1 - the bare goal cell

Hybrid A*, goal = STOP, any heading. It finds the
lane run: 53 steps straight east along the gate
road, cost 530, ending facing EAST. Heading runs:
E 53. Combo PASS, worst articulation 0.0 degrees,
grass 0, curb 0. The goal cell does not say which
way the truck faces - and the lane run ends facing
the wrong way for the job. The line-up is a reverse
south, and a reverse needs a facing to reverse FROM.

### Stage 2 - the goal cell AND facing north

Hybrid A*, goal = STOP AND heading N. The one
change in this file: `goal_h = 2`. It finds a
54-step route, cost 556 - one step and 26 cost
more than the lane run. Heading runs: E 19, SE 12,
E 11, NE 11, N 1. The shape is a shallow dip
across the open middle of the yard: east along the
lane to (29, 35), diagonal down to (41, 23), east
to (52, 23), diagonal up to (63, 34), one step
north into STOP. It never goes to the bays. It is
12.00 m off the preset at worst (avg 4.80 m).

Every check passes: turns PASS, fold PASS,
footprint PASS, combo PASS, grass 0, curb 0.
Worst articulation 47.5 degrees at step 32, first
over the old 45 at step 20 (45.4 degrees), none
over the working 50. The 47.5 is the same figure
the old swing showed - it failed the old 45 and
passes the working 50, shown both ways.

But the arrival is the finding. At STOP the
tractor faces 90 degrees (north) and the trailer
faces 42.5 degrees: articulation 47.5 degrees.
The last arc (NE to N) folds the trailer, and
only one step of north follows it, so the trailer
never straightens out. The trailer DID straighten
on the NE diagonal (0.0 degrees from step 49 to
step 53) - the final turn folds it again. The
preset arrives at STOP with tractor 90 degrees
and trailer 90 degrees: articulation 0.0 degrees.
Its final run north is 21 m from the west leg to
STOP, the last 11 m of it straight after the
corner - and the trailer straightens out on it
before the reverse starts.

### Stage 3 - the job

The job is a waypoint sequence: STOP, then
line-up (63, 18), then B7 (63, 1). The facing leg
ends at STOP heading north, so the job can start.
Both following legs are reverses - the truck faces
north and moves south. This planner has no reverse
move, so the reverses are NOT planned: they are
the driver's straight lines, checked, not found.
Each is 17 steps, cost 170, and each checks PASS.
The line-up reverse measures 0.0 degrees worst
articulation, grass 0, curb 0 - a straight line
has no turn in it.

Job total: 54 + 17 + 17 = 88 steps, cost
556 + 170 + 170 = 896. Preset job: 202 steps,
cost 2008. The planner's job is 114 steps and
1112 cost cheaper on paper - and it arrives at
STOP with the trailer folded 47.5 degrees, so the
reverse it assumes (trailer straight) is not the
reverse it has. The preset's job costs more
because the preset does the straightening.

## Why cost doesn't know the job

The planner minimises the drive to a cell (plus a
tractor facing). It does not minimise the
trailer's angle at the goal, because the goal
never states it. The job as a waypoint sequence
does not state it either - it assumes the reverse
starts straight. The driver's preset states it by
doing it: the wide swing out to the bays and the
long straight leg north exist so the trailer is
straight at STOP. A goal that said "STOP, facing
north, trailer straight" would cost the planner
the straightening leg - that is the next change
to try, not a fix to this file.

## The checker and the fakes

The checker re-adds everything itself: start,
end, pavement, arcs, radius rule, total, facing,
job total, and the peak articulation. Six fakes,
all FAIL; three controls, all PASS.

| Fake | Lie | Checker says |
|---|---|---|
| 1. Doctored facing total | cost 566, not 556 | FAIL - measured 556 |
| 2. Doctored peak | claims 0.0 deg | FAIL - measured 47.5 deg at step 32 |
| 3. Grass-cutting route | north of the lane past the west block | FAIL - step 28, (33, 40), blocked |
| 4. Jumping route | (10, 35) to (12, 35) | FAIL - not one cell |
| 5. Lane run, facing north | ends E, claimed N | FAIL - ends facing E, not N |
| 6. Doctored job total | cost 906, not 896 | FAIL - measured 896 |

Controls: the facing route as reported PASS, the
job total as reported PASS, the preset route PASS.

## What is still a guess

- The north turn and the bottom arc geometry,
  the parking lot north of the lane at STOP,
  PC's spot, the fence line - model guesses,
  his to confirm.
- The swing block (the open pavement the dip
  crosses) is paved in this model. If part of
  it is not drivable in the real yard, the
  54-step route is not real either - and the
  preset's long way round is the only way.
- The 50-degree limit is his call, a line to
  judge against, not a wall. The old 45 is kept
  visible: the facing route's 47.5 degrees fails
  45 and passes 50.
- The bay is one cell deep in this model. The
  trailer's body inside the bay is not checked.
- RECONCILIATION NOTE (Nov 13): the comparison
  file has since baked in the bend 5 m further
  forward (E 5), so its preset is now 168 steps,
  166.82 m, cost 1668. This file pins BEND_EAST =
  0.0 and measures against the 158-step preset
  this task specified (158 steps, 156.82 m, cost
  1568). The facing route (54/556) and the job
  (88/896) do not depend on the preset - only the
  benchmark comparison does - so the finding
  stands either way, and the gap to the preset
  widens by 10 steps / 100 cost against the new
  preset (preset job 202/2008 vs planner job
  88/896).

## Q&A - this scenario

Q1. The planner found a 54-step route to STOP
facing north. Why isn't that the answer?

Because the goal only says where the tractor ends and which way it faces. It says nothing about the trailer, and the trailer arrives folded 47.5 degrees. The job after STOP is a reverse, and a reverse needs the trailer straight. The planner found the cheapest drive to a cell, not the cheapest start to a reverse.


Q2. The preset costs 1668 and the planner's route
costs 556. Is the driver wasting 1112?

No. The preset's extra cost is the straightening: the wide swing and the final run north put the trailer straight behind the tractor at STOP, 0.0 degrees. The planner's route skips the swing and arrives folded. The 1112 buys the reverse.


Q3. What would make the planner find the preset's
kind of route?

A goal that states the trailer too - STOP, facing north, trailer straight - or a cost that charges the fold at arrival. Until the goal says it, the planner will keep finding the dip, because the dip is cheaper and the checker passes it.


## Explain-back

In the notebook, after running: what the facing
adds, what the job adds, and why the cheapest
facing route arrives with the trailer folded.
One change to try, prediction first: in the facing
run, set `goal_h` to 0 (east) instead of 2. Is it
the lane run again?

## Credit

Map, preset, footprint and combo checks, Hybrid A*
- the planner comparison (Stage 2, combo). Turn
measure and peak-claim check - the checker build.
New here: the goal heading (`goal_h`), the facing
check, the job check, and the arrival articulation
(the trailer's angle at STOP).
