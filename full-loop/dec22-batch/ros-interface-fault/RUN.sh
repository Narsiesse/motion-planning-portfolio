#!/bin/bash
# ROS 2 interface + fault injection (VM). Census gate in runner:
# missing stack writes BLOCKED JSON, installs nothing.
cd "$(dirname "$0")" || exit 1
source /opt/ros/jazzy/setup.bash
[ -f "$HOME/ros2_ws/install/setup.bash" ] && source "$HOME/ros2_ws/install/setup.bash"
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
export PYTHONUTF8=1
pkill -f "synthetic_publishers|fault_injector|interface_consumer" 2>/dev/null
sleep 1
ros2 daemon stop 2>/dev/null
rm -f /dev/shm/fastrtps_* /dev/shm/sem.fastrtps_* 2>/dev/null
python3 run_ros_interface_fault.py --self-test || exit 1
python3 run_ros_interface_fault.py
echo "RUN FINISHED - send ros-interface-fault-results-dec22.json back"
