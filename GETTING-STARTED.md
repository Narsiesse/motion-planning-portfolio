# Getting started

One command from a clean clone recreates the graded Python layer of
this repo — checks first, proofs after, nothing silent:

```sh
./rebuild.sh
```

## The two layers, stated plainly

This repo has two layers, and they do not reproduce the same way.
Read this before running anything:

- **The Python layer — one command, verified here.** `rebuild.sh`
  checks the pinned environment first (Python 3.12 — recorded
  reference 3.12.3; numpy 1.26.4 and matplotlib 3.6.3, pinned in
  `requirements.txt` and installed from it if missing), then runs
  the two graded proof runs below and checks their *verdicts*, not
  just their exit codes. Any unmet prerequisite stops it at once,
  in plain words, naming what to install. The whole pass takes
  under five minutes.
- **The simulation layer (ROS 2 / Gazebo) — a pinned spec, not a
  clone install.** The full-loop work runs under Ubuntu 24.04,
  ROS 2 Jazzy, Nav2 1.3.14, and Gazebo Sim 8.16.x. That layer is
  reproduced from the project's frozen run packs — one pack per
  graded run, with pinned versions, hash manifests, and a single
  RUN.sh — not from this clone. `rebuild.sh` detects whether the
  layer is present on your machine and reports its state; it does
  not pretend to install it. The record itself is in
  [`full-loop/README.md`](full-loop/README.md).

## The runs `rebuild.sh` proves

### The gate encounter

```sh
python3 planning/flagship-yard/layers/behaviour-layer-run2-tree/behaviour-layer-run2-tree.py
```

A yard with a one-in-one-out gate, and another rig already in it. The
behaviour layer decides — hold, sound off, stop, walk over and talk — from
rules written out of driver practice, and an independent checker grades every
encounter: footprint, contact, and whether the rigs ever shared ground they
should not have.

**The graded result:** the encounter set runs at **25 timings × 3 behaviours**,
and the layer passes **75 of 75** simulated encounters. The same encounter is
built in three forms — the driver's decision tree, a backward-chained
behaviour tree, and a finite state machine — and each form passes 75 of 75
(worst clearances 0.67 / 0.61 / 0.61 m). A C++ port of the decider reproduces
the record byte for byte.

The record also states the boundary honestly: the tree models a yard where
the other driver responds. If both rigs drove on blindly, they would meet at
five of the timings, and at three of them no safe stop exists once they are
in the shared ground. That case is outside the model, it is measured and
written down in the build, and in the real yard its last rung is a person
standing between the rigs talking — rather harder to ignore than a horn.

Conflicts in this layer resolve by waiting, never by pricing a closer pass.

### The turn checker

```sh
python3 benchmarks/fields2cover/turn_checker.py
```

The turn checker grading a reproduced published system: a gentle arc PASS, a
tight arc FAIL at 2.00 m, a straight PASS — the checker passing *and* failing,
in under a minute.

## The deep dive: the full loop, graded

The behaviour run is one stage. The whole stack — planner, checker, follower,
behaviour, localization — chained over a **9,987.4 m** route and graded end
to end by the independent checker is in
[`full-loop/README.md`](full-loop/README.md), including the loop-legs record
(stages 9–10: all 20 checker bars true, independently recounted) and the CAN
integration arc. It is the strongest evidence in the repo; it is linked here
rather than made the first run because it pulls the full simulation stack.
