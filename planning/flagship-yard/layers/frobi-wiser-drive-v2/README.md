# FROBI to Wiser drive — v2, his route


## What changed from v1

v1 ran on the Google Maps route — the bridge street → the avenue → the Yard B street, 5.3 km. **His ground truth (Nov 12) superseded that route**: his drive uses neither the bridge street nor the Yard B street. v2 is built on his route, with the decision points he named on Nov 14. v1 is held in the in-house archive, unchanged — its numbers belong to a route he does not drive.

## The route, in his words

Out the gate, to the end of the driveway, **right on the Yard A street**, **quick right onto the avenue**, then straight until the Wiser location. The entry is on the avenue itself — across from a small mall, about **150 m past the cross street**, on the **left**, at the **end of a concrete median**.

Decision points (his road reports, Nov 14 — the set is his; their order along the road in the model is approximate):

- **Lights:** four lights along the avenue (the second at the arena entry)
- **Roundabout:** where the avenue meets the cross street — he takes the **2nd exit**

## Distances — read this first

- **Straight line: 3.41 km. VERIFIED** — haversine from the two site coordinates; the code re-adds the maths itself.
- **His route: 4.60 km. ESTIMATE.** Derivation: 3.41 km × a road factor of ~1.35 for a direct route (the Maps route, on different roads, measured 5.3 km = a factor of 1.55). The eight segment lengths are rough pieces that sum to the estimate. **One timed real drive replaces the whole table** — that measurement is on the Friday/next-week list. If a segment is wrong, the segments move — not the method.
- **Speed: 50 km/h**, stated assumption, urban road. Not measured.

## Waits (simulation numbers, stated)

Red light 30 s (green 0) · busy roundabout 15 s (clear 0) · FOB gate stop at the Wiser entrance 20 s (every entry — the gate is always closed) · pressure-pad gate 10 s (every exit) · stop sign at the Wiser exit 5 s (every exit — his Nov 12 note: all vehicles stop before turning onto the avenue).

## Verified run results (run by the builder, here, Nov 17)

`frobi-wiser-drive-v2.py`, exit 0. Notebook code identical to the `.py`.

- Moving time at 50 km/h over 4.60 km: **331 s**.
- **Outbound A** (all green, roundabout clear, FOB stop): **351 s**. **Outbound B** (two reds, roundabout busy): **426 s**.
- **Return A** (stop sign + pad gate, lights green): **346 s**. **Return B**: **421 s**. The return is NOT the outbound backwards — leaving Wiser carries the stop sign and the pad gate; arriving carries the FOB stop.
- **Round trip: A 697 s (11.6 min), B 847 s (14.1 min).**
- Checker: segment sum PASS; straight line claimed as road distance **FAIL**; outbound B with the waits left out **FAIL** — both as designed.

## Where it breaks / limits

- The 4.60 km is an estimate and every time here inherits it. The old "Maps usual ~17 min" comparison belonged to the Maps route and does not carry over.
- Segment lengths and the decision points' order along the road are approximate.
- Traffic is not modelled; the waits are stated simulation numbers, not light timings.

## Future work

- His timed drive (gate to gate, both ways) replaces the estimate; segments re-fit to it.
- Then this leg chains into the loop build: FROBI out → this drive → Wiser Run 1 → dwell → return → FROBI home.

## Files

- `frobi-wiser-drive-v2.py` — the build..
- `frobi-wiser-drive-v2.ipynb` — the Colab notebook, code identical..
- `run-output.txt` — the verified run output.
- `README.md` — this file..

## Q&A

**Q1. Why did the distance drop from 5.3 km to 4.60 km between v1 and v2 — did the road get shorter?**
No — the route changed. The 5.3 km was measured on the Maps route (the bridge street, the Yard B street), which the driver does not drive. His route is more direct, so its estimate is shorter. And the two numbers have different standing: 5.3 was measured (on the wrong route); 4.60 is an estimate (on the right one) until his timed drive measures it.

**Q2. Why is the return trip not just the outbound trip backwards?**
The gates differ by direction. Arriving at Wiser costs the FOB stop at the entrance. Leaving costs the stop sign and the pressure-pad gate. Same road, different work at the ends — so the model prices them separately (351 s out vs 346 s back, Scenario A).

**Q3. Which numbers here are verified, and which single run replaces the biggest estimate?**
Verified: the 3.41 km straight line (the code re-adds the haversine itself) and the arithmetic of every total (the checker re-adds them). Estimated: the 4.60 km road distance and everything timed from it. One timed real drive, FROBI gate to Wiser gate, replaces the estimate with a measurement.
