#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONUTF8=1
python3 run_carla_obstacle_stop.py --self-test
