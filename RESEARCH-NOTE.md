# Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt

*Faint, Still, Rare: night, winter, small animals*

Research note (Dec 15, 2026).

The hard cases in autonomous driving — a grey cat on asphalt, a
still animal at night, snow-buried geometry — are exactly where
Canadian winter operations live. I chose them as my training
ground instead of a classroom: fifty registered studies,
predictions written before each run, misses printed, 36 graded so
far. The intensity channel is what fell out.

Method in one line: every claim verified, reproduced, and graded,
no rung skipped, no band moved after the result. A fired gate is
a finding, never a bypass.

## Headline finding: the LiDAR intensity channel

Removing the LiDAR intensity channel closes most of the
sim-to-real gap for vehicles: muting it lifts the frozen
detector's coincident share on placed sim actors from 0.0458 to
0.575, zeroing it to 0.775 — an order of magnitude, predicted
before the run. (Study 20; programme 36 of 50 graded,
predictions registered before each run, misses printed.
Pedestrian follow-up: intensity is not the binding constraint
there — returns and placement are.)

Statistics, with denominators: Paired ablation on identical actor placements: vehicle coincident share 22/480 live → 276/480 muted → 372/480 zeroed; Wilson 95% intervals non-overlapping, Cohen's h 1.29–1.72; leakage audit 75 drives, zero duplicates.
Detail: vehicle coincident share 22/480
live (0.0458, Wilson 95% interval 0.030–0.068), 276/480 muted
(0.575, 0.530–0.618), 372/480 zeroed (0.775, 0.736–0.810) —
intervals nowhere near overlapping; effect size Cohen's h 1.29
(live→muted) to 1.72 (live→zeroed). Pedestrians barely moved on
mute (9/330 → 15/330, intervals overlapping, h = 0.10), which
quantifies the asymmetry. The same placed actors were measured in
every arm, so these intervals are a descriptive uncertainty floor,
not an independent-sample test; the formal upgrade is a paired
cluster bootstrap by frame. Comparison families are declared
before testing, not after.

The xyz-only retrain — intensity dropped, everything else held —
missed all three registered predictions on real data (car recall
−9.90 points, pedestrian recall −16.03) even as it repaired sim
matching. The misses stand.

## Quantified outcomes

| Measure | Result | Bar / note |
|---|---|---|
| Round trip, checker-graded | 9,987.4 m, 11 stages, PASS | independent checker, footprint/articulation/grass/curb |
| Stop accuracy, Nav2 yard run | rest pose 0.598 m from commanded STOP | bar 0.5 m — MISSED, printed; rest pose, not planner command |
| Cross-track, same run | 1.309 m max | bar 1.0 m — MISSED, printed |
| Disturbance recovery, NMPC | final pose 2.4 cm from unshoved base after 0.40 m shove | measured at vehicle pose at rest, post-settling; follower 1.2 cm, same test; shoved-vs-base trajectory overlay from odom logs |
| Path smoothness, Fields2Cover | worst turn radius 2.00 m recovered from raw points | 8,341 points / 1,162.8 m; rerun v2.1.1 digit-for-digit |
| Localization | max error 1.42 m — own 1.0 m bar unmet | mean 0.30 m, final 0.07 m |

The checker is a script in the repo, sharing no code with the
planner it grades; rerunning it is the reproduction. Verify in
minutes: `python3 benchmarks/fields2cover/turn_checker.py` runs
its built-in self-test (gentle arc PASS, tight arc FAIL at
2.00 m, straight PASS); flagship checker code lives in
`planning/flagship-yard/cpp/checker-evaluator/` with tests in
`planning/flagship-yard/tests/test_frobi_checker.py`.

## Dead ends and failed predictions

- xyz-only retrain: 0 of 3 predictions held (above).
- Study 32 calibration: error halved (ECE 0.1022 → 0.0535), still
  missed 3 of 5 predictions.
- AutoE2E reproduction surfaced a checkpoint defect instead:
  documented upstream, autowarefoundation/auto_e2e#251, two fixes
  built and tested.

## Where simulation ends

No CAN bus or real-vehicle actuation data. Real
inputs are CADC winter driving data and a yard measured where it
mattered (gate, concrete posts, gate width by tape; island paced),
plus operational ground truth from driving fuel at night in
Ontario winters. Simulation-first, graded against that ground
truth; hardware validation is the next rung, not a claimed one.

AI assistance used openly throughout; directed, run, and reviewed
by me, assistance labelled in the record.
