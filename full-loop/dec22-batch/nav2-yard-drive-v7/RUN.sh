#!/bin/bash
# Nav2 RPP drives Gazebo yard gate->B7. Census gate is in the runner
# (BLOCKED_MISSING_STACK JSON, installs nothing). Cleanup pattern from
# Phase 2 v2 / v7 seat lessons: kill stale nodes, UDP-only FastDDS
# (SHM lock broke lifecycle discovery), clear stale SHM locks.
cd "$(dirname "$0")" || exit 1
source /opt/ros/jazzy/setup.bash
[ -f "$HOME/ros2_ws/install/setup.bash" ] && source "$HOME/ros2_ws/install/setup.bash"
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
export PYTHONUTF8=1
pkill -f "gz sim|parameter_bridge|map_server|planner_server|controller_server|smoother_server|behavior_server|bt_navigator|static_transform_publisher" 2>/dev/null
sleep 2
ros2 daemon stop 2>/dev/null
rm -f /dev/shm/fastrtps_* /dev/shm/sem.fastrtps_* 2>/dev/null
python3 run_nav2_drive.py
echo "RUN FINISHED - send ros-nav2-drive-results-dec22-v7.json back"
