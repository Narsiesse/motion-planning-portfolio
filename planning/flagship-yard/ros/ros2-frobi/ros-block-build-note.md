# ROS block — build note (Nov 26, 2026)

Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

## What this block is

C++ Step 7 (`frobi_planner`, this folder) shipped SOURCE-ONLY: ROS 2 was
not installed on the build VM, so its package compile is owed (record:
`cpp-step7-ros2-frobi-build-note.md`, README "Compile status"). This block
is the attempt to pay that debt:

1. Attempt a real ROS 2 Jazzy install IN THIS VM (Ubuntu 24.04.5 LTS,
   noble, x86_64 — Jazzy's native target), official apt route, timeboxed,
   logged below.
2. If the install lands: `colcon build` the Step 7 package, run the
   launch file, capture outputs, and update Step 7's build note with the
   compile record, graded honestly.
3. If it does not land: say exactly why, with evidence, and produce the
   Mac setup package (ROS 2 Jazzy via Homebrew — the banked, UNVERIFIED
   lead on record) plus a ready-to-run Step 7 compile script, everything
   unrun labelled UNRUN-BY-US.
4. Nav2/Smac lane (`../../layers/smac-benchmark/`): proceeds
   ONLY if a working environment exists at the end of this block;
   otherwise its build note skeleton is prepared with the lane marked
   NOT RUN and why.

Known history going in: the Nov 14, 2026 attempt on this VM added the
ROS 2 apt repository successfully, but `apt install ros-jazzy-ros-base`
failed on an exact-version conflict — `libzstd-dev` requires
`libzstd1 (= 1.5.5+dfsg2-2build1.1)` while this VM's image ships
`libzstd1` as a locally rebuilt `+hatch` variant that core system
packages (apt itself, systemd, rsync) link against. Forcing the stock
library in was judged a bad trade and the install was stopped, not
forced. That judgement stands in this block too: no forced downgrades
of system libraries.

## Environment census (taken before any attempt, Nov 26, 2026)

- OS: Ubuntu 24.04.5 LTS (noble), x86_64, kernel 7.0.0-44-generic
- User: root (uid=0) — no sudo needed
- Disk: overlay 7.5G total, 7.4G free — TIGHT; ROS variant choice matters
- RAM: 7.7G; CPU: 4 cores
- ROS present: NO (`/opt/ros` absent, no `ros2`/`colcon` on PATH)
- ROS apt repo: NOT currently configured (no ros2.list in
  /etc/apt/sources.list.d)
- libzstd1: installed `1.5.5+dfsg2-2build1.1+hatch2` (locally rebuilt
  variant — the Nov 14 conflict's root cause is still present)
- Package under test: `src/frobi_planner` — deps rclcpp, nav_msgs,
  geometry_msgs, ament_cmake; exec deps launch, launch_ros

## Predictions — written BEFORE the install attempt (misses stand)

- R1: The full `ros-jazzy-ros-base` install will FAIL again on the
  libzstd-dev ↔ libzstd1(+hatch) exact-version conflict, because the
  root cause is unchanged since Nov 14. Confidence: high.
- R2: A minimal Jazzy set covering only frobi_planner's declared deps
  (ros-jazzy-rclcpp, ros-jazzy-nav-msgs, ros-jazzy-geometry-msgs,
  ros-jazzy-ament-cmake, ros-jazzy-launch, ros-jazzy-launch-ros,
  python3-colcon-common-extensions + build tools) will resolve WITHOUT
  pulling libzstd-dev, because the libzstd chain enters ros-base
  through storage/bag packages the planner never uses. Confidence:
  medium — if wrong, the note records which package pulls it.
- R3: If the minimal install lands, `colcon build` succeeds within two
  attempts; the likely friction is a missing build tool
  (cmake / g++ / python3-dev), not source errors — the sources use
  standard Jazzy APIs and were syntax-reviewed at the desk.
  Confidence: medium.
- R4: The launch run will print the planner's path log and the
  checker's `FROBI CHECK: PASS` repeating at ~1 Hz, matching the
  Nov 14 offline-mirror numbers: 15 cells, ~35.5 m cell-centre line,
  first pose (93.0, 65.0), last pose (67.0, 45.0). Confidence:
  medium-high, conditional on R3.
- R5: Disk (7.4G free) fits the minimal set but NOT ros-jazzy-desktop,
  and likely not the full Nav2 stack either. Confidence: high for
  desktop, medium for Nav2.
- R6: If the minimal set also hits the libzstd wall, no compile happens
  in this VM; the deliverable becomes the Mac setup package with
  everything labelled UNRUN-BY-US. No forcing, no downgrades.

## Attempt log

_(appended as the block runs — predictions above are not edited)_

- **Repo setup (Nov 26, 2026, this VM):** full `apt-get update` of the
  stock Ubuntu sources took ~11 min (this VM's apt list processing is
  slow: ~500 MB of lists on 1.5 shared CPUs) but completed; prerequisites
  (curl, gnupg, software-properties-common, locales) installed.
  `add-apt-repository universe` failed with a PermissionError on
  /etc/apt/sources.list (that file is owned by `nobody` and this
  sandbox's root cannot rewrite it) — harmless: universe was already
  enabled in /etc/apt/sources.list.d/ubuntu.sources.
- ROS key fetched from rosdistro (ros.key, 1,167 bytes) into
  /usr/share/keyrings/ros-archive-keyring.gpg; ros2.list written for
  noble. First ROS update failed signature verification because the
  sandbox umask (0007) left the keyring mode 660, unreadable by apt's
  `_apt` user; `chmod 644` fixed it. A targeted update of only the ROS
  source then fetched its lists in ~2 s (2,153 kB).
- **R1 — HELD (confirmed by dry run):** `apt-get install -s
  ros-jazzy-ros-base python3-colcon-common-extensions` fails with the
  Nov 14 error, unchanged in substance:
  `libzstd-dev : Depends: libzstd1 (= 1.5.5+dfsg2-2build1.1) but
  1.5.5+dfsg2-2build1.1+hatch2 is to be installed` /
  `E: Unable to correct problems, you have held broken packages.`
  The full ros-base route is dead on this VM for the diagnosed reason;
  no downgrade was attempted or will be.
- **R2 — resolving as predicted (dry run):** the minimal set
  (ros-jazzy-rclcpp, ros-jazzy-nav-msgs, ros-jazzy-geometry-msgs,
  ros-jazzy-ament-cmake, ros-jazzy-launch, ros-jazzy-launch-ros,
  python3-colcon-common-extensions, build-essential, cmake,
  python3-dev) resolves cleanly: **191 newly installed, 0 upgraded,
  0 to remove** — libzstd-dev is NOT in its dependency closure. Real
  install started from this resolution (log: /tmp/ros-install.log on
  the VM during the block).
- **Install — LANDED.** `apt-get install` of the minimal set: exit 0,
  all 191 packages set up. One gap found on verification: the minimal
  set contains no `ros2` command (ros2cli is its own package and
  rclcpp does not pull it) and no ROS_DISTRO (ros_environment, same
  story). A 9-package supplement (ros-jazzy-ros2cli, ros2pkg, ros2run,
  ros2launch, ros-environment, rclpy) resolved clean and installed,
  exit 0. Verified live: `ROS_DISTRO=jazzy`, `ros2` CLI answers,
  `ros2 pkg list` sees 106 packages, /opt/ros = 79 MB at that point.
  **ROS 2 Jazzy is installed and working on this VM** — by the
  minimal-set route around the libzstd wall, not by ros-base.
- **Build attempt 1 — FAILED on a source defect (not a tool gap).**
  `colcon build` died in package.xml validation:
  `Invalid email "narsiesse@localhost" for person "Narsiesse"`
  (catkin_pkg requires a dotted-domain email; the Nov 26 desk pass had
  confirmed the file *well-formed XML*, which is not the same check —
  only a real build runs the validator). One-line metadata fix:
  maintainer email → `narsiesse@example.com` (reserved placeholder
  domain; no logic, no other file touched).
- **Build attempt 2 — SUCCEEDED.** `colcon build`: `Finished <<<
  frobi_planner [23.0s]`, 1 package finished. **Step 7's compile debt
  is paid: the package compiles under ROS 2 Jazzy on Ubuntu 24.04.**
  Build residue (build/ 14 MB, install/ 5.5 MB, log/) left in the
  workspace as the physical record.
- **Run attempts — planner half verified, message exchange blocked
  by this sandbox.** Six configurations tried:
  1. `ros2 launch frobi_planner frobi.launch.py` (Fast DDS defaults):
     both processes start; planner logs its path; checker logs only
     "listening". 0 PASS in 14 s.
  2. Same, output straight to file, 16 s: identical. 0 PASS.
  3. `ROS_LOCALHOST_ONLY=1`: 0 PASS.
  4. + `FASTDDS_BUILTIN_TRANSPORTS=UDPv4`: 0 PASS.
  5. Cyclone DDS (`ros-jazzy-rmw-cyclonedds-cpp`, installed clean) +
     localhost-only: 0 PASS.
  6. Fast DDS TCPv4 initial-peers profiles (per-node XML, loopback
     only, ports 7410/7412; second variant adding explicit
     physical_port): 0 PASS both variants.
  Root cause, proven at the socket level: a raw Python UDP `sendto`
  to 127.0.0.1 raises `PermissionError: [Errno 1] Operation not
  permitted` in this sandbox — UDP is denied outright, loopback
  included, so no DDS vendor can discover or deliver here. (Raw TCP
  loopback works; the Fast DDS TCP profiles above still did not
  establish a link, and why — profile application vs TCP discovery
  mechanics — was not isolated inside this block's timebox. Not
  claimed as more than an attempt.) Source audit confirms the code
  is not the problem: planner publishes `nav_msgs/Path` on
  `frobi/path` depth 10, checker subscribes to the same topic, type
  and depth, both spin.
  **What the runs DID verify:** the launch file starts both nodes;
  the planner node executes as a real ROS 2 node and logs
  `path found on simplified grid — 15 cells, 35.5 m of cell-centre
  line, START (92.5, 65.7) -> STOP (67.0, 45.0)` — the Nov 14
  offline-mirror numbers (15 cells, 35.5 m) reproduced by the
  compiled C++; the checker node starts and listens. The
  planner→checker PASS exchange remains **unverified-by-run** —
  owed on any machine whose network stack permits UDP (a normal
  Ubuntu 24.04, e.g. an Ubuntu VM on his Mac): no code change is
  needed, only an unrestricted network.
- **Nav2/Smac lane — environment probed package by package.**
  Dry runs: nav2-msgs, nav2-util, nav2-lifecycle-manager,
  nav2-planner and **nav2-smac-planner all resolve clean** (smac
  closure: 231 packages); **nav2-map-server alone is BLOCKED** —
  its dependency closure includes libzstd-dev, the same wall.
  The resolving set was then really installed (see Results) so the
  lane's status rests on binaries on disk, not apt's say-so. The
  lane itself is **NOT RUN**: it needs three ROS processes talking
  (map server, planner server, action client) and this sandbox's
  UDP block stops that before the map-server gap even matters.
  Lane record: `../../layers/smac-benchmark/smac-lane-status-nov26.md`.

## Results and grades

_(appended at the end of the block)_

**What works now, on this VM (all verified this block):**
- ROS 2 Jazzy installed via the official apt repository (minimal-set
  route): rclcpp, nav_msgs, geometry_msgs, ament_cmake, launch,
  launch_ros, ros2cli (+ run/launch/pkg verbs), rclpy, Cyclone RMW,
  and the Nav2 planner-side set (below).
- `frobi_planner` **compiles** (`colcon build`, 23 s) and its nodes
  **execute**: planner computes and publishes the predicted path;
  checker runs and listens.
- Nav2 on disk: nav2_planner's `planner_server` binary and the
  Smac plugin libraries (`libnav2_smac_planner.so` + 2D/lattice)
  installed for real (apt exit 0; 152 packages visible to
  `ros2 pkg list`; /opt/ros 203 MB). Only nav2-map-server is
  missing — blocked by libzstd, per the lane record.

**Prediction grades (predictions at the top of this note, unedited):**
- R1 — **HELD.** ros-base fails on the libzstd conflict, verbatim.
- R2 — **HELD.** The minimal set resolved and installed with no
  libzstd-dev in its closure.
- R3 — **PARTLY HELD.** Build succeeded on attempt 2 of 2, as
  bounded — but the friction was a *source metadata defect*
  (maintainer email), not the predicted missing build tool. The
  mechanism half of R3 is a MISS, recorded as such.
- R4 — **SPLIT.** Planner half HELD exactly: 15 cells, 35.5 m,
  endpoints START (92.5, 65.7) → STOP (67.0, 45.0) from the compiled
  node (the mirror's (93.0, 65.0) was its rounded first pose).
  Checker-PASS half NOT ACHIEVED in this sandbox — blocked by the
  proven UDP policy, not by the code. The prediction as written
  (PASS repeating at ~1 Hz) is a MISS for this VM, with the cause
  evidenced, and stays owed on an unrestricted machine.
- R5 — **HELD** for the minimal set (79 MB — disk never close).
  Desktop was not attempted (moot: ros-base is dead here). Nav2:
  the planner-side set fits and installs; the full lane is blocked
  by one package (map-server) plus the network policy, not disk.
- R6 — **MOOT as framed.** Its condition (minimal set hits the
  wall) did not occur, so no Mac setup package was produced under
  task step 3 — the install it was the fallback for succeeded.
  What remains Mac-shaped is only the two-node PASS confirmation
  and the Smac run, both of which run on his Mac's Ubuntu VM (per
  the Step 7 README) with zero code changes when he chooses.

**Step grade:** Step 7 moves from *source-only / compiled-not-run*
to **compiled and node-verified on ROS 2 Jazzy (this VM)** — compile
grade (a) for the build itself (ran here, output in hand); the
two-node PASS exchange is graded **not yet run anywhere**, blocked
here by sandbox network policy with socket-level evidence.
