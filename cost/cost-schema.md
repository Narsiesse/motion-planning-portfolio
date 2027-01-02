# The cost schema — one record for every cost figure

Every cost figure in this portfolio is filed under one schema, in the
same results record as the pass/fail grade it belongs to — never in a
side notebook, never as an aggregate without the samples behind it.
The instrument is [`cost_meter.py`](cost_meter.py); the method is
*instrument first, decorate second*: planner calls, detector passes,
and checker evaluations are timed where they run, warm-up calls are
discarded and the discards are counted in the record, GPU stages are
bracketed by synchronization where a GPU is present, and where there
is no GPU the block says so (`cpu_only: true`) instead of implying
one.

## Instrument versioning

`cost_meter.py` carries an `INSTRUMENT_VERSION` constant — the first
stamp is `cost_meter-1.0.0` — written into every cost block it emits
and every results record it is merged into. Any change to the meter's
timing, sampling, warm-up handling, or block shape bumps the version
in the same edit. Cost blocks are comparable only within one
instrument version, or across versions joined by a migration note
naming what changed and why the figures remain (or do not remain)
comparable. A block carrying a different version is never silently
re-stamped: the skew stays visible. Blocks filed before the stamp
existed are pre-version blocks; their raw samples are filed, so their
statistics recompute under any later definition.

## Every number carries a label

| Label | Meaning |
|---|---|
| **ARTIFACT** | Read or recomputed from the artifact itself (the results file or log in hand). |
| **DERIVED** | Computed from two or more filed ARTIFACT values; both sources named beside the figure. |
| **REPORT** | Stated in a filed grade or report. |
| **CARRIED** | Stated in working notes only — the weakest class; never load-bearing alone. |
| **REPLAY-MEASURED** | Re-executed under the cost meter after the fact, machine named; entered only when the re-execution reproduces the filed result it prices. |
| **BOUND** | An honestly labelled bound (e.g. GPU-hours ≤ stage wall time on a single-GPU machine). Never quoted as a measurement. |
| **MODELLED** | Computed from a *named* assumption multiplied by a measured quantity. The assumption is stated beside the figure, every time, and a MODELLED figure is never upgraded to measured by repetition. |
| **NOT RECORDED** | Never captured. The cell states why it is absent and what claim the absence blocks — see the register in [`retro-cost-tables.md`](retro-cost-tables.md). |

## The standard form for a latency

A latency is reported as **mean + 95% confidence interval + p95 + max
+ n**, computed from the filed raw samples (bootstrap percentile
interval on the mean, resample count and seed stated), never as a
point estimate alone. **The tail, not the mean, is the real-time
figure**: a mean of 20 ms with a 300 ms tail is a real-time failure,
so p95 and max ride in the standard form, not as extras. p99 is
reported only when n supports it — at n = 50–100 a "p99" is one
sample wearing a percentile's clothes, and the max is the honest
tail statement; p99 enters the form when a stage's filed n reaches
the low thousands.

**Load condition is part of the figure.** Every latency names its
load condition — `quiet` (nothing else running on the machine) or
`loaded` (the full stack live). A quiet figure is never presented as
a loaded figure.

## The field set

Under the top-level `cost` key of a run record:

- `stages.<stage>` — n, warm-up discards, mean / p95, peak CPU traced
  bytes, peak GPU bytes where a GPU seat runs the meter, and the
  **raw samples**, so every statistic recomputes.
- `stages.<stage>.ci95_mean_ms` — the bootstrap interval, with its
  method, resample count, and seed.
- `stages.<stage>.load_condition` — `quiet` | `loaded`.
- `energy` — `{joules, basis, assumption}`, plus `energy_per_metre_j`
  where a distance is filed. `basis` is `MEASURED` only where power
  was logged during the run; otherwise `MODELLED`, with the power
  assumption named. **No energy figure exists without its basis
  label.**
- `failure_recovery` — present on any run that failed:
  `{time_to_detect_s, dispatch_to_abort_s, wall_lost_s, retry_cost}`,
  each entry labelled. A component that cannot be derived from the
  artifact is omitted and the omission stated, never estimated.
- `human_minutes` — human supervision and intervention minutes for
  the run. **Prospective only**; never backfilled — a recovered
  session wall span bounds a whole session loosely and is a
  different quantity, not this field.
- `sim_to_real` — `{sim_measured, target_projected,
  projection_method}`. Ships **empty**: no target compute is chosen
  and no projection is computed. The registered method, when a
  target exists: re-run the identical frozen instance on the target
  under this same meter and file the pair — a measured ratio, not an
  extrapolation.
- `wall_amortized_per_frame_ms` — run wall ÷ filed frame count,
  class DERIVED, labelled **WALL-AMORTIZED**: it prices a mission's
  frame throughput including settles, dwells, and aborts. It is
  **not** marginal compute cost and is never quoted as such. The
  marginal question — per-frame compute cost against batch size,
  sublinear or cliff — is a separate registered measurement.
- `composite_loop_cost` — the plan-check loop's true price as one
  line: planner + checker + re-verification, each term with its own
  class. A term absent from the record is **named as missing in the
  line**, never silently dropped.
- `storage_bytes` — per-run filed volume (simulation logs, results
  files, bundles). Grading re-read cost rides inside the checker
  replay timings, not as a separate term. The field exists because
  on hardware these logs live on embedded storage with wear limits;
  the simulation-side volume is the sizing input.
- `regrade_cost` — the recurring calibration tax as a pair:
  `{unit_cost_s, regrade_interval}`. A tax rate without a frequency
  is half a figure, and the record says which half it holds.
- `supervision_trend` — human hands-on minutes per run, defined as
  first operator step → results returned, logged from the next runs
  forward. Becomes a publishable element once ≥3 points exist; the
  descent of this line is the supervision-transfer story.
- **Replay parity** — a replay counts as reproducing a run when the
  **grade reproduces exactly** (bar-for-bar) and the replay's cost
  lands within a registered tolerance band of the original figure.
  Timings never match byte-for-byte, and demanding they do would
  make every cost record decorative.

## Where the schema reaches

- **Grades** carry a `failure_recovery` line for every failed run.
- **Per-change records** gain a `cost` field beside their existing
  limit and assistance slots.
- **Hazard and stage records** fold their cost-adjacent figures into
  these labels rather than keeping parallel vocabularies.
- **Degraded-condition scenarios** carry this instrumentation by
  design: each isolates one variable, so each is a ready-made cost
  experiment once the meter rides the run.
- **CI** gates on cost regression for the yard planner: a named step
  in the workflow times the yard A* against a loose bar — 3× the
  filed desk median — that catches an algorithmic regression, not
  machine variance. The gate was proven in both directions before it
  shipped: it passes at its bar, and it fails when the bar is forced
  down.
