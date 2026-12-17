# Layer 10 — About to enter B7 (Yard A)


No real company names, site names, street addresses, or town names are used in this layer. This is Yard A — a food distribution yard known to the driver. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft and from Layers 1–9. Do not change them. This layer adds ONE thing only: the wait before the back-up — a person walks by, or a truck drives by, and the main truck waits before entering the B7 space.

## The story, in his words (Nov 12, 04:17)

- As our main truck is about to enter the B7 space, a person walks by, or a truck drives by it.
- Our main truck waits for the other truck to drive by.
- Same wait rule as the other scenarios: do not drive into a blocked space — wait, then go.

## What the code does

- **The entry:** GATE to STOP, PC parked, gate open — **20 steps, cost 208**, the original draft's Scenario B. The wait starts only at STOP, after the entry is done.
- **The back-up:** STOP (14, 6) straight south to B7 (14, 1) — 5 steps, same x, no angle, no drift, between the yellow guide lines (x = 13 and x = 15). It crosses the lane in front of the bays at (14, 3) and the faded walkway at (14, 2).
- **The person** walks the faded walkway east, one cell a step, from (10, 2) to (19, 2). They are at the crossing, (14, 2), at time 4.
- **The passing truck** drives the lane in front of the bays east, one cell a step, from (11, 3) to (17, 3). It is at the crossing, (14, 3), at time 3.
- **Scenario A — a person walks by, main waits 2:** total time **7 steps** (2 wait + 5 back-up). Main crosses the walkway at time 6; the person is at (16, 2) — two cells clear. Encounter check **PASS**.
- **Scenario B — a truck drives by, main waits 2:** total time **7 steps**. Main crosses the lane at time 5; the passing truck is at (16, 3) — two cells clear. Encounter check **PASS**.
- **Scenario C — both at once, main waits 2:** one wait covers both. Encounter check **PASS** against the person and **PASS** against the truck.
- **Scenario D — both at once, main does not wait:** encounter check **FAIL** against the truck — time 3, both at (14, 3) — and **FAIL** against the person — time 4, both at (14, 2). The truck meet comes first, because the lane crossing (14, 3) is closer to STOP than the walkway crossing (14, 2).
- **The checker** lines the timelines up time by time and catches same-cell meets, head-on swaps, jumps, and driving on blocked cells. It also re-checks the straight back-up and the entry, and catches a doctored total and a jumping route.

## What is imagined, and what is not

- **Photographed:** Bay 7 door with green light and dock lock (_87), the area in front of Bay 7 (_88), the faded walkway paint (_89), the path near the parked trailers (_85).
- **IMAGINED:** the person and the passing truck. After hours the yard was quiet, only the fuel driver and his truck on site, so no person was seen walking and no second truck was seen driving by. Both are there because his words put them there. Their exact start cells are assumed, not photographed: the person starts at (10, 2), the truck at (11, 3).

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same output, exit 0.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Entry: **20 steps, total cost 208**.
- Back-up: **5 steps**, STOP to B7, straight.
- Scenario A: encounter **PASS**, total time **7 steps**, person at (16, 2) when the main truck crosses (14, 2).
- Scenario B: encounter **PASS**, total time **7 steps**, passing truck at (16, 3) when the main truck crosses (14, 3).
- Scenario C: encounter **PASS** against the person and **PASS** against the truck.
- Scenario D: encounter **FAIL** against the truck at time 3, (14, 3); **FAIL** against the person at time 4, (14, 2).
- Checker: back-up PASS; entry PASS; doctored total FAIL (218 vs 208); jumping route FAIL.

## Where it breaks / limits

- Rough grid, not to scale. B7 approximate. The person and truck start cells are assumed, not photographed.
- Point planner only — the truck's size is not checked here. A real truck backing in is 4 cells long; a real person is not a wall one cell wide.
- One cell per step for everyone — same speed, no speeding up, no slowing down. A real person walks slower than a truck drives.
- No trailer, no reversing model in the planner. The back-up is a separate straight line.
- The wait is counted in steps, not seconds. Nothing here says how long a step takes in the real yard.

## Future work

- Real speeds: a person walks slower than a truck drives — does the wait change when the speeds differ?
- The person does not walk in a straight line — they stop, check a reefer, turn back. A stopped person in the back-up line, and what the wait becomes.
- The passing truck is a full combo, 4 cells long — the crossing is blocked for more than one time step.
- The dock itself after the back-up — Layer 7 already covers the dock lock, chocks, and green light.

## Files

- `layer10-about-to-enter-b7.ipynb` — the Colab notebook..
- `layer10-about-to-enter-b7.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. About to enter is not entering. What does the main truck wait for — and where does it wait?
2. Scenario A and Scenario B pass with the same wait, 2 steps. Why does one wait cover a person AND a truck — and what would have to change for the wait to be different?
3. Scenario D fails twice, truck first, person second. Why does the truck meet come first — and what does that tell you about which crossing is closer to STOP?
4. The walkway paint is faded, night, rain. Why does faded paint make the person harder to see — and what is the rule when you cannot see the line clearly?

Then one change to try himself, with a prediction first: the main truck waits only 1 step instead of 2, then backs in, with both the person and the truck coming. Does the encounter still pass — and if it does, by how many cells at each crossing?
