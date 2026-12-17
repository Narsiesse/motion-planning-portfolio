# FROBI Layer 1 — Moving PC


## What it is

The original FROBI draft, plus one thing only: **PC moves, in time.**

- Time 0 — PC on the road, on the bend: **no path**, the truck waits.
- Time 1 — PC half parked, one cell still on the road south: **still no path**, the wait lasts.
- Time 2 — PC parked: the road opens, the planner **replans** and finds the route — **20 steps, cost 208**, to STOP (14, 6).

The replan rule: run the planner again every time the world changes. A new answer is a new plan.

## Files

- `frobi-layer1-moving-pc.ipynb` — run this in Colab.
- `frobi-layer1-moving-pc.py` — the twin, same code, plain text.
- This README.

## How to run in Colab

Download the `.ipynb` WITHOUT opening it, then Colab **File > Upload notebook**, pick the file, **Run all**.

## What changed vs the original draft

Only the time steps. The map, the planner (A*, 8 moves, 10 straight / 14 diagonal), and the checker are reused from the original draft. Grass is still no-drive here.

## What it proves

That "no path" can last two steps, not one — one cell of PC on the road is enough to block it. And that waiting, then replanning, is part of the route, not a bug.

## Limits

- One quadrant, rough grid, 20 × 12. **B7 is approximate, not to scale** — the photo is the truth, the grid is the model.
- PC moves in three fixed steps, not in real time.
- No engineering-title claims, no unverified figures.

## Future work

Wiser (Yard B, the paired site) is mentioned only — future add-on, not built here. Next layers: grass penalties, tracking error, back-up tracking.
