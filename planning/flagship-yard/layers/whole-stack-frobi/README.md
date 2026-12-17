# The whole stack, on the turn — Yard A (FROBI)

One notebook, the whole stack, on the turn. The separate Colabs stay separate — this one only stacks them.

## The story

The sprint built the planner, the checker, the cost, the follower, and the behaviour tree one at a time, each in its own Colab. Each one works on its own. This notebook puts them all in one place, on the same turn, in the order they work: the planner finds the route, the checker verifies it, the cost prices it, the follower drives it, the behaviour layer decides WAIT, GO or HOLD while it is driven, and the back-up finishes the job, straight into B7. Nothing new is invented here — every number below is the number the separate Colab already measured. If any number in this stack came out different from its separate Colab, the stack would be wrong. None did.

The turn is the driver's own: in the gate, east along the enter lane, the bend (his square — straight, then turn again), south down the east road, the bottom arc (R 10 m, his fix, Nov 13), west along the apron, the north turn (R 10 m, Nov 13), north up STOP's column to STOP. 168 steps, 166.82 m, cost 1668. Facing at STOP is north — the truck reverses south from there. Then the line-up and the back-up: from STOP straight south to the line-up point, then straight south into B7 — 17 steps each, cost 170 each. Together that is the drawing's dotted line, STOP to B7, straight south. No grass problem: the line-up stays on the pavement, 0 grass. The back-up is in.

## What the stack is, in plain words

**SEE → KNOW WHERE YOU ARE → DECIDE → DO.**

* **SEE** — what is around the truck. Not in this notebook yet. The perception layer stacks on top later.
* **KNOW WHERE YOU ARE** — where the truck is on the map. Not in this notebook yet. The localisation layer stacks on top later.
* **DECIDE, the route** — the planner. It finds the route.
* **DECIDE above the route** — the behaviour layer. It decides WAIT, GO or HOLD at each step: the wait/go/yield choices on top of the route.
* **DO** — the follower. It drives the plan, one step at a time, and the tracking error says how far off the plan it sits. The back-up finishes the job: straight south into B7.
* **The checker** — the second pair of eyes over all of it. It does not trust any planner, any preset, or any report. It re-adds everything itself and says PASS or FAIL.
* **Cost** — how the route is priced. Cost is distance plus what the ground charges, and changing the price can change the cheapest route.

**THE TURN, PLUS THE BACK-UP. Enter + turn + back into B7. No other yard, no new scenario. The line-up is the drive from STOP straight south to the line-up point, 17 steps, 170 — then the back-up straight south into B7, the drawing's dotted line.**

## The layers and their results

### 1. Planner (DECIDE, the route)

* The driver preset: **168 steps, 166.82 m, cost 1668**.
* A* on the grid: **53 steps, cost 530** — the lane run, straight east along the gate road.
* Hybrid A*: **53 steps, cost 530**, the same cells as A*, final heading east.
* The turn is the preset, not what a planner finds: the goal cell does not say what the job is. The job is face north at STOP, swing the trailer, line up for B7, back south in — and cost alone cannot find that.

### 2. Checker (the second pair of eyes)

* Turn check on the preset: **PASS — 168 steps, length 166.82 m, cost 1668, worst articulation 34.9 deg at step 101, grass 0, curb 0**.
* First over the old 45: none. First over the working 50: none. The working limit is 50 — a line to judge against, not a wall. The old 45 is kept visible.
* Tractor: grass 0, curb 0.
* A* lane run: route check PASS, combo PASS — worst 0.0 deg, grass 0, curb 0. Hybrid lane run: the same.
* Fakes caught: doctored total (1678 vs 1668) FAIL; doctored peak (30.0 vs 34.9) FAIL.

### 3. Cost (how the route is priced)

* The lane run, START to STOP: **53 steps, cost 530, 0 grass at every grass price (0, 5, 10, 30, 100)**. It is the GetDistance floor — no price can beat it, and it never touches grass, so no price can move it. No flip here.
* The preset, re-priced: **cost 1668, 0 grass, at grass 0, 10 and 30**. The gap to the lane run is **1138 at every price**. No grass price makes the preset cheapest. The turn is not a cost answer — it is a manoeuvre answer.
* The goal in the grass, (63, 50) — a test point, not a real stop: at grass 0 the planner cuts straight through, **53 steps, cost 590, 47 grass cells**. At grass 1 it hugs the pavement and cuts in late, **cost 603, 13 grass cells**. At grass 5: 655, 13. At grass 10: 720, 13. At grass 30: 62 steps, 974, 11 grass cells. **The flip is at grass 1.** The two routes have the same distance cost (590) — only the grass count differs, so the first unit of grass price decides. In Days 19–23 the flip took a range, grass 10 to 30, because the routes differed in distance too. Here it takes 1.
* The close grass goal, (20, 50): **15 steps, 9 grass cells, at grass 0, 10 and 100** (costs 190, 280, 1090). No flip — the grass is unavoidable, so the price only raises the total.
* Checks PASS: lane run 530/0, diagonal 590/47, hugging route 720/13, the hugging route cheaper than the diagonal at grass 10 (720 vs 1060, by 340), flip at grass 1.
* Fakes caught: doctored total (590 for the lane run) FAIL; claimed flip at grass 10 FAIL; jumping route FAIL.
* **Price experiment only.** In the real yard grass is a hard line — no-drive, the driver's rule. Here grass is priced so the planner CAN step on it, at a cost. That is the point of the experiment: to find the flip. It is NOT the FROBI rule. Do not read it as permission to drive on grass.

### 4. Follower (DO, driving the plan)

* Look-ahead 2: **171 steps, biggest error 0.50 m at step 29, final 0.00, reached STOP**. The biggest error sits on the east leg — a straight, not a turn. Before the fix it sat at the bottom arc (0.57 m).
* Look-ahead 4: **170 steps, biggest error 0.90 m at step 32, final 0.01, reached STOP**. Same pattern as Days 17–18 (0.64 grew to 1.47): looking further ahead cuts the corner, so the biggest error grows. The fix shrank both; it did not erase the gap.
* Pavement: **0 grass, 0 curb, both look-aheads** — the follower stays on the pavement, like the plan.
* The follower steers toward a point a few steps ahead, turns at most 0.3 radians (about 17 degrees) per step, drives 1 m per step, then takes a 0.2 m push north. The target point only moves forward along the plan — the enter lane and the gate road are the same road, so a plain nearest point would send the truck around the turn a second time.
* **The fix (Nov 13): when the plan turns more than about 8 degrees between where the follower is and where it is aiming, the look-ahead is halved and the follower aims closer.** That moved the biggest error off the turns entirely: the bottom arc fell to 0.38 m (look-ahead 2) and 0.61 m (look-ahead 4); the north turn fell to 0.23 m and 0.45 m. Slowing down through the arc was tried first and made it WORSE (0.57 to 0.92 m at look-ahead 2) — the push is per step, so slower means more push per metre.
* Checks PASS: every reported error re-measured and matched; pavement 0/0. Fakes caught: doctored biggest error FAIL, doctored summary FAIL, jumping route (91 m in one step) FAIL.

### 5. Behaviour (DECIDE above the route)

The behaviour layer runs on the small 20 x 12 draft yard — the same scenario, one planner function serving both yards. The turn itself stays the 1-metre whole-yard preset. Three yes/no questions each step: is the way clear, is the person clear, is the oncoming truck clear? All three yes: GO. Any no: WAIT. An incoming combo: step aside into the hold cell beside PC and HOLD until it passes.

* **Scenario A — all clear: 20 drive steps, 0 waits, total 208.** GO all the way to STOP.
* **Scenario B — PC on the road, then parks: 20 drive steps, 5 waits, total time 25, total 208.** The plan is the same as A; the behaviour is different — the truck waits at the gate until PC parks.
* **Scenario C — a person crosses the enter lane at (10, 10): 20 drive steps, 2 waits, total time 22, total 208.** The truck waits at (9, 10) instead of driving up to the person.
* **Scenario D — an oncoming combo comes out: 22 drive steps, 2 waits, total time 24, driven cost 228.** The truck steps aside into HOLD beside PC and holds until the oncoming combo passes — waiting on the road would block the oncoming combo's way out.
* Checks PASS: all four behaviour checks, all four route checks (20 steps, total 208).
* Fakes caught: doctored total (218 vs 208) FAIL; no wait straight through the person FAIL; jumping route FAIL.

### 6. Back-up (DO, the job finished)

The turn exists to get the truck to B7, and the back-up is what puts it there. From the line-up point (63, 18), 17 m north of the dock face, straight south into B7 (63, 1). Same column all the way — no angle, no drift — and clear of B6, the bay to the west. This is the comparison's back-up, exact: the same cells, the same numbers, checked the same way.

* **Back-up: 17 steps, cost 170. Route check PASS. Straight check PASS** — same column (x = 63) all the way, ends exactly at B7 (63, 1).
* The back-up is the reference point moving south into the bay; the trailer's body inside the bay is not checked — the bay is one cell deep in this model, a known limit.
* Fakes caught: doctored total (180 vs 170) FAIL; angled back-up FAIL — it ends at (62, 1), not B7 (63, 1).
* **THE LINE-UP FOLLOWS THE DRAWING.** The truck arrives at STOP facing north, then drives straight south to the line-up point (63, 18) — then the back-up goes straight south from the line-up point into B7. Together that is the drawing's dotted line, STOP to B7, straight south. No east leg, no arc. The line-up is the same straight line the back-up runs on: **17 steps, cost 170, route PASS, footprint PASS, 0 grass, 0 curb**. There is no grass problem to flag — the line-up stays on the pavement.

## The senior MPE fix list — Nov 13

What the senior MPE flagged, and what was fixed, one knob at a time:

* **The bottom arc — FIXED.** It was a single 90-degree arc at R 6 m, and the full preset's peak sat there: 48.2 degrees at step 110, over the old 45, the only place left over 45 — and the biggest tracking errors sat there too. The wider arc fixed it: R 10 m, bottom peak 29.7 degrees, 0 grass, 0 curb. The square's best was S = 3 m (36.9 degrees); going further south alone changed nothing (48.2 at every y0). The full preset is now 168 steps, 166.82 m, cost 1668, worst 34.9 degrees at step 101 (the bend's square) — under BOTH limits, none over the old 45, none over the working 50.
* **The line-up — FIXED, by following the drawing.** The old line-up drove east from (43.5, 35.5), 20 m west of STOP — a place the truck is never at — then south, arced as the square. The drawing has no east leg: the truck arrives at STOP facing north and drives straight south to the line-up point. The corrected line-up is 17 steps, cost 170, route PASS, footprint PASS, 0 grass, 0 curb. The back-up is unchanged (17 steps, 170, PASS).
* **The north turn — FIXED, by following the drawing.** The old preset ended with a 180-degree semi-circle and an east leg into STOP, arriving heading east. The drawing's final leg into STOP heads north, so the preset turns from west to north at STOP's column (R 10 m) and arrives heading north. The back-up is unchanged (17 steps, 170, PASS).
* **The follower — IMPROVED.** Aim closer in a turn (halve the look-ahead when the plan bends more than about 8 degrees): look-ahead 2 went 0.57 to 0.50 m, look-ahead 4 went 1.15 to 0.90 m, and the biggest error moved off the turns onto the east leg. Slowing down was tried and made it worse (0.57 to 0.92 m) — the push is per step, so slower means more push per metre. Not baked in.

What stays as a named limit — NOT a fix, and not hidden:

* **Perception (SEE)** — no camera, no sensor, no uncertainty in this stack. The behaviour tree has perfect information.
* **Localisation (KNOW WHERE YOU ARE)** — the truck's position is given, never measured. No GPS, no sensor fusion.
* **Real trailer kinematics** — the trailer is a lag approximation (its centre rides the route behind the tractor), not a full kinematic model.
* **Survey-grade map** — the grid is a rough model, not a survey. B7 is approximate, not to scale.
* **The planner does not find the turn** — the goal cell does not say what the job is. The turn is the preset; the planner finds the lane run (53/530). Making the planner find the turn itself (cell + facing + job) is a new build, not a fix.

## Verified run results

* `whole-stack-frobi.py` runs clean: **exit 0**.
* The notebook's code cells are the `.py` apart from the `# --- CELL ---` separator lines.
* Executing the notebook's code cells in order gives **exactly the `.py` run's stdout** (12,460 characters).
* Every layer's numbers match its separate Colab exactly: planner-comparison-combo (168/166.82/1668, 53/530, 34.9 deg at step 101), checker-on-turn (PASS, fakes FAIL), cost-on-turn (53/530 at every price, 1668, gap 1138, flip at grass 1), tracking-error-turn (171 steps / 0.50 m at step 29; 170 steps / 0.90 m at step 32), behaviour-layer-frobi (A 20/0/208, B 20/5/208, C 20/2/208, D 22 drive / 228), and the back-up from planner-comparison-combo (17 steps, cost 170, route PASS, straight PASS).
* All code lines are 64 characters or fewer.
* Markdown renders correctly — no run-together lines.
* Zero real company names, site names, street addresses, or town names anywhere. The yard is "Yard A (FROBI)".

## Limits — stated, not hidden

* Rough model, not a survey. B7 is approximate, not to scale. The grid is the model; the photos are the truth.
* **SEE and KNOW WHERE YOU ARE are NOT in this notebook yet.** Perception and localisation are the future layers that stack on top of this later.
* **The back-up is in now. The line-up follows the drawing** — straight south from STOP to the line-up point, 17 steps, 170, 0 grass.
* The behaviour layer runs on the small 20 x 12 draft yard; the planner, checker, cost and follower run on the whole-yard 1-m map. Same scenario, two scales — stated, not hidden.
* Grass is no-drive in the real yard. The cost layer prices grass only as an experiment to find the flip — it is not the FROBI rule.
* The follower's push is one fixed number (0.2 m north every step), always north — a simulation stand-in, not a measured slope. Speed is 1 m per step, constant — a real truck slows for turns; this follower does not. Slowing down was tried (Nov 13) and made the error worse — the push is per step, so slower means more push per metre through the turn. The fix was aiming closer in a turn instead.
* The trailer model assumes the trailer centres itself on the route behind the tractor; it does not swing the trailer around the corner separately. That is the simplification — which is why the turn is built as arcs, not hops.
* The 50-degree articulation limit is a working line to judge against, not a wall — the angle is reported as measured, even past 50. The old 45 is kept visible.
* The curb width (0.15 m) is a modelling choice — the concrete edge surrounding the grass area.

## Files

* `whole-stack-frobi.ipynb` — the notebook. Download it WITHOUT opening it, then Colab File > Upload notebook, pick the file, Run all.
* `whole-stack-frobi.py` — the twin. Same code, same numbers, exit 0.
* `README.md` — this file.

## Study first — explain-back questions

Say it in your own words, after running. The answers are NOT in this README.

1. The planner found a 53-step lane run. The driver preset is 168 steps. Why is the preset the route that matters, and why does no planner find the turn on its own?
2. What does the checker check that the planner does not — and why does a doctored total fail?
3. The lane run costs 530 at every grass price and the preset costs 1668 at every price. Why does no grass price flip the turn itself?
4. The flip at the grass goal happens at grass 1. In Days 19-23 the flip took a range, grass 10 to 30. What is different here?
5. Look-ahead 2 beats look-ahead 4 on the turn, and the biggest errors sit on the east leg now — a straight, not a turn — after the fix (aim closer in a turn). Before the fix they sat at the bottom arc, where the trailer articulation peaked too. Why does a straight carry an error at all, and why did the turn errors fall below it?
6. Scenario B waits 5 times, Scenario C waits 2 times, Scenario D holds once. What is the difference between a WAIT and a HOLD — and when does the truck step aside instead of just waiting?
7. The back-up is 17 steps straight south, same column all the way, and it ends exactly at B7. Why does the checker need the straight check as well as the route check — what would a one-cell drift west do?
8. One change: in the behaviour layer, in Scenario B PC parks after 8 steps instead of 5. Predict first — how many waits does the truck make, and what is the total time to STOP? (Answer withheld — run it and see.)
