# Layer 8 — One in, one out (Yard A)


No real company names, site names, street addresses, or town names are used in this layer. This is Yard A — a food distribution yard known to the driver. The geometry, bays, gates, and operations are real; the site is not named.

## What this is

Separate from the original Yard A draft and from Layers 1–7 and 9. Do not change them. This layer adds ONE thing only: the encounter — one truck comes in while another goes out, and the rule that keeps them apart.

## The story, in his words (Nov 12, 04:17)

- One truck comes in, another is exiting.
- As the truck we focus on leaves B7 and heads out, it meets a truck coming in.
- The exiting truck goes parallel to PC and stops beside PC, and waits for the truck that is entering the yard.
- Reverse, same rule: when our main truck is entering and another combo is exiting, that other combo waits parallel to PC as our main truck enters the yard.
- PC is the parked combo on the bend. Waiting beside PC is the hold point — one truck passes, the other waits.

## What the code does

- **The legs, from the planner:** entry GATE to STOP — **20 steps, cost 208**. Exit leg STOP to GATE — **20 steps, cost 208**, the reverse of the entry, same corridor, same price. The planner does NOT route the exit leg through the hold cell — the hold is a waiting place, not a shortcut.
- **The hold point:** HOLD (16, 8), beside PC at (15, 9) and (16, 9), off the through lane, parallel to it. The entering truck passes the bend at (17, 9) at step 15, (17, 8) at step 16, (17, 7) at step 17. The exiting truck reaches the hold at step 10 and waits 7 steps, leaving at step 18.
- **Scenario A — main truck exits, other truck enters:** main pulls out of B7 (5 steps), runs to the hold (5), waits 7, runs hold to gate (18). Total **35 steps**. The other truck enters, 20 steps, and stays at STOP. Encounter check **PASS** — no meet in 36 time steps.
- **Scenario B — reverse: main truck enters, other combo exits.** Same rule, same numbers — that is the point, not a copy error. The other combo pulls out (5), runs to the hold (5), waits 7, runs to the gate (18). Total **35 steps**. Encounter check **PASS**.
- **Scenario C — nobody waits, the wrong move.** Both trucks drive straight, both from time 0. Encounter check **FAIL — time 12–13: the trucks swap (15, 10) and (14, 10), head-on.** Each truck moves into the cell the other just left. Two trucks, one corridor, nobody waits.
- **Scenario D — waiting in the wrong place.** The exiting truck waits on the road itself, at (17, 9), instead of beside PC. The entering truck reaches (17, 9) at step 15. Encounter check **FAIL — time 15: both trucks at (17, 9).** Waiting counts only if you wait OFF the through lane, beside PC.
- **The checker** lines the two timelines up time by time and catches same-cell meets, head-on swaps, jumps, and driving on blocked cells. It also re-checks the entry and exit legs, and catches a doctored total and a jumping route.

## What is imagined, and what is not

- **Photographed:** the gate and booth (_80/_81), the path near the parked trailers (_85), PC in the yard (_86), Bay 7 and the area in front of it (_87/_88).
- **IMAGINED:** the hold cell (16, 8). No photo shows exactly where a truck pulls in beside PC; the RULE is his words, the CELL is the model's guess. The exit path itself he will show tomorrow — nothing past the gate in this layer is built from the exit path. If his showing moves the hold point, the map moves — not the rule.
- **IMAGINED:** the other truck in the encounter. After hours the yard was quiet, only the fuel driver and his truck on site, so no second truck was photographed. It is there because his words put it there.

## Verified run results

Ran the `.py`, exit 0. Notebook code identical to the `.py`, same output, exit 0.

- GetDistance: 3 across, 1 up = **34**; 2 across, 2 up = **28**.
- Entry: **20 steps, total cost 208**. Exit leg: **20 steps, total cost 208**. Hold cell in the exit leg? **No**.
- Pull-out: **5 steps**, B7 to STOP, straight. STOP to HOLD: **5 steps**. HOLD to GATE: **18 steps**.
- Scenario A: encounter **PASS**, main total **35 steps**, other total **35 steps** (other stays at STOP after step 20).
- Scenario B: encounter **PASS**, other total **35 steps**, main total **35 steps**.
- Scenario C: encounter **FAIL** — head-on swap, time 12–13, (15, 10) and (14, 10).
- Scenario D: encounter **FAIL** — both trucks at (17, 9), time 15.
- Checker: entry PASS; exit leg PASS; doctored total FAIL (218 vs 208); jumping route FAIL.

## Where it breaks / limits

- Rough grid, not to scale. B7 approximate. The hold cell is a guess, pending his exit-path showing tomorrow.
- Point planner only — the truck's size is not checked here. Two trucks are two points, one cell each; a real combo is 4 cells long and 2 wide, so a real "meet" would happen sooner than a point meet.
- One cell per step for both trucks — same speed, no speeding up, no slowing down, no turning time. A real truck takes longer to turn than to drive straight.
- No trailer, no reversing model in the planner. The pull-out is a separate straight line.
- The exit path past the gate is NOT built here — he shows it tomorrow.

## Future work

- His exit path, once he shows it — the real geometry past the gate, and whether the hold point moves.
- Truck size in the encounter: two 4×2 rectangles, not two points — the meet would come sooner, and the hold would need to be further off the road.
- Different speeds: the entering truck faster than the exiting one, or the other way round — when does the wait change?
- A third truck: one waiting at the gate while two move inside.

## Files

- `layer8-one-in-one-out.ipynb` — the Colab notebook..
- `layer8-one-in-one-out.py` — the `.py` twin, same code..
- `README.md` — this file..

## Study first — explain-back questions

In the notebook, with answers **withheld**:

1. The road holds one truck at a time. What is the hold point — and where is it, in plain words?
2. Scenario A passes and Scenario C fails. What is the one difference between them — and what kind of meet happens in Scenario C, at what time?
3. Scenario D fails too, even though the truck waited. Why does waiting on the road not count — and what does that say about WHERE a hold point has to be?
4. Scenario B has the same times as Scenario A. Why — and what does that tell you about the rule?

Then one change to try himself, with a prediction first: the exiting truck waits only 4 steps at the hold instead of 7, then leaves. Does the encounter still pass — and if not, what kind of meet is it?
