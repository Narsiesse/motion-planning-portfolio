# Tape correction — the curb curve measured, the map corrected, the planner re-run
### Nov 28, 2026 — Yard A (FROBI), Run 2 map + his tape of Nov 27–28

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

**His instruction (Nov 28, 01:06):** use tonight's tape measurements to correct the map, re-run the planner, and measure whether accuracy actually gained — "that was the whole point of doing this so we can see if it's more accurate or not."

**Files:** `frobi-map-run2-tape-nov28.py` (the corrected map — a NEW VERSION; `frobi-map-run2.py` is untouched), `frobi-map-run2-tape-nov28.png` (its picture), `tape-correction-run-nov28.py` (this job's run — every number below is its printed output).

**Verification grades (VRG):** the geometry, the residuals and the planner comparison ran end-to-end at the desk — **grade (a)**. The apex *placement* is **grade (b)**: the construction is stated in §3 and sensitivity-tested in §6, but it stands on the photo-grounded box position and the model's own bearing — the tape's triangle could not be trilaterated into the frame outright, for the reason §3 gives. The curve's *shape* is the tape's, grade (a).

---

## 1. The tape (his, Nov 28, 00:41–00:50)

The curve: the rounded curb curve at the east climb, beside the car-park grass patch — the same curve the localization line has been circling since Nov 14 (v7 ran its satellite estimate; v8 was always "the same build on his taped numbers"). It was the map's weak spot: the one feature near a driven line that rested on a photo alone.

| Measure | His tape | In metres |
|---|---|---|
| Chord (straight edge to straight edge, "the long horizontal one") | 31 ft 1 in | 9.4742 |
| Rise (at the chord's centre; centre taped at 15 ft 6.5 in — exactly half the chord, consistent) | 9 ft 5.5 in | 2.8829 |
| Tie: apex M → nearest corner C of the white electric transformer box | 105 ft 5 in | 32.131 |
| Range: M → square end corner of the asphalt pavement (E; no curb, not a structure — his correction, 00:57) | 141 ft 8 in | 43.180 |
| Baseline: E → C | 81 ft 4 in | 24.790 |

Radius from chord + rise: R = (h² + (c/2)²) / (2h) = (8.3111 + 22.4401) / 5.7658 = **5.333 m (17 ft 6 in)**. Arc span 125.3° — a minor arc (rise 2.88 < R 5.33). The three ranges form a valid triangle (32.13 + 24.79 > 43.18; 43.18 − 32.13 < 24.79): the set closes on itself.

This set supersedes his first taping of the same curve (Nov 21: chord 29 ft 9 in, rise 10 ft 2 in, R = 4.87 m) and the photo fit under it (R ≈ 3.2–3.34 m). Two tapings of one curve now agree with each other (R 4.87 → 5.33) far better than either agrees with the photo (3.34) — the shape question is settled by the tape, twice.

## 2. The before error — what the current map carries for this curve

The Run 2 yard map carries **no arc at all** at this corner: the grass patch is a rectangle (x 133–147, y 21–31) with a square corner — an implied radius of zero. The curve as a feature lives in the localization lineage: v7's circle, centre (136.1, 35.6), **R = 3.34 m**, chord ≈ 5.60 m, sagitta ≈ 1.52 m, all read off the satellite photo through the survey anchors.

| Quantity | Map (photo) | Tape | Error the tape removes |
|---|---|---|---|
| Radius | 3.34 m | 5.333 m | **+1.99 m — the map's radius is 37% too small** |
| Chord | ≈5.60 m | 9.474 m | +3.87 m |
| Rise | ≈1.52 m | 2.883 m | +1.36 m |
| Raster at the corner | square rectangle corner | rounded cap | **40 cells** the map called pavement are grass (§4) |

## 3. Placing the apex — trilateration, the baseline residual, and what the map does not carry

Anchors: C, the box's near corner, is the one anchor the map can speak for — the box's modelled centre is (115.4, 11.0) (photo-grounded Nov 14; the box is a point in the model, not a raster feature), and the Nov 15 protocol put the near corner ≈0.9 m from the centre toward the curve. On the model's bearing to the v7 centre, C = (115.98, 11.69).

**The baseline check does not close — and that is a finding.** The taped baseline E→C is 24.790 m. No feature the map carries sits at that distance from C:

| Candidate for E | Map distance to C | Residual vs taped 24.79 |
|---|---|---|
| Patch NW corner (133, 31) | 25.74 | +0.95 |
| Patch SW corner (133, 21) | 19.40 | −5.39 |
| Lot vertex (134, 18) | 19.09 | −5.70 |
| Dock face east end (104, 6) | 13.26 | −11.53 |
| Patch NE corner (147, 31) | 36.54 | +11.75 |
| Staging centre (155, 38) | 47.06 | +22.27 |
| Lot vertex (165, 32) | 53.06 | +28.27 |

The closest candidate (patch NW corner, +0.95 m) is **disproven by its own trilateration**: forcing E = (133, 31) puts the apex at (89.8, 30.4) or (137.8, −11.9) — neither within 40 m of the curve. Conclusion: **the pavement end is not a point the map carries at all.** The photo-built frame (±3–5 m survey tolerance) never modelled it. The tape therefore *creates* the fixed point: with the apex placed (below), E derives to **(95.01, 24.91)** in the model frame — open pavement in the model, no named feature within ~3 m, ~2.7 m north of the docked trailers' noses. Derived, not verified: it is where the taped triangle puts E, and a future tape can check it.

**Placement used (stated, so it can be challenged):** the apex M sits on the model's own bearing from C (toward the v7 centre) at the taped tie: M = (136.67, 36.27). His chord is horizontal — the cap's straights run south on both sides — so the chord line is y = 33.39, the arc's centre is O = (136.67, 30.94), inside the grass as a curb cap's centre should be, and the chord ends are (131.93, 33.39) and (141.40, 33.39).

**Apex shift (the before/after position error):** against the v7 circle's own apex readings, the taped apex sits **2.70 m** from the polyline's midpoint reading (139.37, 36.29) and **4.07 m** from the minor-arc sagitta reading (132.83, 34.91). And the tie grades the Nov 15 estimate on record kindly: centre-based ≈32.4 (tape 32.13, residual −0.27), corner-based ≈31.5 (residual +0.63). Read together: **the model's apex *range* from the box was already good to ~0.6 m; its *shape* was wrong by metres.** The photo found the corner; it misread the curve.

One more distance the tape moves: from the localization gap point (125.6, 30.2), the arc stood 8.47 m away on the photo fit; on the taped arc it stands **5.76 m** — the true curb is closer to the climb than the photo said. That is v8's business (the localization build his plan already owns), noted here, not run.

## 4. The corrected map

`frobi-map-run2-tape-nov28.py` — Run 2's file copied, ONE change: the patch becomes the rectangle **plus** the taped cap (the arc segment of circle (O, 5.333) at or north of the chord line) **plus** the band between the chord ends from the rectangle's top edge up to the chord line (the cap's shoulders, drawn vertical — the neutral join; the tape certifies the cap, the band is the stated join). Everything else — frame, fence, island, PC, trailers, STOP, B7, all machinery and judges — is Run 2's, unchanged. Raster effect: **40 cells flip pavement → grass, 0 flip back** (x 132–140, y 31–35).

## 5. The planner re-run — both maps, same settings, nothing retuned

Machinery: Run 2's own — the tuned preset (trial 217 knobs: fence-parallel entry, R20 bigger turn), the back-up segment STOP → B7, his exit loop (the comparison build's greedy builder and FT4 waypoints — a fixed driven line, map-blind by construction; what changes is its judging), and A* B7 → gate. First, the VRG reproduction rung: on the old map the preset reproduces the record **digit-for-digit** — 91 steps, 89.73 m, cost 897, whole-route peak 29.2° at step 88, bend peak 15.1° at step 33, fence clearance 2.88 m, NO ISSUES. The comparison below is therefore measured, not remembered.

| Route | Measure | Old map | Corrected map |
|---|---|---|---|
| **Preset (entry)** | steps / length / cost | 91 / 89.73 m / 897 | 91 / 89.73 m / 897 |
| | peak articulation (whole / bend) | 29.2° / 15.1° | 29.2° / 15.1° |
| | checker / true judge | PASS / NO ISSUES | PASS / NO ISSUES |
| | min clearance to grass / to box point | 1.49 m / 23.13 m | 1.49 m / 23.13 m |
| **Back-up STOP → B7** | steps / length | 44 / 44.18 m | 44 / 44.18 m |
| | combo | PASS, peak 0.0°, grass 0 | PASS, peak 0.0°, grass 0 |
| **Exit loop (his line)** | steps / cost | 142 / 1520 | 142 / 1520 (same cells) |
| | route checker | PASS | PASS |
| | combo peak articulation | 79.0° (step 87) | 79.0° (step 87) |
| | trailer grass corners | **0** | **6** |
| | curb contacts (trailer) | 0 | 1 |
| | min clearance to box point | 9.85 m | 9.85 m |
| **A\* exit B7 → gate** | steps / cost | 74 / 832 | 74 / 832 |
| | checker | PASS | PASS |
| | combo peak / trailer grass | 71.2° / 7 | 71.2° / 7 |

Identical rows are the control doing its job: the correction is local (one corner), and every route that never goes near that corner is untouched to the digit. The back-up's footprint line reads FAIL on both maps for the known dock artefact — at step 42 a rear corner hangs 0.03 m south of the map's edge as the rig docks (the same artefact family the Run 2 record names at the loop's start); the record's portion-wise judging of the back-up stands, and tonight's point is old-vs-new: identical.

**The decisive check — did the old map's planned path cross grass where the corrected geometry says pavement, or vice versa?** The correction only adds grass, so the second direction cannot occur (0 cells flip back). The first direction **occurs, on his driven exit line**: six trailer corners that the old map scored as clean pavement land on flipped cells — steps **91, 106, 107 (×2), 108 (×2)**, on the east-side climb and the turn onto the gate road — at (132.23, 31.29), (133.75, 31.89), (132.44, 32.85), (134.77, 33.84), (133.53, 34.62), (135.69, 35.94). Measured against the old map's grass edge, those corners stand up to **4.94 m inside ground the old map called open pavement** (the deepest, (135.69, 35.94), is 4.94 m north of the rectangle's top edge). The old A* exit path never uses the flipped cells (its line stays west), so A* is unchanged — the incursion belongs to his loop's wider swing, which is exactly the line a driver actually drives.

## 6. Predictions, graded — both miss, and the misses are the finding

- **P1 — "the wider true radius eases the turn, so peak articulation on the corrected map is LOWER": MISS.** Every peak is identical to the digit (preset 29.2°/15.1°, loop 79.0°, A* 71.2°). The premise was wrong: no planned turn drives *on* this curve. The curve is a grass boundary the routes pass *beside*, not an arc any route follows — a wider radius there changes what the ground *is*, not how the truck turns.
- **P2 — "the planned path shifts by roughly the apex-shift distance (2.7–4.1 m)": MISS, as stated.** No planned path shifts at all (0 cells change on every route). What shifts is the *verdict* on the fixed driven line: six corners move from "clean" to "on grass" without the line moving a centimetre. The correction's effect is truth, not route geometry.

**Sensitivity (does the headline survive placement error?):** with the apex shifted ±1.5 m in each of the four directions, the old loop judged on the shifted corrected maps draws grass-corner totals of 5, 23, 9, 6 (base placement: 8 = 2 footprint + 6 combo; old map: 2) — the count is placement-sensitive, the existence is not: under every placement the driven line clips the cap. A* stays 74/832 under all four shifts.

## 7. Did we gain? — the answer, fenced

**Yes — a measured gain, of a specific kind.** The map's weakest feature went from a photo guess (R 3.34, square raster corner, no surveyed position) to tape geometry (R 5.333, chord and rise taped twice, apex ranged from a fixed point), and the gain is visible in the only place it could appear: the judging of the line that passes the corner. The old map certified the exit climb clean; the corrected map shows the trailer overhanging the real grass cap by up to ~4.9 m at six corners. Nothing else moved — which is itself the second half of the answer: the entry preset, the back-up and A* were already as accurate as this correction can make them, because they never touch the corner.

**The fence:** tonight's tape certifies this one curve — its shape at grade (a), its placement at grade (b) on a stated construction. It says nothing about the rest of the map, which remains photo-survey (±3–5 m) until taped. Two follow-ons the numbers point at, both his call, neither built tonight: (i) his exit line, re-anchored west at the climb (the (130, 44) waypoint is the knob the six corners indict), is a manoeuvre change, not a fine-tune; (ii) localization v8 — the build his Nov 14 plan already names — now has its taped witness, and the witness says the curb stands 5.76 m from the gap point, not 8.47.
