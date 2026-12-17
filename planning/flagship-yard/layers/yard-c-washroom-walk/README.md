# Yard C — Walk to the washroom


No real company names, site names, street addresses, or town names are used in this layer. This is Yard C — a meat-packing yard known to the driver. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft and from Layers 1–10 and Yard B. Do not change them. This layer adds ONE thing only: a person walking in the yard to the washroom trailer — an obstacle and a pedestrian safety scene.

## The story, in his words (Nov 12, 04:21)

- People walking in the yard to the washroom trailer is a good obstacle and pedestrian safety scene.

## What the code does

- **The yard:** 20 x 12, one quadrant, rough grid. GATE (2, 10) is the enter lane; BACK (14, 6) is the open area at the back; open bay B16 (8, 1). The entry road has two lanes — in lane y = 10, out lane y = 9. The shipping office is the neat white trailer at (7, 3) by Door 15; the silver car is parked by it at (9, 3); the green bin sits at (9, 2); the washroom trailer is at (18, 8), (19, 8), by the fence; the walkway runs north on column x = 16 to the washroom door at (16, 7).
- **The entry:** GATE to BACK, lanes clear — **17 steps, cost 182**, the same route as the entry-blocked layer's Time 2. The truck turns the corner at (16, 8) at time 14 and (16, 7) at time 15, then west to BACK.
- **The person** steps onto the walkway at (16, 3) at time 11, walks north one cell a step — (16, 4), (16, 5), (16, 6) — reaches the washroom door at (16, 7) at time 15, and goes inside. The walkway and the truck's corner cross at (16, 7).
- **Scenario A — wait 0, enter straight away:** encounter check **FAIL** — time 15, truck and person both at (16, 7). The truck reaches the door the same step the person does.
- **Scenario B — wait 1 step at the gate:** encounter check **PASS** — no meet in 19 time steps. Total time **18 steps**. The person is inside one step before the truck reaches the door. That is the margin — one step.
- **Scenario C — wait 2 steps at the gate:** encounter check **PASS** — no meet in 20 time steps. Total time **19 steps**.
- **The person goes inside:** after the last step of their walk, the person is gone from the yard — they are inside the washroom. The checker stops counting them after that. That is a choice, stated plainly: a person who has gone inside is not on the road any more. If the checker held them at the door forever, no wait would ever clear the crossing — and that is not what happens in the real yard.
- **The checker** lines the timelines up time by time and catches same-cell meets, head-on swaps, jumps, and driving on blocked cells. It also re-checks the entry route, and catches a doctored total, a jumping route, and a route that cuts south across the grass.

## What is imagined, and what is not

- **Photographed:** the washroom trailer in the distance, by staff parking and the fence (_60, _61); the roadway in with yellow arrows and the centre line (_68).
- **IMAGINED:** the person's walk. No photo shows a person walking. The start time, the walk, and the door are the model's guess, not measured: the person steps onto the walkway at (16, 3) at time 11, walks north one cell a step, reaches the door at (16, 7) at time 15, and goes inside. If a photo moves the walkway or the door, the map moves, not the rule.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same output, exit 0.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Entry: **17 steps, total cost 182**.
- Scenario A: encounter **FAIL** — time 15, both at (16, 7).
- Scenario B: encounter **PASS**, total time **18 steps**.
- Scenario C: encounter **PASS**, total time **19 steps**.
- Checker: doctored total FAIL (192 vs 182); jumping route FAIL (big jump from (2, 10) to (14, 6)); grass-cutting route FAIL (step 8 on blocked cell (9, 8)).

## Where it breaks / limits

- Rough grid, not to scale. The person's walk, start time, and door are the model's guess, not photographed.
- Point planner only — the truck's size is not checked here. A real truck turning the corner is 4 cells long; a real person is not a point.
- One cell per step for everyone — same speed, no speeding up, no slowing down. A real person walks slower than a truck drives.
- The person walks in a straight line and never stops. A person who stops on the walkway to check a reefer stays in the crossing longer — and the wait grows.
- The wait is counted in steps, not seconds. Nothing here says how long a step takes in the real yard.
- Night, rain, faded paint: the model does not check whether the truck can SEE the person. Layer 9 covers seeing, not waiting.
- Hookup / drop-off: this layer covers the driving only. Unhooking glad hands, releasing the fifth wheel, and setting the trailer legs down still need a person unless a robot or a person on the receiving end is in the plan.

## Future work

- The person stops on the walkway to check a reefer — they stay in the crossing, and the wait grows. How long a wait is too long?
- A person walking back from the washroom to the bays — the same crossing, the other way.
- Two people at once — one to the washroom, one back — and the wait that covers both.
- Seeing: night rain, faded paint, the person in dark clothes — Layer 9's see-every-N-steps on this crossing.

## Files

- `washroom-walk.ipynb` — the Colab notebook..
- `washroom-walk.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. Wait 0 fails at time 15, both at (16, 7). What is (16, 7) — and why does the truck have to pass through it?
2. Wait 1 passes. How much margin is there — one step, or more? Where does the margin come from?
3. The person is None before time 11 and after time 15. What does None mean here — and what would go wrong if the checker held them at (16, 7) forever?
4. Predict first: the person steps onto the walkway at time 10, not 11 — does the no-wait entry still fail?
