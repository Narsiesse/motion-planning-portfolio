# Stage Ladder — Status (Dec 29, 2026)

The shuttle loop is being built out as a ladder of **11 stages**.
Each stage is brought up to the same standard: as far as simulation
allows, to the point it could go to hardware — built, instrumented,
verified, and graded before the next stage builds on it.

This page is the standing status of that ladder. It is updated as
stages change state; a stage is marked complete only when its grade
says so.

## The ladder

| Stage | Status |
|-------|--------|
| 1 | **COMPLETE** — built as far as simulation allows, all the way to instrumentation implementation |
| 2 | In progress |
| 3 | In progress |
| 4 | In progress |
| 5 | In progress |
| 6 | In progress |
| 7 | In progress |
| 8 | In progress |
| 9 | In progress |
| 10 | In progress |
| 11 | In progress |

**Stage 1 — complete.** The first stage of the loop stands finished
at the simulation ceiling: the build is complete and the
instrumentation is implemented, so the stage reports its own
evidence rather than being graded from outside observation alone.

**Stages 2–11 — in progress.** The remaining ten stages are the
ladder still to climb, in order. Each will be brought to the same
standard as stage 1 — built as far as simulation allows, to
instrumentation implementation — and this page will record each
stage's state as it changes. Nothing about the later stages is
claimed here beyond that: the ladder is the plan, stage 1 is the
proof of the pattern, and the rest is work in motion.

## Verification state (separate from the ladder)

The loop-legs verification line — the staged driving legs of the
loop (entry, follow, back-in, and a 120 s dwell) — ran end-to-end
under Nav2 for the first time on Dec 29, 2026 (diag7). Graded
elements at (a): the gate check recorded lethal 0, and the dwell
held with a hold excursion of 0.000 m over 240 samples. The witness
arc behind that line (diag3 → diag7) is closed: the costmap witness
that three earlier versions could not produce is now produced and
type-checked.

One open item stands on this lane: **H5** — an unexplained
road-speed anomaly in the yard phases (the yard legs ran at road
speed where yard speed was set). The leading candidate is a
controller process surviving its phase teardown; a census probe in
the teardown gap is designed to convict or clear it. The item stays
open on the record until the probe runs.

These verification results belong to the loop-legs lane. They are
recorded here because they grade the ground the ladder stands on —
they are not rungs of the ladder itself, and the ladder's stage
numbers above are not theirs.
