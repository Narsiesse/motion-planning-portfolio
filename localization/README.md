# Localization — stage contract

**What goes in.** Ranges and bearings against witnesses that stand on the
surveyed yard — the fence line, the docked trailer fronts, the gate post at
its taped position — plus the ground truth those witnesses were measured
against. The method that produced the ground truth is
[`METHODOLOGY.md`](METHODOLOGY.md).

**What comes out.** A position and heading estimate along the route, graded
against ground truth at every rung of the ladder, **worst of ten seeds**
before the next rung is tried.

**The graded result.** The adopted build is v5, the two-line corridor:
**max error 1.42 m, mean 0.30 m, final 0.07 m** against ground truth. The
project's own bar was 1.0 m on the max. **The bar fired: 1.42 m is a miss,
and it stands** — the typical and final figures are context for what the max
is (the worst point of the run, at a coverage edge past the surveyed
witnesses' reach), never a re-grade. The ladder's history is kept whole:
max error across versions 4.21 → 4.16 → 2.29 → 1.84 → 1.42 m, each version's
record intact, including the ones that leaned on photo-estimated geometry
and failed to beat the tape-based build. Per-seed outcomes are in the seed
registry, [`../docs/seed-registry.md`](../docs/seed-registry.md).

**The challenger.** A triangulation build (v7t) — the outer curb curve
plus a line through the surveyed markers to the building corner, graded
by the same methods — cut the error at the very gap where v5 peaks from
1.42 m to **0.47 m**, brought the whole-build max to 1.33 m, the mean to
0.29 m, and heading error from 7.4° to 5.3°; only the climb before the
gap stayed over the bar. v7t leans on photo-estimated geometry where v5
stands on the tape, so v5 remains the adopted build and v7t stands as
the strongest challenger: the direction of the solve is demonstrated,
on the record, at the exact point the adopted build misses.

**Reconstruction from the real footage.** The real route footage was also
run through sparse reconstruction (COLMAP): three 60-second windows of the
drive, each baselined and exported, each independently verified against
hashed results records — window 1: **87 registered images, 2,667 points,
0.785 px** mean reprojection error; window 2: **165 / 1,863 / 1.236 px**;
window 3: **177 / 3,378 / 1.247 px** — all three **PASS**. Guided-matching
and peak-threshold variants graded MIXED; the baselines remain the keepers.
The fence is the result's own: **existence and counts only, in arbitrary
units — no accuracy, scale, or world-position claim is made from it.** It
stands here as evidence that the real footage carries reconstructable
structure, graded and verified — nothing more, and nothing less.

**Where the notebook lives.** The layer builds (v1–v5 and the challengers)
are under `planning/flagship-yard/layers/`; the dated working record is
under [`../docs/lab-notes/`](../docs/lab-notes/).
