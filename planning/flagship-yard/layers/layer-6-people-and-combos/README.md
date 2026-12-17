# FROBI Layer 6 — People and combos


## What this is

Separate from the original FROBI draft and from Layers 1–5. Do not change them. This layer adds ONE thing only: other MOVING things in the yard.

## The story, in his words

People walk the yard checking the reefers are running, on the painted walkways. Another FROBI combo drives in or out or backs up. His photos tonight will show the painted walkways.

## What the code does

- **A person** walks west along the painted walkway, one cell a step: (14, 2) at Time 0, (12, 2) at Time 1, (10, 2) at Time 2.
- **A second combo** drives down the east road at Time 0 and Time 1, then parks on the bend at Time 2 — like PC in Layer 1.
- **Time 0 and Time 1:** the east road is blocked, so the planner says **no path** — the truck waits at the gate. The back-up is also blocked at Time 0, because the person is at (14, 2), right in the back-up line.
- **Time 2 — the replan:** the combo has parked, the person has walked clear, the planner finds the route: **20 steps, total cost 208**. The back-up is clear.
- **The checker** re-adds every step and catches a claim that Time 0 had a route.
- **Walkway position is APPROXIMATE, pending his photos.** Here it is one line, y = 2, along the dock face. If the photos put it somewhere else, the map moves — not the planner.
- **One simplification, stated:** PC is left out of this layer, so the second combo can use the bend parking space. PC is already parked off the bend, out of this map.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same results.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Time 0: **no path** (combo on the east road); back-up **FAIL** (person at (14, 2)).
- Time 1: **no path** (combo still on the east road).
- Time 2: **20 steps, total cost 208**; back-up **PASS**.
- Checker: no-path PASS at Time 0 and Time 1, route PASS at Time 2, back-up PASS at Time 2, fake route FAIL.

## Where it breaks / limits

- Rough grid, not to scale. B7 approximate. Walkway position unverified, pending photos.
- People are one cell, one step at a time, and stay on the walkway. Real people do not walk on a grid.
- The planner does not predict where a person will be next — it only sees where they are now, and replans each time step.
- Point planner only — the truck's size is not checked here. No trailer.

## Future work

- Re-pin the walkways from his photos, then re-run.
- A person who crosses the yard, not just along the walkway.
- A second combo backing up, not just driving in — the hardest moving obstacle.

## Files

- `frobi-layer6-people-and-combos.ipynb` — the Colab notebook..
- `frobi-layer6-people-and-combos.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. At Time 0 the route is blocked by the combo AND the back-up is blocked by the person. Which one is the truck waiting for — and why both?
2. Why does the checker treat a person the same as a wall — and when would that be wrong?
3. What changed at Time 2 — one thing only — and why does the route take the long way round?

Then one change to try himself, with a prediction first: the person walks east instead of west. Is the back-up safe at Time 2 now?
