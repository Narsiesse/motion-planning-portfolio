# FROBI Layer 4 — Back-up Tracking


## What it is

The original FROBI draft's back-up — straight south, 5 steps, STOP (14, 6) to B7 (14, 1), 90 degrees, no angle, no drift — with a follower trying to drive it backwards, while a push shoves it east, toward B6.

## Results (verified, run exit 0)

- Push 0.0 — clean: **biggest error 0.00, final 0.00**, ends exactly at B7.
- Push 0.2 east: **biggest error 0.38 cells, at step 4**, final error 0.23, ends 0.23 cells east of the line — drifting toward B6, still at the bay.
- Push 0.4 east: **biggest error 0.79 cells, at step 4**, final error 0.38, ends 0.22 cells east — the steering catches some of it, but the error does not simply double cleanly.

The Nov 11 lesson, as a number: straight but on an angle is still drift. A small drift toward B6 is a warning. The yard rule is "stop when unsure" — the error tells you when.

The checkers pass the real reports and fail a doctored report (0.00 at the worst step) and an angled back-up (ends at (15, 1), not B7).

## Files

- `frobi-layer4-backup-tracking.ipynb` — run this in Colab.
- `frobi-layer4-backup-tracking.py` — the twin, same code, plain text.
- This README.

## How to run in Colab

Download the `.ipynb` WITHOUT opening it, then Colab **File > Upload notebook**, pick the file, **Run all**.

## What changed vs the original draft

Only the follower, backwards. Same straight line, same STOP and B7, same speed (1 cell/step, constant), same steering limit (0.3 rad/step).

## Limits

- A simple steering rule, not a real controller. The trailer is not modelled — tractor line only, forward first, as in the trailer ruling.
- The push east is a SIMULATION number, not a measured slope or wind. The real yard is level here.
- One quadrant, rough grid, 20 × 12. **B7 is approximate, not to scale**.
- No engineering-title claims, no unverified figures.

## Future work

Wiser (Yard B, the paired site) is mentioned only — future add-on, not built here. Other obstacles (a trailer in a bay near B7, gate closed at night) are future layers, one at a time.
