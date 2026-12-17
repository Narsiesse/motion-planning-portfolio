# RUN — how to run everything in this repo

> Every command below is taken from the build's own README in this repo — nothing here is invented. If a command and a folder README ever disagree, the folder README wins and this file gets fixed.

## 1. Python builds (`python/`)

Each file in `python/` runs standalone. From inside the `python/` folder:

```bash
python3 run2-comparison-nov13.py
```

The same pattern holds for the other builds (`frobi-map-run2.py`, `run2-tuned-preset-nov13.py`, `run2-tuned-exit-nov13.py`, `run2-exit-post-fixed-nov13.py`, `behaviour-layer-run2-tree.py`, `localization-run2-v5.py`, `day8-circle-footprint.py`, `frobi-feasibility.py`, `days19-23-cost-change.py`).

The notebook twin, `python/days19-23-cost-change.ipynb`, opens in Google Colab: **File → Upload notebook → pick the file → Run all.**

Needs: Python 3 and `matplotlib` (the builds draw their yard figures with it).

## 2. Unit tests (`tests/`)

One command, from the **repo root**:

```bash
python3 -m pytest tests/
```

- **16 tests, all passing** (verified locally Nov 15, 2026).
- Needs `pytest` and `matplotlib` (the build scripts under test import matplotlib).
- The suite runs the included planner scripts themselves as subprocesses and grades the numbers they print — golden-output style; the tests hold no planner logic of their own. Coverage and the design are documented in `tests/README.md`.
- CI re-runs the same suite on every push once the repo is live — see `.github/workflows/tests.yml`.

## 3. C++ ports (`cpp/`)

Each port is one `.cpp` file in its own folder, with its exact build and run commands in that folder's README. The commands as recorded in those READMEs (Mac form uses `clang++`, Linux form uses `g++`; both are `-std=c++17`):

**`cpp/cpp-first-step/`** — the Days 19–23 toy-yard A*, ported:

```bash
clang++ -std=c++17 -O2 astar-cost-change.cpp
./a.out
```

Target: grass 0 → 15 steps, cost 178; grass 5 → 15 steps, cost 208; grass 10 → 21 steps, cost 214.

**`cpp/run2-astar/`** — yard A*, preset, back-up, exit:

```bash
clang++ -std=c++17 -O2 run2-astar.cpp -o run2-astar
./run2-astar
```

**`cpp/checker-evaluator/`** — the independent checker:

```bash
clang++ -std=c++17 -O2 -Wall checker-evaluator.cpp -o checker-evaluator
./checker-evaluator
```

**`cpp/follower/`** — look-ahead path follower:

```bash
g++ -std=c++17 -O2 -Wall follower.cpp -o follower
./follower
```

(`clang++` form is in the folder README as well.)

**`cpp/localization-v5/`** — the adopted localization estimator:

```bash
g++ -std=c++17 -O2 -Wall -o localization-v5 localization-v5.cpp
./localization-v5
```

**`cpp/hybrid-astar/`** — Hybrid A*, both variants:

```bash
clang++ -std=c++17 -O2 -Wall hybrid-astar.cpp -o hybrid-astar
./hybrid-astar
```

**`cpp/behaviour-tree/`** — the gate-encounter decision tree:

```bash
g++ -std=c++17 -O2 -Wall -o behaviour-tree behaviour-tree.cpp
./behaviour-tree
```

**`cpp/standing-lines/`** — both standing exit lines, graded:

```bash
clang++ -std=c++17 -O2 -Wall standing-lines.cpp -o standing-lines
./standing-lines
```

Each port's README carries the target numbers its output must reproduce — the ports were verified against their Python twins (exact matches; the Hybrid A* port's output is byte-for-byte identical to the Python's), and several folders keep the recorded outputs (`cpp-output.txt`, `python-output.txt`) beside the source for comparison.

## 4. ROS 2 package (`ros/ros2-frobi/`) — read this first

**Status (Dec 14, 2026): compiled and running on a VM** under ROS 2 Jazzy, with the plan-check loop verified in Gazebo; broader Nav2 integration is in progress. (History: a Nov 14, 2026 compile attempt stopped at install on a `libzstd1` conflict; the diagnosis is in `ros/ros2-frobi/README.md`.)

On a **clean Ubuntu 24.04** machine or VM (on a Mac, run these inside an Ubuntu 24.04 VM — ROS 2 Jazzy does not run in macOS directly), the build commands from `ros/ros2-frobi/README.md` are:

If ROS 2 is not installed yet, add its apt repository first (official ROS 2 Jazzy instructions, condensed, as recorded in that README):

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

Then build and run:

```bash
cd ros2-frobi
source /opt/ros/jazzy/setup.bash
colcon build
source install/setup.bash
ros2 launch frobi_planner frobi.launch.py
```

Expected output, per the offline logic check: the planner logs its path (15 cells, ~35.5 m of cell-centre line on the package's simplified 2 m grid) and the checker logs `FROBI CHECK: PASS` once a second. Stop with Ctrl-C. The simplifications in this package (coarse grid, small embedded obstacle list, basic checker rules — not the full combo evaluator) are stated plainly in its README.
