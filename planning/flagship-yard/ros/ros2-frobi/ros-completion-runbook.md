Built with AI assistance (Beulah), directed, run, and reviewed by Narsiesse — assistance labelled openly, per his standing rule.

# ROS COMPLETION RUNBOOK — the two owed runs, on the Mac's Ubuntu VM

Written Nov 27, 2026, the night before, so tomorrow runs
with zero mid-run discovery (his Nov 27 rule). This
runbook completes the two items the Nov 26 ROS block
left owed — full record in `ros-block-build-note.md`:

1. **The two-node planner→checker PASS exchange** for
   the `frobi_planner` package (Step 7). The package
   **compiles** under ROS 2 Jazzy and the planner node
   **executes and publishes** — both verified Nov 26.
   What never ran anywhere is the checker receiving the
   path and logging PASS: the build VM's sandbox denies
   UDP at the syscall level (proven, six DDS
   configurations), so no two ROS processes can talk
   there. The code is not the problem — planner and
   checker agree on topic (`frobi/path`), type
   (`nav_msgs/Path`) and depth (10), per the source
   audit in the block note.
2. **The Smac lane run** (Nav2's Smac Hybrid A* on the
   Run 2 yard, graded by his combo judge). Status:
   NOT RUN (`../../layers/smac-benchmark/
   smac-lane-status-nov26.md`). Its blockers were this
   VM's UDP policy and one package
   (`ros-jazzy-nav2-map-server`, whose closure pulls the
   libzstd-dev this VM cannot install). Both blockers
   are properties of the build VM, not of the lane.

**On an ordinary Ubuntu 24.04 — this runbook's VM —
neither blocker exists, and no code changes are
expected anywhere.** If a step below produces something
other than its stated expected output, stop and report
it as a finding; do not improvise around it.

## Prerequisites — all stated up front

- **The Mac** (macOS 12.7.6, Monterey). Free disk on the
  Mac: **≥ 90 GB** (Ubuntu ISO ~3–6 GB, VM disk 64–80 GB,
  working room). RAM: 16 GB preferred; 8 GB works with
  the VM at 4 GB. Internet for downloads (~10 GB total
  across the ISO and the apt installs).
- **Time:** one evening, mostly downloads and installs
  (the plan's own estimate for the install session).
- **Files to stage first (desk step, before the
  evening):** two small zips in the **builds-nov27**
  Google Drive folder —
  `frobi_planner-src.zip` (the package source from this
  folder's `src/`, ~32 KB) and `smac-benchmark.zip`
  (the lane folder from
  `../../layers/smac-benchmark/`, ~100 KB).
  If either is missing from builds-nov27 when you start,
  that staging step is owed — it is a one-minute desk
  job, flagged in the Nov 27 prep report.
- **What you send back at the end:** a photo or
  screenshot of the PASS lines and of the benchmark
  table, plus the `smac_path.csv` file itself. The desk
  updates the Step 7 note and the Smac lane record from
  those.

## Step 0 — Identify the Mac's chip, pick the route

On the Mac: Apple menu (top-left) → **About This Mac**.

- It says **"Chip: Apple M…"** → **Apple Silicon.**
- It says **"Processor: Intel Core …"** → **Intel.**

(Cross-check in the Mac's Terminal if the panel is
ambiguous: `uname -m` prints `arm64` for Apple Silicon,
`x86_64` for Intel.)

| | Apple Silicon | Intel |
|---|---|---|
| VM tool | **UTM** (free) | **UTM** (free) |
| UTM mode | Virtualize, ARM64 | Virtualize, x86_64 |
| Ubuntu image | 24.04 **arm64** desktop ISO (~3.3 GB) | 24.04 **amd64** desktop ISO (~6 GB) |

Facts behind the table, verified Nov 27, 2026: UTM's
current release (5.0.x) requires **macOS 12.0 or
later** — it runs on this Mac's Monterey 12.7.6. UTM is
at mac.getutm.app and on the App Store. Ubuntu publishes
the 24.04 desktop ISO for both architectures
(`ubuntu-24.04.x-desktop-arm64.iso` and
`ubuntu-24.04.x-desktop-amd64.iso`, cdimage.ubuntu.com).
ROS 2 Jazzy deb packages are Tier 1 on Ubuntu 24.04 for
**both** arm64 and amd64 (REP-2000) — the architecture
changes nothing in any later step; every package name
below is identical on both.

**Do not** take an emulation route (an x86 guest on an
Apple Silicon Mac or vice versa): same-arch
virtualization is the only route this runbook covers.

## Step 1 — UTM and the Ubuntu VM

1. Install UTM on the Mac (App Store or mac.getutm.app),
   and download the Ubuntu ISO for your chip (table
   above) to the Mac.
2. In UTM: **Create a New Virtual Machine → Virtualize
   → Linux**, architecture per the table, and point it
   at the ISO.
3. VM settings:
   - **Memory: 8192 MB** (4096 MB minimum on an 8 GB Mac)
   - **CPU cores: 4** (2 minimum)
   - **Disk: 80 GB** (64 GB minimum — ROS + Nav2 +
     Gazebo headroom lives here)
4. Boot the VM and run the Ubuntu installer with
   defaults (name, username, password are yours to
   choose — the password is set by you, in the
   installer, and never written down by anyone else).
   When it offers, tick "install third-party software"
   off — nothing in this runbook needs it.
5. Reboot into the installed system and remove the ISO
   from the VM's drives (UTM: the VM's settings → the
   CD/DVD drive → Clear), so later boots go straight to
   disk.

## Step 2 — Ubuntu first updates and prerequisites

In the VM, open Terminal. Every command in its own
block, in order:

```
sudo apt update && sudo apt upgrade -y
```

```
sudo apt install -y curl gnupg software-properties-common locales build-essential cmake python3-dev unzip
```

## Step 3 — The ROS 2 apt repository (the block note's route)

```
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
```

```
sudo chmod 644 /usr/share/keyrings/ros-archive-keyring.gpg
```

(The chmod is belt-and-braces: a restrictive umask left
this keyring unreadable by apt once before, on the
build VM, and cost a debugging round. It is harmless
where it is not needed.)

```
study "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu noble main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
```

```
sudo apt update
```

## Step 4 — ROS 2 Jazzy, the MINIMAL SET (not ros-base)

This is the install the Nov 26 block verified package
by package — deliberately **not** the
`ros-jazzy-ros-base` metapackage: ros-base's closure
pulls `libzstd-dev`, which is the documented wall on
the build VM. On this stock Ubuntu the minimal set is
also simply everything the work needs, nothing it
doesn't:

```
sudo apt install -y ros-jazzy-rclcpp ros-jazzy-nav-msgs ros-jazzy-geometry-msgs ros-jazzy-ament-cmake ros-jazzy-launch ros-jazzy-launch-ros python3-colcon-common-extensions build-essential cmake python3-dev
```

Then the supplement the block found necessary (the
minimal set contains no `ros2` command — ros2cli is its
own package):

```
sudo apt install -y ros-jazzy-ros2cli ros-jazzy-ros2pkg ros-jazzy-ros2run ros-jazzy-ros2launch ros-jazzy-ros-environment ros-jazzy-rclpy
```

Verify the environment before going further:

```
source /opt/ros/jazzy/setup.bash
```

```
study $ROS_DISTRO && ros2 pkg list | wc -l
```

Expected: `jazzy`, and a package count in the low
hundreds. (Add the `source` line to `~/.bashrc` if you
want it in every new terminal; this runbook sources it
explicitly where it matters.)

## Step 5 — Nav2 and the Smac plugin (map-server included)

```
sudo apt install -y ros-jazzy-nav2-msgs ros-jazzy-nav2-util ros-jazzy-nav2-lifecycle-manager ros-jazzy-nav2-planner ros-jazzy-nav2-smac-planner ros-jazzy-nav2-costmap-2d ros-jazzy-nav2-core ros-jazzy-nav2-map-server
```

Every package in this line resolved clean in the Nov 26
block's dry runs; `ros-jazzy-nav2-map-server` is the one
that could not install on the build VM (libzstd) and
installs normally here, on stock Ubuntu. If this
command errors, that is a finding — stop and report the
exact error.

## Step 6 — Bring the workspace over

In the VM's browser, open Google Drive → **builds-nov27**
and download `frobi_planner-src.zip` and
`smac-benchmark.zip` (they land in `~/Downloads`).

```
mkdir -p ~/ros2_ws/src
```

```
unzip -o ~/Downloads/frobi_planner-src.zip -d ~/ros2_ws/src
```

```
ls ~/ros2_ws/src/frobi_planner
```

Expected listing: `CMakeLists.txt`, `launch`,
`package.xml`, `src`. If the zip unpacked with an extra
nesting level, move the `frobi_planner` folder so that
`package.xml` sits exactly at
`~/ros2_ws/src/frobi_planner/package.xml`.

```
unzip -o ~/Downloads/smac-benchmark.zip -d ~
```

```
ls ~/smac-benchmark
```

Expected: `benchmark.py`, `run_smac_benchmark.py`,
`smac_params.yaml`, `yard_map.pgm`, `yard_map.yaml`
(plus README files).

## Step 7 — Build the package

```
cd ~/ros2_ws
```

```
colcon build
```

Expected: `Finished <<< frobi_planner` — the Nov 26
build on the build VM took 23.0 s; a Mac VM should be in
that neighbourhood, no promise made. A failure here is
a finding (the sources compiled clean on Nov 26 with no
changes since — the package.xml on file already carries
the maintainer-email fix that the first Nov 26 build
required).

```
source install/setup.bash
```

## Step 8 — THE TWO-NODE RUN (owed item 1)

```
ros2 launch frobi_planner frobi.launch.py
```

Expected output — the planner half is the exact log
line the compiled node produced on Nov 26; the checker
half is the PASS line as written in
`checker_node.cpp`, with the same numbers:

```
[frobi_planner]: path found on simplified grid — 15 cells, 35.5 m of cell-centre line, START (92.5, 65.7) -> STOP (67.0, 45.0)
[frobi_checker]: FROBI CHECK: PASS — 15 poses, 35.5 m, steps continuous, no pose inside an obstacle, endpoints at START/STOP.
```

The planner republishes on a timer, so the PASS line
repeats at ~1 Hz. **Success = at least one PASS line
and zero FAIL lines.** Let it run ~15 seconds, then
Ctrl+C.

If 30 seconds pass with the planner line present but no
PASS: open a second terminal and check the topic is
live —

```
source /opt/ros/jazzy/setup.bash && source ~/ros2_ws/install/setup.bash && ros2 topic list
```

`/frobi/path` should be listed. Anything beyond this
check is a finding to report, not a step to improvise:
the exchange has never had a working network before,
so a surprise here is information, and it gets
recorded, not patched over.

## Step 9 — THE SMAC LANE (owed item 2)

Three terminals, each starting with:

```
source /opt/ros/jazzy/setup.bash && source ~/ros2_ws/install/setup.bash
```

**Terminal 1 — serve the yard map** (this command
occupies terminal 1; leave it running):

```
ros2 run nav2_map_server map_server --ros-args -p yaml_filename:=$HOME/smac-benchmark/yard_map.yaml
```

**Terminal 2 — the planner server with the Smac
configuration** (likewise occupies its terminal):

```
ros2 run nav2_planner planner_server --ros-args --params-file $HOME/smac-benchmark/smac_params.yaml
```

**Terminal 3 — lifecycle, the runner, and the judge.**
With both servers up, bring each one live, in this
order:

```
ros2 lifecycle set /map_server configure
```

```
ros2 lifecycle set /map_server activate
```

```
ros2 lifecycle set /planner_server configure
```

```
ros2 lifecycle set /planner_server activate
```

Then the runner and the judge:

```
cd ~/smac-benchmark
```

```
python3 run_smac_benchmark.py
```

```
python3 benchmark.py
```

**Expected artifacts:**

- `smac_path.csv` in `~/smac-benchmark` — x, y, heading
  per pose in the model frame, with Nav2's own planning
  time recorded in the file's first line. One stated
  difference rides along (from the lane's README): Nav2
  plans to a *pose*, so the runner asks for goal heading
  **north** — the facing the job needs at STOP — where
  the local lanes were asked the bare cell question.
- The benchmark table printed by `benchmark.py` with
  the **third (Smac) row filled in with measured
  numbers**, graded by the same combo judge as the two
  local lanes.
- The **rigid-vs-articulated caveat stands beside any
  numbers that land**: Nav2 plans one rigid footprint;
  his combo swings a trailer. The row is a benchmark
  comparison, not an equivalence claim.

## Step 10 — Send back and stop

- Photo/screenshot of the Step 8 PASS lines and the
  Step 9 benchmark table; attach `smac_path.csv` in
  chat. The desk then updates the Step 7 build note
  (PASS exchange: run, verified) and the Smac lane
  status note (lane: RUN, with its numbers) — those
  record updates are desk work, not VM work.
- The VM can simply be shut down; it is now the standing
  ROS machine for the Gazebo build that follows
  (`gazebo-build-spec-nov27.md`, beside this runbook).
