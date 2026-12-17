# FROBI resurvey — questions for his review (Nov 13, 2026)

**What this is:** the map in `map-model-as-built-nov13.png` is the MODEL as built — drawn straight from the code in `planner-comparison-combo.py`, not from the satellite. This file is the list of questions that decide whether the grass in that picture is really there or not.

**How the model got its shape (plain words):**
- The outside box is measured: 226 x 83 m, from Google Maps Measure distance, Nov 7 (226.01 x 83.05 m). 1-m cells.
- The inside was NOT measured. The code lists pavement in 6 blocks (the enter lane, the bend shoulder, the swing block, the apron, the west block, and the small patch at STOP). Everything NOT listed is grass — grass is the default, not a placed feature. So the green in the picture is "we never said it was pavement", not "we measured grass there".
- The file header says "TO SCALE" — but the inside is part guess. The README says it plainer: "Rough model, not a survey. The extent is the measured yard; the truck/combo sizes, PC's spot and offset, the fence line, the west block's pavement, and the north turn's exact radius and STOP point are assumed or model guesses as stated where they appear. The photo is the truth; the grid is the model."
- What he has already said (his ground truth, Nov 13): the real STOP is about 15–20 m further west, in the deeper parking lot in front of the bays; in front of B7 there is a lot of open parking space — no grass, just empty parking lot space in the yard.

**How to use this file:** one question at a time. Each question says what the model currently claims, then what he should check. He answers in his own words — from the yard, from the satellite photo, or from a measurement. He is the guide: nothing is rebuilt before he says the point.

---

## Q1. STOP — where does the truck really stop?

**What the model claims:** STOP is at (63, 35), on the gate road, facing north, on B7's column (x = 63). This is a MODEL GUESS — it was placed by the build, not measured.

**What he already said:** the real STOP is about 15–20 m further west, in the deeper parking lot in front of the bays. The model is not to scale in that direction.

**What to check:** where does the truck really stop? How far west of (63, 35) — is it 15 m, 20 m, or another number? How far is it from the gate road — on the road, or north of it in the parking lot? Does it stop facing north? Is it on B7's column, or west of it?

## Q2. North of the lane, y 38–41, x 33–78 — where does the parking lot end and the grass start?

**What the model claims:** grass — except for one small paved patch, x 60–67, y 38–39, at STOP. That patch is a MODEL GUESS from the satellite (it was added because the north-facing tractor's front corners sit at y ≈ 38.4, where the model had grass). The rest of that strip (x 33–78, y 38–41) is grass only because it was never listed as pavement.

**What to check:** is that whole stretch parking lot (pavement), or is there grass somewhere in it? Where exactly does the parking lot end and the grass start, going north from the lane? Is the patch at STOP in the right place, or is the pavement wider than the patch?

## Q3. The north strip, y 42–81 — grass, pavement, or a mix?

**What the model claims:** all grass, the whole strip, the full width — except the bend shoulder (x 79–225, y 38–41, pavement) and the fence at y = 82. This is the default: nothing up there was ever listed as pavement, so it all came out grass.

**What to check:** is the whole north strip really grass? Is any of it pavement, parking, a road, or something else? What is actually there — and where does the grass start, going north from the lane?

## Q4. The fence line — where is it really?

**What the model claims:** the west edge is x = 0 (except the gate opening, y 34–37) and the north edge is y = 82. Both are a MODEL GUESS — the fence line was placed by the build, not measured.

**What to check:** where is the fence really — the west edge, and the north edge? How far is the fence from the gate road? How far is it from the bays? Is there a fence on the east side too, or only the west and north?

## Q5. PC's spot — where does the parked combo really sit?

**What the model claims:** PC parked at x 66–87, y 30–32 — 22 m long, 3 m wide, 1 m clear of the lane edge. The 1 m is a model guess. The exact spot is his to confirm.

**What to check:** where does the parked combo really sit — which x range, which y range? How far off the lane edge is it — 1 m, or more, or less? Does it sit on the bend the way the model shows it?

## Q6. The bays — bay pitch, and which bays have trailers parked?

**What the model claims:** bay pitch 4 m (assumed). Trailers parked at centres 55, 59, 67, 71 — two west of B7, two east — each 3 m wide, two rows deep at the dock face. B7 itself is open. The dock face (the building) runs the full width, x 32–225, two rows deep (y 0–1).

**What to check:** is the bay pitch really 4 m? Which bays actually have trailers parked in them — and which are open? Is B7 the middle bay of the three, as the model shows? Does the building really run the full width from x = 32?

## Q7. The west block — the open space in front of the bays, how far does it go?

**What the model claims:** the open space in front of the bays, x 1–32, y 2–41, is all pavement, up to the gate road. This is the space the driver swings through.

**What to check:** how far does that open space go — east to x = 32? North to the gate road? Is any of it grass, or blocked by something? Where does it end on the west side?

## Q8. The gate and the enter lane — is the lane 4 m, and where exactly is the gate?

**What the model claims:** the gate (START) is at (10, 35). The enter lane is 4 m wide (y 34–37) and runs the full width of the yard. The 4 m comes from his estimate: the truck is 2.6 m wide, plus about 2 ft each side.

**What to check:** is the lane really 4 m wide? Where exactly is the gate — which x? Does the lane run straight across the whole yard, or does it bend or narrow anywhere?

---

## The method

He answers — one question at a time, in his own words, from the yard, the satellite photo, or a measurement. Then the map gets rebuilt from his answers: pavement where he says pavement, grass where he says grass, nothing left as a default. Nothing is rebuilt before he says the point — he is the guide, the build follows.

## Scope — which files share this map

These files all use this same yard map, so they all need re-measuring once the map is rebuilt. None of them is changed by this package:

- `planner-comparison-combo` (the map lives here)
- `tracking-error-turn`
- `whole-stack-frobi`
- `checker-on-turn`
- `cost-on-turn`
- `best-margin-combo`
- `planner-finds-the-turn`
- `live-replan`
- `exit-optimizer`
- `exit-driver-loop`
- `planner-finds-the-turn-straight-trailer`

The tractor comparison (`planner-comparison-tractor`) uses the same yard too, so it gets the same check. The FROBI feasibility build (`frobi-feasibility`) uses its own small 20 x 12 grid, not this map — it is not in scope.
