# Seed registry

Seed-to-outcome tables for the seeded work in this portfolio. The point
of a registry is that the worst case is not a claim: it is a row, with a
seed beside it, and any reader can regenerate it and confirm it.

## RRT — five fixed seeds (planner comparison, flagship yard)

The sampling planner run on the yard's combination task, five fixed
seeds, graded by the independent checker. **All five fail the combination
check — on articulation, not on grass.** The registry prints them because
the seeded planner's honest record is the finding: a wandering tractor
makes a cutting trailer.

| Seed | Length | Worst articulation | First over 45° / 50° | Trailer fail / grass |
|---|---|---|---|---|
| 11 | 59.61 | 54.2° at step 71 | step 31 / step 31 | None / 0 |
| 22 | 60.71 | 89.9° at step 65 | step 15 / step 15 | None / 0 |
| 33 | 63.94 | 86.0° at step 73 | step 20 / step 20 | None / 0 |
| 44 | 58.32 | 77.2° at step 72 | step 13 / step 13 | None / 0 |
| 55 | 59.28 | 88.4° at step 70 | step 16 / step 16 | None / 0 |

**Worst case: seed 22 — 89.9° worst articulation.** All five routes pass
the route check itself (segments clear, lengths add up); the failure is
the combination check, and seed 55 additionally clips the post the
direct planners never meet. Source record:
`planning/flagship-yard/layers/planner-comparison-combo/`.

## Localization ladder — graded worst of ten seeds

Every rung of the localization ladder (S0–S7T) was graded **worst of ten
seeds** before the next rung was tried — a rung ships at its worst seed's
numbers, not its average's. The adopted build's standing row:

| Build | Grading | Max | Mean | Final | Note |
|---|---|---|---|---|---|
| v4 (staging row + lines) | worst of 10 seeds | 1.84 m | 0.31 m | 0.12 m | Worst seed **55**; independently recomputed from scratch, every headline number reproduced exactly |
| v5 (two-line corridor) — **adopted** | worst of 10 seeds | **1.42 m** | 0.30 m | 0.07 m | The 1.42 m max is over the project's 1.0 m bar — a standing miss; see [`../localization/METHODOLOGY.md`](../localization/METHODOLOGY.md) |

Ladder history, worst-of-seeds max error by version: 4.21 → 4.16 → 2.29 →
1.84 → 1.42 m. The full per-seed tables live in each layer build's record
under `planning/flagship-yard/layers/`; the registry carries the rows the
portfolio's headline numbers rest on.

## Behaviour sweep — the timing registry

The gate-encounter set is a sweep rather than a seed set: **25 timings ×
3 behaviours = 75 encounters**, each form of the layer (decision tree,
behaviour tree, state machine) passing 75 of 75, worst clearances
0.67 / 0.61 / 0.61 m. The sweep's own worst case is registered too: with
both rigs driving blindly — outside the layer's model — the rigs meet at
five timings, and at three no safe stop exists. Source record:
`planning/flagship-yard/layers/resurvey/run2-results-nov13.md` and the
three-ways comparison in the same tree.
