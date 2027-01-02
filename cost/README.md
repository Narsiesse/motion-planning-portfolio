# Cost — what does the system cost?

**What does the system cost?**

Not what it does — the stage contracts answer that. What it *costs*:
in milliseconds per call, in wall-clock per mission, in gigabytes
written, in hours of training, in seconds lost when a run fails, and
in the minutes a human spends supervising it. A result without its
cost is half a result, and for work aimed at hardware — battery
budgets, embedded storage, a supervisor's attention — the cost half
is the half that decides whether the other half ships.

This exhibit is the cost record, kept under the same discipline as
everything else here: predictions and bars before runs, an
independent checker, misses standing. Every figure carries an
evidence label: **ARTIFACT** (read from the results file or log
itself), **DERIVED** (computed from filed values, with the sources
named), **REPLAY-MEASURED** (re-executed after the fact under the
meter — the `cost_meter.py` instrument, version
`cost_meter-1.0.0`), **REPORT** (stated in a filed grade or
report), or **NOT RECORDED** (never captured; the entry states
why, and what claim the absence blocks). The full label vocabulary
and the schema live in [`cost-schema.md`](cost-schema.md); the
instrument is [`cost_meter.py`](cost_meter.py), and its version
stamp rides in every block it emits. The recovered figures live
in [`retro-cost-tables.md`](retro-cost-tables.md).

## The record at a glance

| Item | Figure | Evidence |
|---|---|---|
| Verified yard plan (planner + checker + re-verification) | 40.30 ms per verified plan | ARTIFACT |
| A* planning call | mean 20.06 ms (95% CI [19.73, 20.46] ms, p95 24.19 ms, n = 100) | ARTIFACT |
| Completed joined mission | 2,538 s wall, 48,479 frames, 52.36 ms/frame | ARTIFACT (wall, frames); DERIVED (per frame) |
| Grading, priced | 9.50 s (join checker replay), 36.05 s (heading replay), 2.69 s (lateral-control checker) | REPLAY-MEASURED |
| Failure, priced | December training attempt: 42,689.8 s; drive-failure detection → abort: 0.19–0.61 s | ARTIFACT; DERIVED |
| Human supervision | 56 → 36 minutes across the first two logged runs | REPORT |

The sections below carry the detail, the method, and the gaps.

## Machines of record

Costs are only comparable against the machines that produced them.
The seats, as censused in December 2026 (evidence: REPORT):

| Seat | Hardware | Stack | Carries |
|---|---|---|---|
| 3050 seat | NVIDIA RTX 3050, 8 GB VRAM; AMD Ryzen 5 5500; 15.9 GB RAM | WSL2 Ubuntu 24.04, ROS 2 Jazzy, Gazebo Sim 8.16 | joined-mission runs |
| 3060 seat | NVIDIA RTX 3060, 12 GB VRAM | Windows 11, torch 2.14.1+cu126 | training runs |
| Mac seat | MacBook Pro (13-inch, Early 2015): 2.7 GHz dual-core Intel Core i5, 8 GB DDR3; macOS Monterey 12.7.6 host, UTM virtual machine | Ubuntu 24.04, Gazebo Sim 8.16.0, Nav2 1.3.14 | lateral-control (holder) runs |

CPU and RAM for the 3060 seat were not recorded; the Mac host was
recorded Jan 2, 2027 (About This Mac, REPORT). No figure in this
chapter depends on them. (Table added
Jan 1, 2027, on the author's catch that the chapter priced the work
without naming the iron it ran on.)

## What is on the record

- **The verified yard plan costs 40.30 ms** — planner, checker, and
  re-verification all priced, all measured: the A* planning call at
  a mean of 20.06 ms (95% CI [19.73, 20.46] ms, p95 24.19 ms, max
  29.34 ms, n = 100, raw samples filed), reported in the standard
  form because the tail, not the mean, is the real-time figure. The
  verdict on the measurement itself: REPRODUCED, against an
  expectation registered before the first run.
- **A full joined mission prices per frame, and the price holds
  flat.** Across four joined runs the wall-amortized cost (run wall ÷ frames sent — a throughput price, not a marginal compute price) sits in a
  59.97–61.72 ms/frame band while the frame count grows 1.6× (the
  full mission: 42,018 frames, 2,520 s of wall, ≈1.65 GB of logs).
  The simulator's real-time factor, derived from the runs' own
  stamp pairs, is 1.023–1.055 — the simulator was never the
  bottleneck.
- **Failure is priced, not just graded.** The three headline drive
  failures each carry a recovery line — dispatch → abort,
  time-to-detect, wall lost, retry cost. The pattern they expose:
  detection → abort takes 0.19–0.61 s every time; the cost is incurred
  *before* detection, in 6.0–41.5 s of commanded bad motion and in
  the 796–1,809 s of wall already spent. A failed training attempt
  is priced at the same size: 11.9 hours, control failure included.
- **Grading itself is priced.** The frozen checkers were re-run on
  their artifacts under the meter, and their timings entered only
  after the re-runs reproduced the filed grades exactly: 9.50 s and
  36.05 s for the join line's two grading passes, and 2.69 s for the
  lateral-control line's checker on its revision-4 artifact. The
  grading was never the expensive part; the runs were.
- **The lateral-control line carries its session record.** Six of
  its seven total session walls are DERIVED from filed stamp pairs
  (176–1,877 s); its archived bundles run 5.9–20.9 MB. The seventh
  wall remains NOT RECORDED: its bundle mixes two sessions, so only
  a ≥527 s floor for its final three-cell portion is filed, and its
  per-frame cost is therefore not entered.
- **The gaps are on the record too.** Per-call latency for the
  production planner, peak GPU memory, and peak memory on the
  workstation runs were never captured, and no reconstruction supplies
  them: they stand in the register as NOT RECORDED, each with the
  claim its absence blocks. From the next runs forward, the meter
  rides the packs so those cells are recorded from the start.

## Registered, and honestly empty

Some fields exist before their numbers do, and the empty field —
labelled, with its method registered — is itself part of the
exhibit:

- **Energy.** No planner energy figure exists yet. In simulation
  the figure can only be MODELLED (a named power assumption × a
  measured time); on the GPU machine it can be MEASURED, by power
  logging during training — registered for the next training runs.
  Nothing is computed until a run pairs a duration with a power
  assumption registered for it.
- **Loaded latency.** Every latency here is a quiet-machine figure
  and says so. The loaded figure — the planner's cost with the full
  stack live — is measurable at the supervisor's own plan-request
  round trip, no stack internals needed, and is registered for a
  future run.
- **Sim-to-real delta.** The field pair ships empty: no target
  compute is chosen, so no ratio is invented. When a target exists,
  the method is a re-run of the identical frozen instance on the
  target under the same meter — a measured pair, not an
  extrapolation.
- **Supervision minutes.** The human's hands-on minutes per run are
  a schema field from Jan 1, 2027 — prospective only, never
  backfilled. Session walls recovered retroactively are a different
  quantity and are not substituted. Logged from the next runs
  forward; once three points exist, the trend line — supervision
  minutes per mission, descending — becomes an exhibit of its own.
  The first two points are logged in `comparison-tables.md`.
- **The batch-scaling curve.** Whether per-frame detector cost
  bends down with batch size or hides a cliff is a registered
  measurement (batch 1 / 2 / 4 / 8 on the GPU machine, under the
  meter), not a desk question.

## Why this exhibit exists

I use AI as a force multiplier and I measure what it costs.
Because unmeasured assistance is unaccountable assistance. The cost
system itself is priced in the tables, at the strength the record
allows: its passes and deliverables are dated and listed, and its
minutes are NOT RECORDED, because no honest clock ran on them. That
is the through-line of this whole portfolio applied to the work
itself: what was measured, what was derived, what is still missing,
and what each absence means — stated as part of the record.

## The files

| File | What it holds |
|---|---|
| `cost-schema.md` | The shared schema: label vocabulary, the standard latency form, the field set, instrument versioning and the migration rule |
| `cost_meter.py` | The instrument (version `cost_meter-1.0.0`): perf-counter timing, filed raw samples, warm-up discards counted, GPU posture stated honestly |
| `retro-cost-tables.md` | The recovered record: yard chain, join-line walls/frames/RTF/storage, lateral-control session walls/grading/storage and its blocked per-frame case, per-frame amortization, failure-recovery lines, training and calibration costs, the NOT RECORDED register |
| `yard-cost-ci.json` | The yard chain's bootstrap intervals as data (B = 10,000, seed 20270101) |
| `run-cost-registry.csv` | The run index: every graded run in the record with its verdict, bar counts where the grade tables them, wall and evidence class — including runs the tables price only in part |
| `comparison-tables.md` | The paired comparisons the grades contain: per-frame cost across the join lineage (the completed mission's figure added), the fix6→fix7 bar pairing, the lateral-control revision pairing, the first two supervision points, and the detector-tuning anchors against the current ladder's banked state |
