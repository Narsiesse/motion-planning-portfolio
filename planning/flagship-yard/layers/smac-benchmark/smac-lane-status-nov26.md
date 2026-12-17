# Smac lane — status note (Nov 26, 2026, ROS block)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## Status: NOT RUN — but the ground under it moved

The Smac lane (Nav2's Smac Hybrid A* on the Run 2 yard, graded by his
combo judge) has **not run**. No Smac path exists, no CSV, no third
row. What changed in the Nov 26, 2026 ROS block is *why* it hasn't
run — the Nov 14 record ("this machine cannot install ROS") is now
half dead. The lane's blockers, in the order they would bite:

1. **WAS the blocker, now dead — ROS itself.** ROS 2 Jazzy is
   installed on the build VM (official apt repo, minimal-set route
   around the libzstd conflict that still kills `ros-jazzy-ros-base`
   verbatim). The Step 7 package compiles there and its nodes
   execute. Full record:
   `../../ros/ros2-frobi/ros-block-build-note.md`.
2. **Mostly dead — Nav2.** Installed on the VM this block, for real
   (apt exit 0, binaries verified on disk): `nav2_planner` with
   `planner_server` at /opt/ros/jazzy/lib/nav2_planner/, the Smac
   plugin libraries `libnav2_smac_planner.so` (+ 2D and lattice
   variants), nav2_costmap_2d, nav2_lifecycle_manager, nav2_msgs,
   nav2_util, nav2_core. `ros2 pkg list` sees 152 packages.
3. **ALIVE — one package: `ros-jazzy-nav2-map-server` does not
   install on this VM.** Its dependency closure includes
   `libzstd-dev`, which demands the stock `libzstd1` this VM's
   image replaces with a `+hatch` rebuild (the Nov 14 root cause).
   Dry-run evidence: every other Nav2 package the lane needs
   resolves clean; map-server alone is blocked. Without it, the
   runbook's step 2 (serve yard_map.yaml) cannot be done with
   Nav2's own server on this machine.
4. **ALIVE and decisive here — this sandbox denies UDP.** Even a
   complete install could not run the lane on this VM: the lane is
   three ROS processes exchanging messages, and the sandbox blocks
   UDP at the syscall level (raw loopback UDP `sendto` →
   `PermissionError: [Errno 1] Operation not permitted`; proven
   during the Step 7 run attempts, six DDS configurations tried).
   ROS 2 inter-process traffic is UDP-based; there is no
   configuration fix for a denied syscall.

## What runs the lane, when he chooses

Any ordinary Ubuntu 24.04 with a normal network stack — the Ubuntu
24.04 VM on his Mac named in the Step 7 README is the standing
candidate. Nothing in this folder needs to change: the runbook in
README.md ("Completing the Smac row after the install") runs
as written — install Nav2 (on a normal machine
`ros-jazzy-nav2-bringup` or the component set above *plus*
`ros-jazzy-nav2-map-server`, which installs fine where libzstd is
stock), serve the map, start the planner server with
smac_params.yaml, run `run_smac_benchmark.py`, re-run
`benchmark.py`. The rigid-vs-articulated caveat in README.md
stands beside any numbers that ever land.

## Grade

Lane: **NOT RUN** (unchanged). Environment claim upgraded from
"cannot install ROS" to: ROS 2 Jazzy + Nav2 planner/Smac
**installed and compile-verified on the build VM**; lane execution
owed on an unrestricted machine, blockers 3–4 above being
properties of this VM, not of the benchmark.

## Update — Dec 7, 2026 (appended; sections above unedited)

**Lane: RUN.** Executed on the Ubuntu 24.04 VM on his Mac, following
the completion runbook: map server and planner server served by hand
and brought live with lifecycle transitions, the runner asked Nav2
for the path, and `benchmark.py` graded it with the same combo judge
as the two local lanes. Results (Run 2 yard, START (92.5, 65.7) →
STOP (67, 45)):

| Planner | Result | Steps | Len m | Cost | Time s | Grass | Curb | Peak |
|---|---|---|---|---|---|---|---|---|
| His Grid A* | path found | 27 | 34.46 | 342 | 0.0012 | 27 | 3 | 71.2 |
| His Hybrid A* | path found | 62 | 76.50 | 644 | 0.0065 | 11 | 0 | 47.5 |
| Nav2 Smac Hybrid A* | path found | 41 | 68.85 | n/a (continuous) | 0.0298 | 1 | 1 | 33.9 |

- The two local lanes reproduced their recorded numbers in the same
  run (Grid A*: 27 steps, cost 342 — REPRODUCED against
  run2-results-nov13.md), so the judge re-verified itself on the way
  through.
- The Smac row under his judges: tractor footprint clean (0 grass
  corners, 0 curb contacts); combo 1 trailer grass corner, 1 curb
  contact; peak articulation 33.9° at step 35, the lowest of the
  three. **Route checker: FAIL — does not end at the goal.**
  Measured from `smac_path.csv`: the path starts exactly at START
  and ends at (67.43, 45.008) with heading 90.00° (north, as the
  runner requests) — **0.43 m from STOP**, inside Nav2's goal
  tolerance and outside the checker's endpoint rule. The FAIL
  stands as the graded result.
- Defect found on first execution: `smac_params.yaml` named the
  planner plugin `nav2_smac_planner/SmacPlannerHybrid` (slash);
  planner_server refuses that form at configure time — the declared
  type is `nav2_smac_planner::SmacPlannerHybrid`. One-character-class
  fix, applied at the seat, in the desk master, in the repo copy,
  and in the staging zip (rebuilt with identical layout; new md5
  ae0c4d941e40c77b0c4e260eab27113f, was fc0cb97726fb3aedcc9c89e8afdabcdd).
  The lane had never executed anywhere before this run; the defect
  is the lane package's own, found by running it.
- `smac_path.csv` (42 poses; planning time 0.0298 s in its first
  line) is filed beside this note.
- The rigid-vs-articulated caveat stands: Nav2 plans one rigid
  footprint; the combo judge grades it as a tractor-trailer anyway.
  The row is a benchmark comparison, not an equivalence claim.

Grade: **lane RUN, grade (a)** — seat run end to end, table and CSV
in hand.

## Variation rep — goal tolerance (Dec 7, 2026, appended)

One variable: the planner's goal `tolerance` (the metres the
planner may stop short of the goal), 0.5 → 0.1, in a variant
params file; the as-run original untouched. Same servers, same
runner, same judges. Predictions registered before the run:
endpoint within 0.15 m of STOP; route checker flips to PASS;
peak articulation ≤ 40° with grass/curb no worse than 1/1;
a path returned under the 5.0 s planning cap.

Result: **the returned path is pose-for-pose identical to the
tolerance-0.5 run** (42 poses, verified by diffing the two CSVs;
only the recorded planning time differs, 0.0384 s vs 0.0298 s).
Endpoint unchanged at (67.43, 45.008) — **0.43 m from STOP**.
P1 MISSED, P2 MISSED (route checker still FAILs the endpoint),
P3 HELD (33.9°, 1/1), P4 HELD.

Finding: at this setup the tolerance dial does not govern the
endpoint — the terminal pose is set by the planner's final
approach, not by the acceptance tolerance. A midpoint run at
0.25 was registered as a possibility and cancelled on this
evidence: both ends of the range return the same path, so a
midpoint can only repeat it. The variation CSV is filed beside
this note as `smac_path_tol01.csv`.
