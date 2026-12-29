# The 12 m Learning Set — separated Dec 29, 2026 (his directive)

The 12 m course was an invented bench width, never a guideline width. Its runs failed
(BLOCKED_WEAVE, no stable speed). Per his word (Dec 29 ~11:32): **no 12 m data carries
into any new build.** The set below is closed learning material — it stays in the record
and the repo as the history the corrections were learned from, and nothing else consumes it.

## Contents of the set
- v17 run 2 bundle + graded outcome (12 m, law OFF): `s2-v17-run2-bundle-dec28.tgz`, evidence at `~/workspace/proactivity/s2-v17-run2-evidence-dec29/`
- v19 bundle + graded outcome (12 m, law ON): `s2-v19-bundle-dec29.tgz`, evidence at `~/workspace/proactivity/s2-v19-evidence-dec29/`
- The 2×2 before-cells (12 m columns): `TWO-BY-TWO-BEFORE-CELLS-dec29.md`
- The inflation replay's 12 m column (centreline cost 50.1, no channel below 50): `INFLATION-REPLAY-15M-dec29.md`
- τ ≈ 0.7 s: a machine (truck + controller) measurement taken on 12 m runs — `TAU-MEASUREMENT-dec29.md`. Classed here because of where it was measured; the new builds re-measure it from their own joint/cmd instrumentation on the 15 m course.
- Diagnosis records of the 12 m failures: `DIAGNOSIS-v19-dec29.md`, `KNOWN-SOLVES-v19-dec29.md`, and the S2 bringup diagnosis.

## What new builds take from this set
Nothing. New builds stand on: the guideline (widths by traffic pattern, slopes, grades),
the truck's own geometry (footprint, inscribed radius, turning radius — vehicle facts, not
course data), the STABLE definition (max |yaw| ≤ 10°, max |y| ≤ 3 m), and computations on
each build's own new geometry. Expectations or predictions extrapolated from 12 m run
behaviour are not carried; where a pack's record held one, it is marked as learning-set
material in place (never silently deleted — the record keeps what was learned and when
it stopped being an input).
