# The tape arc — one night's measurements, taken as far as they go
### Nov 28, 2026 — Yard A, Run 2 map + localization lineage

*Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.*

**His ruling (Nov 28, 01:29):** "apply whatever it is to make it better… and also show what we did… get as much as we could out of this and show that we took it the next level, we took it as far as we could."

This is the single record of the whole arc: his tape of Nov 27–28 → the map correction → the two improvements the corrected numbers pointed at, both applied under that ruling, each with its before/after numbers and its fences. The detailed derivations live in `tape-correction-build-note-nov28.md`; this record is the arc in one place.

**Verification grades (VRG):** every run below ran end-to-end at the desk — **grade (a)** — except the apex *placement* inside the map correction, which is **grade (b)** (stated construction, sensitivity-tested; §2). Predictions were stated before each run; grades are in §3 and §4. Misses stand where they fell.

---

## 1. The measurements (his tape, Nov 28, 00:41–00:50)

One curve: the rounded curb curve at the east climb, beside the car-park grass patch — the map's weak spot, the one feature near a driven line that rested on a satellite photo alone.

| Measure | His tape | In metres |
|---|---|---|
| Chord (straight edge to straight edge) | 31 ft 1 in | 9.4742 |
| Rise (at the chord's centre; centre taped at 15 ft 6.5 in — exactly half the chord, consistent) | 9 ft 5.5 in | 2.8829 |
| Tie: apex M → nearest corner C of the white electric transformer box | 105 ft 5 in | 32.131 |
| Range: M → square end corner of the asphalt pavement (E; no curb, not a structure — his correction) | 141 ft 8 in | 43.180 |
| Baseline: E → C | 81 ft 4 in | 24.790 |

Radius from chord + rise: R = (h² + (c/2)²) / (2h) = (8.3111 + 22.4401) / 5.7658 = **5.333 m (17 ft 6 in)**. Arc span 125.3°, a minor arc. The three ranges form a valid triangle — the set closes on itself. This was his second taping of the same curve (Nov 21: R = 4.87 m); the two tapings agree with each other far better than either agrees with the photo.

## 2. The map correction (`frobi-map-run2-tape-nov28.py`)

The Run 2 map carried **no arc at all** at this corner — the grass patch was a rectangle with a square corner. The curve as a feature lived in the localization lineage as a photo fit. The correction is one change to a copied map file (Run 2's file untouched): the patch becomes the rectangle ∪ the taped cap ∪ its shoulder band.

| Quantity | Map (photo) | Tape | Error the tape removes |
|---|---|---|---|
| Radius | 3.34 m | 5.333 m | **+1.99 m — the map's radius was 37% too small** |
| Chord | ≈5.60 m | 9.474 m | +3.87 m |
| Rise | ≈1.52 m | 2.883 m | +1.36 m |
| Raster at the corner | square corner | rounded cap | **40 cells** the map called pavement are grass |

The planner re-run (both maps, same settings, nothing retuned; the old map first reproduced its record digit-for-digit) showed the gain is **truth, not route geometry**: the entry preset, the back-up, and the A* exit are identical to the digit on both maps, because they never touch the corner. What changed is the verdict on his driven exit line: scored clean on the old map (**0 trailer corners on grass**), it puts **6 trailer corners over the real grass cap** on the corrected geometry — steps 91, 106, 107 (×2), 108 (×2), the deepest 4.94 m past the old map's grass edge — plus **1 trailer curb contact**. The old map's "clean" verdict on the exit climb was wrong, and the tape caught it.

Two predictions made before that run **missed, and stand**: the wider radius did not ease any turn (no route drives *on* the curve — it is a boundary the routes pass beside), and no path shifted (the line is fixed; its judging moved). The baseline check also produced a finding: the taped baseline E→C (24.790 m) closes against **no feature the map carries** — the pavement end E is a point the photo-built frame never modelled. The tape creates it (derived position (95.01, 24.91), not yet verified by a second tape).

## 3. Follow-on 1 — the exit line re-anchored west (`exit-reanchor-run-nov28.py`)

The tape job named the knob: the exit loop's waypoint **(130, 44)**, at the top of the climb, is what the six corners indict. Moving it is a manoeuvre change, not a fine-tune — authorized by his 01:29 ruling. One knob only: that waypoint's x decreases; every other waypoint and the greedy builder are unchanged; judging is on the corrected map with Run 2's own judges.

**Prediction P-A, stated before the run:** the smallest sufficient westward move is small relative to the yard — at most 10 m. **HELD — the move is 3 m.**

The sweep (trailer grass corners / peak articulation by move): 0 m → 6 / 79.0° · 1 m → 3 / 86.5° · 2 m → 1 / 93.3° · **3 m → 0 / 135.4°** · 4–7 m → 0 · 8 m → 2 · 9–10 m → 3 · 11–20 m → 2. The clear window is **3–7 m**; past it the trailer re-offends elsewhere (at 8 m: corners at steps 91–92, (135.04, 21.06) and (134.11, 21.19) — the patch rectangle's south edge, not the taped cap). The 3 m move is the window's smallest member.

**Before / after — waypoint (130, 44) → (127, 44), judged on the corrected map:**

| Measure | Before | After |
|---|---|---|
| Steps / cost | 142 / 1520 | 142 / **1504** |
| Route checker | PASS | PASS |
| Trailer grass corners | **6** | **0** |
| Trailer curb contacts | 1 | **0** |
| Corners on tape-flipped cells | 6 | **0** |
| Tractor grass corners | 2 | 1 |
| Peak articulation | 79.0° (step 87) | 135.4° (step 85) |
| Min grass clearance (in-yard corners) | −1.39 m | −0.33 m |

Side effects, located: of the two pre-existing tractor corners, the one at step 86 (133.46, 28.67 — the patch rectangle's SW, present on both maps) clears with the move; the one at step 125 (111.33, 69.46), up at the gate end, remains — it is the −0.33 m clearance above, far from this knob, and was never the tape's business. The line itself changes 28 cells each way.

**The articulation row, stated plainly — the trade inside this improvement.** The peak rises 79.0° → 135.4°, and the rise is a staircase artefact of the greedy builder, proven from the headings: at the corner where the east run turns onto the climb, the original line's headings run 0°, 45°, 45°, 90° (a NE diagonal cut; `turn_check` PASS), while the re-anchored line's run 0°, **135°**, 90° (a NW diagonal cut; `turn_check` FAIL at step 85, a 135.0° jump). The follow model reads the tractor's one-step heading snap as articulation, and the peak tracks the snap across the sweep (45° cut → 79.0° peak; 90° cut at 2 m → 93.3°; 135° cut → 135.4°). The corner itself is the same ~90° turn on every variant. Two honest fences ride on this: the 50° working limit was **already** exceeded at this corner by his original line on both maps (79.0°), so the combo judge's angle flag is not something this move created or could clear; and what the move *does* clear is the offence the tape actually measured — trailer corners on real grass, 6 → 0, and the curb contact with them. The improvement is real where the ground truth speaks, and worse only in a model reading whose mechanism is named above.

## 4. Follow-on 2 — localization v8, the taped witness (`localization-run2-v8/localization-run2-v8.py`)

His Nov 14 plan, kept: v7 ran the satellite estimate; **v8 is the v7 build with the taped arc** — centre (136.67, 30.94), R 5.333, spanning 27.4° → 152.65° through the apex, the corrected map's cap exactly. The diff against v7 is that arc and nothing else: same estimator, same seeds, same sensor parameters, same arc channel (range 15 m, sigma 0.25, gain 0.4), same world. Before v8 ran, v7 was re-run in place and reproduced its filed record exactly (ladder S5 1.42 / S7 2.23; its PNG re-rendered byte-identical) — the before numbers below are measured, not remembered.

**Prediction P-B, stated before the run:** the correction changes the build's stated geometry by 2.71 m, and any verdict depending on the photo distance is suspect until re-run. **HELD on the geometry** — the build itself prints it: distance from the gap point (125.6, 30.2) to the curb arc, **8.47 m (photo) → 5.76 m (taped)**, a 2.71 m move, the true curb closer to the climb than the photo said. **And the suspicion was warranted**: every arc-dependent verdict moved on re-run, so the photo-based numbers are superseded, not confirmed.

**Before / after (worst of 10 seeds; the v5-final control row reproduced identically in both runs):**

| Measure | v7 (photo arc) | v8 (taped arc) |
|---|---|---|
| Stated gap-to-curb distance | 8.47 m | **5.76 m** |
| Ladder, final config: max error | 2.23 m | **1.96 m** |
| — mean error | 0.34 m | **0.24 m** |
| — final-pose error | 0.11 m | 0.16 m |
| — max heading error | 5.6° | **5.2°** |
| Gate payoff: believed clearance, follow-model trailer (true +1.01 m) | +0.00 m (off by −1.01) | **+0.65 m (off by −0.37)** |
| Gate payoff: believed clearance, hitch trailer (knob 4) | +0.46 m (off by −0.55) | +0.44 m (off by −0.57) |
| Modes A and B (no arc channel) | 4.96 m / 4.50 m max | identical to the digit |

The verdict, with its fences: on taped geometry the configuration improves on most of its own measures — headline max −0.27 m, mean −0.10 m, heading −0.4°, and the belief error at the gate post (the payoff nearest the arc's territory) shrinks from −1.01 m to −0.37 m on the follow model. It does **not** get under the 1.0 m bar, and it does **not** beat v5's standing 1.42 m headline — and per v7's own filed diagnosis, the headline max is a single worst draw whose peak sits in the endgame, some 60 m from the arc: a configuration grade, not a knob grade. The final-pose error ticks up 0.05 m and the hitch channel's reading does not move (−0.55 → −0.57) — both reported, neither smoothed. Whether v8 displaces v5 as the adopted configuration is **his word** under the Nov 15 protocol; these numbers do not take it.

## 5. What remains fenced

- **The tape certifies one curve.** Its shape is grade (a); its placement in the map frame is grade (b) — a stated construction standing on the photo-grounded box position, sensitivity-tested (the six-corner finding survives ±1.5 m apex shifts in every direction; the count moves, the existence does not). The rest of the map remains photo-survey (±3–5 m) until taped.
- **E, the pavement end, is derived, not verified** — the tape's triangle puts it at (95.01, 24.91) in the model frame; a future tape can check it.
- **The re-anchored line is a model line.** Its grass verdict is now clean on the corrected map; its articulation peak is a named staircase artefact, and the corner's 50°-limit flag predates the move on both maps.
- **v8 does not displace v5.** The taped witness improved the arc configuration's measures and its gate-post belief; the adopted configuration changes on his word, not on this record's.

## 6. Files

- `tape-correction-build-note-nov28.md` — the correction job: full derivations, residuals, planner comparison.
- `frobi-map-run2-tape-nov28.py` / `.png` — the corrected map (new version; `frobi-map-run2.py` untouched) and its picture.
- `tape-correction-run-nov28.py` — the correction job's run; every §2 number is its printed output.
- `exit-reanchor-run-nov28.py` / `exit-reanchor-nov28.png` — follow-on 1's run (control, corner locations, the 0–20 m sweep, before/after, diagnostics) and its picture: both lines on the corrected map, flipped cells outlined.
- `localization-run2-v8/localization-run2-v8.py` / `.png` — follow-on 2: the v7 build with the taped arc, and its picture. v7's folder is untouched (its re-run for the before numbers re-rendered a byte-identical PNG).
- This record.
