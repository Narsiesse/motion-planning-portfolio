# Wiser one quadrant


## What this is

The first Wiser build: Yard B - a site known to the driver; real business name and street address removed. One quadrant, rough grid, 20 × 12, **not to scale**. Separate from the original FROBI draft and from Layers 1–6. Do not change them.

**The bay and gate positions are APPROXIMATE — UNVERIFIED, pending his photos tonight.** Do not quote grid distances as real-yard measurements.

## The story, in his words

From FROBI, out the gate on the avenue, just past the Yard B road (an old road), back into a bay at the back of Wiser. Bear in at the back, hard right again, back in, wait to load or unload, then pull out and exit to the left up a slight grade hill to a gate with both a FOB and a pressure pad, then out to the avenue and turn right back to FROBI.

## What the code does

- **Entry:** back gate (17, 10) west along the back road, hard right south down the west road, east into the open apron to STOP (10, 6).
- **Back-up:** STOP straight south to W1 (10, 1), 5 steps, no angle, no drift. Then the wait — load or unload.
- **Pull-out and exit, Scenario A — gate open:** W1 straight north to STOP, then west and north UP the grade to the exit gate (2, 10). The gate needs BOTH the FOB and the pressure pad.
- **Scenario B — the one change: gate shut.** No FOB, no pressure pad, no exit. The planner says **no path**.
- **The grade:** every step on the west road (x = 5) costs 5 extra. A simulation number, stated — the hill is slight, the price is a model, not a measurement.
- **People on the painted path — his words, added Nov 11:** Wiser also has people walking on painted paths at the back, going to staff parking lots, etc. — the same obstacle type as FROBI: people on painted walkways, slow, on walkways only. The path here is x = 8, from the dock apron north to the staff lots. **APPROXIMATE, pending his photos tonight.** A person walks north, one cell a step: (8, 3) at Time 0, (8, 6) at Time 1, (8, 9) at Time 2. At Time 1 the person is on the exit route — and the planner does NOT say "no path", it goes round the person through the open apron. That is the model showing the option, not the decision: a real driver might still wait rather than swing round a person.
- **The checker** re-adds every step, grade steps included, and catches a doctored total that leaves the grade out, and a jumping route. It also checks the three people times.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same results.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Entry: **19 steps, total cost 213** (includes 3 grade steps at 5 extra each). Route: (17, 10) west along the back road, south down the west road, east into the apron to STOP (10, 6).
- Back-up: **5 steps**, straight south, STOP to W1.
- Scenario A: **10 steps, total cost 123** (includes 3 grade steps). Route: STOP west to the west road, north up the grade to EXIT (2, 10).
- Scenario B: **no path** (gate shut).
- People: Time 0 exit clear, **10 steps, 123**; Time 1 person on the exit route, planner goes round through the apron, **10 steps, 131** (8 more); Time 2 exit clear, **10 steps, 123**. Walkway position approximate, pending photos.
- Checker: entry PASS, back-up PASS, pull-out PASS, Scenario A PASS, Scenario B no-path PASS, doctored total FAIL, jumping route FAIL.

## Where it breaks / limits

- Rough grid, not to scale. Bay and gate positions unverified, pending photos.
- Point planner only — the truck's size is not checked here. No trailer.
- The grade price (5 a step) is a simulation number, not measured.
- The wait at W1 (load/unload) is not modelled — the truck simply stays.
- The between-site drive is a separate draft, not this one.

## Future work

- Re-pin the bay and the gates from his photos, then re-run.
- The whole Wiser yard, not one quadrant.
- The between-site drive, FROBI ↔ Wiser — separate draft, already built.
- Lights at bays, people on walkways at Wiser — same layers as FROBI, later.

## Files

- `wiser-one-quadrant.ipynb` — the Colab notebook..
- `wiser-one-quadrant.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. The entry goes DOWN the west road, the exit goes UP it. Why does the same road cost more on the way out?
2. Why does this gate need BOTH a FOB and a pressure pad?
3. Wiser is the mirror of FROBI. What is the same, what is different — and why does the difference change the plan?

Then one change to try himself, with a prediction first: make the grade cost 10 a step, not 5. Does the entry route change?

## Stop sign at the exit — Nov 12 (his)
- The exit from this yard onto the main road has a stop sign on the yard's property.
- All vehicles must stop before turning onto the main road, regardless of direction — left or right.
- Not yet in the model: the exit is a stop, then turn. A future step.
