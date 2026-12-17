# How to run an estimator on public sensor data

A plain-words explainer, end to end: what a public sensor
dataset is, where to get one for $0, how to feed it to the
estimator in this folder, how the grading works, and the
three fixes that came out of the first two runs. Everything
below is what `estimator_real.py`, `estimator_real_v2.py`
and `estimator_real_phase2.py` actually do.

## What a public sensor dataset is

Somebody drove a vehicle around with good instruments,
recorded everything its sensors said, worked out afterwards
where the vehicle truly was, and published the whole thing
for anyone to download. You get two halves:

- **The sensor streams** — what the vehicle could hear at
  the time: wheel speeds, a gyro, a GPS receiver. Noisy,
  gappy, sometimes lying. This is the part your estimator
  is allowed to see while it runs.
- **The truth file** — where the vehicle actually was, at
  every moment, worked out later with better equipment or
  heavier math. Your estimator never sees it while running.
  It exists so the run can be graded.

That split is the whole point. In simulation you invent the
noise yourself, so your estimator is only ever tested
against your own guesses about how sensors misbehave. A
public recording tests it against how one real set of
sensors actually misbehaved, on a real day.

## The menu — three well-known ones, all $0

- **NCLT — University of Michigan.** A Segway ground
  vehicle driving a university campus, session after
  session through 2012–2013. Records cameras, lidar, a
  consumer GPS (plus an RTK unit), an IMU, and wheel
  odometry; the truth file is a SLAM-based reference
  trajectory per session. Licence: Open Database License
  (ODbL) 1.0 — free to use, keep the attribution, cite
  Carlevaris-Bianco, Ushani & Eustice (IJRR 2016). **This
  is the one used in this folder**, because it is a ground
  vehicle outdoors with wheels, a gyro and a consumer GPS
  — the same sensor shape as the yard problem.
- **KITTI — Karlsruhe / Toyota Technological Institute.**
  A car driving city and residential streets. Stereo
  cameras, a Velodyne lidar, and a high-grade GPS/IMU
  unit; for the odometry sequences the published poses are
  the truth. Free for non-commercial / research use, cite
  Geiger et al. Heavier downloads, and its GPS is
  survey-grade — it tests cameras and lidar more than it
  tests a cheap receiver.
- **EuRoC — ETH Zurich.** A drone flying indoors. Stereo
  cameras and an IMU; truth from a Vicon motion-capture
  room. **No GPS at all** (indoors) — it is the pure
  dead-reckoning torture test: how long can you fly on a
  gyro and accelerometers before the estimate is fiction?
  Free for research, cite Burri et al. (2016).

## Picking a session, and the files you need

You need four things from the session you pick:

1. **An odometry stream** — here, `wheels.csv`, the raw
   left/right wheel speeds. (One trap, found in this
   dataset: the session also ships a ready-made odometry
   pose file that barely moves — check your stream
   actually describes the motion before you build on it.)
2. **A heading-rate stream** — here, `ms25.csv`, the
   IMU's gyro column.
3. **A GPS stream** — here, `gps.csv`, the consumer
   receiver.
4. **The truth file** — here, `groundtruth_<date>.csv`.

And one rule about length: pick a session long enough to
hold **a graded window and a separate calibration stretch
after it**. These builds grade 30 minutes starting 120 s
in, and calibrate on the rest of the session. The
2013-01-10 session was checked first for phase 2 and
rejected — at 17 minutes it cannot hold both. The two
sessions used: **2013-04-05** (69 min) and **2013-02-23**
(79.5 min).

Before grading anything, look at the receiver's health in
your window: the fix errors against truth (median, p90,
p95), any stretches with no rows at all, and any stretches
where the fixes sit consistently off to one side. The
three failure shapes you will meet are **honest** (a few
metres of wobble), **wild** (hundreds of metres, or a
position frozen while you move), and **biased** (tens of
metres, consistently shifted, for minutes). They need
different answers, and the grading below is how you tell
them apart.

## How the estimator eats a recording

Three steps, all in the scripts:

1. **One clock.** Every stream is resampled onto a single
   10 Hz tick grid, and the truth is laid on the same grid,
   so at every tick there is an estimate and a truth to
   compare.
2. **One frame alignment.** The GPS and the truth file
   live in different coordinate frames. A single rigid
   alignment (one rotation + one shift) is fit once,
   robustly — the fit downweights wild rows so a lying
   stretch cannot drag the frame — and then frozen. It
   removes frame offset only; the fix error left after it
   is the error the estimator really lived with.
3. **The core loop, unchanged from the yard build.**
   Dead reckoning first: heading updated from the gyro,
   then the position stepped along the new heading by the
   wheel distance. Every 25 ticks (2.5 s) a GPS fix is
   blended in at gain 0.5. A course-over-ground heading
   correction can fire at gain 0.3, behind its gates. The
   estimator starts at the true pose — the question is
   never "can it find itself from nothing", it is "how
   far does real noise push it, and what brings it back".

## How grading works

At every tick, the error is the distance between the
estimate and the truth. A run is reported as:

- **max** — the worst moment of the whole run,
- **mean** — the average,
- **median** — the typical moment,
- **final** — where it ended,
- **max heading error** — the same idea for the compass.

Median tells the everyday story; max tells the worst
minute; a build is graded on both, because a yard system
that is fine typically and lost for ten minutes is two
different systems wearing one name. Real data has no
seeds — one recording is one realization, and the numbers
stand as that day's numbers.

## The three fixes, in plain words

These came out of the first run's wounds (a burst of lying
fixes dragged the estimate to 804 m; the heading channel
poisoned itself; the wheels read +7.6% long). They are
frozen constants in `estimator_real_v2.py`.

**1. Refuse lying fixes — and keep a way back.**
If a GPS fix lands more than **25 m** from where dead
reckoning says you are, refuse it: don't blend it, don't
use it for heading. The 25 m came from the honest fixes'
own spread — median error 3.26 m, p95 about 12 m — plus
the estimate's own ~10 m working error; an honest fix
essentially never disagrees by more. The burst's fixes sat
50–799 m out and were all refused.

But a gate with no way back is its own failure, and the
first re-grade proved it: the gate held through the burst,
dead reckoning drifted to 47 m out during the ~85 s
without fixes, and then every honest fix was refused for
the rest of the run — the estimate was the lost one and
the gate couldn't tell. So the gate has a companion,
**re-acquisition**: if **8 refused fixes in a row** all
imply nearly the same correction (each fix minus where
dead reckoning was at its tick, all within the same 25 m
of their median), the receiver has been telling one
consistent story and the estimate is lost — take the
median correction and carry on. One more guard, learned
from a second failure: late in the burst the receiver
*froze* on one wrong position, which also looks like a
consistent story, so re-acquisition may only apply a
correction up to **the gate plus the distance travelled
since the last accepted fix** — dead reckoning cannot
have lost more than it has travelled. The frozen burst
demanded ~760 m against a ~110 m allowance and stayed
refused; the honest recovery needed ~50 m against ~140 m
and went through. Final shape on 2013-04-05: 720 fixes
offered, 680 accepted, 40 refused — every one of the 31
wild fixes among them — and exactly one re-acquisition,
at t=552 s, just after the burst ended.

**2. Read heading only on a long baseline.**
Course-over-ground means: take two GPS fixes, the
direction from the first to the second is your course.
Between fixes 5 m apart, when each fix wobbles 3–9 m, that
"course" is mostly wobble — in the first run, three such
reads walked the heading from ~31° off to ~92° off in five
seconds, and position fixes cannot heal a heading. The
fix: only read a course between two accepted fixes at
least **30 m apart** (about 3.3× the p90 fix error, so
the travel sets the direction, not the jitter), and only
when the leg was straight — less than 5° of turning
across it, the yard rule carried over. Measured side
effect, stated plainly: on these winding campus routes
the gated channel fired **zero times** in both fixed
runs. It is safe now, and silent — which leaves gyro
drift as the heading's only enemy, and over 30 minutes
that enemy wins (see phase 2 below). Heading over long
timescales is the open wound these fixes do not close.

**3. Calibrate the wheel scale.**
Wheels lie by a percentage: here they read 2,091 m over a
1,942 m window — **+7.6% long**. Measure the percentage
on a **separate stretch** — these builds use the rest of
the session after the graded window, truth length divided
by wheel length — and multiply every wheel step by the
result (0.9282 on 2013-04-05; 0.9277 on 2013-02-23, each
measured on its own day). Never calibrate on the window
you are grading. One flag, kept visible: in these builds
the dataset's truth stands in for the measured course. In
the field, this number comes from driving a measured
straight or a long clean GPS leg. The calibration is
in-sample for the session, out-of-sample for the window.

## What the two graded runs say

**2013-04-05, before → after the three fixes:**
max 804.08 → **57.87 m** · mean 33.34 → **8.97 m** ·
median 9.02 → **7.51 m** · final 9.55 → 9.55 m. The 57.87
that remains is the dead-reckoning drift accumulated
during the ~97 s the burst forced the estimator to fly
blind — the honest price of refusing fixes, visible in
the open. Heading max stayed 180°: the fixes repaired
position; heading on this timescale is not theirs to
repair (fix 2).

**2013-02-23, the fixed estimator with gates unchanged:**
median **8.77 m** — the everyday story held on a second
day. But max **430.23 m**, mean 68.07 m: this day added a
**93 s total GPS outage** followed by minutes of
**biased** fixes (~30–58 m), arriving when the unhealed
heading had already drifted past 90°. Dead reckoning
with a sideways compass runs away faster than position
fixes can pull back; the gate refused the biased fixes
(129 refusals, none of them wild — a category the first
day never produced), re-acquisition re-opened the gate
twice (t=1512 s, t=1532 s), and position recovered to a
~9 m median before the data ran out. Final 72.20 m is
read under the same frozen-tail convention as the first
build (the grading grid runs past the data's end). The
lesson is not "the fixes failed" — each did its named
job, and no wild fix was ever blended on either day. The
lesson is that the three fixes are a position story, and
phase 2 is what a heading story costs when it arrives
with an outage.

## Re-run it

```bash
cd ~/workspace/goals/motion-planning-learning-portfolio/files/frobi-layers/localization-real-data

python3 data/fetch_data.py        # original session's window files (kept in data/)
python3 data/fetch_v2_data.py     # calibration stretches + the phase-2 session
python3 estimator_real.py         # v1: the core as it stood, on 2013-04-05
python3 estimator_real_v2.py      # v2: the three fixes — before/after on 2013-04-05
python3 estimator_real_phase2.py  # phase 2: fixed estimator, gates unchanged, on 2013-02-23
```

## What this does not do

It does not displace v5 — v5 remains the adopted yard
estimate; these builds grade the estimator core against
real noise, a different question. The yard channels
(landmarks, the fence line, the corridor, the hitch
angle) do not transfer to a campus recording and were
never claimed to. And one recording is one day: the
second session is in this folder precisely because a fix
that only survives its own day's noise has not yet
survived much.
