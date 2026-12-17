# Yard B — Bay 24 shunt


No real company names, site names, street addresses, or town names are used in this build. This is Yard B — a second food distribution yard known to the driver, the paired site to Yard A. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft, from Layers 1–7, and from the Yard B one-quadrant draft. Do not change them. This is the second Yard B build: the shunt backing a trailer into Bay 24, and the exit gate up the grade.

## The story, from his photos (Nov 11, night)

- **Back bay doors are 23, 24, 25, 26.** Usually 24 is available for the shunt to back a trailer into.
- **The usual only one through:** the lane between two reefers to Bay 24 — parked trailers on both sides, one gap. Usually 2–3 trailers at the doors, 1–2 bays available.
- **Drive-in area:** open wet yard, where the truck drives in.
- **Exit gate:** at the top, up the slope, with a pressure plate. Sign: "PULL FORWARD / AUTOMATIC GATE WILL OPEN". Exit is the old road, then right onto the main road to go back to Yard A.
- **Entrance gate:** closed, then opening. FOB and intercom on both sides, in and out. Simple — do not overthink it.

## What the code does

- **Entry:** drive-in (17, 10) to STOP (10, 6) — west along the back road, hard right south down the west road (the grade, +5 a step), east into the open apron. 19 steps, cost 213.
- **Back-up:** STOP (10, 6) straight south to B24 (10, 1) — 5 steps, same x, no angle, no drift, through the only lane (x = 9, 10, 11 at y = 4), between the two parked reefers.
- **Scenario B — the one change: Bay 24 is taken.** "Usually" is not "always". A trailer sits in 24, so the planner says **no path**. No other bay is the job — 24 was the one. The shunt waits.
- **Pull-out:** B24 straight north to STOP — 5 steps, the back-up run backwards.
- **Scenario C — exit, plate pressed:** STOP to the exit gate (2, 10), up the grade — 10 steps, cost 123. The route runs over the pressure plate at (5, 8); the plate check PASSES.
- **Scenario D — the one change: stopped short of the plate.** No plate, no gate — the gate cell is blocked and the planner says **no path**. Pull forward onto the plate, or wait. There is no other gate.
- **The checker** re-adds every step (grade included), re-checks the straight back-up and pull-out, checks the route runs over the plate, and catches a doctored total, a jumping route, and a plate-skipping route.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same results. (Jupyter is not installed here, so the notebook's code was also run directly, exit 0.)

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Entry: **19 steps, total cost 213**.
- Back-up: **5 steps**, STOP to B24, straight. Pull-out: **5 steps**, B24 to STOP, straight.
- Scenario B: **no path** (Bay 24 taken).
- Scenario C: **10 steps, total cost 123**, plate check PASS.
- Scenario D: **no path** (short of the plate).
- Checker: entry PASS; back-up PASS; pull-out PASS; Scenario C route PASS; Scenario C plate PASS; Scenario B no-path PASS; Scenario D no-path PASS; doctored total FAIL (98 vs 123 — the grade left out); jumping route FAIL; plate-skipping route FAIL.

## Where it breaks / limits

- Rough grid, not to scale. Bay and gate positions are approximate, from the photos, not a survey.
- Point planner only — the truck's size is not checked here, and the trailer is not modelled. The back-up is a separate straight line.
- The pressure plate is one cell: the route must run over it. A real plate has a size and a weight threshold; neither is modelled.
- The grade is +5 a step, a simulation number, not a measured slope.
- FOB + intercom at the entrance gate are stated, not modelled as steps: the entry assumes the FOB was presented.
- The between-site drive to Yard A is a separate draft, not this build.

## Future work

- The shunt with the trailer attached, forward first — the back-up with a trailer is a different problem.
- The drive-in from the entrance gate, not just the back road — the full Yard B entry.
- People on painted paths at the back, going to staff parking lots — already built in the Yard B one-quadrant draft; the positions there were approximate, and the photos did not pin them down.
- The grade measured, not assumed: the slope of the exit road, in the real yard.

## Files

- `bay24-shunt.ipynb` — the Colab notebook..
- `bay24-shunt.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. Bay 24 is usually open — but in Scenario B it is taken. Why does the planner say "no path" instead of sending the shunt to Bay 23, 25, or 26?
2. The exit route runs over the pressure plate at (5, 8). Why does the plate matter — and what does the sign say to do?
3. The entry goes down the grade and the exit goes up it. Count the grade steps on each way — are they the same, and does the grade cost the same both ways?
4. The only lane through is x = 9, 10, 11 at y = 4, between two parked reefers. What happens if a reefer parks in the lane, at (10, 4)?

Then one change to try himself, with a prediction first: move a reefer into the lane, at (10, 4). Does the back-up still reach B24 — and what does the checker say? Why?
