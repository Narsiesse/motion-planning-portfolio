# The retro-cost tables — what the filed record already priced

These tables were recovered after the fact from the run artifacts
this portfolio had already filed — a census of the existing record,
worked on Jan 1, 2027, under the labels defined in
[`cost-schema.md`](cost-schema.md). Nothing here is estimated: every
figure traces to a filed value (ARTIFACT), a filed pair of values
(DERIVED, both sources named), a filed grade (REPORT), or a labelled
bound (BOUND) — and everything that was never captured is in the
register at the end, named, with what its absence blocks.

## The yard chain — the first instrumented figures

The deterministic yard instance (A* path 55 cells, cost 672, 748
expanded; four path segments), timed in place with `cost_meter.py`,
raw samples filed with the runs. Pooled across two runs; bootstrap
percentile intervals, B = 10,000, seed 20270101 (the intervals are
also filed as data in [`yard-cost-ci.json`](yard-cost-ci.json)). Load
condition: **quiet**, desk machine. The expectation was registered
before the first run — identical n, identical deterministic outputs,
means within ±30% — and the verdict was **REPRODUCED** (A* mean
+0.3% across runs, zero mismatches on all 2,000 segment evaluations).

| Stage | n | Mean | 95% CI on mean | Median | p95 | Max |
|---|---|---|---|---|---|---|
| A* planning call | 100 | 20.06 ms | [19.73, 20.46] ms | 19.44 ms | 24.19 ms | 29.34 ms |
| Segment check | 800 | 0.032 ms | [0.030, 0.035] ms | 0.033 ms | 0.088 ms | 0.179 ms |
| Whole-path check | 100 | 0.142 ms | [0.139, 0.146] ms | 0.135 ms | 0.157 ms | 0.282 ms |

A* stage peak CPU traced memory: 148,168 B (run 1) / 148,192 B
(run 2) — ARTIFACT.

**Composite — the verified plan's true price** (planner + checker +
re-verification, per [`cost-schema.md`](cost-schema.md)):

| Exhibit | Planner | Checker | Re-verification | Composite |
|---|---|---|---|---|
| Yard verified plan (per plan) | 20.06 ms (ARTIFACT) | 0.142 ms whole-path check (ARTIFACT) | 20.10 ms (ARTIFACT — the reproduction run's planner mean; the reproduction run *is* the re-verification) | **40.30 ms per verified plan — all terms present** |

For scale beside it, the sampled planner on the same yard instance:
**RRT\* per-seed solve time, median 1.316 s, p95 1.986 s, max
2.115 s over 40 seeds** (REPORT — the filed study record,
checker-recomputed from its per-seed files).

## The join line — per-run walls, frames, real-time factor, storage

All durations DERIVED from each artifact's own start stamp → results
stamp pair. Frame counts are the artifacts' filed counters. The
real-time factor (RTF) is DERIVED from the `[wall, sim]` stamp pairs
in the segment traces of the same artifacts — both stamps in one
record, no clock mixing; it is trace-derived RTF, not a figure the
simulator itself reported, and that distinction stands.

| Run | Wall (s) | Frames carried | RTF (traced motion) | Storage |
|---|---|---|---|---|
| Join-1 | 557 | — | 1.031 | 52,789,436 B road log (ARTIFACT) |
| Join-1B | 1,578 | 11,045 sent = 11,045 applied, zero rejects (REPORT) | 1.048 | ≈160.8 MB across three phase logs |
| Join-2 (fault run) | 672 | — | 1.051 | — |
| Join-3 (original) | 78 | — | no traces filed (early-abort record shape); the runner's own filed estimate reads 1.0 | 3,180,167 B road log |
| Join-3 fix1 | 179 | — | no traces filed; runner's filed estimate 1.0 | 17,589,436 B road log |
| Join-3 fix2 (full mission) | 2,520 | **42,018** (road 16,374 + yard 9,690 + return 15,954; zero gaps/rejects) | 1.023 | **1,653,405,096 B (≈1.65 GB)** — DERIVED sum of the three phase logs (805,377,689 + 793,077,879 + 54,949,528 B) |
| Join-3 fix3 | 1,817 | 29,781 | 1.029 | ≈1.06 GB (DERIVED sum) |
| Join-3 fix4 | 1,890 | 31,158 | 1.031 | — |
| Join-3 fix5 | 802 | 13,301 on the road phase | 1.031 | 665,163,417 B road log (ARTIFACT) |
| Join-3 fix6 | 1,633 | 26,457 | 1.055 | 810,423,961 B road log + 67,139,681 B results file (ARTIFACT) |

Reading: across the join lineage the simulator ran at real time to
~5% fast (RTF 1.023–1.055 over traced motion) — the simulator was
never the bottleneck the wall durations might suggest.

**Wall-amortized cost per frame** (run wall ÷ frames, DERIVED,
labelled WALL-AMORTIZED — mission throughput including settles,
dwells, and aborts; **not** marginal compute cost):

| Run | Wall (s) | Frames | ms/frame |
|---|---|---|---|
| Join-3 fix2 | 2,520 | 42,018 | **59.97** |
| Join-3 fix3 | 1,817 | 29,781 | **61.01** |
| Join-3 fix4 | 1,890 | 31,158 | **60.66** |
| Join-3 fix6 | 1,633 | 26,457 | **61.72** |
| Join-1B | 1,578 | 11,045 | **142.87** |
| Virtual-CAN kernel bench | 60.9 | 1,086 | **56.08** |

Across fix2–fix6 the amortized figure sits in a 59.97–61.72 ms/frame
band (~3% wide) while the frame count grows 1.6× — no wall-amortized
cliff is visible at these scales. Join-1B's 142.87 is not a scaling
point against that band: its record shows long wall-heavy,
frame-light phases (a 540.83 s yard join window) — a different
mission shape, named rather than averaged away. The bench duration
(60.9 s) is DERIVED from the bench results file's own frame logs —
two independent logs whose spans agree to 0.04 s.

**Grading-side cost, replay-measured.** The frozen checkers were
re-run on their filed artifacts under the meter, on the desk
machine, and each timing was entered only after the re-run
reproduced its filed grade exactly, bar-for-bar:

| Re-execution | Wall | Peak traced memory | Class |
|---|---|---|---|
| Join checker on the fix6 artifact (29 of 36 bars True, pass = False — the filed grade) | 9.50 s | 149,871,307 B | REPLAY-MEASURED |
| Heading-integration replay, same artifact (verdict False — the filed FAIL) | 36.05 s | 157,875,221 B | REPLAY-MEASURED |
| **Join-3 fix6 grading composite** | **45.55 s** | — | checker + replay; **planner term NOT RECORDED — named here, not dropped** |
| Lateral-control checker on the revision-4 artifact (the filed grade reproduced exactly) | 2.69 s | 29,601,088 B | REPLAY-MEASURED |

**Lateral-control grading composite: 2.69 s** — checker term only.
The checker is its own re-verification, so it is priced once;
**planner term NOT RECORDED — named here, not dropped**.

The grading was never the expensive part; the runs were.

**Fault-response latencies** (REPORT — the fault-injection run's
filed grade, a recount from its stream logs): a drop-burst on the
bus zeroed the command in **0.230 s**; an emergency stop zeroed it
in **0.004 s**, with a 2.795 s latch.

## The lateral-control confirmation line — session walls and storage

The lateral-control line's costs were recovered from its archived
run bundles. **Session wall** means the full recorded session span —
build, setup, driving, and grading — not drive time alone. Each
recovered span is DERIVED from the run's build-start stamp and
results stamp, both on the same recorded clock base; archive member
times corroborate the sequence.

| Run | Total session wall | Class |
|---|---|---|
| Initial lateral-control run | **1,877 s** | DERIVED |
| Diagnostic lateral-control run | **325 s** | DERIVED |
| First timing-repair run | **176 s** | DERIVED |
| Timing-repair revision 1 | **1,459 s** | DERIVED |
| Timing-repair revision 2 | **1,433 s** | DERIVED |
| Timing-repair revision 3 | **1,015 s** | DERIVED |
| Timing-repair revision 4 | **NOT RECORDED** | **≥527 s DERIVED floor for the final three-cell portion only — not a run total** |

Revision 4's archive mixes two sessions, and the graded run's own
start anchor is absent. The floor is therefore filed as exactly
that — a floor for three cells — and never as the missing total.

| Archived record | Storage | Class |
|---|---|---|
| Seven lateral-control run bundles | **5.9–20.9 MB** (5,906,678–20,903,751 B) | ARTIFACT |

**The blocked per-frame case.** Revision 4 files **6,360
lateral-control series rows** (ARTIFACT), but no reconcilable total
wall. It therefore cannot enter the wall-amortized table, and no
ms/frame figure is stated for it. The ≥527 s floor covers only its
final three-cell portion and is not substituted for the missing
wall.

## Failure recovery — the three headline drive failures, priced

Stamps are the artifacts' own wall-clock seconds. Anything not
derivable is stated as such, not filled.

**Join-3 fix5 — died on a road segment, 140.534 m in.**
Dispatch → abort **41.69 s** (DERIVED — goal received → controller
patience/abort stamps). Time to detect **41.50 s** (DERIVED — first
collision detection); detection → abort **0.19 s**. Segment window
45.62 s (ARTIFACT). Wall lost **795.95 s of the run's 802 s**
(DERIVED); the yard and return stages never ran. Retry cost:
**1,633 s** — the successor run's full wall.

**Join-3 fix6 — died on the first return segment.**
Dispatch → abort **23.51 s** (ARTIFACT — the segment's filed
window); 45.653 m travelled. Time to detect not separately filed:
first collision detection → trace end ≤ **0.61 s** (DERIVED); no
goal-received stamp is quoted in the grade, so no
dispatch→detection figure is stated. Wall lost **1,624.7 s of
1,633 s** (DERIVED) — the mission died 23.51 s into its return.
Retry cost: **2,538 s** — the successor run's full wall. (As
first filed this read "not yet incurred"; the successor ran on
Jan 1, 2027 and completed the mission, and its wall is the
incurred figure.)

**Join-3 fix3 — died on a return segment.**
Dispatch → abort **6.20 s** (DERIVED). Time to detect **6.00 s**
(DERIVED); detection → abort **0.20 s**. Stage wall **NOT
DERIVABLE**: the artifact's stage record for that stage is null —
the abort erased its own evidence, a finding in the run's grade; a
different window in the same artifact (13.05 s) is a different
quantity and is **not** substituted. Wall lost **1,808.77 s of
1,817 s** (DERIVED). Retry cost: **1,890 s** — the successor run's
full wall.

**The pattern, stated once:** detection → abort is 0.19–0.61 s in
all three — the patience mechanism is fast once it fires. The cost
sits in the dispatch → detection span (6.0–41.5 s of commanded bad
motion) and in the wall already spent when the abort lands
(796–1,809 s). Desk diagnosis and build time between runs is
timestamped nowhere and is not priced.

## Training and calibration

**Detector tuning attempt (December).** Total elapsed **42,689.8 s
(11.9 h)** (ARTIFACT — the attempt's results file), ended when its
control stage failed; the failure is priced at the same size as the
stages that ran:

| Stage | Seconds | Class |
|---|---|---|
| Main training stage | 28,852.5 (8.0 h) | ARTIFACT |
| Second training stage | 12,611.1 (3.5 h) | ARTIFACT |
| Selection / inference stage | 1,146.9 | ARTIFACT |
| **Whole attempt — GPU-hours** | **≤ 11.86 h** | **BOUND** (single-GPU machine; a GPU's busy time cannot exceed its stage's wall time — a bound, never a measurement) |
| Training stages — GPU-hours | ≤ 11.52 h | BOUND |

**Calibration grading (Tier 2).** End-to-end **1,896.9 s (31.6
min)** (ARTIFACT) to extract and grade **182,590 scored rows over
1,496 frames**; scores file 16,857,524 B (ARTIFACT); GPU-hours
**≤ 0.53 h** (BOUND, same form). As a recurring cost this is the
regrade tax's known half: **unit cost 1,896.9 s; regrade frequency
NOT MEASURED** — one grading exists, and a frequency needs a second
point.

**The current tuning run** is still in progress. No cost figure is
filed for it: its only receipts so far are screen readings, which
this record does not convert into figures. The cell closes by
itself when its results file lands.

## The NOT RECORDED register — and what each absence blocks

Recovered from the original nine-cell register: checker execution
time (REPLAY-MEASURED, above), simulator real-time factor (DERIVED,
above), the kernel bench duration (DERIVED, above), lateral-control
session walls for six of seven runs (DERIVED, above), and GPU-hours
(entered as a BOUND, above). The cells or remainders that stay open:

| # | Cell | State | What the absence blocks |
|---|---|---|---|
| 1 | Per-call planner latency inside the stack runs | **NOT RECORDED** — never instrumented per call; verified absent from every filed server log | Any per-call cost or headroom claim for the production planner, and the planner line of the sim-to-real field: stage-wall totals cannot be decomposed after the fact. The registered route to a loaded figure is timing the supervisor's own plan-request round trip, which needs no stack internals. |
| 2 | Peak GPU memory | **NOT RECORDED** — never captured on any run | Any claim that a training or detection configuration fits a named device's memory envelope. Model-size statements are limited to parameter counts until the meter's GPU path runs on a GPU machine. |
| 3 | Peak CPU/RAM, workstation runs | **NOT RECORDED** — never captured | Any minimum-hardware or memory-footprint claim for the stack. (The desk-replay checker peaks above are a different quantity and are not entered against this cell.) |
| 4 | Lateral-control run total wall — revision 4 only | **NOT RECORDED** — its archive mixes two sessions and no honest start anchor exists for the graded run; a **≥527 s floor** for its final three-cell portion is DERIVED and is not a run total | A total session wall or wall-amortized per-frame figure for revision 4, and a complete seven-run wall comparison for the lateral-control line. |
| 5 | Current tuning run — elapsed / GPU-hours | **NOT RECORDED** — still running; screen receipts excluded by the receipts rule | Any cost statement about the current tune until its results file lands. The December attempt's figures describe that attempt only and are not carried onto this one. |
| 9 | GPU-hours as a unit | **BOUND only** | Quoting GPU time as measured anywhere. Any MODELLED energy figure for a GPU run inherits the bound's looseness and must say so. The unit becomes measured only when a runner logs GPU time directly. |

## The cost of the cost system

The instrument, the census, and the recovery work are engineering
time, and a record that prices everything except its own pricing
distorts the efficiency story it claims to tell. The dated desk
passes, with deliverables: the instrument build and first
application (Jan 1, 2027); the retro-cost census (Jan 1, 2027 —
76 recovered figures, the nine-cell register); the workaround pass
(Jan 1, 2027 — three cells closed, two partially, four left open);
the two review addenda that extended the schema (Jan 1, 2027).

**Minutes for every pass: NOT RECORDED.** No honest clock exists
for desk labour — no timer ran, and reconstructing one from message
stamps would manufacture exactly the class of figure this record
refuses to file. The absence is stated here, in the line item
itself, and it blocks any desk-efficiency claim.
