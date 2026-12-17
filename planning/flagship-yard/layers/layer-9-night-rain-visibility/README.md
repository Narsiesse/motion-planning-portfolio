# Layer 9 — Night rain visibility (Yard A)


No real company names, site names, street addresses, or town names are used in this layer. This is Yard A — a food distribution yard known to the driver. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft and from Layers 1–7. Do not change them. This layer adds ONE thing only: what the driver can SEE — the yellow guide lines, at night, in the rain.

## The story, from his words and photos (Nov 11, night)

- **His words, driving in the rain:** street light height and angle and brightness, and rain, and wetness of the road, and night, all affect road line visibility. He barely saw the lines. If the road lines were faded, even harder.
- **The walkway paint is faded** — a yellow line on wet concrete, not fresh.
- **The yellow guide lines in front of Bay 7** — wet concrete, night.
- **The platooning note, same night:** platooning between two yards known to the driver is best studied in bad weather — add slippery roads and hydroplaning. That study is future work, not this layer.

## What the code does

- **The follower** drives the straight back-up, STOP (14, 6) to B7 (14, 1), south, while a steady push shoves it east, toward B6. Same follower as Layer 4 — speed 1 cell a step, look-ahead 2, steering limit 0.3 radians a step.
- **The one new thing is "see every N steps":** how often the follower can see the guide line. On a step where it sees the line, it aims and corrects. On a step where it does not, it holds its last heading — no correction — while the push keeps shoving.
- **Scenario A — day, fresh paint, push 0.2:** sees the line every step. Biggest error **0.38 cells at step 4**, final error **0.23**, drift east **0.23**. Same setting, same answer as Layer 4's push-0.2 run.
- **Scenario B — night, rain, faded paint, push 0.2:** sees the line only every third step. Biggest error **0.60 cells at step 3**, final error **0.43**, drift east **0.43**. It still reaches B7 (0.43 cells off) — but with nearly double the error of the day run.
- **Scenario C — night, rain, faded paint, NO push:** same blindness as B, no shove. Biggest error **0.00**, final **0.00**, drift **0.00**. Blindness alone does not drift the truck; push plus blindness does.
- **The checker** re-measures every error from the positions and the plan, checks the follower arrived at B7, checks the ideal straight back-up, and catches a doctored report and an angled back-up.

## The model, stated plainly

One simulation number — "see every N steps" — stands in for everything his words list: light height, light angle, light brightness, rain, wet road, night, faded paint. **It is NOT measured.** No light was measured, no line was measured. The number is a stand-in, and this layer says so. What IS measured is the error the follower ends up with under each setting — and the checker re-measures it.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same results. (Jupyter is not installed here, so the notebook's code was also run directly, exit 0.)

| Scenario | See the line | Push east | Biggest error | Final error | Drift east | Reached B7? |
|---|---|---|---|---|---|---|
| A — day, fresh paint | every step | 0.2 | 0.38 at step 4 | 0.23 | 0.23 | Yes (0.25 off) |
| B — night, rain, faded | every 3rd step | 0.2 | 0.60 at step 3 | 0.43 | 0.43 | Yes (0.43 off) |
| C — night, rain, faded | every 3rd step | 0.0 | 0.00 | 0.00 | 0.00 | Yes (0.00 off) |

- Checker: tracking PASS on all three; reached PASS on all three; ideal straight back-up PASS; doctored report FAIL (step 3: reported 0.00, measured 0.60); angled back-up FAIL (ends at (15, 1), not B7).

## Where it breaks / limits

- A simple steering rule, not a real controller. Speed is constant; a real driver slows and stops to check.
- The trailer is not modelled — this is the tractor line only, forward first.
- "See every N steps" is a stand-in, not a measurement. Turning it into a measurement needs real yard data: light heights and angles, line paint condition, rain rate — none of it measured here.
- Slippery roads and hydroplaning are future work. The push here is steady, not a skid.
- The yard is level in this model. The push stands in for any sideways shove, and is stated as such.

## Future work

- Measure, don't assume: light positions and line condition in the real yard, then set the visibility number from that.
- Slippery roads and hydroplaning as a varying push — the platooning study in bad weather.
- The same visibility question on the forward route, not just the back-up: what does a follower do when it cannot see the road lines at all?
- A real controller (PID / Stanley / MPC) as the control engineer's work — stated limit, not this layer.

## Files

- `layer9-night-rain-visibility.ipynb` — the Colab notebook..
- `layer9-night-rain-visibility.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. Scenario B has the same push as Scenario A — 0.2 east. Why is its biggest error bigger — and how much bigger?
2. Scenario C has the same blindness as B — see every third step — but no push. Why does it stay on the line — and what does that say about the real problem: the blindness, the push, or the two together?
3. In Scenario B, the follower DID reach B7 — but with a bigger error than in the day. How much bigger — and what does that mean for docking straight into the bay?
4. "See every N steps" is one number standing in for light height, light angle, light brightness, rain, wet road, night, and faded paint. Why is that a model, not a measurement — and what would you have to measure in the real yard to turn it into one?

Then one change to try himself, with a prediction first: set see_every to 2 — the line seen every second step, with push 0.2. Is the biggest error closer to the day number or the night-rain number — and does the follower reach B7?
