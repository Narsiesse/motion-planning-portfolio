# Wiser Run 3 — build note (Dec 1, 2026)

**What this is:** a copy of `wiser-run2/` into `wiser-run3/` (Run 2 untouched), with ONE change: his four-trailer row added as blocked cells across the apron diagonal. Directed by Narsiesse from the cab, Dec 1, 2026, ~22:12 EST, after he identified the row of four trailers in the Feb 2022 still and diagnosed the Run 2 A* fault himself (a point/dot planner, distance-only cost, no trailers drawn).

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## His direction and the numbers used

- **Add the four trailers** from the still as a blocked row: one trailer's dimension, multiplied by four, spacing estimated at **18 inches to 2 feet** between trailers — placed so the A* diagonal dies and the only route is his road.
- **Exception he stated:** do NOT block the wrap-around bay at the front entrance — the bay just as you come in on the left, hard left a few metres inside the gate, wrapping around the building. That access stays open.
- **Footprint chosen:** one trailer = **3 m wide × 16 m long**, long axis north–south (parked perpendicular along the corridor, as trailers stand at the elbow). Why not the file's 15 m docked blocks: those are whole rows of trailers against the building, not one trailer. A real 53 ft trailer is ~2.6 m × ~16.2 m, so 3 × 16 is the truer single-trailer unit.
- **Spacing:** pitch 3.5 m = 3 m trailer + **0.5 m gap (~20 in, inside his 18 in–2 ft band)**. On the 1 m grid each trailer fills the 3 cells from the round-half-up of its real start, so drawn gaps come out 0–1 cells and average his 0.5 m.
- **Placement:** y 100..115; trailers at x 106..108, 110..112, 113..115, 117..119 — centred on the Run 2 diagonal's midsection (112, 108), on the apron south of the entry corridor, the ground he says is occupied from ~20 m in to the turn. West end starts **31 m east of GATE_IN**, clear of the gate's left-turn area — the wrap-around bay route stays open, as he ordered.

## His amendment on the row's width (Dec 1, 22:15 EST, his words)

> "The row may be wider. We're just using what we can there now. I know the row is wider."

Four trailers is the **minimum the photo supports**, so four is what is modelled. Per his ground truth the real row is **wider than four** — and that wider real-world row is what closes the one gap the Run 3 A* still threads (below). The modelled row was **not** widened past four on the builder's own say-so.

## Run output (desk run, end-to-end, Dec 1, 2026)

```
GetDistance check (FROBI house numbers): 34 28 (expect 34 28)
ENTRY preset (his line): 137 steps, cost 1458
ENTRY A* cheapest: 92 steps, cost 1188
BACK-IN preset (reverse, from past the bay): 103 steps, cost 1150 - docked at Bay (empty slot)
PULL-OUT preset: 127 steps, cost 1334
EXIT preset: 104 steps, cost 1363 (incl. grade steps at +5)
CHECKER: exit total with grade omitted = 1128 -> FAIL as designed
EXIT Scenario B (pad gate shut): no path - correct
COMBO SWEEP (entry): peak articulation 31.1 deg (his line: 50), min trailer-corner clearance 4.78 m
COMBO SWEEP (pull-out + exit): peak articulation 35.7 deg, min trailer-corner clearance 0.18 m
COMBO SWEEP (back-in, run in travel order): peak articulation 14.0 deg, min clearance 0.48 m
map saved: wiser-run3.png
```

**Unchanged from Run 2 (verified line by line):** entry preset 137 steps / cost 1458; back-in 103/1150; pull-out 127/1334; exit 104/1363; grade-omitted checker FAILs as designed; pad gate shut = **no path — correct**; all three combo sweeps identical (entry 31.1° / 4.78 m, pull-out + exit 35.7° / 0.18 m, back-in 14.0° / 0.48 m). His road, his presets, and every checker behave exactly as in Run 2.

## The finding — the straight diagonal is dead; a dogleg survives through one slot

Run 2's A* ran a straight hypotenuse, GATE_IN → STOP, 84 steps / cost 1140. Run 3's A* path (corner points read off the returned path):

**(75,150) → (109,116) → (116,116) → (116,99) → (117,99) → (150,66)** — 92 steps, cost **1188**.

- **No A* cell touches a trailer.** Zero path cells inside the four footprints. The straight hypotenuse through the trailers is dead — as he said, it would take a flying truck.
- **What survives is a dogleg, not the road.** The path diagonals from the gate to the row's north-west corner, runs east along the row's north edge at y=116, then turns south and **threads the 1-cell slot at x=116 — the free column between the third trailer (x 113..115) and the fourth (x 117..119)** — straight down through the row band (y 115→100, all 16 cells at x=116), exits at (116,99), and diagonals on to STOP. (A second drawn slot at x=109, between the first and second trailers, exists but was not used.)
- **Why the slot exists:** it is the 1 m grid's rounding of his 0.5 m spacing. The real gap between those trailers is ~0.5 m — no truck fits through it. A point planner fits anywhere a single cell is free; that is the same dot-planner fault he diagnosed in Run 2, now reduced to one cell column.
- **Cost honesty:** 1188 is still 270 cheaper than his road's 1458, so "no shorter path" is **not** achieved by the four-trailer model alone. The row was NOT widened, lengthened, or re-spaced past his stated numbers to force the result. Per his amendment, his wider real-world row is what closes the x=116 slot in the real yard; his Dec 2 ballpark survey of the entry stretch sizes that row, and a later run can draw it at the width he measures.

## Verification / grade

- **Grade (a) for the desk build:** `wiser-run3.py` ran end-to-end here, output in hand (above, also in `run-output.txt`); map saved as `wiser-run3.png` and read back — the row and the dashed A* dogleg render as analysed.
- **Notebook seam tested:** `wiser-run3.ipynb` code cell is byte-identical to the .py (verified programmatically, as Run 2 kept them); the code cell was extracted from the delivered .ipynb and run standalone — output byte-identical to the .py run, map produced. (nbconvert is not installed on this machine, so the seam test ran the cell source directly rather than through a Jupyter kernel.)
- His side still owed, as always: his run/review of Run 3 and the Dec 2 ballpark survey of the real row's width.

## WISER BUILD — HELD BY HIS WORD (Dec 2, 2026, 09:34 EST)

On the Run 3 map question he chose NEITHER option offered (not 'accept the reading', not 're-draw'). His ruling: stop creating for an unfinished yard; the route and path in the current model are not even correct; he will get more Wiser trailer measurements so the yard design is accurate; the build stays paused until those measurements come. He directed Beulah to go back to the path he already showed and that was already agreed (his drawn line / agreed route in the earlier build image) — and recorded his statement that what Beulah described last night is not what he saw in an image she sent. Do NOT re-draw, re-run, or extend the Wiser model until his trailer measurements land and he reopens it. The Dec 2-shift ballpark/trailer-row measurement and the 16 ft re-check are his to bring.
