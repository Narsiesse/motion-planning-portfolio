#!/bin/bash
# Road-leg RETURN FINAL short tile (60 m, westbound): kill stale Gazebo/Nav2/bridge, UDP-only FastDDS
# (SHM lesson), clear SHM locks, run. Installs nothing.
cd "$(dirname "$0")" || exit 1
source /opt/ros/jazzy/setup.bash
[ -f "$HOME/ros2_ws/install/setup.bash" ] && source "$HOME/ros2_ws/install/setup.bash"
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
pkill -f "gz sim|parameter_bridge|planner_server|map_server|static_transform_publisher" 2>/dev/null
sleep 2
ros2 daemon stop 2>/dev/null
rm -f /dev/shm/fastrtps_* /dev/shm/sem.fastrtps_* 2>/dev/null
python3 run_road_bigtile.py
