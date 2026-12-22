#!/bin/bash
# Phase3: kill stale Gazebo/Nav3/bridge, UDP-only FastDDS (Phase2 v3
# SHM lesson), clear SHM locks, run. Installs nothing.
cd "$(dirname "$0")" || exit 1
source /opt/ros/jazzy/setup.bash
[ -f "$HOME/ros2_ws/install/setup.bash" ] && source "$HOME/ros2_ws/install/setup.bash"
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
pkill -f "gz sim|parameter_bridge|nav3_map_server|nav3_planner|planner_server|map_server|static_transform_publisher" 2>/dev/null
sleep 2
ros2 daemon stop 2>/dev/null
rm -f /dev/shm/fastrtps_* /dev/shm/sem.fastrtps_* 2>/dev/null
python3 run_gazebo_drive.py
