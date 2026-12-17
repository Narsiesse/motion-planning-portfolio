# Build note — object layer notebook (Level 1 + Level 2)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Built Nov 24, 2026, at his direction the same day he raised the idea.
Deliverables in this folder (new files only; nothing existing was
modified):

- `object-layer-level1-2.ipynb` — 11 cells: 5 markdown, 6 code.
- This build note.

## What it is

A CPU-only, Run-all Colab notebook that builds the object layer for
the drive segment between the two yards, in two levels, then grades
the second level against the first:

1. **Level 1 — ground-truth object layer.** Every surveyed object on
   the route as data: id, type, s-position (metres along the route
   from Yard A), and a behaviour rule — what the object asks of the
   plan. 27 objects: 9 painted crosswalks (yield zones), 4 pedestrian
   signs, 1 pedestrian-light crosswalk (stop only if activated), 2
   unmarked trail crossings (caution zones) with their 2 warning signs
   and 2 medians with handrails, 3 bus stops (stop-behind-or-pass
   rule), 1 fire department (awareness zone), 1 continuous concrete
   median (a physical object spanning most of the route), 1
   manoeuvre-anticipation point (lane change LEFT prepared before the
   left turn onto the entry), and the destination entry (the site's
   front entrance).
2. **Level 2 — simulated perception.** A `detect()` pass over the
   route. Objects register by channel — paint, sign, structure — when
   the truck comes within the sensor-range parameter; the anticipation
   point passes through from the map. The unmarked trail crossings
   have **no channel**: they enter the perceived layer only by
   inference, when **both** their warning sign and their median with
   handrails were picked up. Miss either piece of evidence and the
   crossing is absent from the perceived layer.
3. **The checker.** Grades perceived vs truth and sorts every truth
   object into perceived / inferred / missed, each miss reported with
   its planning consequence. It runs on the main pass and on a forced
   case (sign channel disabled).

It stands alone now and is built to plug into the future chained-loop
notebook (Run 2 + drive + Run 2 as one loop): the drive segment's
object layer is this notebook's output shape — a truth layer, a
perceived layer, and a checker report.

## Design decisions

- **Anonymization is structural, not cosmetic.** No real street,
  site, company, or town names appear anywhere in the notebook. The
  yards are Yard A and Yard B; every object carries a role label
  ("pedestrian-light crosswalk", "trail crossing 1"). The one real
  name in his survey was replaced by its role before it reached the
  data.
- **Counts are surveyed; positions are now map-measured.** The object
  counts come from his drive survey (nine painted crosswalks, one
  pedestrian-light crosswalk, two unmarked trail crossings).
  Positions originally were schematic placement along a ~4.6 km road
  estimate; the Nov 24 satellite pass replaced them (see Measurement
  reconciliation below). Every object now carries a source tag —
  `satellite_measured`, `driver_surveyed`, or `schematic_parameter` —
  stated in the notebook's title cell, in the summary JSON, and here.
  The painted-crosswalk count (nine) was independently confirmed
  from above.
- **The pedestrian-light crosswalk is not a traffic light.** It is
  modelled as its own object type whose rule is "stop only if
  activated", with activation a chosen parameter (`PED_LIGHT_ACTIVATED`,
  set True in the demo so the stop consequence shows). It is never
  folded into a generic traffic-light category.
- **Inference needs both legs.** Sign alone or median alone does not
  create a trail crossing in the perceived layer. This is the build's
  central claim: the crossing with no paint is a reasoning product,
  and the checker shows exactly what its loss costs (caution zone
  absent while the crossing is still in the world).
- **The anticipation point is map data, not a detection.** It is
  labelled `how = "map"` in the perceived layer so no reader mistakes
  it for something a sensor found.

## Parameters (chosen, except the measured route length)

- `ROUTE_LENGTH_M = 5060` — the satellite-measured route length
  (~5.06 km, ±40 m class). A measurement now, not a parameter.
- `SENSOR_RANGE_M = 60` — simulated perception range; an object
  registers that many metres before the truck reaches it.
- `BUS_STOP_COUNT = 3` — the survey noted bus stops along the route
  but did not count them; the count is a labelled parameter and their
  positions are schematic.
- `PED_LIGHT_ACTIVATED = True` — demo setting for the
  pedestrian-light crosswalk.
- Forced case: `disabled_channels = {"sign"}` — a pass in which no
  signs are read at all.

## Measurement reconciliation — Nov 24, 2026

A satellite measurement pass over the drive segment (same day, after
the first build) replaced the schematic positions, and the driver
ruled on every disagreement. Role labels only, as everywhere in this
build:

- **Route length:** measured at ~5.06 km (was the ~4.6 km road
  estimate). Positions are now map-measured, ±40 m class.
- **Painted crosswalks:** the pass counted nine across the main
  road — the driver's surveyed count, confirmed independently from
  above.
- **Trail crossings:** both located from above (the trails are
  visible crossing the road corridor). Their warning signs and
  medians with handrails stay driver-surveyed — they cannot be read
  from above — and the inference rule is unchanged: a crossing is
  inferred only when both its sign and its median were picked up.
- **Median:** what the survey carried as separate medians is one
  continuous raised median running from s=1060 to the destination
  entry at s=5060; the layer now carries it as a single object with
  a length. The two medians with handrails at the trail crossings
  remain separate objects — they carry the inference role.
- **Fire department:** the driver's ~+300 m past the
  pedestrian-light crosswalk was his guess, and he ruled "use your
  data": the object now sits at the measured s=2900 (about
  550–600 m past the crosswalk junction).
- **Start leg:** the satellite pass initially misread the exit as a
  hop via a different street. Driver ground truth governs: a service
  road runs out of the site parallel to the main road, with about
  7 m of grass between the two roads — from above, the grass reads
  as a green finger — joining at the start street, then a right turn
  onto the main road.
- **Roundabout:** carries the driver's name for it (he can supply
  more names if needed); the satellite labels disagreed and were not
  used.
- **Destination entry:** the entry at the end of the route is the
  site's front entrance; the site also has a shipping/receiving
  entry. This layer uses the front entrance, per the driver's
  ruling.
- **Still not from above:** signs, handrails, and bus stops cannot
  be read from satellite imagery. They remain driver-surveyed or
  schematic, tagged per object.

## Verification (sandbox, Nov 24, 2026)

The notebook's code cells were extracted verbatim into a plain .py
and run here before delivery — **grade (a): ran it here, output in
hand.** Results:

- Main pass: **28 of 28** truth objects in the perceived layer —
  26 perceived directly or by map (all 9 painted crosswalks by paint;
  the pedestrian-light crosswalk perceived, light ACTIVATED, stop
  required), **2 inferred** (both trail crossings, from sign +
  median), **0 missed**.
- Forced case (sign channel disabled): 20 perceived, 0 inferred,
  **8 missed** — the 6 signs plus **both trail crossings**, each
  reported with its consequence, the crossings as "caution zone
  absent — the crossing is in the world but not in the plan". The
  medians were still detected as physical objects; a median alone
  did not resurrect a crossing, as designed.
- The route-strip plot renders as intended (truth row vs perceived
  row, inferred crossings as open marks), and the pack cell produces
  `object_layer_outputs.zip` (summary JSON + plot).

The Colab run itself is still his to do — the grade above covers the
code's logic, run end-to-end here; the notebook in Colab is the same
code, unmodified.

### Re-verification after the measurement update (Nov 24, 2026)

The updated notebook's code cells were extracted verbatim and
re-run in the sandbox — **grade (a): ran it here, output in hand.**
The behaviour holds with the measured positions:

- Main pass: **27 of 27** truth objects in the perceived layer —
  25 perceived directly or by map, **2 inferred** (both trail
  crossings, from sign + median), **0 missed**. The
  pedestrian-light crosswalk perceived, light ACTIVATED, stop
  required, as before.
- Forced case (sign channel disabled): 19 perceived, 0 inferred,
  **8 missed** — the 6 signs plus **both trail crossings**, each
  reported with its consequence, the crossings as "caution zone
  absent — the crossing is in the world but not in the plan". The
  medians were still detected as physical objects; a median alone
  did not resurrect a crossing, as designed.
- The route-strip plot renders with the new positions and the pack
  cell produces `object_layer_outputs.zip` (summary JSON + plot).
  One fix during re-verification: the new destination-entry type
  needed a plot colour entry; added, and the full run is clean.

The Colab run of the updated notebook is still his to do.

## Limitations

- **Positions are map-measured, not tape-surveyed.** Satellite
  measurement is ±40 m class — enough to place objects along the
  route, not a substitute for tape where tape matters. Signs,
  handrails, and bus stops remain driver-surveyed or schematic, as
  their per-object source tags say; the layer's logic does not
  change as better distances arrive.
- **Perception is simulated, not a camera model.** Level 2 is a
  channel + range model with chosen parameters. It makes no claim
  about real detection performance — no precision/recall against
  images, because there are no images in this build.
- **One pass, one direction.** Yard A → Yard B only; the return pass
  and any behaviour *execution* (actually yielding, stopping, passing
  the bus) belong to the chained-loop build, not this layer.
- **Level 3 is a separate future project**: a real detector on real
  route imagery, with the labelling and image-to-map work that needs.
  Nothing in this notebook borrows Level 3's claims.
