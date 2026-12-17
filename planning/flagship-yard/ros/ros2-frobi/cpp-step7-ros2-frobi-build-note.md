# C++ Step 7 — ROS 2 package frobi_planner (planner node + checker node) — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

Walk-through notebook for plan build #6 of `../BUILD-PLAN-nov14.md`.
Python twin: the Run 2 START → STOP problem, housed in ROS 2 Jazzy. The C++ port itself was built and verified Nov 14, 2026
(record: `../BUILD-LOG-nov14.md`, `../VERIFICATION-nov14.md`); this step adds
the Colab-style walk-through notebook in the Step 1 / Step 2 pattern, plus a
fresh desk compile + run of the delivered notebook's own code cells.


## Predictions — written BEFORE the desk run of this notebook

- P1: NO compile prediction is made: ROS 2 is not installed on this VM (Nov 14 install attempt failed on a libzstd version conflict, recorded in the build README). This step is a SOURCE walk-through, labelled compiled-not-run / source-only, exactly as the plan's honesty rules require.
- P2: Logic prediction (from the Nov 14 offline mirror check, labelled a logic check not a compile): on the simplified 2 m grid a path exists — 15 cells, 35.5 m cell-centre line, first pose (93.0, 65.0), last pose (67.0, 45.0), max step 2.83 m under the checker's 3.0 m limit
- P3: The desk pass will re-run that offline mirror in Python and syntax-check what can be checked without ROS headers (package.xml well-formed, launch file parses)

## Desk run results

_(appended after the run — predictions above are not edited)_

Desk pass Nov 26, 2026: ROS 2 still not installed on this VM (no /opt/ros) — no compile attempted or claimed. The notebook's own check cell was run: package.xml well-formed XML — CONFIRMED; launch file parses as Python — CONFIRMED.
- Grades: P1 stands (no compile, honest label kept). P2 (offline-mirror logic numbers) NOT re-run at the desk — the Nov 14 mirror was not saved as a file, so it stands as the Nov 14 record, labelled as such; the notebook states this. P3 HELD.
- **Grade: source-only / compiled-not-run**, exactly as the plan's honesty rules require. Compile owed on a clean Ubuntu 24.04 + ROS 2 Jazzy machine (the ROS block).

## Compile record — ROS block, Nov 26, 2026 (appended; sections above unedited)

Full record: `ros-block-build-note.md` (this folder). Summary:

- **ROS 2 Jazzy is now installed on this VM** (Ubuntu 24.04.5, official
  apt repository). The full `ros-jazzy-ros-base` still fails on the
  Nov 14 libzstd conflict (root cause unchanged: `libzstd1` is a
  `+hatch2` local rebuild) — the install landed by the minimal-set
  route instead: the packages this package actually declares
  (rclcpp, nav_msgs, geometry_msgs, ament_cmake, launch, launch_ros)
  plus colcon/build tools and the ros2 CLI set. None of that closure
  touches libzstd-dev.
- **First `colcon build` FAILED on this package's own metadata:**
  `Invalid email "narsiesse@localhost" for person "Narsiesse"` —
  catkin_pkg's validator requires a dotted-domain email. (The desk
  pass above confirmed the XML *well-formed*; validity is a stricter
  check only the real toolchain runs.) Fixed in one line:
  maintainer email → `narsiesse@example.com`. No other source change.
- **Second `colcon build` SUCCEEDED:** `Finished <<< frobi_planner
  [23.0s]`. **The compile owed since Nov 14 is paid.**
- **Run:** the launch file starts both nodes. The planner node logs
  `path found on simplified grid — 15 cells, 35.5 m of cell-centre
  line, START (92.5, 65.7) -> STOP (67.0, 45.0)` — P2's offline-mirror
  numbers (15 cells, 35.5 m) reproduced by the compiled C++ node,
  so **P2 is now HELD by execution**, not just by the mirror. The
  checker node starts and listens on frobi/path, but the PASS
  exchange did **not** occur on this VM: the sandbox denies UDP
  outright (raw loopback UDP `sendto` → `PermissionError: [Errno 1]
  Operation not permitted`), so no DDS configuration can deliver
  messages here — six configurations were tried and the block is
  proven at the socket level, with the sources audited clean (same
  topic, type, QoS depth; both nodes spin). The two-node PASS
  remains owed on an unrestricted Ubuntu 24.04 (e.g. an Ubuntu VM
  on his Mac); no code change is needed for it.
- **New grade: compiled and node-verified on ROS 2 Jazzy** —
  compile grade (a) (ran here, output in hand); the planner→checker
  PASS exchange is graded **not yet run anywhere**, with the blocker
  evidenced.

## Change record — Nov 27, 2026 (appended; sections above unedited)

- **Defect (found on his Colab run, Nov 27, 2026, ~14:44):** the walk-through notebook's five `%%writefile` cells write into `src/frobi_planner/...` but no cell created those folders — `FileNotFoundError` on a fresh Colab runtime. The Nov 26 desk pass missed it because the desk workspace already contained the package tree; the fresh-directory seam was never exercised. The notebook's grade for that seam was (b) in substance while the note read as checked — recorded here as the miss it was.
- **Fix (approved by him Nov 27, 2026, 14:50):** one setup cell inserted as the notebook's first code cell — `os.makedirs(..., exist_ok=True)` for `src/frobi_planner/src` and `src/frobi_planner/launch` (the `-p` parents come with them). No other cell changed.
- **Verification of the fix (desk, Nov 27, 2026):** the patched notebook's code cells were executed in order in an empty directory: setup cell ran, all five files written, verify cell output identical to his unblocked run (package.xml well-formed; launch file parses). Grade (a) for the patch: ran here, output in hand.
- The patched notebook replaces the builds-nov27 Drive copy; the workspace copy in this folder is canonical.

## Update — Dec 7, 2026 (appended; sections above unedited)

The completion runbook ran end to end on the Ubuntu 24.04 VM on his
Mac (UTM; VM host name "beulah"):

- ROS 2 Jazzy installed from the official apt repo by the minimal-set
  route (the libzstd wall avoided as designed); verify: ROS_DISTRO
  `jazzy`, 106 packages after the CLI supplement. Nav2 set installed
  complete, including `nav2_map_server` — the package that could not
  install on the build VM.
- The package compiled clean in that environment:
  `Finished <<< frobi_planner [31.2s]`.
- **The two-node PASS exchange ran.** `ros2 launch frobi_planner
  frobi.launch.py` produced the planner line and, at ~1 Hz, the
  checker line: "FROBI CHECK: PASS — 15 poses, 35.5 m, steps
  continuous, no pose inside an obstacle, endpoints at START/STOP."
  Zero FAIL lines. The numbers match the expected lines in the
  runbook exactly. The UDP blocker recorded above is a property of
  the old build VM's sandbox; on stock Ubuntu the exchange works as
  written, with no code changes.
- Runbook gap found on the day: the runbook's Step 4 supplement does
  not list `ros-jazzy-ros2lifecycle`, which its own Step 9 needs for
  `ros2 lifecycle set`. Installed at the seat; recorded here.

New grade: **planner→checker PASS exchange — run, verified, grade
(a)** (seat run, output photographed). The item this note carried as
owed since Nov 26 is closed.
