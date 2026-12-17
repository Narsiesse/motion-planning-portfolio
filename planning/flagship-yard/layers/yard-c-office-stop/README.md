# Yard C — Truck stopped by the office


No real company names, site names, street addresses, or town names are used in this layer. This is Yard C — a meat-packing yard known to the driver. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft and from Layers 1–10 and Yard B. Do not change them. This layer adds ONE thing only: a truck stopped near the shipping office trailer, in the truck's way to the back — a normal situation.

## The story, in his words (Nov 12, 04:21)

- A truck stopped near the shipping office (trailer) is a normal situation.
- Good to recreate: the entering truck finds the way to the back blocked and goes round when safe, or waits.

## What the code does

- **The yard:** 20 x 12, one quadrant, rough grid. GATE (2, 10) is the enter lane; BACKW (5, 6) is the far west of the apron, where the truck does its job; open bay B16 (8, 1). The entry road has two lanes — in lane y = 10, out lane y = 9. The shipping office is the neat white trailer at (7, 3) by Door 15; the silver car is parked by it at (9, 3); the green bin sits at (9, 2); the washroom trailer is at (18, 8), (19, 8), by the fence; the walkway runs north on column x = 16 to the washroom door at (16, 7).
- **The stopped truck** sits on the apron lane west at (8, 6) and (9, 6), right in front of the office.
- **Scenario A — stopped truck there, go round:** the truck dips south to y = 5 — (10, 6) to (9, 5) to (8, 5) to (7, 6) — then on to BACKW. **26 steps, cost 280**. Check **PASS**.
- **Scenario B — stopped truck gone, direct:** straight along y = 6 to BACKW. **26 steps, cost 272**. Same steps as the go-round, 8 less. Check **PASS**.
- **Where the extra 8 come from:** the dip adds two diagonal moves — (10, 6) to (9, 5), and (8, 5) to (7, 6) — each 14 instead of 10. Two diagonals instead of two straights: 2 x 4 = 8.
- **Scenario C — wait 5 at (14, 6), then direct:** the truck holds on the lane at (14, 6) — east of the stopped truck — for 5 steps, then drives the direct route once it moves on. Total time **31 steps**. The price is still **272** — a wait costs no distance, only time. Check **PASS**. The hold is ON the lane; nobody is behind, so it works here. What would change if another truck came in behind?
- **Go round: 26 steps. Wait, then direct: 31.** Going round is faster — but it drives the apron past the office, and the cost cannot see that risk either.
- **The entry lane here:** the entry route runs on the out lane (y = 9). That is the planner's cheapest route for this goal, and it costs the same 272 as the in-lane route. More than one route costs 272; the planner returns one of them. The entry lane is not this layer's question — the stopped truck is.
- **The checker** re-checks every route — each cell not blocked, each move legal, the total adding up — and catches a route straight through the stopped truck, a doctored total, and a jumping route.

## What is imagined, and what is not

- **Photographed:** the shipping office, a neat white trailer with a lit window, wooden stairs, and a plywood skirt, by Bays 14 and 16, by Door 15 (_57, _58); Bay 16 with a Conestoga reefer backed in, the silver car by the office (_59); the green bin in the middle of the apron, in front of the Bay 16 and 17 area, by a yellow bollard (_57); the roadway in with yellow arrows and the centre line (_68).
- **IMAGINED:** the stopped truck's cells. No photo shows a truck stopped at (8, 6) and (9, 6). The model puts it there because that is the lane in front of the office. Those exact cells are the model's guess, not measured. The wait is the model's guess too — the stopped truck moves on after 5 steps; in the real yard it may sit there longer. The count is in steps, not minutes.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same output, exit 0.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Scenario A: go-round, **26 steps, total cost 280** — check **PASS**.
- Scenario B: direct, **26 steps, total cost 272** — check **PASS**.
- Scenario C: wait 5, then direct, total time **31 steps**, price still **272** — check **PASS**.
- Checker: route through the stopped truck FAIL (step 22 on blocked cell (9, 6)); doctored total FAIL (282 vs 272); jumping route FAIL (big jump from (2, 10) to (5, 6)).

## Where it breaks / limits

- Rough grid, not to scale. The stopped truck's cells and the 5-step wait are the model's guess, not measured.
- Point planner only — the truck's size is not checked here. A real combo going round is 4 cells long; the dip to y = 5 needs more room than two cells.
- The cost counts distance only. It cannot see the office, the people at the office, or the risk of driving the apron past it.
- One cell per step for everyone — same speed, no speeding up, no slowing down.
- The wait is counted in steps, not seconds. Nothing here says how long a step takes in the real yard.
- Hookup / drop-off: this layer covers the driving only. Unhooking glad hands, releasing the fifth wheel, and setting the trailer legs down still need a person unless a robot or a person on the receiving end is in the plan.

## Future work

- The stopped truck is a full combo, 4 cells long — the dip needs a wider swing, and the go-round costs more.
- A second truck comes in behind while the first waits at (14, 6) — the hold on the lane blocks the yard, Layer 8.
- The stopped truck's driver gets out and walks to the office — a person on foot in the same crossing, Layer 10.
- The wait in real time: if the stopped truck sits 30 minutes, going round always wins — unless the apron is busy.

## Files

- `office-stop.ipynb` — the Colab notebook..
- `office-stop.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. The go-round costs 280, the direct route 272. Same 26 steps. Where do the extra 8 come from — which moves cost more?
2. Waiting costs no distance — the price is still 272 — but 5 more steps of time. When is waiting worth it, and when is going round worth it?
3. The hold at (14, 6) is on the lane. What would change if another truck came in behind while this one waits?
4. Predict first: move the stopped truck one cell east, to (9, 6) and (10, 6). Does the go-round still cost 280?
