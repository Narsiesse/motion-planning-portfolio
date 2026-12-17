Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# The chained loop — the weld's second half

One continuous run: **Yard A yard run → the road leg → Yard B yard run →
the road leg back → Yard A gate**, closed where it started, with **one
checker over the whole loop**. In shape it is a bounded shuttle loop
between two yards — out and back on the 4.6 km road leg, 9,987.4 m in
total, and the loop checker passed it end to end. This build assembles
the existing Lane 2 pieces; it rebuilds nothing.

Anonymized throughout, per the standing rule: the yards are **Yard A**
and **Yard B**, the road legs are named by their parts (the arterial,
Junction J1/J2/J3, the roundabout, the pedestrian crosswalk). No real
company, site, street, or town name appears in this build's notebook,
this note, or its outputs. (The loader cell finds the existing source
builds on disk by their contents and file patterns — the portfolio's
internal file names are pointers, not this build's text.)

## What is assembled (sources, all Run 2)

- **Yard A entry** — the tuned preset (fence-parallel entry, the bigger
  turn), judged by its own true-geometry judge, on the tuned map layer
  (gate moved back to its open position — the same layer the tuned
  exit was settled on, one map instance throughout).
- **Yard A back-up** — the Run 2 back-up: one straight reverse from
  the stop point into Bay 7, judged the way Run 2 judged it (line-up
  footprint/combo checks + the grid checker).
- **Yard A exit** — the tuned exit loop in its settled configuration
  (east leg 1 m west, gate-road approach lowered, staircase corners
  merged and filleted at R 6 m), judged by its own continuous judge,
  corner scan, and follower.
- **The road leg** — the drive model's segment table and wait model,
  carried over with two changes only: names anonymized, and the
  pedestrian-crosswalk correction (change record CR1 below).
  Segment lengths and
  every wait constant are the source model's, unchanged. The segment
  sum (4.60 km) stands as the source left it — an estimate; the
  object layer's later measured route total (~5,060 m) is a named
  fine-tune item, NOT silently applied here.
- **Yard B** — the second yard's Run 2 build, run as-is: its entry
  preset, back-in, pull-out, and exit presets, its pricing, and its
  combo sweeps. The chained stage table must reproduce the source
  build's own printed numbers exactly (a gate inside the run).

## The STOP condition (Yard A)

A stop is a condition, not a point: straight, and in line with the
bay. The chain checks it as numbers: the entry's final heading at the
stop point against the back-up's facing line (bar: within 10°), and
the back-up running as one straight segment into the bay.

## Change record CR1 — the pedestrian crosswalk (the fix this build lands)

- **What was wrong:** the source drive model listed the mid-route
  crossing point as a traffic light ("light") and counted it in the
  reds bucket — a scenario's "two reds" could be drawn from four
  signal points, and the crossing charged the full 30 s red-light
  wait like any signal.
- **Ground truth (the driver's correction, Nov 21):** that point is
  **a pedestrian crosswalk with a light — not a traffic light.** It
  stops the vehicle only if a pedestrian has activated it.
- **The change:** the point is its own decision-point type,
  `pedestrian crosswalk (light)`. It never appears in any red count.
  Its wait is a stated simulation number of its own: **20 s, charged
  only in the scenario where it is activated** (Scenario A: not
  activated, 0 s; Scenario B: activated, 20 s). The true signal
  junctions are three (J1, J2, J3); Scenario B's two reds are drawn
  from those three only. Every other constant is the source's:
  red 30 s, roundabout busy 15 s, entrance-gate stop 20 s,
  pressure-pad gate 10 s, stop sign 5 s, 50 km/h moving.
- **Effect on the source's published scenarios:** A scenarios are
  unchanged (351 s out / 346 s back). B scenarios rise by exactly
  the 20 s activation wait (426 → 446 s out; 421 → 441 s back) —
  not because the trip got slower, but because the corrected model
  charges the crosswalk as what it is instead of folding it into
  the reds.

## Stated simulation numbers (all labelled, none measured)

Road speed 50 km/h; yard crawl 5 km/h (new in this build, stated so
the loop can carry one total time); dock dwell 120 s at each yard;
the wait constants above. Yard stage distances are the source
builds' own measured path lengths; road distance is the source
model's segment sum.

## Predictions — written BEFORE the run (graded after, misses stand)

- **P1 (Yard A reproduces):** entry 91 steps, cost 897, whole-route
  articulation peak 29.2°, true judge NO ISSUES; back-up continuous
  44 steps / 44.18 m / cost 442, grid 44 steps / cost 456 with the
  route checker PASS, line-up combo peak ≤ 1°; exit 149 steps /
  145.23 m / cost 1452, combo peak 48.2°, the settled clean bar met,
  follower reaches the gate.
- **P2 (Yard B reproduces):** every Yard B stage's steps and cost in
  the chained table equal the source build's own printed values
  exactly, and its three combo sweeps print the same peaks.
- **P3 (road, corrected):** distance 4.60 km, moving 331 s;
  outbound A 351 s, outbound B 446 s; return A 346 s, return B
  441 s; round trips A 697 s, B 887 s.
- **P4 (the fix, machine-checked):** the decision-point census per
  direction reads exactly 3 signal junctions, 1 roundabout, 1
  pedestrian crosswalk, 1 gate event — and the crosswalk appears in
  zero red counts in every scenario.
- **P5 (the loop closes):** the loop checker passes end to end —
  every handoff continuous, the final position the Yard A gate,
  loop totals equal to an independent re-sum.
- **P6 (negative controls bite):** all three sabotage cases FAIL as
  designed — (a) the crosswalk wait dropped from Scenario B's road
  time, (b) the crosswalk counted as a red light (the old way),
  (c) one stage's start shifted off its handoff.
- **P7 (loop peak):** the loop's peak articulation is the exit's
  48.2° — under the 50° working line, judged against it, not a wall.
- **P8 (STOP condition):** entry's final heading at the stop point
  is 90.0°; the back-up's facing line is 84.8°; agreement 5.2°,
  inside the 10° bar.
- **P9 (scenario spread):** total loop time, Scenario B minus
  Scenario A, is exactly 190 s — road waits are the only difference
  between the two loop scenarios.
- **P10 (Yard B sweeps):** all three Yard B combo sweeps peak at or
  under the 50° working line.

## Results (desk runs, Nov 26–27; predictions above are unedited)

**The loop closes.** One checker over all 11 stages: every handoff
continuous, closure at the Yard A gate, all stage verdicts standing.
Loop totals: **distance 9,987.4 m; time A 1,504 s (25.1 min);
time B 1,694 s (28.2 min); B − A = 190 s exactly** (road waits are
the only difference). **Loop peak articulation 48.2°** — the Yard A
exit's, under the 50° working line.

Stage record, all reproduced from the source builds:

- **Yard A entry:** 91 steps, 89.73 m, cost 897, peak 29.2°,
  NO ISSUES under the true judge, fence line clearance 2.88 m.
- **Yard A back-up:** 44 steps, 44.18 m, cost 442 (grid 44 / 456,
  route checker PASS); line-up combo peak 0.0°. STOP condition
  MET: agreement 8.0° inside the 10° bar (see P8 below).
- **Yard A exit:** 149 steps, 145.23 m, cost 1452, combo peak
  48.2°, settled clean bar met, follower reaches the gate
  (biggest error 2.56 m, final 0.24 m). The 21 docked-start
  artefact contacts stand named, as in the source build.
- **Road leg (corrected):** 4.60 km, moving 331 s; out A 351 /
  B 446; back A 346 / B 441; round trips 697 / 887 s. Census per
  direction: 3 signals, 1 roundabout, 1 pedestrian crosswalk,
  1 gate event; the crosswalk is in zero red counts.
- **Yard B:** entry 137 steps / cost 1458 (A* reference 84 / 1140);
  back-in 103 / 1150; pull-out 127 / 1334; exit 104 / 1363.
  Sweeps: entry peak 31.1°, pull-out + exit 35.7°, back-in 14.0°.
  The reproduction gate — chained table vs the source build's own
  printed numbers — PASS on every figure. (Standing colour from
  the source: the pull-out + exit sweep's minimum trailer-corner
  clearance is 0.18 m — positive, and the tightest number in the
  loop. It is the source build's own figure, reproduced, not a
  new finding.)

**Predictions: 9 of 10 HELD.** P1–P7, P9, P10 held. **P8 MISSED,
standing:** the point values were wrong — the entry's final
heading measures 92.8°, not 90.0°, and the agreement is 8.0°, not
5.2°. Mechanism: the heading is read off the final ~1 m step of
the sampled arc, which chords slightly off the ideal tangent.
The STOP condition itself was MET (8.0° ≤ the 10° bar) — the
miss is on the predicted figures, and it stays.

**Finding F1 — the loop checker's own gap, caught by its negative
control (run 1), fixed in-build.** Run 1 graded P6 MISSED: the
shifted-start sabotage (Yard B entry's start moved 3 cells)
PASSED the checker, because the road→yard handoff is verified by
gate name, and nothing pinned the yard stage's geometric start.
Fix: every yard stage now carries the start anchor its source
build defines, and the loop checker verifies each stage starts
on its anchor. Runs 2 and 3: all three negative controls FAIL as
designed, every other figure identical to run 1 (the run-to-run
diff is the sabotage line, P6's grade, and timing only). The
predictions were not edited; P6's run-1 miss is part of this
record.

**Timing (desk VM, Linux, 4 CPUs, Python 3.12.3; compute only,
acquisition is local files):** Yard B source run 3.0 s; pictures
1.1 s; Yard A stages + road + assembly under 0.6 s combined;
total wall ≈ 4.9 s.

## Verification grade

**(a) at the desk** — the delivered notebook was executed end to
end three times in its delivered configuration (nbconvert,
exit-clean, no error outputs); the delivered copy is that code
with outputs stripped, verified byte-identical in every cell.
Per the close-out rule, the build is complete when his own run
of the notebook reproduces these numbers — that side is still
owed, and this note does not call the build closed until it
lands.

## Change record — Nov 27, 2026 (appended)

- **Defect (found on his PC run, Nov 27, 2026, ~14:58):** the notebook is not self-contained — cell 1 searches the notebook's folder and its parents for the layers root (a folder holding `frobi-map-run2.py`) and loads five source builds from it (the Run 2 map, tuned preset, gate variants, tuned exit, and `wiser-run2/wiser-run2.py` as the Yard B source). Inside the workspace tree those files surround it; in a bare `C:\content` they do not exist — `AssertionError: layers root not found from C:\content`. The desk run lived inside the tree, so the bare-folder seam was never exercised (same family as the Step 7 notebook's missing-folder defect, found the same afternoon).
- **Fix:** `chained-loop-layers-bundle.zip` (5 files, 124,593 B uncompressed) placed beside the notebook and in builds-nov27: the four flat modules at the top level and `wiser-run2/wiser-run2.py` in its subfolder — exactly the layout the notebook's two searches expect. The notebook itself is unchanged, so the run stays identical to the desk run.
- **Verification (desk, Nov 27, 2026):** bundle extracted into an empty folder with the notebook; both searches replayed — layers root located at the folder itself, Yard B source uniquely located. Grade (a) for the fix's seam: ran here, output in hand.
