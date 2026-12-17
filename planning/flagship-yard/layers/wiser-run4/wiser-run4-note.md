# Wiser Run 4 — build note (Dec 3, 2026)

**What this is:** a copy of `wiser-run3/` into `wiser-run4/` (Runs 2 and 3 untouched), with ONE change: the trailer row is now his measured row — **13 reefers** at tonight's spacing — plus one judging addition (the A* path is run through the trailer sweep and its corners printed). Planner, presets, checker and sweeps are byte-identical to Runs 2–3: the only changed variable is the world.

Built with AI assistance (Beulah), directed, and to be reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## Hold status

The Dec 2 hold (09:34) was measurement-gated: "pause until more Wiser trailer measurements come." Tonight the measurements came (13-count, 2–4 ft gaps, the four bend anchors, the 25-pace average), and at ~00:04 EST Dec 3 he directed this run himself: "do a new one with these trailers... using those pacing measurements... see which route they pick." The hold is lifted by his word for this run.

## His direction and the numbers used

- **13 reefers**, 53 ft each. Same unit footprint as Run 3: 3 m wide × 16 m long, long axis north–south, band y 100..115.
- **Spacing 2–4 ft** → pitch 3.9 m = 3 m trailer + 0.9 m gap (3 ft, the middle of his band).
- **Placement:** anchored on Run 3's east end — last trailer at x 117..119, the end he identifies as the long-standing four on the bend that match the aerial photos — and extended west: starts at x 70, 74, 78, 82, 86, 90, 94, 98, 101, 105, 109, 113, 117. (East-end starts shift ≤1 m vs Run 3 because tonight's 0.9 m gap replaces Dec 1's 0.5 m — his new dial, stated, not silent.)
- **Pacing cross-check (labelled):** his 25-pace average, building to first roof, ≈ 18.5 m at his height-estimated pace (~0.74 m). The docked band's east edge is x 54, so a first roof near x 72 is what the pacing predicts; the row's west end at x 70 sits within ~2 m of it. The anchor and pitch were set before the comparison — agreement, not a fit. The 25-pace line's endpoints ("that building", "the first roof") are still his to pin exactly.

## Record correction (Run 3)

Run 3's four-trailer row was **his Dec 1 direction**, taken from the Feb 2022 still — not a builder invention. What failed in Run 3 was the 1 m grid rounding his 0.5 m spacing into a threadable slot, and the description of that night not matching what he saw. Tonight's ground truth (13, solid) replaces the photo read (4, minimum the still supports). Beulah's Dec 2, 23:58 voice summary ("my additions, my error") oversimplified this and is corrected here.

## Run output (desk run, end-to-end, Dec 3, 2026)

```
GetDistance check (FROBI house numbers): 34 28 (expect 34 28)
ENTRY preset (his line): 137 steps, cost 1458
ENTRY A* cheapest: 92 steps, cost 1188
ENTRY A* corners: [(75, 150), (109, 116), (116, 116), (116, 99), (117, 99), (150, 66)]
COMBO SWEEP (entry A*): peak articulation 51.7 deg, min trailer-corner clearance 0.11 m
A* cells inside the trailer-row band: 16
BACK-IN preset: 103 steps, cost 1150 - docked at Bay (empty slot)
PULL-OUT preset: 127 steps, cost 1334
EXIT preset: 104 steps, cost 1363 (incl. grade steps at +5)
CHECKER: exit total with grade omitted = 1128 -> FAIL as designed
EXIT Scenario B (pad gate shut): no path - correct
COMBO SWEEP (entry): peak articulation 31.1 deg, min trailer-corner clearance 4.78 m
COMBO SWEEP (pull-out + exit): peak articulation 35.7 deg, min clearance 0.18 m
COMBO SWEEP (back-in, run in travel order): peak articulation 14.0 deg, min clearance 0.48 m
map saved: wiser-run4.png
```

**Unchanged from Runs 2–3 (verified line by line):** every preset cost, the grade-omitted checker FAIL, pad-gate-shut = no path, and all three combo sweeps of his road. The corrected world did not move his road at all.

## The finding — the world is fixed; the point planner is the remaining cheat

- The A* pick is **identical to Run 3**: same dogleg, same corners, same cost 1188 vs his road's 1458. It runs the row's north edge at y=116 and drops through the 1-cell slot at x=116, between the trailers at 113..115 and 117..119 (16 path cells inside the row band — that column). Widening the row westward changed nothing the planner uses: the slot it threads sits at the east end, where the grid still rounds a 0.9 m gap into one free column.
- No prediction was registered with him before this run; the desk expectation was that an east-end slot would persist. Recorded as an expectation, not a prediction.
- **The sweep convicts the route physically:** peak articulation **51.7°** — over his 50° line — and minimum trailer-corner clearance **0.11 m**: the trailer corners would clip the row. A point fits through a 3 ft gap; a truck-and-trailer does not. With the dials right, the reading is clean: it is no longer the world that's wrong — it is the planner, pricing a route no combo can drive. This is the same dot-planner fault he diagnosed in Run 2, now isolated as the only remaining error source.
- **Not done, on purpose:** no footprint inflation, no spacing fudge, no planner change to force his road to win. The next dial — making the planner respect the truck's footprint — is his call.

## Verification / grade

- **Grade (a) for the desk build:** `wiser-run4.py` ran end-to-end here, output in hand (above, also in `run4-output.txt`); map saved as `wiser-run4.png` and read back — the 13-trailer row and the dashed dogleg render as analysed.
- **Notebook seam tested:** `wiser-run4.ipynb`'s single code cell is byte-identical to the .py; the cell was extracted and run standalone — output byte-identical to the .py run.
- His side still owed, as always: his review of Run 4 (and his 2 AM screenshots for the Run 3 dispute file).
