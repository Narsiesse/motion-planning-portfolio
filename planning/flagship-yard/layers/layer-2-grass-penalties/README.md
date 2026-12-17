# FROBI Layer 2 — Grass Penalties


## What it is

The original FROBI draft, with **one modelling choice changed**: in the original, grass is NO-DRIVE. Here, grass is PRICEY, not blocked — the planner may drive on it, but it pays for every grass cell. PC is parked in all three scenarios, so PC is not the change. The grass price is.

**Ruling, Nov 11, his call: grass at FROBI is no-drive. This layer is a separate experiment only — it shows what a price would do. It is NOT the FROBI model. Do not use it as the flagship rule.**

## Results (verified, run exit 0)

- Grass 0 — free: shortcut, **12 steps, cost 136**.
- Grass 10: still the shortcut, **12 steps, cost 166** — dearer, but still cheaper than the road.
- Grass 30: the road wins, **20 steps, cost 208**. The shortcut priced at grass 30 would cost 226.

Cost is a choice, not a fact. The planner finds the cheapest path BY THE COST YOU SET. The yard did not change. Only the price did.

## Files

- `frobi-layer2-grass-penalties.ipynb` — run this in Colab.
- `frobi-layer2-grass-penalties.py` — the twin, same code, plain text.
- This README.

## How to run in Colab

Download the `.ipynb` WITHOUT opening it, then Colab **File > Upload notebook**, pick the file, **Run all**.

## What changed vs the original draft

Only the grass rule. Same map, same start T (2, 10), same STOP (14, 6), same planner idea from Days 19-23 (Lague Episode 6 weights: step cost = GetDistance + ground price; the guess counts distance only).

## Limits

- One quadrant, rough grid, 20 × 12. **B7 is approximate, not to scale** — the photo is the truth, the grid is the model.
- Which model is truer to the real yard — no-drive grass or pricey grass — is the driver's call, not the planner's. A loaded combo on wet grass is not a car on a lawn.
- No engineering-title claims, no unverified figures.

## Future work

Wiser (Yard B, the paired site) is mentioned only — future add-on, not built here. Next layers: tracking error, back-up tracking.
