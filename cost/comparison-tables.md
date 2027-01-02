# Comparison tables

The paired comparisons the grades already contain, extracted as
tables. A comparison is worth filing only when both sides were
measured under the same bars; where a side is missing, the cell
says so. Companion to `retro-cost-tables.md` (the cost record) and
`run-cost-registry.csv` (the run index). Every figure carries the
class its source grade filed it under; the grades themselves are
the authority.

## Per-frame cost across the join lineage

Wall-amortized cost per frame (run wall ÷ frames sent), DERIVED
throughout. The label matters: this is the whole run's wall divided
by its frame count, not a marginal per-frame price — see the
join-line section of `retro-cost-tables.md` for the registered
interpretation fence.

| Run | Wall (s) | Frames | ms/frame |
|---|---|---|---|
| Join-3 fix2 (first full mission) | 2,520 | 42,018 | 59.97 |
| Join-3 fix3 | 1,817 | 29,781 | 61.01 |
| Join-3 fix4 | 1,890 | 31,158 | 60.66 |
| Join-3 fix6 | 1,633 | 26,457 | 61.72 |
| Join-3 fix7 (first completed mission) | 2,538 | 48,479 | 52.36 |
| Join-1B | 1,578 | 11,045 | 142.87 |
| Virtual-CAN kernel bench (active span, not a mission) | 60.9 | 1,086 | 56.08 |

The fix2–fix6 band (59.97–61.72) covers aborted runs; fix7's 52.36
is the first completed mission's figure — the endpoints are not
like-for-like and are tabled as such. Join-1B's 142.87 is a
different mission shape and is named, not averaged into the band.
No per-frame figure was filed for fix5, and none is manufactured
here; the lateral-control line's revision 4 has no run wall (a
mixed-session return bundle), so it carries no per-frame figure
either.

## Join fix6 → fix7, bar by bar

Same frozen checker on both runs (the file is byte-identical
between them).

| Outcome | Bars |
|---|---|
| PASS → PASS | 29 |
| FAIL → PASS | 7 — exactly the bars the aborted return leg took with it in fix6 |
| FAIL → FAIL | 1 — the heading-integration bar, failing as registered in both runs |

Totals: fix6 29 PASS / 8 FAIL → fix7 36 PASS / 1 FAIL, of 37. The
return segment that ended fix6 (its rest instrument priced a
repose as motion; the truck travelled 45.653 m in 23.51 s before
the abort) completed cleanly in fix7: settle 20.0 s, rest 0.0, the
segment driven in one piece, its post-check inside both bars. The
heading-integration bar's failure velocity agreement is excellent
(p95 |Δvx| ≤ 0.0291 m/s in every phase); its mechanism is NOT
DECIDED and is registered as the next repair build's subject.

## Lateral-control line, revision 4 → revision 5

Same cells, same bars, one change between the runs (the command
pre-shape). Readings per cell; the sloped-world cell (E) has no
revision-4 reading — its witness placement failed closed in that
run, so the cell is NOT DECIDED there, not zero.

| Reading | Cell C: rev 4 → rev 5 | Cell D: rev 4 → rev 5 | Cell E: rev 4 → rev 5 |
|---|---|---|---|
| Max \|yaw\| (deg) | 12.635 → 15.472 (worse) | 18.823 → 11.194 (better by 7.63) | — → 14.555 (first reading) |
| Start-curvature peak (bar ≤ 0.060) | 0.0707 → 0.0585 (now passes) | 0.0563 → 0.0483 | — → 0.0654 (fails) |
| Cross-track error, rms / max (m) | 0.8052 / 1.9577 → 1.0370 / 2.7691 (worse) | 1.0678 / 2.5795 → 0.8334 / 1.8179 (better) | — → 2.3074 / 2.7419 |
| Estimator error (deg) | no basis → no basis | 3.767 → 1.883 (halved; sign flipped) | NOT DECIDED → 0.548 (decided) |
| Station reached (m) | 42.59 → 28.87 | 21.21 → 129.71 | 0.00 → 48.44 |
| Conversion-added steering rail (s) | 1.355 → 0.000 | 2.945 → 0.000 | — → NOT DECIDED (its data slice is corrupted as filed; the fix is per-clock slicing) |

Summary of the pair: the pre-shape did exactly the job it
was built for (the conversion's added rail is 0.000 s in both
measurable cells) and the run still failed — the steering mirror
the controller trusted diverged from measurement in every cell (11
sustained divergence events), and the estimator's premise was
convicted by its own registered null test. The next build separates
the two paths: commands never read the mirror; measurement reaches
the grader and the logger only; the two reconcile at standstill.

## Supervision — the first two points

The metric (registered in `cost-schema.md`): the user's hands-on
minutes per seat run, first seat step to results returned. Logged
prospectively only, never backfilled; the trend becomes an exhibit
at three points.

| Point | Run | Minutes | Basis |
|---|---|---|---|
| 1 | Join-3 fix7 | 56 (session span) | REPORT — the session span is filed; the hands-on subset inside it is NOT RECORDED |
| 2 | Lateral-control revision 5 | 36 (hands-on) | REPORT — hands-on span including the return-bundle repair detour, counted by the run's own ruling |

## Detector tuning — anchors vs the current ladder

The frozen anchors the current tuning run will be graded against
(registered before the ladder started), and the ladder's state
as filed. Stage losses are not comparable across stages — each stage
trains a different parameter subset on a different frame subset —
and no stage's loss is a verdict.

| Item | Value | Class |
|---|---|---|
| Car delta anchor | −4.57 pp, 95% CI [−6.72, −1.78] | REPORT |
| Pedestrian delta anchor | −3.25 pp, 95% CI [−9.25, +4.43] | REPORT |
| Control bar (shuffled-split delta, both classes) | ≤ +2.0 pp | registered bar |
| December attempt | ended at its control stage; priced whole at 42,689.8 s | ARTIFACT |
| Current ladder, stage 4a | complete, 15/15 epochs; final loss 0.6309 | returned console record |
| Current ladder, stage 4b | complete, 15/15 epochs; final loss 0.6817 | returned console record |
| Current ladder, stage 5 | in progress at filing | returned console record |
| Tune verdict | NOT DECIDED — graded from the ladder's returned results file when it lands, against the anchors above | — |
