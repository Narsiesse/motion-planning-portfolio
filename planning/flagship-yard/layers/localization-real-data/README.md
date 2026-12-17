# Localization on Real Sensor Data — NCLT

The yard estimator's core — dead reckoning, GPS fixes, and
course-over-ground, with the gain structure of the adopted yard build
(`../localization-run2-v5/`) unchanged — run against public real-world
recordings and graded against ground truth. In simulation the sensor
noise is invented in code and can be made gentle; this build measures
what the same estimator does when the noise, gaps, and failures are a
real vehicle's own.

**Data.** University of Michigan North Campus Long-Term (NCLT)
dataset, sessions **2013-04-05** ("day 1") and **2013-02-23**
("day 2"). Streams used: wheel odometry, the MS25 IMU (gyro and
magnetometer), and consumer GPS. Ground truth grades the runs and is
never visible to the estimator while it runs. Both days are graded
over the same window convention: 120–1920 s (30 minutes, 18,001 ticks
at 10 Hz); truth paths 1,942 m (day 1) and 1,933 m (day 2).

The CSV extracts are not included in this repository (261 MB reduced;
the full dataset is public). The scripts in `data/` download the
sessions from the NCLT bucket and reproduce the extracts exactly.
Dataset licence: ODbL 1.0 (http://robots.engin.umich.edu/nclt/).

## Plumbing first

Before any estimator number was trusted, the wiring was checked
against the truth file on day 1: gyro heading changes track truth at
slope 1.001 (correlation +1.000); the wheel stream reads 2,091 m
against the truth's 1,942 m in the window — the right stream in the
right units, carrying the sensor's own +7.6% scale error; feeding the
truth's own increments back through the integrator leaves a 0.44%
residue, the recording's internal-consistency floor, roughly two
orders of magnitude below the errors graded below.

## The three failure modes

The unmodified core (v1, mode B: dead reckoning + GPS) scored, on
day 1: **max 804.08 m, mean 33.34 m, median 9.02 m**, heading error to
172.1°. Three distinct failures produced that line, and each was
diagnosed and fixed in turn.

**1. Wild-fix outliers.** One 45-second receiver burst
(t = 457–532 s) delivered 31 fixes more than 50 m from the truth;
with no outlier rejection the core blended them all. Fix (v2): a
25 m gate against the dead-reckoned estimate, with re-acquisition —
8 consistent refused fixes and a correction cap of gate + distance
travelled before the stream is trusted again. All 31 wild fixes
refused, one re-acquisition at t = 552 s: **max 804.08 → 57.87 m,
mean 33.34 → 8.97 m, median 9.02 → 7.51 m**. The same build also
calibrated the wheel scale (0.9282) on the post-window stretch and
gated the course-over-ground channel to fix baselines of 30 m or
more.

**2. Heading drift.** The core read only the IMU's gyro column, and
over 30 minutes the heading wound to 180° (day 1) and 131.9°
(day 2, where a drifted heading past 90° during a GPS outage drove
the position error to 430.23 m). Fix (v3): the tilt-compensated
magnetometer heading the sensor had been recording all along — a
slow blend (gain 0.05 at the fix cadence) behind a |B| calm-band
gate, with the offset and band fit only on held-out calibration
stretches (offsets −8.99° / −7.81°; calm-sample median errors
4.27° / 3.23°). Day 1: **heading 180 → 16.6°, max 57.87 → 21.84 m,
median 7.51 → 3.46 m**. Day 2: **heading 131.9 → 22.0°,
max 430.23 → 156.31 m, median 8.77 → 4.04 m**.

**3. Stale-fix reuse.** Day 2 contains a 93 s gap with no GPS rows
at all. The loop kept re-blending the last received row — one stale
witness counted again and again (102 fix ticks in the window had no
new row) — anchoring the estimate while the vehicle drove on. Fix
(v3b): a freshness rule — a GPS row is a witness once. Day 2:
**max 156.31 → 84.29 m, median 4.04 → 3.87 m**; day 1 unchanged in
substance (max 21.84 m, median 3.46 m).

The v3b record named one residual: at day 2's end the receiver
**ramps** — its reported position walks away slowly (residuals
6 → 91 m over ~30 s), each fix small enough to pass the 25 m gate
while the stream itself migrates. The final build (v3c) adds a
fix-stream integrity monitor: it sums the last 10 accepted
corrections as vectors, and a net pull of 42.93 m or more (twice the
worst honest net pull measured on the calibration stretches;
derivation in `v3c-monitor-derivation.py`, calibration data only)
declares the stream walking and suspends GPS blending until 8
offered fixes in a row land back inside the gate. Day 2: one
declaration at t = 1740 s, 13 s after the ramp's onset;
**max 84.29 → 57.32 m, final error 81.94 → 37.03 m**, median and
heading unchanged. Day 1: the monitor never fired, and every
statistic is identical to v3b — no false fire, and the wild burst
was not mistaken for a walk.

## Results — final build (v3c)

| | Day 1 — 2013-04-05 | Day 2 — 2013-02-23 |
|---|---|---|
| Median error | **3.46 m** | **3.87 m** |
| Mean error | 4.75 m | 11.43 m |
| Max error | 21.84 m | 57.32 m |
| Final error | 9.30 m | 37.03 m |
| Max heading error | 16.6° | 22.0° |

Full ladder (median / max, metres):

| Build | Day 1 | Day 2 |
|---|---|---|
| v1 core, mode B | 9.02 / 804.08 | — |
| v2 (gate, CoG baseline, wheel scale) | 7.51 / 57.87 | 8.77 / 430.23 |
| v3 (+ compass heading) | 3.46 / 21.84 | 4.04 / 156.31 |
| v3b (+ freshness) | 3.46 / 21.84 | 3.87 / 84.29 |
| v3c (+ stream monitor) | 3.46 / 21.84 | 3.87 / 57.32 |

Every rung re-runs the previous build in-process and checks its
output against the recorded numbers before grading its own; the
figures above are the final build's printouts.

## How to run

Requires Python 3 with NumPy and Matplotlib. Fetch the data first
(the scripts in `data/` run in ladder order and cut both the graded
windows and the held-out calibration stretches):

```
cd data
python3 fetch_data.py        # day 1 window streams + ground truth
python3 fetch_v2_data.py     # calibration stretches; day 2 session
python3 fetch_v3_data.py     # IMU rows for the compass calibration
python3 fetch_v3c_data.py    # GPS rows over the calibration stretches
cd ..
```

Then the ladder, in order (each script prints its full grading):

```
python3 estimator_real.py            # v1, day 1
python3 estimator_real_v2.py         # v2, day 1
python3 estimator_real_phase2.py     # v2, day 2
python3 estimator_real_v3.py         # v3, day 1
python3 estimator_real_v3_phase2.py  # v3, day 2
python3 estimator_real_v3b.py        # v3b, day 1
python3 estimator_real_v3b_phase2.py # v3b, day 2
python3 v3c-monitor-derivation.py    # the monitor's constants
python3 estimator_real_v3c.py        # v3c, day 1
python3 estimator_real_v3c_phase2.py # v3c, day 2
```

Each run also writes its error chart (`real-data-error*.png`); the
four charts in this folder are the recorded ones. The plain-words
method note for working with public sensor data is
`HOW-TO-public-sensor-data.md`.

## Limitations

- One 30-minute window per session, two sessions. The constants
  (gate, wheel scales, compass offsets, monitor threshold) are fit
  on the same sessions' post-window stretches — held out from the
  graded windows, but the same days, vehicle, and sensors.
- Day 2's GPS rows end at t = 1755 s; the final error is read under
  a frozen-tail convention (the grid runs to 1920 s), as in v1.
- Day 2's walk runs off the end of the recording: the monitor
  declared and held, and no release was observed in the data.
- The sensor is a consumer GPS; the errors here are metres. This
  build does not displace the yard estimator — v5 remains the yard
  estimate. What transfers is the failure discipline: gate what a
  sensor claims, never count one witness twice, and watch the
  stream, not just the fix.
