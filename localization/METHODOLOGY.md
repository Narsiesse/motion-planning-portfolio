# Ground truth, measured by hand

The numbers in this portfolio are only worth what their ground truth is
worth. This page is about how that ground truth was made: by hand, by the
person who drives the route, before any model was trusted against it.

## The method

- **Triangulation and paced measurement.** The yard and the route were
  measured on foot: the gate width by tape, the island paced off, the
  posts and fence lines fixed against each other by triangulation from
  known points. Where a later build leaned on satellite-photo estimates
  instead, it lost to the tape-based build — and that loss is on the
  record in the localization ladder.
- **The measured loop.** The shuttle loop's ground truth is a **measured
  10,903.5 m**, adopted Dec 25, 2026 from the paced and driven
  measurement (gate legs of 5.1 km each way, corroborated by vehicle
  drives). The model's own metres never upgrade it: the graded loop in
  the record is 9,987.4 m, and the two figures are never blended.
- **Witnesses on the surveyed ground.** The localization estimator reads
  ranges against witnesses that stand where the tape put them — the
  fence, the docked trailer fronts, the gate post — not against geometry
  estimated from imagery. "Tape beats photo" is not a slogan in this
  work; it is the ladder's experimental result.

## LOC-A, whole

The adopted localization build (v5, the two-line corridor) is graded
against that ground truth, worst of ten seeds:

- **Max error 1.42 m — against the project's own 1.0 m bar. The bar
  fired. LOC-A is a miss, and it stands.**
- Mean error 0.30 m; final error 0.07 m.

The mean and the final are printed because they say what the max *is*:
the worst point of the run, at the top of the east climb, about a metre
and a half past the reach of the surveyed witnesses — a coverage edge,
not a mystery. They are context. They are never a re-grade: the bar was
set on the max, the max is 1.42 m, and the verdict is MISS.

Why publish a miss as the headline of the method page? Because the number
is only believable if the method is — and a record that prints its worst
point at full size is what makes the passing numbers in this portfolio
worth trusting. The worst case is also reproducible: the seed registry
([`../docs/seed-registry.md`](../docs/seed-registry.md)) names the seeds
the ladder was graded on, worst first.
