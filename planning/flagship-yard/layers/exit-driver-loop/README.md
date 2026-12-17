# Exit — the driver's loop — Yard A

Not run by him yet. The driver's way out,
as he drew it on Nov 13: from B7, a big loop — up the east side of the
yard, around the top, then west along the gate road to the black dot at
the exit gate on the left side. This notebook adds that loop to the
build: its cost, and the full chain — request, planner, callback,
follower, unit.

**The loop is a preset, not a planner route.** The driver drew it; the
code measures it. The planner's cheapest route is measured beside it,
not instead of it.

## Ground truth — his drawing, Nov 13

His exit showing: the black dot is the end target at the exit gate, on
the left side. The blue mark is B7. The red line is his usual exit path
— a big loop: from B7 up the east side of the yard, around the top,
then west along the gate road to the black dot.

The loop preset runs through these waypoints:

- B7 (63, 1) -> (100, 8) -> (150, 20) -> (170, 32) -> (120, 36)
  -> (0, 36) black dot

**Every waypoint is an ESTIMATE read from his drawing — his to correct,
never presented as measured.** The path between them is built with
8-direction steps, and its cost is re-added by hand in the checker.

## Ground truth — the bay front is parking lot, not grass

Nov 13, 12:50, his words, looking at the map image: in front of B7
there is a LOT of open parking space — no grass, just empty parking lot
space in the yard. The loop's waypoints along the bay front and the
area in front of B7 are on pavement, not grass. **The model already
treats that area as pavement, so no change to the path.** Stated here
so the ground truth is on the record.

## Known, deferred — the STOP offset

Nov 13, 01:32, his ground truth: the real STOP sits ~15–20 m further
west, in the deeper parking lot in front of the bays. The model is NOT
to scale in that dimension. **Fix DEFERRED by him — deal with it later,
no rebuild now.** The loop in this notebook starts at B7 and ends at
the black dot, so the STOP offset does not change its numbers — but it
is noted here so it is not lost when the STOP geometry is revisited.

## The chain

1. **Path request.** Start B7, end black dot (0, 36), and a CALLBACK —
   "call me back when the route is ready". The request manager does one
   path at a time and keeps the rest waiting in a queue. The request is
   a small piece of data with the three parts named: start, end,
   callback.
2. **Planner.** A* finds the CHEAPEST route B7 -> black dot on the same
   grid.
3. **Callback fires.** "Route ready", with the planner's route. The
   output states plainly what the callback delivered.
4. **Compare.** The driver's loop cost against the planner's cheapest
   route cost — steps and cost for both, and the gap.
5. **Follower + unit.** The follower drives the DRIVER'S LOOP — the
   route that actually happens — with the unit (the truck) following
   it. Look-ahead 2, a small push (0.2 m north, same as the Layers 3/4
   convention).

## Verified run results

GetDistance checks: 3 across, 1 up = 34; 2 across, 2 up = 28.

**The loop:** 277 steps, cost 2910.

- Pull out of the bay: steps 0 to 37
- North-east up the apron: steps 37 to 87
- Up the east side: steps 87 to 107
- Turn onto the gate road: steps 107 to 157
- West along the gate road: steps 157 to 277

**A* cheapest, B7 -> black dot:** 63 steps, cost 770 — 35 diagonal
steps north-west from (63, 1) to (28, 36), then 28 straight steps west
along the gate road to (0, 36). That is the finding the task expected:
A* cuts diagonally across the open apron, because every diagonal cell
there is pavement. The cheapest cells, not a drivable shape.

**Gap: 214 steps, cost 2140.** The loop costs more. What it buys is
in the finding below.

**Entry check (second request in the queue):** START (10, 35) -> STOP
(63, 35): 53 steps, cost 530 — the lane run, from the comparison. The
manager ran both requests one at a time, and both callbacks fired.

**Follower, look-ahead 2, on the loop:** 306 steps taken, reached the
black dot YES, final error 0.27 m. Biggest error **7.37 m, at step 127**,
at (173.18, 40.25), nearest plan point 110 — the turn onto the gate
road.

Error every 20 steps: 0: 0.00, 20: 0.48, 40: 0.04, 60: 0.65,
80: 0.37, 100: 0.18, 120: 2.22, 140: 0.63, 160: 0.33, 180: 0.40,
200: 0.48, 220: 0.37, 240: 0.44, 260: 0.33, 280: 0.41, 300: 0.49.

**Why the biggest error sits at the top corner — a finding, not a
bug in the run.** The grid path turns about 104 degrees in ONE step at
(170, 32): the loop comes up the east side heading north-east and
leaves heading west. The follower steers at most 17 degrees per step,
so it cannot swing round in one step — it overshoots north onto the
paved shoulder (y 38–42) while it turns, then steers back down to the
plan and recovers (error 2.22 m at step 120, 0.63 m at step 140). The
overshoot stays on pavement: 0 grass, 0 curb. The real driver rounds
that corner over many steps — an arc, like the bend fix. Rounding the
loop's top corner into an arc is future work, not this build. The
follower took 306 steps against the plan's 277 — 29 extra steps, the
overshoot and the recovery.

**Checker:**

- Driver loop: route check PASS
- A* cheapest: route check PASS
- Look-ahead 2: tracking check PASS — every reported error matches
  when measured again
- Look-ahead 2: pavement — grass 0, curb 0

**Fakes — all FAIL, as they must:**

- Doctored total: FAIL — total 2900 claimed, measured 2910
- Jumping route: FAIL — step 100 jumps from (162, 32) to (127, 36),
  not one cell
- Doctored biggest error: FAIL — step 127 reported 0.00, measured
  7.37

## The finding

The loop costs more, and the extra cost buys the west-facing gate
approach: the truck joins the gate road heading west with the trailer
straight behind it and leaves on the far lane, with no standing
90-degree turn on the spot. A*'s route is cheaper because it moves
cells — it has no heading and no trailer in the plan.

**Open question:** Hybrid A* found NO drivable exit from STOP
(exit-optimizer build), because the goal was a cell, not a cell plus a
facing plus a job. The loop is the facing and the job made visible —
and the model cannot yet explain it. What would the goal have to say
for a planner to find the loop on its own?

## Defense — how he defends these choices to a senior MPE

Worked answers to the questions a senior engineer would ask.

**(a) Why the exit is a preset (the driver's loop) and not a planner
route:**

The planners were given the same goal and they did not find the loop. A* found the cheapest cells — a diagonal across the open apron, 63 steps, cost 770 — and Hybrid found no drivable exit at all. The loop is the driver's job: pull out of the bay, swing wide, join the gate road heading west, and leave on the far lane. No planner in this build can say that job, because the goal is a cell and the loop is a cell plus a facing plus a job. So the loop is written down as a preset first, measured, and the planners are judged against it. When a planner can find it, the preset retires.


**(b) Why the callback chain (request -> planner -> callback ->
follower) instead of calling the planner and waiting:**

Calling the planner and waiting blocks everything on the slowest planner. The request is data — start, end, and a callback — the manager works the queue one path at a time, and the callback fires when the route is ready. While the planner works, the truck waits at the bay instead of standing in the planner's way, and the system can queue the exit behind the entry instead of handling one call at a time. It is also how the real system works: the request manager does one path at a time and calls back when it is ready.


**(c) Why the follower drives the driver's loop and not the planner's
cheapest route:**

Because the planner's route is the route that happens on paper, and the loop is the route that happens in the yard. A*'s diagonal crosses the open apron as a point; the truck pulls out of the bay facing north with a trailer behind it and cannot take that diagonal. The follower's job is to drive what the driver drives and measure how far it drifts — not to drive the cheapest cells and pretend the combo follows. If the follower drove A*'s route, the error would measure a route no truck ever takes.


**(d) Why the loop costs more and why that cost is worth paying (the
west-facing gate approach, no standing turn):**

The loop is 277 steps and cost 2910 against A*'s 63 and 770 — 214 steps and 2140 cost more. The extra cost buys the west-facing gate approach: the truck joins the gate road heading west with the trailer straight behind it and leaves on the far lane, with no standing 90-degree turn on the spot. A* arrives at the gate cheaper, but its arrival is a point's arrival — it says nothing about the facing or the trailer. The loop's cost is the cost of the job, not waste: the driver pays it every time because the alternative — a standing turn at the gate, or a diagonal across the apron with a trailer — is not a manoeuvre the combo can do.


## The One Question — answered for THIS Colab

**The bounded problem:** the exit from B7 to the black dot at the
gate — what does the driver's loop cost, and can the full chain
(request -> planner -> callback -> follower) carry it?

**The change he made:** the loop preset, from his drawing, plus the
callback chain carrying it — the request as data, the manager working
one path at a time, the callback firing when the route is ready, the
follower driving the loop.

**The test:** checker PASS on the loop and on the planner's route;
fakes FAIL — doctored total, jumping route, doctored biggest error;
follower reached the black dot, final error 0.27 m.

**The explanation:** his explain-back, still pending — say so plainly.
This section counts only after he explains it back in his own words,
without notes.

## Known limit

The fold and turn checks are written for driving arcs, not standing
turns or planner joins, so they do not judge the loop's turn at the
gate. That is a known limit, not a fix. The loop's top corner is the
same story in miniature: the grid path turns about 104 degrees in one
step at (170, 32), and the follower's 7.37 m overshoot is the measured
cost of that sharp corner. Rounding it into an arc is future work.

## What this build assumes — plain words

- The yard is 226 x 83 m, 1-m cells. The lane (gate road) is y 34–37.
  STOP (63, 35) facing north. B7 (63, 1). The black dot (0, 36).
- Grass is HARD no-drive, curb too. The parking-lot patch x 60–67,
  y 38–39 is a MODEL GUESS from the satellite — his to confirm.
- Articulation working limit 50 degrees; the old 45 shown as the fail.
- Cost = GetDistance (10 straight / 14 diagonal) + ground price;
  h = GetDistance only.
- The push (0.2 m north every step) is a SIMULATION number, not a
  measured slope. Speed is 1 m per step, CONSTANT — stated, not
  hidden. A real truck slows for turns; this follower does not.
  Slowing was TRIED and made the error worse (the push is per step,
  so slower means more push per metre). What it DOES do: it aims
  CLOSER when the road ahead bends — the look-ahead is halved in a
  turn.
- The loop waypoints are ESTIMATES from his drawing, his to correct.

## Files

- `exit-driver-loop.py` — the whole build, one file.
- `exit-driver-loop.ipynb` — the same code, built FROM the .py.
  Download it WITHOUT opening it, then Colab File > Upload notebook,
  pick the file, Run all.
- `README.md` — this file.

## Explain-back — say it in your own words, after running

1. The callback fires after the planner finishes. Why not call the
   planner and wait — what does the truck (or the system) do while the
   planner is working?
2. A* finds the cheapest route from B7 to the black dot. The loop
   costs more. What does the loop buy for the extra cost — and what
   does A*'s shortcut ignore?
3. The follower drives the loop, not the planner's route. Why — what
   would happen if the follower drove A*'s diagonal instead?
4. The checker catches a doctored total and a jumping route. What
   would each fake hide if it passed?
5. Hybrid found NO drivable exit from STOP. The loop is the facing
   plus the job made visible. What would the goal have to say for a
   planner to find the loop?

Then change one thing yourself and predict before you run it: move
the loop's top waypoint from (170, 32) to (170, 36) — join the gate
road further east, so the loop turns onto the road sooner. Does the
loop get shorter or longer, and does the gap to A* shrink? Answers are
WITHHELD. Study first, like a Lague episode. Predict before you run.
Explain after.
