# Reference — the v3.5 ground-truth conversion (upstream issue #210)

Accessed Nov 17, 2026, at his request, from the live
issue and its comments (GitHub API read of the body and
all comments).

## Source

- Issue: "[Feature]: AutoE2E Publication, Benchmarking
  and Code Cleanup", autowarefoundation/auto_e2e #210
  https://github.com/autowarefoundation/auto_e2e/issues/210
  Opened 2026-09-23 by m-zain-khawaja; labels
  type:benchmark, priority:high; still open.
- Report comment (contributor, benchmarking METEOR):
  https://github.com/autowarefoundation/auto_e2e/issues/210#issuecomment-5961541645
- Maintainer confirmation (riita10069, collaborator,
  2026-10-06):
  https://github.com/autowarefoundation/auto_e2e/issues/210#issuecomment-6013946793

## What the source says

A contributor scoring external models against the
kitscenes-val v3.5 mirror found its `trajectory_xy_m`
ground truth rotated by a small angle against the
vehicle heading in KIT's own `poses.txt` — almost
constant within a scene, different between scenes
(measured examples −0.325°, −0.361°). The mirror's own
`geo/sample_pose.parquet` matches poses.txt exactly;
only `trajectory_xy_m` implies a different heading.
Worked example: at 5 s the mirror gives (36.900, 0.312)
where poses.txt gives 36.935 m ahead and 0.108 m left.

The maintainer confirmed the mechanism: v3.5 used the
same poses.txt stream, built by the older pre-c44be718
path (local XY → UTM → WGS84 → wgs84_future_to_ego_xy(),
heading from the poses.txt quaternion). The main
mismatch is a UTM-grid-referenced yaw applied to
true-north lat/lon deltas, plus a smaller spherical-
approximation residual. Commit c44be718 switched to the
direct local-pose transform, but — his words — "v3.5
was not regenerated or re-versioned."

Maintainer's ruling for comparisons: score against
ground truth recomputed from official poses.txt
@6fde0034 with the current direct transform; keep v3.5
`trajectory_xy_m` only as an explicitly labelled legacy
reproducibility track; never mix the two definitions in
one ranking. His impact note: AutoE2E is trained on
this ground truth, so it is consistent with it; external
models are penalised slightly (a constant-velocity
baseline's ADE moved only ~0.01–0.03 m between the two
definitions on a 10-scene subset).

## What it means for our piece

- Our reproduction (ADE@3s 0.4136, 110 samples) scored
  against the mirror's `trajectory_xy_m` — the legacy
  track, which is the correct definition for
  reproducing their published 0.745. Label it that way.
- We made no cross-model ranking (the nuplan pass never
  ran), so no mixing occurred.
- For the section-9 ground-truth control: the GT we
  graded is this legacy conversion, carrying a known
  per-scene heading rotation on top of being recorded
  positions. That is a second documented imperfection
  in the GT representation; it does not by itself
  explain the 0/110 feasibility result (a constant
  rotation creates no jerk) — the per-check breakdown
  from the re-run remains the decider.
