# Verification and the SITL ladder

## The ladder, in plain words

Before any planner is trusted near a real vehicle, its
behaviour is verified on rungs, cheapest and safest first:

1. **Unit tests** — one small piece at a time, checked
   against known answers, including the cases designed to
   fail. In this repo: the pytest suite in `tests/`, which
   runs the actual build scripts and grades what they print,
   and the independent checker that re-adds every step of a
   route and catches doctored totals and jumping routes.
2. **SITL — software-in-the-loop** — the whole software
   stack (planner, checker, follower, behaviour layer,
   localization estimator) running against a simulated
   vehicle in a simulated world. No hardware, no vehicle:
   behaviour is graded in the sim before anything real is
   asked to move.
3. **HITL — hardware-in-the-loop** — the software running
   on the real target computer, fed simulated sensor data,
   so real-hardware timing and behaviour are tested before
   a vehicle moves.
4. **Live deployment** — a real vehicle, in the real world,
   under whatever safety case the earlier rungs built.

Each rung costs more and proves more. You only climb when
the rung below passes.

## Where this project stands

**This project lives on rungs 1 and 2, and says so.**

The simulated yard — one known site, resurveyed and
corrected against measurements from the real yard — is the
SITL environment. Everything graded in this repo was graded
there: the planner comparisons against the driver's preset,
the behaviour layer's 75-of-75 simulated gate encounters,
the cooperative sweeps (25 of 25 synchronizations), and the
localization ladder graded worst-of-ten-seeds against
ground truth.

What SITL proves here:

- The planner finds feasible routes — or correctly reports
  that none exists — on a yard whose geometry was corrected
  against the real site, and an independent checker, which
  shares no code path with the planner's verdict, confirms
  every route it is handed.
- The behaviour layer resolves the one-in-one-out gate
  conflict by the standing rule — hard no-hit + wait — in
  every synchronization tested, including the ablations that
  show the wait, not the width, is what solves it.
- The localization estimator's error is measured, not
  assumed: worst case 1.42 m over the full exit run, typical
  error about 0.3 m, against the project's own 1.0 m bar —
  which is **unmet**, and stays on the record as unmet.

What SITL cannot prove, and this project does not claim:

- **Nothing about real hardware.** No target computer has
  run this code; timing, load and hardware behaviour are
  untested. That is the HITL rung, and it is **not claimed**.
- **Nothing about real sensors.** The localization witnesses
  are simulated; the real-data estimator work (public
  dataset, graded separately in the working archive) grades
  the estimator core on recorded noise, not on a live sensor
  feed from this yard.
- **Nothing about a real vehicle.** No truck has driven
  these lines under this software. Live deployment is a
  later rung, **not claimed**, and would belong to an
  employer with a vehicle, a safety case and a test site.

## Why the unclaimed rungs are named

A verification story that only lists what passed is
advertising. Locating the work honestly on the ladder —
unit tests and SITL done and graded; HITL and live
deployment named as later rungs, not claimed — is what lets
a reviewer trust the numbers that are claimed. The failures
stay on the record for the same reason: the 1.0 m
localization bar, the behaviour port's recorded contact at
t=165 that the stop-fix then solved, the curb channel that
graded worse and was rejected. The checker decides, not
the hope.
