#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONUTF8=1
python3 run_carla_moving_ego.py --self-test
