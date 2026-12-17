# Yard C — Entry blocked


No real company names, site names, street addresses, or town names are used in this layer. This is Yard C — a meat-packing yard known to the driver. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft and from Layers 1–10 and Yard B. Do not change them. This layer adds ONE thing only: a combo parked in the entryway, blocking the trucks coming in.

## The story, in his words (Nov 12, 04:21)

- A combo parks in the entryway and blocks other trucks entering the yard.
- This is a common occurrence.
- Good scenario to duplicate: the entering truck finds the entry blocked, waits, or goes round when safe.

## What the code does

- **The yard:** 20 x 12, one quadrant, rough grid. GATE (2, 10) is the enter lane; BACK (14, 6) is the open area at the back; open bay B16 (8, 1). The entry road has two lanes — in lane y = 10, out lane y = 9, marked by the yellow line. The shipping office is the neat white trailer at (7, 3) by Door 15; the silver car is parked by it at (9, 3); the green bin sits at (9, 2); the washroom trailer is at (18, 8), (19, 8), by the fence; the walkway runs north on column x = 16 to the washroom door at (16, 7).
- **Time 0 — the combo sits across both lanes:** (8, 9), (8, 10), (9, 9), (9, 10) blocked. The planner says **no path**. That is a real answer, not an error — the truck waits. Check **PASS**.
- **Time 1 — the combo has moved half off the road:** only the in lane is blocked, (8, 10), (9, 10). The truck goes round on the out lane — **17 steps, cost 182**. It stays on the in lane until (7, 10), then dips to the out lane at (8, 9). Check **PASS**.
- **Time 2 — the combo is gone:** both lanes open, straight in — **17 steps, cost 182**. Same steps, same cost as the go-round. Check **PASS**.
- **Same cost, both ways.** The go-round costs 182 — the same as straight in — because the cost only counts distance. It cannot see the risk of driving the out lane against the flow. The driver sees it.
- **The checker** re-checks every route — each cell not blocked, each move legal, the total adding up — and catches a route straight through the blocker, a doctored total, and a jumping route.

## What is imagined, and what is not

- **Photographed:** the black truck + white trailer across the way in (_64), the roadway in with yellow arrows and the centre line (_68).
- **IMAGINED:** the blocker cells. The combo in _64 sits across the road; the model puts it at (8, 10) and (9, 10) — two cells — or across both lanes at Time 0. Those exact cells are the model's guess, not measured. The times are three pictures of the same evening, not three photos. The combo "may sit there 30 minutes" — the model counts waits in steps, not minutes.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same output, exit 0.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Time 0: **no path** — check **PASS**.
- Time 1: go-round, **17 steps, total cost 182** — check **PASS**.
- Time 2: straight in, **17 steps, total cost 182** — check **PASS**.
- Checker: route through the blocker FAIL (step 6 on blocked cell (8, 10)); doctored total FAIL (192 vs 182); jumping route FAIL (big jump from (2, 10) to (14, 6)).

## Where it breaks / limits

- Rough grid, not to scale. The blocker cells are the model's guess, not measured.
- Point planner only — the truck's size is not checked here. A real combo is 4 cells long; a real meet on the out lane would come sooner.
- The cost counts distance only. It cannot see lanes, flow, or risk — the go-round and straight in cost the same, and that is the point of the layer, not a bug.
- One cell per step for everyone — same speed, no speeding up, no slowing down.
- The wait is counted in steps, not seconds. "30 minutes, more or less" is not modelled.
- Hookup / drop-off: this layer covers the driving only. Unhooking glad hands, releasing the fifth wheel, and setting the trailer legs down still need a person unless a robot or a person on the receiving end is in the plan.

## Future work

- A risk price for the out lane — the same idea as the grass price in Layer 2. When the go-round costs more than straight in, the planner stops choosing it for free.
- The combo is a full unit, 4 cells long — the block is longer than two cells, and the go-round needs more room.
- A second truck coming out while the first goes round on the out lane — the one-in-one-out case, Layer 8, on this yard.
- The wait in real time: the combo may sit 30 minutes — when does waiting beat going round?

## Files

- `entry-blocked.ipynb` — the Colab notebook..
- `entry-blocked.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. Time 0, the truck waits. What does "no path" mean — is the planner wrong?
2. The go-round and straight in both cost 182. Does that mean the go-round is just as safe? What does the cost not count?
3. The truck stays on the in lane until (7, 10), then dips to the out lane at (8, 9). Why does it dip there, and not at the gate?
4. Predict first: why does the go-round cost the same as straight in — and what would you add to the cost to make the go-round cost MORE?
