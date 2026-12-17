# Best-margin combo — re-measured Nov 13

This file re-measures the best-margin combination for the bend on the CURRENT preset — and bakes in E = 5, because it ties E = 10 on every check at 10 m less driving.

## The question

On the OLD preset the best-margin combination was the bend square S = 5 m PLUS the first turn 10 m further forward (E = 10): bend peak 34.9 degrees, 0 grass, 0 curb, margin 0.79 m (vs 0.47 m for S = 5 alone). It was measured but NEVER baked in. Those numbers were measured on the old preset and may not hold on the current one — so this file re-measures them, one knob at a time, on the current preset as it stands (square S = 5 m, E = 0: 158 steps, 156.82 m, cost 1568; bottom R 10 m, north R 10 m).

Yard A: a food distribution yard known to the driver. **The whole yard, 226 × 83 m, 1-m cells. TO SCALE — no quadrant limit.** START (10, 35) at the gate, STOP (63, 35) on the gate road, B7 at (63, 1). Grass is a HARD no-drive, curb too. The parking-lot patch north of the lane (x 60–67, y 38–39) is a MODEL GUESS, his to confirm.

## The measurement — one knob at a time

The checks for a win: bend peak no worse, grass 0, curb 0, margin better. The bend peak is the geometric bend window (first step off east until the south leg), so it is the bend's own number — not the bottom arc's. Margin is minus the closest approach of a trailer corner to the grass edge: positive means inside the edge.

| Step | The change | Measured result |
|---|---|---|
| STEP 0 — the preset as it stands | Square S = 5 m, E = 0 m. 158 steps, 156.82 m. | Bend peak **34.9° at step 96**; trailer **0 grass**, curb **0**; margin **0.47 m** inside the edge (closest corner (78.92, 37.53), by the shoulder's west end). |
| Knob 1 — the first turn further forward, E = 5 m | Square S = 5 m, E = 5 m. 168 steps, 166.82 m. | Bend peak **34.9° at step 101** (no worse); trailer **0 grass**, curb **0**; margin **0.79 m** (closest corner (93.29, 41.21)). |
| Knob 1 — the first turn further forward, E = 10 m | Square S = 5 m, E = 10 m. 178 steps, 176.82 m. | Bend peak **34.9° at step 106** (no worse); trailer **0 grass**, curb **0**; margin **0.79 m** (closest corner (98.29, 41.21)). |
| Knob 1 — the first turn further forward, E = 15 m | Square S = 5 m, E = 15 m. 188 steps, 186.82 m. | Bend peak **34.9° at step 111** (no worse); trailer **0 grass**, curb **0**; margin **0.79 m** (closest corner (103.29, 41.21)). |
| Knob 2 — the neighbour the other way | Square S = 3 m, E = 10 m. 176 steps, 174.82 m. | Bend peak **36.9° at step 104** (WORSE than 34.9); trailer **0 grass**, curb **0**; margin **0.42 m** (WORSE than 0.47). Loses both ways. |

The full table, from the run:

| Variant | Steps | Length | Cost | Bend peak | Margin | Grass | Curb | Overall peak |
|---|---|---|---|---|---|---|---|---|
| S = 5, E = 0 | 158 | 156.82 m | 1568 | 34.9° at step 96 | 0.47 m | 0 | 0 | 34.9° at step 96 |
| S = 5, E = 5 | 168 | 166.82 m | 1668 | 34.9° at step 101 | 0.79 m | 0 | 0 | 34.9° at step 101 |
| S = 5, E = 10 | 178 | 176.82 m | 1768 | 34.9° at step 106 | 0.79 m | 0 | 0 | 34.9° at step 106 |
| S = 5, E = 15 | 188 | 186.82 m | 1868 | 34.9° at step 111 | 0.79 m | 0 | 0 | 34.9° at step 111 |
| S = 3, E = 10 | 176 | 174.82 m | 1748 | 36.9° at step 104 | 0.42 m | 0 | 0 | 36.9° at step 104 |

Spot check on the baked-in preset (E = 5): bottom arc 29.7° at step 104, north turn 29.2° at step 154, grass 0, curb 0 — the bend is still the peak, and it is unchanged.

## The decision — BAKED IN Nov 13

**S = 5 m, E = 5 m ties E = 10 m on EVERY check: bend peak 34.9° (no worse), 0 grass, 0 curb, margin 0.47 m → 0.79 m — at 10 m less driving.** Baked in Nov 13 (his call: E = 5 over E = 10, same checks, 10 m less driving) as the preset in the comparison file and the four files that share it (`planner-comparison-combo`, `tracking-error-turn`, `whole-stack-frobi`, `checker-on-turn`, `cost-on-turn`): the preset is now **168 steps, 166.82 m, cost 1668** — bend peak 34.9° at step 101, bottom 29.7° at step 104, north 29.2° at step 154, grass 0, curb 0. E = 10 was the interim bake the same day. The lane run is unchanged (53 steps, cost 530); the cost gap is now 1138 at every price.

## Why E = 5, not E = 10 — we measured both

E is how far forward the first hard-right turn starts, in metres. E = 10 was not skipped — it was measured, baked in first the same day, and then beaten by E = 5 on the same checks. Side by side, square S = 5 m throughout:

- **E = 0:** 158 steps, 156.82 m, cost 1568, gap 1038, margin 0.47 m, bend peak 34.9°
- **E = 5 (baked in):** 168 steps, 166.82 m, cost 1668, gap 1138, margin 0.79 m, bend peak 34.9°
- **E = 10:** 178 steps, 176.82 m, cost 1768, gap 1238, margin 0.79 m, bend peak 34.9°
- **E = 15:** 188 steps, 186.82 m, cost 1868, gap 1338, margin 0.79 m, bend peak 34.9°

E = 10 is 10 steps, 10 m, and 100 cost more than E = 5 — and buys nothing. Same bend peak (34.9°), same margin (0.79 m), same 0 grass, same 0 curb. Two reasons, both measured:

1. **The angle does not move with E.** The bend peak is set by the square (S = 5 m), not by where the turn starts. Moving the turn east does not change how sharp it is — the same turn, in the same shape, folds the trailer the same way.
2. **The margin caps.** The margin grows from 0.47 m (E = 0) to 0.79 m (E = 5) and then stops — 0.79 m at E = 5, E = 10, and E = 15 alike. Once the turn clears the shoulder's west end (x = 79), the closest corner rides the straight grass edge at y = 42 instead, and that edge does not move when the turn moves east. There is no more margin to buy.

So E = 5 is the smallest E that gets the full margin — the cheapest route that clears the shoulder with the most room. E = 0 leaves margin on the table (0.47 m); E = 10 and E = 15 pay extra driving for margin that does not exist. That is the whole reason: same checks, 10 m less driving.

## What did not hold, and what did

- The old combination numbers (**179 steps, 178.53 m**) do NOT hold exactly — they were measured with the bottom at R 6 m, before the bottom fix widened it to R 10 m. The re-measure on the E=10 preset reads **178 steps, 176.82 m**.
- The margin (**0.79 m**) and the bend peak (**34.9°**) DO hold exactly.
- **E = 5 ties E = 10 on EVERY check** (same 34.9°, same 0.79 m margin) at 10 m less driving (168 steps, 166.82 m, cost 1668) — and **E = 5 IS baked in** (his call, Nov 13: same checks, 10 m less driving). E = 10 was the interim bake the same day: it tied E = 5 on every check at 10 m more driving (178 steps, 176.82 m, cost 1768).
- **E = 15 buys nothing more:** the margin sits at 0.79 m once the turn clears the shoulder's west end (x = 79) — past it the closest corner rides the straight grass edge at y = 42 instead, and that edge does not move when the turn moves east.
- Moving the turn changes the MARGIN but not the ANGLE: position does not change a turn's sharpness — the same turn, in the same shape, folds the trailer the same way. The margin is about WHERE the turn sits against the grass edge, not how sharp it is.

## Why the square stays S = 5 m

A shorter straight between the two turns (S = 3 m at E = 10 m) loses both ways: bend peak 36.9° and margin 0.42 m. The straight lets the trailer catch up and straighten out before the second turn — too short and it has no room to catch up.

## The checker

The file checks its own claims and catches doctored ones:

- Baked-in preset (E = 5) through the continuous checker: **PASS** (no false positive on the real route).
- Doctored length (167.82 vs 166.82): **FAIL** — the measured length is real.
- Doctored margin (claimed 1.50 m, measured 0.79 m): **FAIL** — the checker re-measures the margin itself.
- True margin claimed (0.79 m): **PASS**.
- One-arc bend R 6 (the error the square fixed), on the current bottom: **FAIL** — worst 48.2° at step 90, 4 grass corners, first at step 91, rear corner (87.82, 42.00).
- 90-degree hop: turn check **FAIL** (heading jumps 90 degrees).
- Jackknife (trailer at 90° to the tractor): **90.0°** — past the coupling range (45–60), past the working 50, past the old 45.

## What is still a guess

- The parking-lot patch north of the lane (x 60–67, y 38–39) is a MODEL GUESS from the satellite, his to confirm.
- PC's spot (22 m long, 1 m clear of the lane edge) is a model guess, his to confirm.
- The working articulation limit is 50° (his call, raised from 45); the old 45 is kept visible. Grass is the HARD line — if the model shows grass, the model is wrong.

## Explain-back

1. E = 10 moves the first turn 10 m further forward, and the whole south leg moves east with it. The bend peak stays 34.9 degrees. Why does moving the turn change the MARGIN but not the ANGLE?
2. The margin sits at 0.79 m at E = 5, E = 10 and E = 15 — it stops growing. What caps it, and where is the closest corner at E = 10?
3. E = 5 ties E = 10 on every check at 10 m less driving. Why is E = 5 baked in — and what would you say to an engineer who asks why not E = 10?
4. S = 3 at E = 10 loses both ways: bend peak 36.9 degrees and margin 0.42 m. Why does a SHORTER straight between the two turns make the bend WORSE on both numbers?
5. The old combination numbers (179 steps, 178.53 m) do not hold on the E=10 preset — the re-measure reads 178 steps, 176.82 m. What changed between the two presets, and which old numbers DO still hold?

Answers are WITHHELD. Study first, like a Lague episode. Predict before you run. Explain after.

## Verification (Nov 13)

- `.py` runs exit 0; notebook == `.py` verified mechanically (10 code cells).
- Code lines ≤ 64 chars (max 59).
- All numbers above match the run output; the sweep reproduces the independent probe exactly.
- Zero real site, company, street or town names (grep-checked).
