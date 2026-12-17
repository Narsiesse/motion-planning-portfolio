# The north-turn sweep — one knob at a time (proof of concept, Nov 13)

## The question

The current preset bakes in a north turn radius of **R 10 m**. Is R 10 the best, or just the first that passed? Same method as the bend and bottom-arc fixes: vary one knob, measure, then the next. Nothing in the preset changes here — this file measures and writes up only.

Ground truth, verified, not re-derived: Yard A, a food distribution yard known to the driver — no real company, site, street or town names anywhere in this file. Whole yard 226 × 83 m, 1-m cells. START at the gate road, STOP (63, 35) facing NORTH (the truck reverses south from there). B7 is at (63, 1). Line-up: STOP straight south to (63, 18), 17 steps, cost 170. Back-up: straight south into B7, 17 steps, cost 170. Lane (gate road) y 34–37. Grass is a HARD no-drive, curb too. Parking-lot patch (model guess, his to confirm): paved cells x 60–67, y 38–39.

The model is reused from the comparison file — same map, same preset builder, same trailer model (16.15 m trailer, 1.5 m overlap, lag 9.575 m), same combo and footprint checks. Articulation working limit 50 degrees (his call, Nov 12); old 45 shown as the fail at 47.5 degrees — shown, never hidden. Coupling range 45–60. Grass is the HARD fail; the angle is judged, not a wall. Simulation only, Colab only.

## The baseline, re-measured first

Before any knob moves, the baked-in preset is re-measured, so the sweep is judged against the preset as it stands: **158 steps, 156.82 m, cost 1568, worst articulation 34.9 degrees at step 96 (the bend's square), north window 29.2 degrees at step 144, grass 0, curb 0.** Every number matches the comparison file exactly — the baseline is the ground truth, not a new claim.

The north window is geometric — the first step the tractor leaves due west to the first step it reaches due north on STOP's column — so it isolates the north turn itself. The full-preset worst is always reported beside it, so the north turn's share is never confused with the bend's 34.9 degrees at step 96.

## Knob 1 — the north radius (R 4, 6, 8, 10 m)

The error, then one change at a time. Turn only first — the corner alone, 30 steps of west leg, the corner, 10 steps north, so the bend cannot hide the turn's own numbers — then the same radius on the full preset.

| Radius | Turn only: steps / length | Turn only: peak | Turn only: over 45 / over 50 | Turn only: margin to grass | Full preset: steps / length / cost | Full preset: worst (where) | Full preset: north window | Full preset: margin | Grass / curb |
|---|---|---|---|---|---|---|---|---|---|
| R 4 m | 42 / 42.27 m | **63.0°** at step 32 | step 30 (46.7°) / step 31 (55.8°) | 20.05 m at step 32 | 160 / 159.38 m / 1594 | **63.0° at step 143** (the north turn) | 63.0° at step 143 | 20.05 m at step 143 | 0 / 0 |
| R 6 m | 43 / 43.41 m | **48.2°** at step 33 | step 31 (45.4°) / none | 18.19 m at step 33 | 159 / 158.53 m / 1585 | **48.2° at step 144** (the north turn) | 48.2° at step 144 | 18.19 m at step 144 | 0 / 0 |
| R 8 m | 45 / 44.56 m | **36.6°** at step 32 | none / none | 16.48 m at step 35 | 159 / 157.68 m / 1577 | **36.6° at step 143** (the north turn) | 36.6° at step 143 | 16.48 m at step 146 | 0 / 0 |
| R 10 m | 46 / 45.70 m | **29.2°** at step 33 | none / none | 14.71 m at step 36 | 158 / 156.82 m / 1568 | **34.9° at step 96** (the bend's square) | 29.2° at step 144 | 14.71 m at step 147 | 0 / 0 |

Measured result, knob 1: the peak falls as the radius grows — 63.0, 48.2, 36.6, 29.2 degrees. R 4 is past the coupling range (45–60), past the working 50, past the old 45: the tightest turn the driver could take is not R 4 m. R 6 is over the old 45 and under the working 50 — the same reading the bend and the bottom arc gave before their fixes, and the north turn was the weak point there. R 8 passes both limits, but the north turn is still the overall peak (36.6° at step 143, above the bend's 34.9°). Only at R 10 does the overall peak move back to the bend — the north turn stops being the weak point at all.

Two things that did not bind: grass and curb are 0 at every radius, tractor and trailer, and the margin never runs out — it shrinks as the radius grows (20.05 m at R 4 down to 14.71 m at R 10), but 14.71 m still stands at the widest turn tried. A wider turn is kinder to the trailer and costs margin, but the margin it costs is margin nobody needs. And the wider turn is shorter, not longer: the R 10 full preset is 158 steps against 159–160 at the tighter radii, because the turn starts further east and the west leg shortens.

## Knob 2 — the square (his idea)

Turn 45 degrees, straight, turn 45 degrees — two R 6 m arcs with a straight between them, same as the bend. The straight lets the trailer catch up and straighten out before the second turn.

| Straight | Turn only: steps / length | Turn only: peak | Turn only: margin | Full preset: steps / length / cost | Full preset: worst (where) | Full preset: north window | Full preset: margin | Grass / curb |
|---|---|---|---|---|---|---|---|---|
| S = 2 m | 52 / 51.42 m | **39.7°** at step 42 | 17.05 m at step 42 | 159 / 157.70 m / 1577 | **39.7° at step 145** (the north turn) | 39.7° at step 145 | 17.05 m at step 145 | 0 / 0 |
| S = 3 m | 53 / 52.42 m | **36.9°** at step 43 | 16.45 m at step 43 | 158 / 157.29 m / 1573 | **36.9° at step 145** (the north turn) | 36.9° at step 145 | 16.45 m at step 145 | 0 / 0 |
| S = 5 m | 55 / 54.42 m | **34.9°** at step 45 | 15.13 m at step 45 | 157 / 156.46 m / 1565 | **34.9° at step 146** (the north turn) | 34.9° at step 146 | 15.13 m at step 146 | 0 / 0 |

Measured result, knob 2: the square has the same sweet-spot shape as the bend and the bottom — longer straight, kinder turn — and its best (S = 5 m, 34.9°) ties the bend but never beats the R 10 m arc's 29.2°. The square mattered at the bend because the wide arc put the trailer on the grass; here there is no grass pressure at all (margins 14–20 m), so the wide arc wins outright. The square's best is also marginally shorter than the R 10 arc (157 steps, 156.46 m, cost 1565 against 158 / 156.82 / 1568) — but length is not the judge here, and 5.7 degrees on the angle is worth more than 1 step and 0.36 m.

## The verdict: is R 10 m the best, or just the first that passed?

**R 10 m is the best of those tried — not just the first that passed.** R 8 m also passes both limits (36.6°, grass 0, curb 0), so R 10 was not the only pass. But R 10 buys 7.3 degrees over R 8 (and 19.0 over R 6), and it is the smallest radius that hands the overall peak back to the bend: at R 8 the north turn itself is still the overall peak. A larger radius would buy nothing on the full preset — the overall peak is already the bend's 34.9 degrees, so widening past R 10 cannot move it (not run: the ceiling is the bend, not the north turn, and the margin is already 14.71 m with grass 0 everywhere). The square's best (34.9°) does not beat it either. Baked in: R 10 m — and the reason is now measured, not assumed.

## The checker: it does not trust the sweep

- Baked-in preset through the continuous checker: **PASS** — the arc preset is valid, no false positive on the real route.
- Headline steps/length re-measured: **PASS** — 158 steps, 156.82 m.
- Doctored length (156.82 + 1.0 m): **FAIL** — "length 157.82, measured 156.82". The measured length is real.
- Doctored step count (150 claimed): **FAIL** — "steps 150, measured 158". The measured count is real.
- Sharp north corner (west leg, then north in one step): turn check **FAIL** — heading jumps 90 degrees in one step. The combo check on the same corner measures **93.3 degrees at step 31**, over the old 45 and over the working 50 — and grass stays 0, curb 0. The corner is on pavement but undrivable: the turn check, not the grass, catches it, and the angle shows why the arc, not the corner, is the model.
- Jackknife (tractor 0°, trailer 90°): **90.0 degrees**, over 45 yes, over 50 yes — past the coupling range.

Cross-check, built into the run: the turn-only peak and the full-preset north window agree exactly at every radius (63.0 / 48.2 / 36.6 / 29.2 degrees) and every square length (39.7 / 36.9 / 34.9 degrees) — two independent builds of the same corner, same answer. If they ever disagree, the sweep is wrong, not the corner.

One number to note: the comparison file's docstring says the R 8 turn-only peak is 36.5 degrees; this sweep measures **36.6**, and the comparison README says 36.6 too. The 36.6 is the measured one — both builds in this file agree at 36.6, turn only and full preset.

## What is still a guess

- **The north turn is a MODEL GUESS**, not the driver's path: the west leg row (y = 14), the turn radius (R 10 m), STOP (63, 35), the parking lot north of the lane, and the fence line are his to confirm. If he says the turn is elsewhere, the points change here and the run changes with them.
- The margin is measured to the modelled grass edge. The bay interior is not checked — the bay is one cell deep in this model, a known limit, same as the comparison file.
- The 50-degree working limit is his call, judged against, not a wall; the old 45 is kept visible throughout.

## How to run it

Colab only, simulation only. Download `north-turn-sweep.ipynb` WITHOUT opening it, then Colab File > Upload notebook, pick the file, Run all. The `.py` is the same code — the notebook equals the `.py` apart from the `# --- CELL ---` separator lines — and it runs exit 0.
