Family: ROS 2 housing — planner and checker nodes · Relatives: the Run 2 problem in `../../python/run2-comparison-nov13.py` and `../../cpp/run2-astar/`; this is the only ROS build; Questions: none yet · Map: ../../MAP.md

---
# ros2-frobi — the first ROS 2 housing of the FROBI work


Built Nov 14, 2026.

**Status (Dec 14, 2026):** the ROS 2 package compiles and runs on a VM
(ROS 2 Jazzy), and the plan-check loop is verified in Gazebo. Nav2's
Smac Hybrid A* has been benchmarked on the yard map; broader Nav2
integration is **in progress, not complete**.

## What this is

The FROBI planner/checker split from the Python builds, housed in
ROS 2 (Jazzy, Ubuntu 24.04) as two separate C++ nodes passing messages:

- **`planner_node`** — solves the FROBI Run 2 START → STOP problem and
  publishes the path as a `nav_msgs/Path` on the topic **`frobi/path`**
  (republished at 1 Hz so the checker hears it whenever it starts).
- **`checker_node`** — subscribes to `frobi/path` and verifies each
  path: non-empty, steps continuous, no pose inside the obstacle list,
  first pose at START and last pose at STOP. Logs **PASS**, or **FAIL**
  with every reason found.
- **`frobi.launch.py`** — starts both nodes together.

Planner proposes, checker verifies — the project's standing discipline,
now running as two processes talking over a topic instead of two
functions in one notebook. The planner logic moved in unchanged in
spirit (a grid A\*); only the housing is new.

Standard messages only — no custom `.msg` types.

## What is real, what is simplified

**Real (from the Run 2 record):**
- The problem: yard frame 226 × 95 m, **START (92.5, 65.7)** at the gate,
  **STOP (67.0, 45.0)** from the Nov 13 resurvey.
- The entrance island's position and size: 20 × 10 m centred (91.0, 57.8)
  (template v6).
- The two-process discipline itself: independent checker, its own code,
  its own restated numbers, PASS/FAIL logged.

**Simplified (stated plainly):**
- The planner's grid is **coarse: 2 m cells** (113 × 48) with cell-centre
  blocking — not the full Run 2 raster map from `frobi-map-run2.py`.
- The obstacle list is small and embedded in the source: the island as
  an ellipse test, plus two rectangles (a parked-combo block and one
  docked-trailer block). No grass cells, no fence polyline, no docked
  row, no combo footprint or articulation — that full evaluator is the
  separate C++ build `../../cpp/checker-evaluator/`, not this node.
- The path is the raw A\* cell-centre line: no smoothing, no follower.
  The follower is `../../cpp/follower/`; it does not live inside ROS yet.
- The checker's checks are the basic rules above, not the full combo
  grading (footprint / articulation / margins) of the Python checker.

## Layout

```
ros2-frobi/                       <- colcon workspace root
  README.md                       <- this file
  src/
    frobi_planner/
      package.xml
      CMakeLists.txt
      src/planner_node.cpp
      src/checker_node.cpp
      launch/frobi.launch.py
```

## Build and run (Ubuntu 24.04, ROS 2 Jazzy)

If ROS 2 is not installed yet, add its apt repository first
(official ROS 2 Jazzy instructions, condensed):

```bash
sudo apt update && sudo apt install -y curl gnupg software-properties-common
sudo add-apt-repository -y universe
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /usr/share/keyrings/ros-archive-keyring.gpg
study "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu noble main" \
  | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
sudo apt update
sudo apt install -y ros-jazzy-ros-base python3-colcon-common-extensions
```

Then:

```bash
cd ros2-frobi
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash
ros2 launch frobi_planner frobi.launch.py
```

Expected output: the planner logs its path (cell count and length),
the checker logs `FROBI CHECK: PASS` once a second. Stop with Ctrl-C.

On Narsiesse's Mac: ROS 2 Jazzy targets Ubuntu 24.04 — run the same
commands inside an Ubuntu 24.04 VM (or container) on the Mac, not in
macOS directly.

## Compile status (Nov 14, 2026 attempt — superseded by the Dec 14 status above)

**SOURCE COMPLETE — NOT COMPILED HERE (Nov 14, 2026).**

A real compile was attempted on the build VM (Ubuntu 24.04.5, x86_64)
on Nov 14, 2026: the ROS 2 apt repository was added successfully, but
`apt install ros-jazzy-ros-base` failed and the install was stopped
there rather than forced:

```
libzstd-dev : Depends: libzstd1 (= 1.5.5+dfsg2-2build1.1)
              but 1.5.5+dfsg2-2build1.1+hatch1 is to be installed
E: Unable to correct problems, you have held broken packages.
```

Root cause, diagnosed: this VM's image ships `libzstd1` as a locally
rebuilt `+hatch1` variant, and core system packages on the VM (apt
itself, systemd, rsync) link against it. Forcing the stock library in
to satisfy ROS was judged a bad trade on someone else's machine, so
the source stands unverified-by-compiler for now. Nothing in this
README claims a build that did not run.

What WAS verified here, short of compiling:

- The planner's grid math was mirror-checked offline with the same
  numbers in Python: a path exists on the simplified grid — 15 cells,
  35.5 m of cell-centre line, first pose (93.0, 65.0), last pose
  (67.0, 45.0), no pose inside an obstacle, max step 2.83 m against
  the checker's 3.0 m limit. That is a logic check, not a ROS compile.
- `package.xml` is well-formed XML; the launch file parses as Python.

To build and run it later (clean Ubuntu 24.04 machine or VM — e.g. an
Ubuntu 24.04 VM on Narsiesse's Mac), use the exact commands in
"Build and run" above: add the ROS 2 apt repository, install
`ros-jazzy-ros-base python3-colcon-common-extensions`, `colcon
build`, source the setup files, `ros2 launch frobi_planner
frobi.launch.py`. Expected result per the logic check: the planner
logs a 15-cell, ~35.5 m path and the checker logs
`FROBI CHECK: PASS`.
