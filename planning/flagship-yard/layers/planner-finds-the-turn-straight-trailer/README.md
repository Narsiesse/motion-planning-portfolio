# Planner finds the turn, trailer straight — Yard A

Not run by him yet. This build removes the
biggest remaining fixable flag from the planner-finds-the-turn build:
the 54-step route arrives at STOP folded 47.5 degrees — and the reverse
needs the trailer straight. The goal is changed to "STOP, facing north,
trailer straight". The question: does the planner find a route that
arrives straight?

## The finding — the fix works

**Yes. The planner finds a route that arrives with the trailer
straight: 63 steps, cost 646, arrival articulation 0.0 degrees
(tractor 90, trailer 90.0).** The rule predicted straight, and the
trailer judge MEASURED 0.0 degrees at arrival — the two agree. If they
had disagreed, the rule would be wrong.

The price of straightness: **9 steps and 90 cost more than the folded
route (54 steps, cost 556).** Far cheaper than the preset's own drive
to STOP (168 steps, cost 1668).

## The one change

The goal takes a straight run: **GOAL_STRAIGHT = 10** — the last 10 m
straight north into STOP. The trailer lag is 9.575 m (1.5 m overlap +
half the 16.15-m trailer), so 10 m of straight north puts the trailer
centre on the straight and the trailer pointing north. The search
tracks a run count: consecutive steps in the goal heading — an arc
into it counts as 1, a straight in it adds 1, any other heading resets
it to 0. Only a state at STOP, facing north, with run at least 10
counts as done.

The straight run is a search-time rule for the trailer's state at
arrival — the arrival fold is still MEASURED by the trailer judge, not
assumed from the rule. The planner still plans the TRACTOR only,
forward only. There is no reverse in this planner at all.

## Verified run results

**Bare goal cell (the lane run):** 53 steps, cost 530, ends facing E.
It cannot start the line-up reverse, which needs north.

**Facing north (the folded baseline, re-measured):** 54 steps, cost
556, runs E 19, SE 12, E 11, NE 11, N 1. Arrives folded: tractor 90
deg, trailer 42.5 deg, **articulation 47.5 deg**. Worst articulation
47.5 deg at step 32; first over the old 45 at step 20 (45.4 deg); none
over the working 50. Off the preset: worst 12.00 m, avg 4.80 m.

**Trailer straight (the new route):** 63 steps, cost 646, runs E 10,
SE 21, E 11, NE 11, N 10. Route: east 10, dip south-east 21 steps
down to y = 14, east 11 along y = 14, north-east 11 up to (63, 25),
then north 10 straight to STOP. It turns onto STOP's column earlier
and lower than the facing route, so it has room for the 10-m straight
run in.

- Turns: PASS. Fold (90 deg in 5 steps): PASS.
- Footprint 6 x 2.6 strict: PASS. Grass overhang: 0 corners.
  Curb (0.15 m): 0 contacts.
- Against the flow: 0 steps.
- Off the preset: worst 21.00 m, avg 7.63 m — further from the preset
  than the facing route (12.00 m), because it dips lower and wider.
  Stated plainly, not hidden.
- Combo 16.15 m trailer: PASS — worst articulation 47.5 deg at step
  54, first over the old 45 at step 11 (45.4 deg), none over the
  working 50, fail None, grass corners 0, curb 0.
- **At STOP: tractor 90 deg, trailer 90.0 deg, articulation 0.0 deg.**

**The job (from the straight leg):** 97 steps, cost 986 — straight leg
63/646 + line-up 17/170 + back-up 17/170. Preset job (baked E = 5):
202 steps, cost 2008. Job legs: leg 1 (drive to STOP, trailer
straight) PASS; leg 2 (line-up, reverse south) PASS; leg 3 (back-up
into B7) PASS. Line-up reverse: worst articulation 0.0 deg — a
straight line has no turn in it, so the trailer never swings.

## The honest part — the fold is still there

The worst articulation on the straight route is **still 47.5 degrees
— at step 54, early in the north run.** The fix did NOT remove the
fold. What it did: it gave the trailer 10 m to straighten out before
arrival. The fold happens at the turn onto STOP's column, then the
trailer follows the straight north run and arrives at 0.0 degrees. The
arrival is what the reverse needs — the reverse starts from a straight
trailer, not from a mid-route peak.

## Checker

**Fakes — all FAIL, as they must:**

- Fake 1 — doctored straight total: FAIL — total 656, measured 646
- Fake 2 — doctored peak (claims 0.0 deg on the facing route): FAIL —
  claimed 0.0, measured 47.5 at step 32
- Fake 3 — grass-cutting route: FAIL — step 28, (33, 40), is blocked
- Fake 4 — jumping route: FAIL — step 1 jumps from (10, 35) to
  (12, 35), 2 m
- Fake 5 — lane run claimed facing north: FAIL — ends facing E, not N
- Fake 6 — doctored job total: FAIL — job total 996, measured 986

**Controls — all PASS:**

- Facing route as reported: PASS
- Job total as reported: PASS
- Preset route: PASS
- Straight route as reported: PASS — the new straight-run check
- Straight peak as measured: PASS — peak 47.5 deg at step 54

The straight-run check is new in this build: after the facing check
(start, end, pavement, arcs, radius rule, total, last heading north),
it checks the last 10 headings are all north — so the tractor drove
the last 10 m straight. A route that ends facing north after 1 m of
north passes the facing check and fails the straight check. That is
the facing route itself.

## What this build assumes — plain words

- The yard is 226 x 83 m, 1-m cells. STOP (63, 35) facing north.
  B7 (63, 1). Line-up (63, 18).
- Grass is HARD no-drive, curb too. The parking-lot patch x 60–67,
  y 38–39 is a MODEL GUESS from the satellite — his to confirm.
- Articulation working limit 50 degrees; the old 45 kept visible.
- The preset is PINNED at BEND_EAST = 0.0 (158 steps, 156.82 m, cost
  1568) — the preset this task specified. The comparison file has
  since baked in E = 5 (168 steps, cost 1668); the preset JOB is
  reconciled against that baked preset, not the pinned one.
- The straight run (10 m) is a rule about the tractor's path, not
  trailer planning. The trailer is still a judge, not planned.

## Files

- `planner-finds-the-turn-straight-trailer.py` — the whole build, one
  file. The original `planner-finds-the-turn` files are NOT changed.
- `planner-finds-the-turn-straight-trailer.ipynb` — the same code,
  built FROM the .py. Download it WITHOUT opening it, then Colab File
  > Upload notebook, pick the file, Run all.
- `README.md` — this file.

## Explain-back — say it in your own words, after running

1. The facing route arrives folded 47.5 degrees; the straight route
   arrives at 0.0 degrees. What did the straight rule change about the
   ROUTE — where does it go that the facing route does not, and why
   does that straighten the trailer?
2. The straight route costs 646 against the facing route's 556 — 90
   more. What does the extra 90 buy — and why is it far cheaper than
   the preset's own drive to STOP (168 steps, cost 1668)?
3. The worst articulation on the straight route is still 47.5 degrees
   — at step 54, early in the north run. The fix did NOT remove the
   fold. What did it do instead?
4. The checker has a new check (the straight run). What does it check
   that the facing check does not — and which fake would pass if it
   only checked the facing?
5. The planner still plans the tractor only, forward only. What would
   it need to plan the reverse — and why is the straight arrival the
   thing the reverse needs?

Then change one thing yourself and predict before you run it: in the
straight run, set GOAL_STRAIGHT to 5 instead of 10. Does the trailer
still arrive straight? Answers are WITHHELD. Study first, like a Lague
episode. Predict before you run. Explain after.
