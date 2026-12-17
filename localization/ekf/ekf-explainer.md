# Explainer — the Extended Kalman Filter, in plain words

Study material for the EKF project (`ekf-project.ipynb` in
this folder). Written to be read *before* running the
notebook, and again after. The explain-back questions at the
end are questions only — the answers are yours to give, in
your own words, when you get there.

## The core idea, first

**Predict, measure, correct. Repeat.**

You are tracking something you cannot see directly — a
vehicle, say — through sensors that are noisy. At every
moment you keep two things:

- a **best guess** of where it is and how fast it is moving
  (the *state*: here, position x, y and velocity vx, vy);
- a **measure of your own doubt** about that guess (the
  uncertainty, carried in a matrix called `P`).

Then the loop:

1. **Predict.** Roll the guess forward with a motion model:
   "moving east at 6 m/s, so in a tenth of a second it moves
   0.6 m east." Rolling forward *adds* doubt — the model is
   an approximation, and time passing means more room to be
   wrong.
2. **Measure.** A sensor reports something.
3. **Correct.** Compare the report with what your guess
   *predicted* the sensor would say. The difference is the
   **innovation**. Nudge the guess toward the report by an
   amount decided by the relative doubt: sure of the guess
   and the sensor is sloppy → small nudge; lost, and the
   sensor is sharp → big nudge. The weighting is the
   **Kalman gain**, and working it out from the two doubts
   is the filter's entire job.

That balance — trust the model this much, trust the sensor
that much, updated every step from the doubts themselves —
is why a Kalman filter beats both "believe the model" and
"believe the latest reading." In the notebook's desk
numbers (measured at the desk, seed 7 — not Colab numbers):
raw lidar alone scores 0.535 m RMSE; the fused track scores
0.347 m, from the *same* readings.

## Why "extended" — the world isn't linear

The original Kalman filter's math only works when the
motion and the measurements are **linear** — straight-line
relationships between numbers.

A lidar-style sensor that reports x and y *is* linear: the
reading is just the position part of the state, read off.

A radar is not. It reports **range** — `sqrt(x² + y²)`, a
curve — and **bearing** — an angle, `atan2(y, x)`, also a
curve. There is no straight-line formula from state to
radar reading, so the plain filter cannot use a radar at
all.

The **Extended** Kalman Filter's fix is **linearization**:
at each step, take the curved measurement function and
replace it, *around the current guess*, with its tangent —
the slope of the curve at that one point. The matrix of
those slopes is the **Jacobian**. Near the guess, the curve
and its tangent nearly agree, so the linear machinery works
for that one step; next step, re-linearize around the new
guess. Think of it as approximating a bendy road by a short
straight ruler, re-laid every step, always at the spot
where you currently stand.

The cost is written into the trick: the tangent is only
right *near the guess*. Start far from the truth, and you
take the slope at the wrong place, and the correction can
push the wrong way. The EKF is a local method — excellent
at refining a decent track, with no promise of rescuing a
hopeless one.

One small detail that is not small: bearings are angles,
and angles wrap. +179° and −179° are 2° apart. If the
innovation (guess-bearing minus measured-bearing) is not
wrapped into [−π, π] before use, the filter can read a 2°
error as a 358° error and throw the track across the map.
The notebook wraps it, and says so in the code.

## Where it sits in the autonomy stack

Perception sensors do not hand the rest of the system
truth; they hand noisy, partial, differently-shaped
reports, at different rates. **Sensor fusion / state
estimation** is the layer that turns those reports into
one coherent track — position, velocity, and an honest
uncertainty — and everything downstream consumes the
track, not the raw readings:

- **Prediction** needs the track (and especially the
  velocity no single position reading contains) to project
  where other road users will be.
- **Planning** plans around those projected tracks; a
  planner fed raw, jittering measurements would plan
  around ghosts and jitter in reply.
- **Control** needs a smooth, current estimate, not a
  reading that arrives when a sensor feels like it.

So the EKF sits between the sensors and the decisions:
sensors → **fusion / tracking (this project)** →
prediction → planning → control. It is one of the oldest
parts of the stack — Kalman filtering flew on Apollo —
and it is still the default tool for exactly this job:
one object, a decent motion model, Gaussian-ish noise.

## How it connects to work you already have

Your real-data estimator — the one that fuses **wheel
odometry + IMU + GPS** on a public driving log — does this
same job by hand: dead-reckoning from the wheels and the
IMU (that is the *predict* step), GPS fixes pulling the
drift back (that is the *correct* step), and gates deciding
whether a fix is believable before it is allowed to move
the estimate.

The EKF is the **formal version of that same structure**:

| By hand (real-data estimator) | Formal (EKF) |
|---|---|
| Roll forward on odometry / IMU | Predict step, motion model `F` |
| Accept a GPS fix, pull estimate toward it | Correct step, Kalman gain sets how far |
| "How much do I trust this fix?" judged by a gate | Trust computed from `P` and `R`, every step |
| Drift grows between fixes | `P` grows at every predict, shrinks at every correct |

What the formal version adds: the trust decision is no
longer a hand-set threshold but a quantity the filter
carries and updates itself, the velocity is estimated
rather than derived after the fact, and a nonlinear sensor
like radar becomes usable through the Jacobian. What it
does *not* add: immunity to a wrong model. Your estimator
and the EKF share that limit — when the motion model is
wrong (the notebook's turn), both pay for it in error
until the measurements drag them back.

## The notebook's scenario, in one paragraph

Known truth, generated from formulas: 6 m/s east, a
quarter-circle turn, then north — 25 seconds. Lidar-style
x/y readings every step (σ 0.40 m), radar-style range and
bearing every third step (σ 0.60 m, 0.015 rad). The filter
assumes constant velocity — deliberately simpler than the
turning truth. Scores — all desk numbers (desk smoke run, seed 7, not
Colab numbers): EKF 0.347 m RMSE vs 0.535 m for raw
lidar with no filter and 1.046 m for raw radar converted
to x/y; in the turn alone the EKF's RMSE rises to 0.655 m
against ~0.25 m on the straights — the model mismatch,
measured. The EKF and raw-lidar RMSEs are scored over all
251 steps; the raw-radar RMSE is scored over only its 84
firing steps. (Desk numbers, seed 7; they are expected to
reproduce in Colab because the seed is fixed, but that
has not been tested yet — the Colab run is the untested
seam, which is why this build is grade (b): pieces
checked, seam untested.)

**One more limitation, named:** the filter is handed the
*true* noise values. The sigmas it uses for `R` (lidar
0.40 m per axis; radar 0.60 m and 0.015 rad) are the same
sigmas that generated the measurements — in a real
deployment those values would have to be estimated, and a
wrong `R` means a wrong Kalman gain.

## Explain-back questions

Answer these in your own words when you study this — no
answers are written here, on purpose.

1. In one breath: what does the filter keep, and what are
   the two steps of its loop?
2. What is the innovation, and what decides how big a
   nudge it gives the guess?
3. Why can't a plain (linear) Kalman filter use a radar
   reading? What does the EKF do instead, and what is a
   Jacobian in that sentence?
4. Why must the bearing innovation be wrapped, and what
   goes wrong in one concrete case if it isn't?
5. The notebook's filter assumes constant velocity but the
   truth turns. Where does that show up in the results,
   and which single knob (`sigma_a`) trades turn-following
   against straight-line smoothness? Which way do you turn
   it for each?
6. Why is "EKF vs raw lidar" the honest headline, rather
   than the EKF's RMSE on its own? What would it mean if
   the filter *lost* that comparison?
7. Map the EKF onto your odometry + IMU + GPS estimator:
   what plays the predict role, what plays the correct
   role, and what does the formal version compute that
   the by-hand version sets by judgement?
8. The filter starts with velocity guessed at zero. Why
   does the error start high and fall in the first
   second — and what in `P` makes that recovery possible?
9. Name one situation where an EKF can fail outright
   (not just get noisier), and say why in terms of
   linearization.
