# Ground truth — surveyed by hand

Every number in this portfolio stands on ground truth that was measured
by hand, by the person who drives the route: tape first, pace calibrated
against the tape, vehicle trip meters for the road legs. This folder is
that survey — the story of the first map, the error in it, and the
resurvey that caught it — with the raw measurements themselves in the
data files below. The method page for the localization grading that
rests on this ground truth is
[`../localization/METHODOLOGY.md`](../localization/METHODOLOGY.md).

## The first map, and what was wrong with it

The yard model was first built from a map image: a 226 × 83 m box
measured off the image as the whole property outline. The outline was
measured; the inside was never read off the image — default grass
filled whatever the model did not name. The as-built model counted
9,141 grass cells against 8,836 paved. Two geometry errors rode in
with it: the 226 m was the lot's length along the road, not along the
bays, and the model's depth from the building face to the stop point
was 34 m where the real lot runs about 44 m.

The error was caught the way ground truth is supposed to catch errors:
the man who works the yard looked at the map and said it was wrong —
there is no grass in front of those bays. His line for the record is
this portfolio's rule: **"During resurvey we found an error and fixed
it."** The original build and its numbers are kept, not deleted — the
flaw was not concealed, just postponed, and the flaw-and-fix is part of
the record.

## The resurvey

The resurvey was measured off his marked-up satellite photo, at a
scale of 0.0638 m/px taken from eight trailer tops (median 253 px =
16.15 m). What it found:

- The yard is **one open paved lot**, about 70 m deep in front of the
  bays. The only real grass inside is the entrance island and the berm.
- The lot is a **trapezoid**, not the model's rectangle: in model
  coordinates the north edge falls away at roughly y ≈ 84 − 0.21x.
- The building face measures about **75 m**; the stop point sits about
  **44 m** from the face, against the model's 34 m.
- The bay pitch is **4 m** — measured from the staging row's spacing,
  no longer assumed. The entrance drive is about **7–8 m** wide; there
  is no marked lane across the yard.

Then the tape settled what the photo could not. The gate-post station
was taped on the ground: 4.55 m on the exit side, 5.67 m on the entry
side, 4.54 m for the post itself — **10.22 m of clear width** at the
post, where the model's two lanes sat 4.49 m apart. The post only
became a decisive witness when it was taped. Photo-placed geometry
carries ±3–5 m of slop; the localization ladder keeps the lesson in
its own words: a survey draft is not a witness.

## The pace net

The route yard's ground-truth net was walked and paced on Dec 25,
2026, with the pace itself calibrated first: **0.902 m/step**, on a
taped cord of 9.47 m covered in 10.5 steps. The legs — cord apex to
island apex 34.29 m, island apex to the electric box 49.18 m, building
corner to far chord apex 17.14 m, the far chord 11.73 m, a 3.16 m tie,
and 39.70 m from the straight's begin to the light-post corner — are in
`measurements-pace-net.csv`. The entrance island converts out of the
same net at **27.07 × 22.56 m**, radius 11.28 m.

## The loop, measured

The road legs between the two sites were measured by vehicle trip
meter on Dec 20, 2026: **5.1 km each way** (outbound 9 min, 0.8 kWh;
return 8 min, 0.7 kWh), with the return leg's features logged by
distance from the far gate — a lit pedestrian crosswalk at 2.2 km, a
dynamic speed sign at 4.1 km, a lit intersection at 4.4 km, a bus stop
at 4.7 km. The graded model carries that road leg as a 4.60 km
segment-sum estimate; the trip meters corroborate about 5,060 m a leg.
The correction is flagged in the record at roughly +460–500 m a leg —
named, not silently applied.

The full loop was measured on Dec 25, 2026: 5.6 km outbound (zeroed
just before the far site's driveway turn-in) plus 5.1 km on the return
read at the far gate — 10.7 km driven — plus his +200 m correction,
averaged with the desk's 10,907 m and adopted, by his ruling, as the
**measured loop: 10,903.5 m**. The graded loop in the model is
9,987.4 m. The model's metres never upgrade the measured figure, and
the two are never blended.

## LOC-A, whole

The adopted localization build (v5, the two-line corridor) is graded
against this ground truth, worst of ten seeds:

- **Max error 1.42 m — against the project's own 1.0 m bar. The bar
  fired. LOC-A is a miss, and it stands.**
- Mean error 0.30 m; final error 0.07 m.

The mean and the final are printed because they say what the max *is*:
the worst point of the run, at a coverage edge past the surveyed
witnesses' reach. They are context, never a re-grade. It closes when a
feature at that coverage edge is measured on the ground and the build
is re-graded against the taped geometry — the named challenger is the
same build on taped numbers, entered when the in-situ measurements
exist.

## The data

| File | What it holds |
|---|---|
| `measurements-yard-resurvey.csv` | The original model's figures against the resurvey's, quantity by quantity |
| `measurements-gate-post.csv` | The taped gate-post station, Nov 14, 2026 |
| `measurements-pace-net.csv` | The Dec 25, 2026 pace-walk net and its calibration |
| `measurements-loop.csv` | The gate legs, the feature distances, and the adopted measured loop |

Every figure in this folder traces to a dated survey record — the
November 2026 resurvey, the November 14 tape verification, the
December 20 trip-meter legs, and the December 25 pace-walk and loop
measurement. Nothing here is estimated from imagery except where the
resurvey table says so, at its stated tolerance.
