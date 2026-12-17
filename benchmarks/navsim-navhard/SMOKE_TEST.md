# Smoke test record — breakdown.py

Date: 2026-11-16 (builder run, local, no NAVSIM data involved)

## What was run

```
python3 breakdown.py --input synthetic_per_scene_scores.csv --output-dir smoke_output
```
Exit code: 0. Outputs written to `smoke_output/` (aggregate.csv,
breakdown_by_manoeuvre.csv, worst_decile.csv).

Input: `synthetic_per_scene_scores.csv` — 10 invented scenes, structure
only (scene_token, manoeuvre, PDMS, NC, DAC, TTC, Comfort, EP).
These are NOT NAVSIM scores.

## Hand-computed expectation vs actual output

| Quantity | Hand-computed | Script output | Match |
|---|---|---|---|
| Aggregate PDMS | (90+70+80+100+80+60+40+50+30+90)/10 = 69.0 | 69.0 | yes |
| Aggregate NC | 820/10 = 82.0 | 82.0 | yes |
| Aggregate DAC | 940/10 = 94.0 | 94.0 | yes |
| Aggregate TTC | 600/10 = 60.0 | 60.0 | yes |
| Aggregate Comfort | 100.0 | 100.0 | yes |
| Aggregate EP | 600/10 = 60.0 | 60.0 | yes |
| intersection PDMS (n=3) | 240/3 = 80.0 | 80.0 | yes |
| lane_follow PDMS (n=2) | 180/2 = 90.0 | 90.0 | yes |
| lane_change PDMS (n=3) | 150/3 = 50.0 | 50.0 | yes |
| turn PDMS (n=2) | 120/2 = 60.0 | 60.0 | yes |
| Worst decile (1 of 10) | s09, turn, PDMS 30 (lowest) | s09, turn, PDMS 30 | yes |

All group means and the worst-decile pick match the hand-computed
values exactly.

## Also checked in the same session

- `breakdown.py` and `kinematic_check.py` both pass `ast.parse`.
- `kinematic_check.check_trajectory` on a straight-line trajectory
  (x = 0..4, y = 0, dt = 0.5) returned zero violations, as expected.
  That is a sanity check of the scaffold's geometry function only —
  `kinematic_check.py` remains scaffold-only against real NAVSIM
  output (its input format is TO-VERIFY).
