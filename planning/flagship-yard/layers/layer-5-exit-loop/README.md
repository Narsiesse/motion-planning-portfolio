# FROBI Layer 5 — Exit loop


## What this is

Separate from the original FROBI draft and from Layers 1–4. Do not change them. This layer adds ONE thing only: the way OUT of FROBI.

## The story, in his words

The combo pulls out of B7, maneuvers right, and loops back out the way it came in — except on the far right side. There is a median there, with a FOB and intercom systems on a post.

## What the code does

- **Pull-out:** B7 (14, 1) straight north to STOP (14, 6) — 5 steps, same x, no angle, no drift. The back-up run backwards.
- **Scenario A — exit, gate open:** STOP to GATE (2, 10), by the far right lane — east to the east road, north, west along the top road to the gate. Route and cost verified by running the code (see below).
- **Scenario B — the one change: gate shut.** No FOB, no exit. The planner says **no path**. One gate, one way out — and it is shut.
- **The median post** at (18, 10) is blocked. Its exact spot is **UNVERIFIED, pending his photos tonight**. If the photos put it somewhere else, the map moves — not the planner.
- **The checker** re-adds every step and catches a doctored total and a jumping route.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same results.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Pull-out: **5 steps**, B7 to STOP, straight.
- Scenario A: **20 steps, total cost 208**. Route: (14, 6) east to (17, 7), north up the east road, west along the top road to GATE (2, 10).
- Scenario B: **no path** (gate shut).
- Checker: pull-out PASS; Scenario A route PASS; Scenario B no-path PASS; doctored total FAIL; jumping route FAIL.

## Where it breaks / limits

- Rough grid, not to scale. B7 approximate. The median post spot is unverified, pending photos.
- Point planner only — the truck's size is not checked here.
- No trailer, no reversing model in the planner. The pull-out is a separate straight line.
- Exit lane is modelled inside the yard only — the road beyond the gate is the drive draft, not this layer.

## Future work

- Re-pin the median post from his photos, then re-run.
- The exit lane beyond the gate, and the drive back to the yard entrance.
- A reversing model for the pull-out, and the trailer combo, forward first.

## Files

- `frobi-layer5-exit-loop.ipynb` — the Colab notebook..
- `frobi-layer5-exit-loop.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. Why is the pull-out still straight — and what would the checker catch if it were angled?
2. Why does the exit take the far right lane instead of cutting straight west across the apron?
3. Scenario B says "no path" with the gate shut. What opens the gate in the real yard?

Then one change to try himself, with a prediction first: move the median post one cell west, to (17, 10). Does the exit route change?
