#!/bin/bash
# v2: kill stale Nav2 nodes, stop ros2 daemon, clear stale FastDDS SHM
# locks, force UDP-only transport (SHM lock broke lifecycle discovery
# at seat v1), then run. Installs nothing.
cd "$(dirname "$0")" || exit 1
source /opt/ros/jazzy/setup.bash
[ -f "$HOME/ros2_ws/install/setup.bash" ] && source "$HOME/ros2_ws/install/setup.bash"
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
pkill -f "nav2_map_server|nav2_planner|planner_server|map_server|static_transform_publisher" 2>/dev/null
sleep 2
ros2 daemon stop 2>/dev/null
rm -f /dev/shm/fastrtps_* /dev/shm/sem.fastrtps_* 2>/dev/null
python3 run_nav2_plan.py
