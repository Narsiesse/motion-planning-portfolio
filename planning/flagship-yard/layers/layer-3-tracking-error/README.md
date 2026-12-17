# FROBI Layer 3 — Tracking Error


## What it is

The original FROBI draft, plus the follower (Days 17-18). The planner hands over the FROBI Scenario B route — PC parked, 20 steps, cost 208. A follower tries to drive it, with a steady push of 0.2 cells north per step. The gap between the plan and the follower is the tracking error.

## Results (verified, run exit 0)

- Look-ahead 2: **biggest error 0.44 cells, at step 13**, on the straight east leg approaching the bend (worst spot about (15.3, 10.9)). Final error 0.24. The follower reaches STOP.
- Look-ahead 4: **biggest error 3.34 cells, at step 24**, final error 2.46. The follower does **NOT** reach STOP in the 25-step cap — look-ahead 4 cuts the corner and misses the turn.

The tracking checker passes both real reports, and fails a doctored report (0.00 written at the worst step).

## The point

Tracking error is a signal, not the problem. It shows the truck is off the path. The job is finding WHY — plan or following — so you can adjust or replan. Some error will always be there.

## Files

- `frobi-layer3-tracking-error.ipynb` — run this in Colab.
- `frobi-layer3-tracking-error.py` — the twin, same code, plain text.
- This README.

## How to run in Colab

Download the `.ipynb` WITHOUT opening it, then Colab **File > Upload notebook**, pick the file, **Run all**.

## What changed vs the original draft

Only the follower. Same route, same map, same speed (1 cell/step, constant), same steering limit (0.3 rad/step).

## Limits

- A simple steering rule, not a real controller — no PID, no MPC, no Stanley. This shows the ERROR, not a finished controller.
- Speed is constant; a real truck slows for turns.
- One quadrant, rough grid, 20 × 12. **B7 is approximate, not to scale**.
- No engineering-title claims, no unverified figures.

## Future work

Wiser (Yard B, the paired site) is mentioned only — future add-on, not built here. Next layer: back-up tracking.
