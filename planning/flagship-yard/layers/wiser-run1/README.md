# Wiser Run 1


## What this is

The first real-scale Wiser build — Yard B in the portfolio (a site known to the driver; real name and address stay in the private record). Frame **206 × 157 m** at 1 m — his survey dimensions (206.15 × 156.79 m; plant building 116.40 m long). This replaces the rough 20 × 12 quadrant draft as the working Wiser build; the draft stays on file, unchanged.

Built Nov 17, 2026 on his order: the FROBI ↔ Wiser loop is his original idea for the feasibility repo, and Wiser is a leg of it. Both gates are in the build, per his ruling the same night: path to the bay area, then up to the pressure-pad gate, out between the building and the employee parking to the stop sign, then the avenue (the road legs live in the drive build).

## The story, in his words

In the entrance gate off the avenue (sliding gate, always closed, FOB + intercom on a post). Back into a bay at the back — bays **23, 24, 25, 26**, usually **24 is available**. Bear in at the back, hard right, back in, wait to load or unload. Then pull out and exit up the slight grade to the second gate (FOB **and** pressure pad — "PULL FORWARD / AUTOMATIC GATE WILL OPEN"), stop sign on the property, then right onto the avenue back to FROBI.

## What is pinned, and what is still a placement

**Pinned (his survey / photos / word):** frame 206 × 157 m; building 116 m long, NW; back bays 23–26, 24 the target; entrance gate off the avenue, always closed, FOB; exit gate separate, up the grade, FOB + pressure pad; stop sign at the exit; docked trailers in the other bays.

**Placements (v1, approximate — fine-tune with him):** exact gate positions on the north edge; lane lines; the dock-lane height (STOP line); bay door spacing (14 m centres assumed); the west road's line; the grade stretch (y 90–150 on the west road). Gate gaps are drawn 10 m wide, borrowed from the FROBI gate tape (10.22 m) — Wiser's own gate widths are not yet measured.

## What the code does

- **Entry:** A* and his preset both run gate → STOP in front of Bay 24. The preset follows the lanes: south on the gate lane, a wide right swing (R18 arc, drawn magenta on the map) onto the dock lane, west to STOP.
- **Back-up:** STOP straight south 21 m into Bay 24 — the FROBI pattern (both sites back to the bay; common practice, his ruling: Wiser gets the full footprint treatment, not the cheap point version).
- **Combo sweep:** a trailer-follow model (hitch to trailer axle 12 m) runs the entry preset and reports peak articulation and the trailer corners' closest approach to any obstacle. Tractor heading is the path tangent over ±3 steps — a real tractor cannot flicker heading step to step on a grid staircase.
- **Exit, Scenario A:** pull out, swing west, up the west road and the grade to the exit gate. Grade steps (61 of them) cost +5 each — a simulation number, stated, the same convention as the quadrant draft.
- **Exit, Scenario B — the one change: exit gate shut.** No FOB, no pad, no exit. The planner says **no path**.
- **The checker** re-adds every step (base + bends + grade) and catches a doctored total that leaves the grade out, and any route that jumps or passes through an obstacle.

## Verified run results (run by the builder, here, Nov 17)

`wiser-run1.py`, exit 0. Notebook code identical to the `.py`.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Entry preset: **140 steps, cost 1546**, checker PASS. A*: **116 steps, cost 1294**, checker PASS — cheaper because it cuts across the open apron; the preset stays on the lanes, which is why the driver drives it.
- Back-up: **21 steps, cost 210**, straight, checker PASS.
- Exit Scenario A: **275 steps, cost 6098** (61 grade steps), checker PASS. Doctored total with the grade left out: **FAIL**, as designed.
- Exit Scenario B: **no path**.
- Combo sweep on the entry preset: **peak articulation 39.7°** (the line to judge against is 50° — a line, not a wall); **min trailer-corner clearance 4.50 m**, at the entrance gate post as the combo comes in.

## Two bugs caught while building (kept, per house rule)

1. The first sweep froze the trailer heading — the axle was re-placed from the current hitch along the old angle, so the angle could never change, and the sweep reported a false 90.0°. Fixed: the axle chases the hitch (direction from the old axle to the new hitch sets the trailer heading).
2. The second sweep measured articulation against the raw grid-step heading, which flickers up to 45° between steps on a rounded arc — a false 75.5°. Fixed: heading is the ±3-step path tangent. The 39.7° above is the third, honest reading.

## Where it breaks / limits

- Positions are v1 placements (see above). Do not quote lane or bay positions as measurements.
- The back-up is checked for straightness and cost; the footprint sweep runs on the entry, not yet on the back-up or the exit swings.
- The wait at Bay 24 (load/unload dwell) is not timed here — it becomes a timed stage in the loop build, per his ruling.
- People on painted walkways at Wiser (his Nov 11 note: staff paths at the back) are not in this build yet — walkway positions are still his to give.
- The grade price (+5 a step) and gate widths (10 m) are stated assumptions, not measurements.

## Measurements that would pin this build (his offer: Friday or next week)

- Both gate widths (clear opening, post to post).
- Bay door centres — pace or tape the 23→26 spacing.
- STOP distance: dock face to where the tractor stops before the back-in.
- The west road: where it runs relative to the building's west wall.
- One timed real drive, FROBI gate to Wiser gate (pins the drive build).

## Future work

- Fine-tune positions with him; re-run.
- Footprint sweep on the back-up and the exit swings.
- People on painted walkways, once he gives the paths.
- The loop build: FROBI out → drive → this build → dwell → drive back → FROBI home, one chained run.

## Files

- `wiser-run1.py` — the build..
- `wiser-run1.ipynb` — the Colab notebook, code identical to the `.py`..
- `wiser-run1.png` — the map..
- `run-output.txt` — the verified run output.
- `README.md` — this file..

## Q&A

**Q1. Why does A\* come in cheaper than the preset, and why does the driver still drive the preset?**
A* is cheaper (1294 vs 1546) because it cuts straight across the open apron. The preset costs more because it stays on the lanes — the roads the yard actually runs. The planner optimizes cost; the driver follows the yard's rules. Cheapest is not the same as correct.

**Q2. What does the checker catch that the planner cannot catch about itself?**
The planner reports its own total. The checker re-adds the path from scratch — base steps, bends, grade — and compares. When the grade was left out of the total, the planner's number looked fine and the checker failed it. A system grading its own homework cannot catch its own omission.

**Q3. The peak articulation was 39.7°. What set that number — the truck, the trailer, or the swing?**
The swing. The trailer's 12 m hitch-to-axle length sets how much angle a turn of a given radius must produce; the R18 arc sets the radius. A tighter swing would push the peak up toward the 50° line; a wider one brings it down. The truck just follows the path it is given.

**Q4. Scenario B says no path. Is that the planner failing, or the planner telling the truth?**
Telling the truth. With the exit gate shut there is no legal way out of the yard, so "no path" is the correct answer. A planner that invented a route through a closed gate would be the failure.

**Q5. Which numbers in this build are measurements, which are his survey, and which are still placements?**
Measurements: none yet at Wiser — the gate widths and bay spacing are the Friday list. His survey: the frame (206 × 157 m) and the building length (116 m). Placements: gate positions, lane lines, bay spacing, the west road, the grade stretch — all v1, all labelled, all fine-tuned with him before this reads as finished.
