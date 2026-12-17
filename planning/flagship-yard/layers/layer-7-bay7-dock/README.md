# Layer 7 — Bay 7 dock (Yard A)


No real company names, site names, street addresses, or town names are used in this layer. This is Yard A — a food distribution yard known to the driver. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft and from Layers 1–6. Do not change them. This layer adds ONE thing only: the dock itself — the Bay 7 door, the yellow guide lines, the dock lock, the chocks rule, and the faded walkway paint.

## The story, from his photos (Nov 11, night)

- **Bay 7 door:** closed, number 7, dock seal around it, green light on the right, dock lock below the door. Sign: "IF OVERRIDING DOCK LOCK DRIVER MUST CHOCK WHEELS".
- **Area in front of Bay 7:** where the combo goes before backing up — open wet yard, yellow guide lines, the site's blue tractors parked in the distance.
- **Walkway paint:** faded — a yellow line on wet concrete, not fresh.
- **Path near the parked trailers:** the path to follow before the hard right turn to set up for the back into B7.

## What the code does

- **Entry:** GATE to STOP, PC parked, gate open — 20 steps, cost 208. Same route as the original draft's Scenario B. The dock rules do not change the entry; they start at STOP.
- **Back-up:** STOP (14, 6) straight south to B7 (14, 1) — 5 steps, same x, no angle, no drift, between the yellow guide lines (x = 13 and x = 15), across the faded walkway at (14, 2).
- **Scenario A — the clean dock:** green light, lock engaged, chocks set. Dock PASS.
- **Scenario B — the one change: dock lock overridden, no chocks.** Same bay, same green light. Dock FAIL — the exact case the sign calls out.
- **Scenario C — red light:** the bay is not ready. No back-up at all; the truck waits at STOP. Dock FAIL as a dock — and the wait is the right move, not a longer route.
- **Scenario D — a person on the faded walkway, at (14, 2).** IMAGINED, not photographed: after hours the yard was quiet, only the fuel driver and his truck on site, so no person was seen walking. His words say people walk the yard checking the reefers are running. The back-up straight check FAILS at step 4 — the person is in the back-up line, on faded paint, at night, in the rain. Wait; do not back over a person you cannot see.
- **The checker** re-adds every step, re-checks the straight line and the guides, and catches a doctored total, a jumping route, and a fake dock claim.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same results. (Jupyter is not installed here, so the notebook's code was also run directly, exit 0.)

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Entry: **20 steps, total cost 208**. Route: (2, 10) east to (16, 10), (17, 9), (17, 8), (17, 7), (16, 6), (15, 6), (14, 6) STOP.
- Back-up: **5 steps**, STOP to B7, straight.
- Dock: A **PASS**; B **FAIL** (lock overridden, no chocks); C **FAIL** (red light).
- Scenario D: straight check **FAIL at step 4**, (14, 2) blocked.
- Checker: entry PASS; back-up PASS; guides PASS; doctored total FAIL (218 vs 208); jumping route FAIL; fake dock claim FAIL.

## Where it breaks / limits

- Rough grid, not to scale. B7 approximate. Guide-line and walkway positions are from the photos, not a survey.
- Point planner only — the truck's size is not checked here.
- No trailer, no reversing model in the planner. The back-up is a separate straight line.
- The person in Scenario D is imagined from his words, not photographed. If a photo ever shows a real walkway position, the map moves — not the planner.
- The dock lock is a rule check, not a physical model of the lock. It cannot tell you whether a real lock is jammed.

## Future work

- A reversing model for the back-up, and the trailer combo, forward first.
- The dock lock as a state: engaged / overridden / failed — and what each one costs in time.
- Fresh vs faded paint as a measured visibility factor — see Layer 9.
- The exit loop from B7, already built as Layer 5 — the dock is the part before it.

## Files

- `layer7-bay7-dock.ipynb` — the Colab notebook..
- `layer7-bay7-dock.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. The dock needs three things. What are they — and which one does the green light stand for?
2. Scenario B fails on the dock rule. What would you do instead — skip the chocks, or set them before you override the lock?
3. The walkway paint is faded, and it is night and raining. Why does that change the back-up — and what is the rule when you cannot see the line clearly?
4. Why did the dock rules not change the entry — and where do the dock rules start?

Then one change to try himself, with a prediction first: dock with the lock overridden AND the chocks set. Does the dock check pass — and what does its message say? Why?
