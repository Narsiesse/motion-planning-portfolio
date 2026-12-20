# FROBI shuttle loop — the industry process, at small scale

A bounded, measured shuttle loop between FROBI and Wiser, built to study what
autonomous trucking does at scale: **define the route → measure ground truth →
plan → simulate → check against bars set in advance → log misses → iterate →
document for reproduction.**

## The loop
- 11 stages, yard + road legs, gates, roundabout, lit intersections, pedestrian crossing.
- Graded model total: **9,987.4 m**, checker PASS as built.
- Field gate legs measured Dec 20, 2026: **5.1 km each way** (9 min out, 8 min return),
  trip-meter screen and callout agree. The model road leg was a 4.60 km estimate;
  measurement corroborates ~5.06–5.1 km. Re-chain and checker re-run are pending —
  9,987.4 m remains the graded model figure until then, not a silently updated claim.

## Process, step by step
1. **Operational design domain** — one bounded loop, night/wet running, behaviour layer per site.
2. **Ground truth** — odometer/trip anchors, landmark distance chain, dwell/speed receipts.
3. **Planning** — C++ hybrid endpoint PASS; Nav2 Smac FAIL 0.43 m short, standing.
4. **Simulation** — ROS/Gazebo yard, NMPC 0.40 m clean, Gazebo stop 0.6 m vs 0.5 m bar FAIL, separate.
5. **Behaviour** — signal approach, roundabout yield, gate dwell, crossing.
6. **Validation** — **Rule of Nines: Finding the Long Tail of Grau KITTI on Grey Asphalt** —
   *Faint, Still, Rare: night, winter, small animals*. Paired ablation 22/480 → 276/480 → 372/480,
   Wilson intervals non-overlapping, Cohen's h 1.29–1.72, leakage 75 drives zero duplicates,
   calibration 0.1022 → 0.0535.
7. **Reproduction** — published systems reproduced/graded, defects included, AutoE2E issue #251.
8. **Release** — DOI 10.5281/zenodo.25333962, v1.0.1, demos, claims graded.

## Next, in order
Full-loop C++/ROS/Gazebo/Nav2 chain (11 stages, checker each handoff), measured-leg
re-chain, latency/runtime table, hazard/recovery table, ops-cost line,
weather/light repeat matrix, stage data cards. Bars unchanged; misses stand.
