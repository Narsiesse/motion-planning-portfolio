# Build note — Closed-loop yard run (Rung 5)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 26, 2026. Deliverables, all NEW files in this
folder (`map-builds/closed-loop-yard/`); nothing existing was
modified:

- `closed-loop-yard.ipynb` — 16 cells (8 markdown, 8 code),
  delivered without stored outputs.
- `closed_loop_yard_summary.json` — the desk run's summary,
  mirroring the printed numbers.
- `closed_loop_yard_outputs.zip` — summary JSON, trajectory
  CSV (both arms, every step), `yard_map.png`,
  `error_plot.png`.
- `closed-loop-yard-build-note.md` — this file.

## What it is

The first build in the stack where two earlier builds meet:
the sprint planner (Days 15–16 heading-state A*, carried
byte-for-byte — constants plus nine functions, extracted
programmatically from the original file and asserted verbatim)
plans a route on Yard A, and the PID build's controller (same
code form, same bicycle plant) drives a simulated vehicle
along it. The run is graded on tracking error against the
plan, split by segment type, plus corridor-keeping.

**Framing, on the build itself:** this narrows the stack's
"offline" label; it does NOT remove it. The loop is closed in
simulation only — no real vehicle, no sensor in the loop, the
controller is handed the true position every step. The
notebook's opening cell and the summary JSON both say so.

## Design

- **Yard A (anonymized; no real names anywhere, grep-checked):**
  30 × 20 cells, 1 cell = 1.25 m. A wall at column 14 with a
  three-row gap (rows 2–4). Grass (no-drive) fills the
  north-east except a paved strip five cells wide (x = 22–26).
  Start (3, 3) facing east; goal (24, 16) facing north.
- **Plan:** the sprint planner's route — 34 states, 32 forward
  moves + 1 turn, cost 34 — re-judged by the Days 15–16
  checker (PASS).
- **The smoothing seam, stated rather than hidden:** the
  planner's own turn arc has radius 1 cell (1.25 m); the
  vehicle (wheelbase 3.1 m, steering clipped at 0.60 rad)
  cannot circle tighter than 4.53 m. The reference handed to
  the controller is the plan with its corner rounded at
  R = 6.0 m, tangent to both straights. Grading is against
  the reference; the same trajectory is also measured
  against the planner's raw corner line and reported
  (C9) — the rounding is priced, not buried.
- **Plant/controller:** kinematic bicycle, speed 2.0 m/s,
  dt 0.05 s, steering clip ±0.60 rad, the PID build's planted
  steering bias (+0.015 rad, plant only). The one change of
  substance from the PID build: the error is the signed
  distance to the nearest point of the reference (the
  Days 17–18 measure, grown a sign), because a yard route
  turns and a y(x) gap cannot follow it. The PID sum that
  consumes the error is unchanged (integral clip ±30,
  derivative on error).
- **Two arms, one difference — the gains.** Arm 1: the PID
  build's tuned gains carried unchanged (0.08 / 0.01 / 0.08),
  testing that build's own closing lesson — gains belong to
  the plant. Arm 2: re-tuned for this plant (1.00 / 0.05 /
  1.00). The mechanism is arithmetic: holding the 6.0 m arc
  needs 0.477 rad of steering; a P term of 0.08 supplies it
  only at ~6 m of error, so no tuning of I or D can save
  Arm 1 in the turn.
- **Corridor:** |error| ≤ 2.5 m at every step, and the
  footprint (5.0 m × 2.5 m rectangle, centre + four corners
  sampled) must never touch a wall cell, a grass cell, or
  the yard edge.
- **Deterministic:** no randomness anywhere; every run
  reproduces these numbers exactly.

## Pre-test design record (before predictions were written)

Desk pre-tests shaped two design decisions, recorded here
rather than smoothed over:

1. **The planner staircases when it can.** On an open yard
   the cheapest route chained three turns diagonally
   (cost 30 beats the clean L's 32 on a shorter yard) — a
   route no vehicle follows smoothly. The grass layout
   (pavement strip) is what forces the single clean turn;
   it is a yard-design answer, stated in the open.
2. **The first strip was 4 cells wide and failed.** With
   the strip at x = 22–25, Arm 2's tracking was already
   good — but its front corner clipped grass column 26 on
   27 steps of the turn, by centimetres: the Days 15–16
   corner-swing lesson landing at design time. The strip
   was widened to 5 cells before any prediction was
   written. A yard is paved for the turning truck, not
   the straight one.

## Results (desk run, Nov 26, 2026)

| measure | Arm 1 (carried gains) | Arm 2 (re-tuned) |
|---|---|---|
| overall RMSE | 4.8146 m | **0.2002 m** |
| straight RMSE | 5.0930 m | **0.0987 m** |
| turn RMSE | 3.2411 m | **0.3621 m** |
| worst \|error\| | 10.8971 m | **0.4518 m** (in the turn) |
| tail (last 5 s) | 6.4830 m | **0.1470 m** (44.1× better) |
| vs raw plan RMSE / worst | 4.7623 / 10.8971 m | 0.3064 / 1.4219 m |
| footprint-violating steps | 518 | **0** |
| arrived | no (40 s cap, 11.03 m short) | yes — goal distance 0.1418 m, final error +0.1043 m |

Arm 2's error plot shows the predicted shape: near-zero on
the straights, a steady ≈ −0.45 m offset held through the
arc (the P term paying for the arc's steering demand, the
known cost of having no curvature feedforward — a stated
limit, not a surprise), then re-convergence on the final
straight.

**Predictions C1–C9, written before the run — all nine
HELD.** C1 plan cost 34 / one turn / checker PASS; C2 Arm 1
fails on every clause; C3–C9 Arm 2 inside every band,
including C9 (vs the raw plan line: RMSE 0.3064 in
[0.20, 0.50], worst 1.4219 in [1.0, 2.0] — the corner
rounding, priced). No misses this build; the bands came
from the pre-test scan, and the misses-standing rule is
unchanged for the builds where they land.

**Checker:** the §5 checker re-measured Arm 2 with a
separately written projection — RMSE / worst / tail match
the reported figures exactly — and caught the doctored
trajectory (one position shifted +1.0 m: re-measured worst
1.0098 m vs reported 0.4518 m).

## Timing (desk VM, 4 vCPU, Linux, Python 3.12.3, numpy 2.5.5)

Plan 0.054 s; reference build 0.002 s; Arm 1 0.146 s
(0.183 ms/step, 800 steps); Arm 2 0.084 s (0.208 ms/step,
404 steps). Whole notebook executes end to end in ~14 s.

## Verification performed

- Notebook structure: JSON parses; 16 cells; ids unique;
  no stored outputs; all 8 code cells compile clean.
- Carried planner code: extracted with `ast` from
  `days15-16-turning.py`; the builder asserts every
  function's source appears verbatim in the original.
- Desk execution: the notebook's own code executed end to
  end via nbconvert (kernel: this build's venv), with ONE
  documented adaptation — (A1) the output folder `BASE`
  was redirected from `/content/closed_loop_yard` to the
  desk output folder; no code, gains, or constants changed.
  All outputs produced; both plots read back and inspected
  (map shows the wall gap transit, the strip, Arm 1's
  wandering drawn in full, Arm 2 tight on the reference).
- Anonymization: grep over all deliverables for real site,
  street, town, and company names — clean. "Yard A" only.

## Limits (also stated on the build)

- True position handed to the controller — no sensor, no
  noise, no localization error in the loop.
- One constant steering bias is the only disturbance; no
  slope push (Days 17–18 modelled it separately), wind,
  surface change, or moving obstacles.
- Footprint check samples centre + four corners, not full
  polygon overlap.
- Fixed speed — no slowing for the turn.
- Simulation only: narrows the "offline" label, does not
  remove it.

## Gaps / open seams

- The notebook has not yet run in Colab or on his 3050;
  per the close-out rule it is complete both sides when
  his run's zip comes back matching these numbers (the
  build is deterministic, so an exact match is expected).
- No explain-back has happened yet — none is written
  anywhere, by design.

## Grade

**(a) at the desk** — ran end to end here, outputs in hand,
plan and tracking checkers both green, all nine predictions
graded. Becomes grade (a) both sides on his run of record
(Colab or local), per the close-out rule.
